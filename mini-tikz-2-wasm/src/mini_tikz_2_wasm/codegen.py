"""Emit a WebAssembly draw function for the Canvas host contract."""

import math
from struct import pack

from .errors import Diagnostic, StepResult
from .symbol_table import SymbolTable

# Function types are represented by the number of f64 parameters and results.
_SIGNATURES = {
    "moveTo": (2, 0), "lineTo": (2, 0), "stroke": (0, 0),
    "fillCircle": (3, 0), "sin": (1, 1), "cos": (1, 1),
}
_F64 = b"\x7c"
_BINARY = {"+": b"\xa0", "-": b"\xa1", "*": b"\xa2", "/": b"\xa3"}
_ABS, _NEG, _SQRT = b"\x99", b"\x9a", b"\x9f"
_EQ, _LT, _LE, _GT = b"\x61", b"\x63", b"\x65", b"\x64"
_END = b"\x0b"


class _CodegenError(Exception):
    def __init__(self, message, source, *, code="GEN001"):
        super().__init__(message, source)
        self.code = code


def _unsigned(value):
    """Encode a nonnegative WebAssembly index or length as unsigned LEB128."""
    result = bytearray()
    while value >= 128:
        result.append((value & 127) | 128)
        value >>= 7
    result.append(value)
    return bytes(result)


def _vector(items):
    return _unsigned(len(items)) + b"".join(items)


def _sized(data):
    return _unsigned(len(data)) + data


def _name(name):
    return _sized(name.encode("utf-8"))


def _section(number, data):
    return bytes([number]) + _sized(data)


class _Emitter:
    def __init__(self):
        self.instructions = bytearray()
        self.imports = {}
        self.local_count = 0

    def emit(self, *instructions):
        for instruction in instructions:
            self.instructions.extend(instruction)

    def local(self):
        index = self.local_count
        self.local_count += 1
        return index

    def get(self, index):
        self.emit(b"\x20", _unsigned(index))  # local.get

    def set(self, index):
        self.emit(b"\x21", _unsigned(index))  # local.set

    def const(self, number):
        self.emit(b"\x44", pack("<d", number))  # f64.const

    def call(self, name):
        index = self.imports.setdefault(name, len(self.imports))
        self.emit(b"\x10", _unsigned(index))  # call

    def binding(self, scope, kind, source):
        name = source["name"]
        binding = scope.lookup((kind, name))
        if binding is None:
            label = "node" if kind == "node" else "loop variable"
            raise _CodegenError(f"missing binding for {label} {name!r}", source, code="GEN002")
        return binding

    def expression(self, expr, scope):
        if type(expr) in (float, int):
            self.const(expr)
            return
        match expr["kind"]:
            case "Number":
                self.const(expr["value"])
            case "Variable":
                self.get(self.binding(scope, "loopVariable", expr))
            case "Unary":
                self.expression(expr["operand"], scope)
                if expr["operator"] == "-":
                    self.emit(_NEG)
                elif expr["operator"] != "+":
                    raise _CodegenError("no Wasm translation for unary operator", expr, code="GEN003")
            case "Binary":
                instruction = _BINARY.get(expr["operator"])
                if instruction is None:
                    raise _CodegenError("no Wasm translation for binary operator", expr, code="GEN003")
                self.expression(expr["left"], scope)
                self.expression(expr["right"], scope)
                self.emit(instruction)
            case "Call":
                self.expression(expr["argument"], scope)
                function = expr["function"]
                if function == "sqrt":
                    self.emit(_SQRT)
                elif function in {"sin", "cos"}:
                    self.call(function)
                else:
                    raise _CodegenError(f"no Wasm translation for function {function!r}", expr, code="GEN003")
            case kind:
                raise _CodegenError(f"no Wasm translation for expression {kind!r}", expr, code="GEN003")

    def point(self, point, scope):
        if point.get("kind") == "NodeRef":
            x, y = self.binding(scope, "node", point)
            self.get(x)
            self.get(y)
        else:
            self.expression(point["x"], scope)
            self.expression(point["y"], scope)

    def statements(self, body, scope):
        for statement in body:
            try:
                self.statement(statement, scope)
            except (KeyError, TypeError, ValueError, OverflowError, AttributeError) as error:
                raise _CodegenError("malformed AST statement", statement) from error

    def statement(self, statement, scope):
        match statement["kind"]:
            case "Node":
                self.declare_node(statement, scope)
            case "Draw":
                first, *remaining = statement["points"]
                if not remaining:
                    raise _CodegenError("draw path must contain at least two points", statement)
                self.point(first, scope)
                self.call("moveTo")
                for point in remaining:
                    self.point(point, scope)
                    self.call("lineTo")
                self.call("stroke")
            case "Foreach":
                self.foreach(statement, scope)
            case kind:
                raise _CodegenError(f"no Wasm translation for statement {kind!r}", statement, code="GEN003")

    def declare_node(self, statement, scope):
        self.point(statement["position"], scope)
        x, y = self.local(), self.local()
        self.set(y)
        self.set(x)
        name = statement["name"]
        if not scope.define(("node", name), (x, y)):
            raise _CodegenError(f"duplicate binding for node {name!r}", statement, code="GEN002")
        self.get(x)
        self.get(y)
        self.const(3)
        self.call("fillCircle")

    def foreach(self, statement, scope):
        counter, limit, step, next_value = (self.local() for _ in range(4))
        self.expression(statement["start"], scope)
        self.set(counter)
        self.expression(statement["end"], scope)
        self.set(limit)
        inner = SymbolTable(scope)
        inner.define(("loopVariable", statement["variable"]), counter)

        self.emit(b"\x02\x40")  # block $exit
        for bound in (counter, limit):
            self.get(bound)
            self.emit(_ABS)
            self.const(math.inf)
            self.emit(_LT, b"\x45", b"\x0d\x00")  # i32.eqz; br_if $exit

        self.const(-1)
        self.const(1)
        self.get(counter)
        self.get(limit)
        self.emit(_GT, b"\x1b")  # select -1 for a descending range, +1 otherwise
        self.set(step)

        self.emit(b"\x03\x40")  # loop $repeat
        # Multiplying both sides by the step lets one comparison handle both directions.
        self.get(counter)
        self.get(step)
        self.emit(_BINARY["*"])
        self.get(limit)
        self.get(step)
        self.emit(_BINARY["*"], _LE, b"\x45", b"\x0d\x01")  # exit past the limit
        self.statements(statement["body"], inner)

        self.get(counter)
        self.get(step)
        self.emit(_BINARY["+"], b"\x22", _unsigned(next_value))  # local.tee
        self.get(counter)
        self.emit(_EQ, b"\x0d\x01")  # exit if f64 rounding prevents progress
        self.get(next_value)
        self.set(counter)
        self.emit(b"\x0c\x00", _END, _END)  # br $repeat; end loop; end block

    def module(self):
        draw_signature = (0, 0)
        signatures = list(dict.fromkeys([*(_SIGNATURES[name] for name in self.imports), draw_signature]))
        types = [b"\x60" + _vector([_F64] * params) + _vector([_F64] * results)
                 for params, results in signatures]
        imports = [_name("env") + _name(name) + b"\x00" + _unsigned(signatures.index(_SIGNATURES[name]))
                   for name in self.imports]
        draw_type = _unsigned(signatures.index(draw_signature))
        draw_export = _name("draw") + b"\x00" + _unsigned(len(imports))
        locals_ = [_unsigned(self.local_count) + _F64] if self.local_count else []
        function = _sized(_vector(locals_) + self.instructions + _END)
        return (
            b"\x00asm\x01\x00\x00\x00"
            + _section(1, _vector(types))
            + (_section(2, _vector(imports)) if imports else b"")
            + _section(3, _vector([draw_type]))
            + _section(7, _vector([draw_export]))
            + _section(10, _vector([function]))
        )


def codegen(analyzed: dict) -> StepResult:
    """Generate a Wasm binary from the successful semantic stage's output."""
    ast = analyzed.get("ast") if isinstance(analyzed, dict) else None
    if not isinstance(ast, dict) or ast.get("kind") != "Program" or not isinstance(ast.get("body"), list):
        return StepResult(errors=[Diagnostic.at("codegen", "expected an analyzed Program AST", ast, code="GEN001")])

    emitter = _Emitter()
    try:
        emitter.statements(ast["body"], SymbolTable())
        return StepResult(emitter.module())
    except _CodegenError as error:
        return StepResult(errors=[Diagnostic.at("codegen", *error.args, code=error.code)])
    except RecursionError:
        return StepResult(errors=[Diagnostic.at("codegen", "AST is nested too deeply", ast, code="GEN004")])
