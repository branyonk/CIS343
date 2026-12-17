# Expressions produce values; these classes store structure, not results.
class Expression:
    pass

# Stores a literal value, such as 5.0.
class Literal(Expression):
    def __init__(self, value):
        self.value = value

class Unary(Expression):
    def __init__(self, operator, right):
        self.operator = operator
        self.right = right

# Stores two operands and an operator, such as 5 + 3.
class Binary(Expression):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

class Grouping(Expression):
    def __init__(self, expression):
        self.expression = expression

# Statements represent actions performed by the interpreter.
class Statement:
    pass

class ExpressionStatement(Statement):
    def __init__(self, expression):
        self.expression = expression

# Represents show followed by an expression.
class ShowStatement(Statement):
    def __init__(self, expression):
        self.expression = expression
# Represents access to an existing variable.
class Variable(Expression):
    def __init__(self, name):
        self.name = name
# Represents updating an existing variable.
class Assign(Expression):
    def __init__(self, name, value):
        self.name = name
        self.value = value

# Represents let x = 5 + 3; the initializer is an expression node.
class DeclareVariable(Statement):
    def __init__(self, name, initial_value):
        self.name = name
        # None means the declaration has no initializer.
        self.initial_value = initial_value

class Block(Statement):
    def __init__(self, statements):
        self.statements = statements

class WhileStatement(Statement):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

class IfStatement(Statement):
    def __init__(self, condition, ThenBranch, ElseBranch):
        self.condition = condition
        self.ThenBranch = ThenBranch
        self.ElseBranch = ElseBranch

class Logical(Expression):
    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right

class BreakStatement(Statement):
    pass
# Stores the function name, parameter tokens, and body statements.
class FunctionDeclaration(Statement):
    def __init__(self, name, parameters, body):
        self.name = name
        self.parameters = parameters
        self.body = body

# Stores the callee expression and arguments for a function call.
class Call(Expression):
    def __init__(self, callee, paren, arguments):
        self.callee = callee
        self.paren = paren
        self.arguments = arguments

# Stores the optional expression to return from a function.
class ReturnStatement(Statement):
    def __init__(self, keyword, value):
        self.keyword = keyword
        self.value = value