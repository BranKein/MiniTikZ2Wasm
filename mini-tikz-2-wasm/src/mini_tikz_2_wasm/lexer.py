"""Lexing stage (docs/compiler-steps/01-lexer)."""

import re

from .errors import Diagnostic, StepResult

# Match a whole candidate before validating it. Stop before an ellipsis so
# numbers and the foreach range delimiter are separate tokens.
_TOKEN = re.compile(
    r"(?P<NEWLINE>\r\n|\r|\n)|(?P<SPACE>[ \t]+)|"
    r"(?P<COMMENT>%[^\r\n]*)|(?P<COMMAND>\\[A-Za-z_][A-Za-z_0-9]*)|"
    r"(?P<IDENTIFIER>[A-Za-z_][A-Za-z_0-9]*)|"
    r"(?P<ELLIPSIS>\.\.\.)|(?P<PATH>--)|"
    r"(?P<NUMBER>(?:[0-9]|\.(?=[0-9]))(?:[0-9]|\.(?!\.\.))*)|"
    r"(?P<PUNCTUATION>[(){},;+\-*/])|(?P<INVALID>.)"
)
_NUMBER = re.compile(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")
_COMMANDS = {
    r"\node": "NODE",
    r"\draw": "DRAW",
    r"\foreach": "FOREACH",
    r"\begin": "BEGIN",
    r"\end": "END",
}
_WORDS = {"at": "AT", "in": "IN", "sin": "FUNCTION", "cos": "FUNCTION", "sqrt": "FUNCTION"}
_PUNCTUATION = {
    "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
    ",": "COMMA", ";": "SEMICOLON", "+": "PLUS", "-": "MINUS",
    "*": "STAR", "/": "SLASH",
}


def lex(source: str) -> StepResult:
    """Return the recognized tokens and all lexical errors."""
    if not isinstance(source, str):
        return StepResult(errors=[Diagnostic("lexical", "expected MiniTikZ source text", code="LEX001")])

    tokens = []
    errors = []
    line = column = 1
    for match in _TOKEN.finditer(source):
        text = match.group()
        kind = match.lastgroup
        if kind == "NEWLINE":
            line += 1
            column = 1
            continue

        start = column
        column += len(text)
        if kind in {"SPACE", "COMMENT"}:
            continue
        if kind == "COMMAND":
            kind = _COMMANDS.get(text, "VARIABLE")
        elif kind == "IDENTIFIER":
            kind = _WORDS.get(text, kind)
        elif kind == "PUNCTUATION":
            kind = _PUNCTUATION[text]
        elif kind == "NUMBER" and not _NUMBER.fullmatch(text):
            errors.append(Diagnostic("lexical", f"invalid number literal {text!r}", line, start, code="LEX002"))
            continue
        elif kind == "INVALID":
            if text == "\\":
                code, message = "LEX003", "expected a name after the backslash"
            elif ord(text) < 32 or 127 <= ord(text) <= 159:
                code, message = "LEX004", f"invalid control character U+{ord(text):04X}"
            else:
                code, message = "LEX005", f"unexpected character {text!r}"
            errors.append(Diagnostic("lexical", message, line, start, code=code))
            continue
        tokens.append({"kind": kind, "text": text, "line": line, "column": start})

    tokens.append({"kind": "EOF", "text": "", "line": line, "column": column})
    return StepResult(tokens, errors)
