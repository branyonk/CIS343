from winreg import REG_QWORD


class Scope:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent
    def define(self, name, value):
        """Declares a new variable"""
        if name.lexeme in self.values:
            raise RuntimeError(f"Line {name.line}: Variable '{name.lexeme}' is already declared")
        self.values[name.lexeme] = value

    def get(self, name):
        """Gets the value of a variable"""
        if name.lexeme in self.values:
            return self.values[name.lexeme]
        if self.parent is not None:
            return self.parent.get(name)
        raise RuntimeError(f"Line {name.line}: Undefined variable '{name.lexeme}'")
    def assign(self, name, value):
        """Updates an existing variable"""
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise RuntimeError(f"Line {name.line}: Undefined variable '{name.lexeme}")