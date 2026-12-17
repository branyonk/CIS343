from quill_ast import Binary, Unary, Literal, Grouping, Variable, Assign, Logical, Call, FunctionDeclaration, ReturnStatement, ShowStatement, ExpressionStatement, DeclareVariable, Block, WhileStatement, IfStatement, BreakStatement

# Displays the AST structure without executing the program.
class AstPrinter:
    def to_string(self, expression):
        # Recursively print both operands in prefix form, such as (+ 5.0 3.0).
        if isinstance(expression, (Binary, Logical)):
            left = self.to_string(expression.left)
            right = self.to_string(expression.right)
            operator = expression.operator.lexeme
            return "(" + operator + " " + left + " " + right + ")"

        elif isinstance(expression, Unary):
            right = self.to_string(expression.right)
            operator = expression.operator.lexeme
            return "(" + operator + " " + right + ")"
        elif isinstance(expression, Grouping):
            inside = self.to_string(expression.expression)
            return "(group " + inside + ")"
        elif isinstance(expression, Literal):
            if expression.value is None:
                return "nil"
            elif expression.value is True:
                return "yes"
            elif expression.value is False:
                return "no"
            else:
                return str(expression.value)
        elif isinstance(expression, Variable):
            return expression.name.lexeme
        elif isinstance(expression, Assign):
            value = self.to_string(expression.value)
            return "(= " + expression.name.lexeme + " " + value + ")"
        # Prints the callee followed by its argument expressions.
        elif isinstance(expression, Call):
            result = "(call " + self.to_string(expression.callee)
            for argument in expression.arguments:
                result += " " + self.to_string(argument)
            return result + ")"
        # Prints the function name, parameter names, and body statements.
        elif isinstance(expression, FunctionDeclaration):
            result = "(fun " + expression.name.lexeme + " ("
            parameters = []
            for parameter in expression.parameters:
                parameters.append(parameter.lexeme)
            result += " ".join(parameters) + ")"
            for statement in expression.body:
                result += " " + self.to_string(statement)
            return result + ")"
        elif isinstance(expression, ReturnStatement):
            if expression.value is None:
                return "(return nil)"
            return "(return " + self.to_string(expression.value) + ")"
        elif isinstance(expression, ShowStatement):
            return "(show " + self.to_string(expression.expression) + ")"
        elif isinstance(expression, ExpressionStatement):
            return self.to_string(expression.expression)
        # Prints a declaration as (let x (+ 5.0 3.0)); do not evaluate it.
        elif isinstance(expression, DeclareVariable):
            value = "nil"
            if expression.initial_value is not None:
                value = self.to_string(expression.initial_value)
            return "(let " + expression.name.lexeme + " " + value + ")"
        elif isinstance(expression, Block):
            result = "(block"
            for statement in expression.statements:
                result += " " + self.to_string(statement)
            return result + ")"
        elif isinstance(expression, WhileStatement):
            condition = self.to_string(expression.condition)
            body = self.to_string(expression.body)
            return "(while " + condition + " " + body + ")"
        elif isinstance(expression, IfStatement):
            condition = self.to_string(expression.condition)
            result = "(if " + condition
            result += " " + self.to_string(expression.ThenBranch)
            if expression.ElseBranch is not None:
                result += " " + self.to_string(expression.ElseBranch)
            return result + ")"
        elif isinstance(expression, BreakStatement):
            return "(break)"
        else:
            return "Unknown expression"