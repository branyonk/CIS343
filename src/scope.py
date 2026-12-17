
class Scope:
    def __init__(self, parent=None):
        # Dictionary mapping variable or function names to their values.
        self.values = {}
        # Parent links allow nested scopes to access outer variables.
        self.parent = parent

    def define(self, name, value):
        """Declares a new variable"""
        # Reject duplicate declarations in this scope, but allow shadowing in a child scope.
        if name.lexeme in self.values:
            raise RuntimeError(f"Line {name.line}: Variable '{name.lexeme}' is already declared")
        # Store the evaluated value using the variable name as the key.
        self.values[name.lexeme] = value

    def get(self, name):
        """Gets the value of a variable"""
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        # Search outward if the name is not in the current scope.
        if self.parent is not None:
            return self.parent.get(name)
        raise RuntimeError(f"Line {name.line}: Undefined variable '{name.lexeme}'")

    def assign(self, name, value):
        """Updates an existing variable"""
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        # Update the nearest scope that already contains the variable.
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise RuntimeError(f"Line {name.line}: Undefined variable '{name.lexeme}'")