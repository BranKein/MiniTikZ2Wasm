"""Resolve scoped names and check constant expressions without rewriting them."""

import math
import operator

from .ast_builder import build_ast
from .errors import Diagnostic, StepResult
from .symbol_table import SymbolTable

_BINARY = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
_UNARY = {"+": operator.pos, "-": operator.neg}
_DEGREES = math.pi / 180


class _Analyzer:
    def __init__(self):
        self.symbols = []
        self.errors = []

    def error(self, code, message, source):
        self.errors.append(Diagnostic.at("semantic", message, source, code=code))

    def declare(self, scope, kind, name, source):
        entry = {"kind": kind, "name": name, "line": source["line"], "column": source["column"]}
        if scope.define((kind, name), entry):
            self.symbols.append(entry)
        else:
            self.error("SEM001", f"duplicate node {name!r}", source)

    def statements(self, body, scope):
        for statement in body:
            try:
                self.statement(statement, scope)
            except (KeyError, TypeError, ValueError, OverflowError):
                self.error("SEM008", "malformed AST statement", statement)

    def statement(self, statement, scope):
        match statement["kind"]:
            case "Node":
                self.point(statement["position"], scope, statement)
                self.declare(scope, "node", statement["name"], statement)
            case "Draw":
                for point in statement["points"]:
                    self.point(point, scope, statement)
            case "Foreach":
                self.expression(statement["start"], scope, statement)
                self.expression(statement["end"], scope, statement)
                inner = SymbolTable(scope)
                self.declare(inner, "loopVariable", statement["variable"], statement)
                self.statements(statement["body"], inner)
            case kind:
                self.error("SEM008", f"unknown AST statement {kind!r}", statement)

    def point(self, point, scope, source):
        if not isinstance(point, dict):
            self.error("SEM008", "malformed AST point", source)
            return
        if point.get("kind") == "NodeRef":
            name = point["name"]
            if scope.lookup(("node", name)) is None:
                self.error("SEM003", f"undefined node {name!r}", point)
        else:
            location = point if "line" in point else source
            self.expression(point["x"], scope, location)
            self.expression(point["y"], scope, location)

    def expression(self, expr, scope, parent):
        source = _location(expr, parent)
        try:
            value = self.constant(expr, scope, source)
        except (KeyError, TypeError, ValueError, OverflowError):
            self.error("SEM008", "malformed AST expression", source)
            return None
        if value is not None and not math.isfinite(value):
            self.error("SEM006", "expression must be finite", source)
            return None
        return value

    def constant(self, expr, scope, source):
        # None means the value depends on a variable or already has a diagnostic.
        if type(expr) in (int, float):
            return float(expr)
        match expr["kind"]:
            case "Number":
                return float(expr["value"])
            case "Variable":
                name = expr["name"]
                if scope.lookup(("loopVariable", name)) is None:
                    self.error("SEM002", f"undefined loop variable {name!r}", expr)
                return None
            case "Unary":
                operand = self.expression(expr["operand"], scope, source)
                operation = _UNARY[expr["operator"]]
                return operation(operand) if operand is not None else None
            case "Binary":
                left = self.expression(expr["left"], scope, source)
                right = self.expression(expr["right"], scope, source)
                operation = _BINARY[expr["operator"]]
                if operation is operator.truediv and right == 0:
                    self.error("SEM004", "division by zero", _location(expr["right"], source))
                    return None
                return operation(left, right) if left is not None and right is not None else None
            case "Call":
                argument = self.expression(expr["argument"], scope, source)
                function = expr["function"]
                if function not in {"sqrt", "sin", "cos"}:
                    self.error("SEM007", f"unknown function {function!r}", expr)
                    return None
                if argument is None:
                    return None
                if function == "sqrt":
                    if argument < 0:
                        self.error("SEM005", "sqrt requires a nonnegative argument", _location(expr["argument"], source))
                        return None
                    return math.sqrt(argument)
                return (math.sin if function == "sin" else math.cos)(argument * _DEGREES)
            case kind:
                self.error("SEM008", f"unknown AST expression {kind!r}", expr)
                return None


def _location(expression, parent):
    return expression if isinstance(expression, dict) else parent


def analyze(ast: dict) -> StepResult:
    """Return the analyzed AST, collected declarations, and diagnostics."""
    if not isinstance(ast, dict) or ast.get("kind") != "Program" or not isinstance(ast.get("body"), list):
        return StepResult(errors=[Diagnostic.at("semantic", "expected a Program AST", ast, code="SEM008")])

    analyzer = _Analyzer()
    try:
        analyzer.statements(ast["body"], SymbolTable())
    except RecursionError:
        analyzer.error("SEM009", "AST is nested too deeply", ast)
    return StepResult({"ast": ast, "symbols": analyzer.symbols}, analyzer.errors)


def semantic(parse_tree: dict) -> StepResult:
    """Build the AST from the parse tree, then analyze it; return `{ast, symbols}` and diagnostics.

    AST construction errors stop the step (no output); semantic errors keep the output.
    """
    built = build_ast(parse_tree)
    if built.errors or built.output is None:
        return built
    return analyze(built.output)
