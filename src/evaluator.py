
from quill_ast import Binary, Unary, Literal, Grouping, ExpressionStatement, ShowStatement, Variable, Assign, DeclareVariable, Block, IfStatement, WhileStatement, Logical, BreakStatement, FunctionDeclaration, Call, ReturnStatement
from token_type import TokenType
from scope import Scope
from quill_function import  QuillFunction, ReturnValue

#This is used to exit a loop immediately when break is executed.
class BreakException(Exception):
    pass

class Evaluator:
    def __init__(self):
        #Starts with a global scope for variables and functions.
        self.scope = Scope()

    def run_statement(self, statement):
        """Run a single statement."""
        #Evaluates the expression before displaying its Quill value.
        if isinstance(statement, ShowStatement):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))

        elif isinstance(statement, ExpressionStatement):
            self.evaluate(statement.expression)
        #Variable declaration:

        #This evaluates the initializer then stores the variable.
        elif isinstance(statement, DeclareVariable):
            #This is a declaration without an initializer which defaults to nil (Python None).
            value = None
            if statement.initial_value is not None:
                value = self.evaluate(statement.initial_value)
            self.scope.define(statement.name, value)

        #A block gets its own scope linked to the current scope.
        elif isinstance(statement, Block):
            self.run_block(statement.statements, Scope(self.scope))
        elif isinstance(statement, IfStatement):
            if self.is_truthy(self.evaluate(statement.condition)):
                self.run_statement(statement.ThenBranch)
            elif statement.ElseBranch is not None:
                self.run_statement(statement.ElseBranch)
        elif isinstance(statement, WhileStatement):
            while self.is_truthy(self.evaluate(statement.condition)):
                try:
                    self.run_statement(statement.body)
                except BreakException:
                    break
        elif isinstance(statement, BreakStatement):
            raise BreakException()
        #Stores the function and its declaration scope without it running its body.
        elif isinstance(statement, FunctionDeclaration):
            function = QuillFunction(statement, self.scope)
            self.scope.define(statement.name, function)
        elif isinstance(statement, ReturnStatement):
            value = None
            if statement.value is not None:
                value = self.evaluate(statement.value)
            #Exits the function immediately even from inside a loop or if statement.
            raise ReturnValue(value)

    def run_block(self, statements, scope):
        """Run statements inside a new scope"""
        previous_scope = self.scope
        try:
            self.scope = scope
            for statement in statements:
                self.run_statement(statement)
        #Always restores the previous scope including after an early return or error.
        finally:
            self.scope = previous_scope

    def run_all_statements(self, statements):
        for statement in statements:
            try:
                self.run_statement(statement)
            #Report runtime errors and continue with the next top level statement.
            except (RuntimeError, ZeroDivisionError) as error:
                print(f"Runtime Error: {error}")

    def evaluate(self, expression):
        #Look up the variable by name in the current scope or its parents.
        if isinstance(expression, Variable):
            return self.scope.get(expression.name)
        if isinstance(expression, Assign):
            value = self.evaluate(expression.value)
            self.scope.assign(expression.name, value)
            return value
        if isinstance(expression, Literal):
            return expression.value

        if isinstance(expression, Grouping):
            return self.evaluate(expression.expression)

        #Resolves the function, evaluates its arguments, and checks the argument count.
        if isinstance(expression, Call):
            function = self.evaluate(expression.callee)
            if not isinstance(function, QuillFunction):
                raise RuntimeError("Can only call functions.")
            arguments = []
            for argument in expression.arguments:
                arguments.append(self.evaluate(argument))
            if len(arguments) != len(function.declaration.parameters):
                raise RuntimeError("Incorrect number of arguments.")
            return function.call(self, arguments)

        if isinstance(expression, Unary):
            right = self.evaluate(expression.right)
            operator = expression.operator.token_type

            if operator == TokenType.MINUS:
                return -self.to_number(right)
            if operator == TokenType.BANG:
                return not self.is_truthy(right)

        #Evaluates both operands before applying the binary operator.
        if isinstance(expression, Binary):
            left = self.evaluate(expression.left)
            right = self.evaluate(expression.right)
            operator = expression.operator.token_type

            if operator == TokenType.EQUAL_EQUAL:
                return left == right
            if operator == TokenType.BANG_EQUAL:
                return left != right

            if operator == TokenType.PLUS:
                return self.to_number(left) + self.to_number(right)
            if operator == TokenType.MINUS:
                return self.to_number(left) - self.to_number(right)
            if operator == TokenType.STAR:
                return self.to_number(left) * self.to_number(right)
            if operator == TokenType.SLASH:
                return self.to_number(left) / self.to_number(right)
            #Modulo gives the remainder, a remainder of zero identifies a factor
            if operator == TokenType.MODULO:
                return self.to_number(left) % self.to_number(right)
            if operator == TokenType.GREATER:
                return self.to_number(left) > self.to_number(right)
            if operator == TokenType.GREATER_EQUAL:
                return self.to_number(left) >= self.to_number(right)
            if operator == TokenType.LESS:
                return self.to_number(left) < self.to_number(right)
            if operator == TokenType.LESS_EQUAL:
                return self.to_number(left) <= self.to_number(right)
        #Short circuit and/or: Only evaluates the right side if the
        # left side does not already determine the result
        if isinstance(expression, Logical):
            left = self.evaluate(expression.left)
            if expression.operator.token_type == TokenType.OR:
                if self.is_truthy(left):
                    return left
            elif expression.operator.token_type == TokenType.AND:
                if not self.is_truthy(left):
                    return left
            return self.evaluate(expression.right)
        raise RuntimeError("Unknown expression.")

    #Number operations reject strings like "42"
    def to_number(self, value):
        if value is True:
            return 1.0
        if value is False:
            return 0.0
        if type(value) in (int, float):
            return float(value)
        raise RuntimeError("Expected a number.")

    #False, nil, and zero are treated as false
    def is_truthy(self, value):
        if value is False or value is None:
            return False
        if type(value) in (int, float):
            return value != 0
        return True

    #Converts Python values to Quill output, such as yes, no, and nil.
    def stringify(self, value):
        if value is True:
            return "yes"
        if value is False:
            return "no"
        if value is None:
            return "nil"
        #Displays whole number floats without the decimal (8.0 becomes 8)
        if type(value) is float and value.is_integer():
            return str(int(value))
        return str(value)
