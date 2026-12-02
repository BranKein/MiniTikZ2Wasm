"""Compiler diagnostics and the common step result."""

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Diagnostic:
    kind: str
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    code: Optional[str] = None

    @classmethod
    def at(cls, kind, message, source, *, code=None):
        if isinstance(source, dict):
            line, column = source.get("line"), source.get("column")
            if type(line) is int and type(column) is int:
                return cls(kind, message, line, column, code=code)
        return cls(kind, message, code=code)

    def to_dict(self):
        data = {"kind": self.kind, "message": self.message, "line": self.line, "column": self.column}
        if self.code is not None:
            data["code"] = self.code
        return data

    def format(self, filename: Optional[str] = None) -> str:
        path = f"{filename}:" if filename else ""
        if self.line is not None and self.column is not None:
            path += f"{self.line}:{self.column}:"
        location = f"{path} " if path else ""
        label = f"error[{self.code}]" if self.code else "error"
        return f"{location}{label}: {self.message}"


class CompileError(Exception):
    def __init__(self, diagnostics: list[Diagnostic]):
        self.diagnostics = diagnostics
        super().__init__("compilation failed")


@dataclass
class StepResult:
    """What every step returns (docs/compiler-steps/README.md: `{ output, errors }`).

    `output` is the step's data (JSON-compatible, except codegen's bytes), possibly a recovered
    partial result; `None` when there is nothing to return. `errors` is empty when there are none.
    Steps report compile errors here instead of raising; they do not raise `CompileError`.
    """

    output: Any = None
    errors: list[Diagnostic] = field(default_factory=list)

    def to_dict(self):
        return {"output": self.output, "errors": [item.to_dict() for item in self.errors]}
