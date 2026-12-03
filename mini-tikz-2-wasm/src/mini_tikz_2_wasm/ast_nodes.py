"""Helpers for the JSON-compatible AST shared by the compiler stages."""


def node(kind, source, **fields):
    """Build an AST node at the start of a parse rule or token."""
    return {"kind": kind, **fields, "line": source["line"], "column": source["column"]}
