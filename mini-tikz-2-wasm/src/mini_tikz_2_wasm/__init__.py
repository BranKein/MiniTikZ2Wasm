"""MiniTikZ-to-Wasm compiler package."""

from .ast_builder import build_ast
from .codegen import codegen
from .errors import CompileError, Diagnostic, StepResult
from .lexer import lex
from .parser import parse
from .semantic import analyze, semantic

STEPS = [("lex", lex), ("parse", parse), ("semantic", semantic), ("codegen", codegen)]

__all__ = [
    "Diagnostic", "CompileError", "StepResult", "STEPS",
    "lex", "parse", "semantic", "build_ast", "analyze", "codegen",
]
