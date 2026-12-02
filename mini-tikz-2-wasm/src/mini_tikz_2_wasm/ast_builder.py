"""Convert the concrete parse tree into the JSON-compatible AST."""

import math

from .ast_nodes import node
from .errors import Diagnostic, StepResult


class _ConversionError(Exception):
    def __init__(self, message, source, *, code="AST001"):
        super().__init__(message, source)
        self.code = code


_EXPRESSION_RULES = {"expression", "product", "group", "number", "variable", "unary", "call"}
_NODE_NAMES = {"IDENTIFIER", "AT", "IN", "FUNCTION"}


def _children(tree, rule):
    if tree["rule"] != rule or not isinstance(tree["children"], list):
        raise _ConversionError(f"expected {rule} parse rule", tree)
    return tree["children"]


def _token_text(token, kinds):
    if not isinstance(token, dict) or token.get("kind") not in kinds or not isinstance(token.get("text"), str):
        raise _ConversionError("unexpected token in parse tree", token)
    return token["text"]


class _Builder:
    def __init__(self):
        self.errors = []

    def convert(self, tree):
        try:
            return self.build(tree)
        except _ConversionError:
            raise
        except (KeyError, TypeError, ValueError, IndexError):
            rule = tree.get("rule", "unknown") if isinstance(tree, dict) else "unknown"
            raise _ConversionError(f"malformed {rule} parse-tree node", tree) from None

    def expression(self, tree):
        if not isinstance(tree, dict) or tree.get("rule") not in _EXPRESSION_RULES:
            raise _ConversionError("expected an expression parse rule", tree)
        return self.convert(tree)

    def statements(self, children, delimiters):
        body = []
        for child in children:
            try:
                if isinstance(child, dict) and child.get("rule", child.get("kind")) in delimiters:
                    continue
                statement = self.convert(child)
                if statement["kind"] not in {"Node", "Draw", "Foreach"}:
                    raise _ConversionError("expected a statement parse rule", child)
                body.append(statement)
            except _ConversionError as error:
                self.errors.append(Diagnostic.at("ast", *error.args, code=error.code))
        return body

    def build(self, tree):
        rule = tree["rule"]
        children = _children(tree, rule)
        match rule:
            case "program":
                body = self.statements(children, {"begin_picture", "end_picture", "EOF"})
                return node("Program", tree, body=body)
            case "node":
                _, _, name, _, _, position, _, _, _ = children
                _children(position, "coordinate")
                return node("Node", tree, name=_token_text(name, _NODE_NAMES), position=self.convert(position))
            case "draw":
                _, path, _ = children
                parts = _children(path, "path")
                if len(parts) < 3 or len(parts) % 2 == 0:
                    raise _ConversionError("malformed draw path", path)
                points = []
                for point in parts[::2]:
                    if not isinstance(point, dict) or point.get("rule") not in {"coordinate", "node_reference"}:
                        raise _ConversionError("expected a path point", point)
                    points.append(self.convert(point))
                for separator in parts[1::2]:
                    _token_text(separator, {"PATH"})
                return node("Draw", tree, points=points)
            case "foreach":
                _, variable, _, bounds, block = children
                _, start, _, _, _, end, _ = _children(bounds, "range")
                return node(
                    "Foreach", tree, variable=_token_text(variable, {"VARIABLE"}).removeprefix("\\"),
                    start=self.expression(start), end=self.expression(end),
                    body=self.statements(_children(block, "block"), {"LBRACE", "RBRACE"}),
                )
            case "coordinate":
                _, x, _, y, _ = children
                return node("Coordinate", tree, x=self.expression(x), y=self.expression(y))
            case "node_reference":
                _, name, _ = children
                return node("NodeRef", tree, name=_token_text(name, _NODE_NAMES))
            case "expression" | "product":
                if len(children) % 2 != 1:
                    raise _ConversionError("expected an operand after operator", tree)
                operator_kinds = {"PLUS", "MINUS"} if rule == "expression" else {"STAR", "SLASH"}
                left = self.expression(children[0])
                for index in range(1, len(children), 2):
                    operator = _token_text(children[index], operator_kinds)
                    right = self.expression(children[index + 1])
                    left = node("Binary", left, operator=operator, left=left, right=right)
                return left
            case "group":
                _, expression, _ = children
                return self.expression(expression)
            case "number":
                token, = children
                try:
                    value = float(_token_text(token, {"NUMBER"}))
                except ValueError:
                    raise _ConversionError("cannot convert numeric token to AST value", token, code="AST003") from None
                if not math.isfinite(value):
                    raise _ConversionError("number literal must be finite", token, code="AST004")
                return node("Number", tree, value=value)
            case "variable":
                token, = children
                return node("Variable", tree, name=_token_text(token, {"VARIABLE"}).removeprefix("\\"))
            case "unary":
                operator, operand = children
                return node(
                    "Unary", tree, operator=_token_text(operator, {"PLUS", "MINUS"}),
                    operand=self.expression(operand),
                )
            case "call":
                name, _, argument, _ = children
                return node("Call", tree, function=_token_text(name, {"FUNCTION"}), argument=self.expression(argument))
            case _:
                raise _ConversionError(f"no AST mapping for parse rule {rule!r}", tree, code="AST002")


def build_ast(parse_tree: dict) -> StepResult:
    """Return the AST for all statements the parser recovered."""
    if not isinstance(parse_tree, dict) or parse_tree.get("rule") != "program":
        return StepResult(errors=[Diagnostic.at("ast", "expected a program parse tree", parse_tree, code="AST001")])

    builder = _Builder()
    try:
        output = builder.convert(parse_tree)
    except _ConversionError as error:
        builder.errors.append(Diagnostic.at("ast", *error.args, code=error.code))
        output = None
    except RecursionError:
        builder.errors.append(Diagnostic.at("ast", "parse tree is nested too deeply", parse_tree, code="AST005"))
        output = None
    return StepResult(output, builder.errors)
