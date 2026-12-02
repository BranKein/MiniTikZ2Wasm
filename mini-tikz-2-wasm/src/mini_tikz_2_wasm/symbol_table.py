"""Lexically scoped bindings for node names and loop variables."""


class SymbolTable:
    def __init__(self, parent=None):
        self.parent = parent
        self.bindings = {}

    def define(self, name, info):
        """Bind a name in the current scope. Return False for a duplicate."""
        if name in self.bindings:
            return False
        self.bindings[name] = info
        return True

    def lookup(self, name):
        scope = self
        while scope is not None:
            if name in scope.bindings:
                return scope.bindings[name]
            scope = scope.parent
        return None
