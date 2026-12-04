"""Recursive-descent parser that preserves rule nodes and terminal tokens."""

from .errors import Diagnostic, StepResult

_STATEMENTS = {"DRAW", "NODE", "FOREACH"}
_NAME_KINDS = {"IDENTIFIER", "AT", "IN", "FUNCTION"}


class _SyntaxError(Exception):
    pass


def _rule(name, children, start=None):
    if start is None:
        start = children[0]
    return {"rule": name, "children": children, "line": start["line"], "column": start["column"]}


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0
        self.errors = []

    @property
    def token(self):
        return self.tokens[self.index]

    @property
    def kind(self):
        return self.token["kind"]

    def take(self):
        token = self.token
        if self.kind != "EOF":
            self.index += 1
        return token

    def expect(self, kind, message):
        if self.kind != kind:
            self.fail(message)
        return self.take()

    def fail(self, message):
        raise _SyntaxError(message, self.token)

    def record(self, error):
        message, token = error.args
        self.errors.append(Diagnostic.at("syntax", message, token, code="SYN001"))

    def wrapper(self, command):
        children = [self.take(), self.expect("LBRACE", "expected '{' before picture name")]
        if self.token["text"] != "tikzpicture":
            self.fail("expected 'tikzpicture'")
        children.append(self.take())
        children.append(self.expect("RBRACE", "expected '}' after picture name"))
        return _rule(command, children)

    def program(self):
        start = self.token
        children = []
        if self.kind != "BEGIN":
            self.errors.append(Diagnostic.at(
                "syntax", r"expected \begin{tikzpicture}", start, code="SYN001",
            ))
            children.extend(self.statements({"BEGIN", "END", "EOF"}))

        wrapped = self.kind == "BEGIN"
        if wrapped:
            try:
                children.append(self.wrapper("begin_picture"))
            except _SyntaxError as error:
                self.record(error)
                self.synchronize({"EOF", "END"})

            children.extend(self.statements({"EOF", "END"}))

        if wrapped or self.kind == "END":
            try:
                if self.kind != "END":
                    self.fail("expected end of tikzpicture")
                children.append(self.wrapper("end_picture"))
                if self.kind != "EOF":
                    self.fail("unexpected input after end of tikzpicture")
            except _SyntaxError as error:
                self.record(error)
        children.append(self.tokens[-1])
        return _rule("program", children, start)

    def statements(self, stop):
        children = []
        while self.kind not in stop:
            start = self.index
            try:
                if self.kind == "DRAW":
                    children.append(self.draw())
                elif self.kind == "NODE":
                    children.append(self.node())
                elif self.kind == "FOREACH":
                    children.append(self.foreach())
                else:
                    self.fail("expected a MiniTikZ statement")
            except _SyntaxError as error:
                self.record(error)
                self.synchronize(stop, start)
        return children

    def synchronize(self, stop, start=None):
        # The next command is a useful boundary even if a bad expression
        # was missing its closing delimiter. Skip complete stray blocks.
        consumed = self.tokens[start:self.index] if start is not None else []
        brace_depth = sum((token["kind"] == "LBRACE") - (token["kind"] == "RBRACE") for token in consumed)
        foreach_header = bool(consumed) and consumed[0]["kind"] == "FOREACH"
        while self.kind not in _STATEMENTS:
            if self.kind == "RBRACE" and brace_depth > 0:
                self.take()
                brace_depth -= 1
                if foreach_header and brace_depth == 0 and self.kind == "LBRACE":
                    self.skip_block()
                continue
            if self.kind in stop:
                return
            if self.kind in {"SEMICOLON", "RBRACE"}:
                self.take()
                return
            if self.kind == "LBRACE":
                self.skip_block()
                if foreach_header and self.kind == "LBRACE":
                    self.skip_block()
            else:
                self.take()

    def skip_block(self):
        depth = 0
        while self.kind not in {"EOF", "END"}:
            kind = self.take()["kind"]
            if kind == "LBRACE":
                depth += 1
            elif kind == "RBRACE":
                depth -= 1
                if depth == 0:
                    return

    def draw(self):
        command = self.take()
        path = [self.point(True)]
        while self.kind == "PATH":
            path.append(self.take())
            if self.kind != "LPAREN":
                self.fail("expected a path point after '--'")
            path.append(self.point(True))
        if len(path) == 1:
            self.fail("expected '--' after first path point")
        semicolon = self.expect("SEMICOLON", "expected ';' after draw statement")
        return _rule("draw", [command, _rule("path", path), semicolon])

    def node(self):
        children = [self.take(), self.expect("LPAREN", "expected '(' before node name")]
        if self.kind not in _NAME_KINDS:
            self.fail("expected a node name")
        children.append(self.take())
        children.append(self.expect("RPAREN", "expected ')' after node name"))
        children.append(self.expect("AT", "expected 'at' after node name"))
        children.append(self.point(False))
        children.append(self.expect("LBRACE", "expected '{}' after node position"))
        children.append(self.expect("RBRACE", "expected '}' in empty node label"))
        children.append(self.expect("SEMICOLON", "expected ';' after node statement"))
        return _rule("node", children)

    def foreach(self):
        children = [self.take(), self.expect("VARIABLE", "expected a foreach loop variable")]
        children.append(self.expect("IN", "expected 'in' after loop variable"))
        bounds = [self.expect("LBRACE", "expected '{' before foreach range"), self.expression()]
        bounds.append(self.expect("COMMA", "expected ',' before '...'"))
        bounds.append(self.expect("ELLIPSIS", "expected '...' in foreach range"))
        bounds.append(self.expect("COMMA", "expected ',' after '...'"))
        bounds.append(self.expression(expected="expected a range endpoint after '...'"))
        bounds.append(self.expect("RBRACE", "expected '}' after foreach range"))
        children.append(_rule("range", bounds))

        body = [self.expect("LBRACE", "expected '{' to start foreach body")]
        body.extend(self.statements({"RBRACE", "END", "EOF"}))
        if self.kind == "RBRACE":
            body.append(self.take())
        else:
            self.errors.append(Diagnostic.at(
                "syntax", "expected '}' to close foreach body", self.token, code="SYN001",
            ))
        children.append(_rule("block", body))
        return _rule("foreach", children)

    def point(self, allow_node):
        opening = self.expect("LPAREN", "expected '(' to start a coordinate")
        if (allow_node and self.kind in _NAME_KINDS
                and self.tokens[self.index + 1]["kind"] == "RPAREN"):
            return _rule("node_reference", [opening, self.take(), self.take()])
        x = self.expression()
        comma = self.expect("COMMA", "expected ',' between coordinate components")
        y = self.expression()
        closing = self.expect("RPAREN", "expected ')' after coordinate components")
        return _rule("coordinate", [opening, x, comma, y, closing])

    def expression(self, expected="expected an expression"):
        items = [self.product(expected)]
        while self.kind in {"PLUS", "MINUS"}:
            operator = self.take()
            items.extend((operator, self.product(f"expected an expression after {operator['text']!r}")))
        return _rule("expression", items)

    def product(self, expected):
        items = [self.unary(expected)]
        while self.kind in {"STAR", "SLASH"}:
            operator = self.take()
            items.extend((operator, self.unary(f"expected an expression after {operator['text']!r}")))
        return _rule("product", items)

    def unary(self, expected):
        if self.kind in {"PLUS", "MINUS"}:
            operator = self.take()
            return _rule("unary", [operator, self.unary(f"expected an expression after {operator['text']!r}")])
        return self.primary(expected)

    def primary(self, expected):
        if self.kind in {"NUMBER", "VARIABLE"}:
            token = self.take()
            return _rule(token["kind"].lower(), [token])
        if self.kind == "FUNCTION":
            name = self.take()
            opening = self.expect("LPAREN", "expected '(' after function name")
            argument = self.expression(expected="expected a function argument")
            closing = self.expect("RPAREN", "expected ')' after function argument")
            return _rule("call", [name, opening, argument, closing])
        if self.kind in {"LPAREN", "LBRACE"}:
            opening = self.take()
            value = self.expression()
            if opening["kind"] == "LPAREN":
                closing = self.expect("RPAREN", "expected ')' after grouped expression")
            else:
                closing = self.expect("RBRACE", "expected '}' after grouped expression")
            return _rule("group", [opening, value, closing])
        self.fail(expected)


def parse(tokens: list[dict]) -> StepResult:
    """Return the concrete parse tree, recovering at statement boundaries."""
    if not isinstance(tokens, list) or any(
        not isinstance(token, dict)
        or not isinstance(token.get("kind"), str)
        or not isinstance(token.get("text"), str)
        or type(token.get("line")) is not int
        or type(token.get("column")) is not int
        for token in tokens
    ):
        return StepResult(errors=[Diagnostic("syntax", "expected a token list", code="SYN002")])

    if any(token["kind"] == "EOF" for token in tokens[:-1]):
        return StepResult(errors=[Diagnostic("syntax", "unexpected tokens after EOF", code="SYN003")])
    if not tokens:
        tokens = [{"kind": "EOF", "text": "", "line": 1, "column": 1}]
    elif tokens[-1]["kind"] != "EOF":
        last = tokens[-1]
        tokens = [*tokens, {
            "kind": "EOF", "text": "", "line": last["line"],
            "column": last["column"] + len(last["text"]),
        }]

    parser = _Parser(tokens)
    try:
        output = parser.program()
    except RecursionError:
        token = parser.token
        parser.errors.append(Diagnostic.at("syntax", "syntax is nested too deeply", token, code="SYN004"))
        output = None
    return StepResult(output, parser.errors)
