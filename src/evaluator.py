
from quill_ast import Binary, Unary, Literal, Grouping, ExpressionStatement, ShowStatement, Variable, Assign, DeclareVariable, Block, IfStatement, WhileStatement, Logical, BreakStatement
from token_type import TokenType
from scope import Scope

class BreakException(Exception):
    pass

class Evaluator:
    def __init__(self):
        self.scope = Scope()
    def run_statement(self, statement):
        """Run a single statement."""
        if isinstance(statement, ShowStatement):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))

        elif isinstance(statement, ExpressionStatement):
            self.evaluate(statement.expression)
        elif isinstance(statement, DeclareVariable):
            value = None
            if statement.initial_value is not None:
                value = self.evaluate(statement.initial_value)
            self.scope.define(statement.name, value)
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

    def run_block(self, statements, scope):
        """Run statements inside a new scope"""
        previous_scope = self.scope
        try:
            self.scope = scope
            for statement in statements:
                self.run_statement(statement)
        finally:
            self.scope = previous_scope

    def run_all_statements(self, statements):
        for statement in statements:
            try:
                self.run_statement(statement)
            except (RuntimeError, ZeroDivisionError) as error:
                print(f"Runtime Error: {error}")

    def evaluate(self, expression):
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

        if isinstance(expression, Unary):
            right = self.evaluate(expression.right)
            operator = expression.operator.token_type

            if operator == TokenType.MINUS:
                return -self.to_number(right)
            if operator == TokenType.BANG:
                return not self.is_truthy(right)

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
            if operator == TokenType.GREATER:
                return self.to_number(left) > self.to_number(right)
            if operator == TokenType.GREATER_EQUAL:
                return self.to_number(left) >= self.to_number(right)
            if operator == TokenType.LESS:
                return self.to_number(left) < self.to_number(right)
            if operator == TokenType.LESS_EQUAL:
                return self.to_number(left) <= self.to_number(right)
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


    def to_number(self, value):
        if value is True:
            return 1.0
        if value is False:
            return 0.0
        if type(value) in (int, float):
            return float(value)
        raise RuntimeError("Expected a number.")

    def is_truthy(self, value):
        if value is False or value is None:
            return False
        if type(value) in (int, float):
            return value != 0
        return True

    def stringify(self, value):
        if value is True:
            return "yes"
        if value is False:
            return "no"
        if value is None:
            return "nil"
        if type(value) is float and value.is_integer():
            return str(int(value))
        return str(value)
