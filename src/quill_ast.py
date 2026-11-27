class Expression:
    pass

class Literal(Expression):
    def __init__(self, value):
        self.value = value

class Unary(Expression):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right

class Binary(Expression):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

class Grouping(Expression):
    def __init__(self, expression):
        self.expression = expression
class Statement:
    pass

class ExpressionStatement(Statement):
    def __init__(self, expression):
        self.expression = expression

class ShowStatement(Statement):
    def __init__(self, expression):
        self.expression = expression
class Variable(Expression):
    def __init__(self, name):
        self.name = name

class Assign(Expression):
    def __init__(self, name, value):
        self.name = name
        self.value = value

class DeclareVariable(Statement):
    def __init__(self, name, initial_value):
        self.name = name
        self.initial_value = initial_value

class Block(Statement):
    def __init__(self, statements):
        self.statements = statements