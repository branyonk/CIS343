from token_type import TokenType
from quill_ast import Binary, Unary, Literal, Grouping, ExpressionStatement, ShowStatement, Variable, Assign, \
    DeclareVariable, Block, WhileStatement, IfStatement, Logical, BreakStatement



class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.loop_depth = 0

    def parse(self):
        """Parse all statements in the source code."""
        statements = []
        while not self.at_end():
            try:
                statements.append(self.statement())
            except SyntaxError as error:
                print(f"Syntax Error: {error}")
                self.synchronize()
        return statements

    def synchronize(self):
        """Skips invalid tokens and find the next statement."""
        if self.at_end():
            return
        error_line = self.peek().line
        while not self.at_end():
            if self.check(TokenType.SEMICOLON):
                self.advance()
                return
            if self.check(TokenType.RIGHT_BRACE):
                self.advance()
                return
            if self.peek().line > error_line:
                return
            if self.check(TokenType.SHOW):
                return
            if self.check(TokenType.LET):
                return
            self.advance()

    def statement(self):
        """Determines which type of statement to parse."""
        if self.match(TokenType.IF):
            return self.if_statement()
        if self.match(TokenType.WHILE):
            return self.while_statement()
        if self.match(TokenType.FOR):
            return self.for_statement()
        if self.match(TokenType.BREAK):
            return self.break_statement()
        if self.match(TokenType.LET):
            return self.declare_variable()
        if self.match(TokenType.SHOW):
            return self.show_statement()
        if self.match(TokenType.LEFT_BRACE):
            return self.block()
        if self.check(TokenType.RIGHT_BRACE):
            raise SyntaxError(f"Line {self.peek().line}: Unmatched closing brace.")
        return self.expression_statement()

    def if_statement(self):
        """"Parses the if statement and optional else statement."""
        if not self.match(TokenType.LEFT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected the '(' after the if condition.")
        condition = self.expression()
        if not self.match(TokenType.RIGHT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected the ')' after the if condition.")
        then_branch = self.statement_body()
        else_branch = None
        if self.match(TokenType.ELSE):
            else_branch = self.statement_body()
        return IfStatement(condition, then_branch, else_branch)

    def statement_body(self):
        """Parses the body of a control flow statement."""
        if self.check(TokenType.LET):
            raise SyntaxError(f"Line {self.peek().line}: Variable declarations require braces.")
        return self.statement()

    def while_statement(self):
        """Parses a while loop."""
        if not self.match(TokenType.LEFT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected '(' after while.")
        condition = self.expression()
        if not self.match(TokenType.RIGHT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected ')' after the while condition.")
        self.loop_depth += 1
        try:
            body = self.statement_body()
        finally:
            self.loop_depth -= 1
        return WhileStatement(condition, body)

    def for_statement(self):
        """Parses a for loop by converting it into a while loop."""
        if not self.match(TokenType.LEFT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected '(' after for.")
        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.LET):
            initializer = self.declare_variable()
        else:
            initializer = self.expression_statement()
        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected ';' after for condition.")
        increment = None
        if not self.check(TokenType.RIGHT_PAREN):
            increment = self.expression()
        if not self.match(TokenType.RIGHT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected ')' after for clauses.")
        self.loop_depth += 1
        try:
            body = self.statement_body()
        finally:
            self.loop_depth -= 1
        if increment is not None:
            body = Block([
                body,
                ExpressionStatement(increment)
            ])
        if condition is None:
            condition = Literal(True)
        body = WhileStatement(condition, body)
        if initializer is not None:
            body = Block([initializer, body])
        return body

    def declare_variable(self):
        """Parse a variable declaration."""
        if not self.match(TokenType.IDENTIFIER):
            raise SyntaxError(f"Line {self.peek().line}: Expected a variable name.")
        name = self.previous()
        initial_value = None
        if self.match(TokenType.EQUAL):
            initial_value = self.expression()
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected a semicolon after variable declaration.")
        return DeclareVariable(name, initial_value)

    def block(self):
        """Parses statements inside curly braces"""
        statements = []
        while not self.check(TokenType.RIGHT_BRACE) and not self.at_end():
            statements.append(self.statement())
        if not self.match(TokenType.RIGHT_BRACE):
            raise SyntaxError(f"Line {self.peek().line}: Missing closing brace.")
        return Block(statements)

    def show_statement(self):
        """Parse a show statement."""
        expression = self.expression()
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected ';' after show statement.")
        return ShowStatement(expression)

    def expression_statement(self):
        """Parse an expression statement."""
        expression = self.expression()
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected ';' after expression.")
        return ExpressionStatement(expression)

    def expression(self):
        return self.assignment()

    def assignment(self):
        """Parses variable assignments and check for valid assignment targets."""
        expression = self.logical_or()
        if self.match(TokenType.EQUAL):
            equals = self.previous()
            value = self.assignment()
            if isinstance(expression, Variable):
                return Assign(expression.name, value)
            raise SyntaxError(f"Line {equals.line}: Invalid assignment target")
        return expression

    def logical_or(self):
        """Parses a logical or expression."""
        expression = self.logical_and()
        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logical_and()
            expression = Logical(expression, operator, right)
        return expression

    def logical_and(self):
        """Parses a logical and expressions."""
        expression = self.equality()
        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()
            expression = Logical(expression, operator, right)
        return expression

    def break_statement(self):
        """Parses a break statement inside a loop."""
        if self.loop_depth == 0:
            raise SyntaxError(f"Line {self.previous().line}: Break must be inside a loop.")
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected ';' after break.")
        return BreakStatement()

    def at_end(self):
        """Check if we reached the end of the tokens."""
        return self.peek().token_type == TokenType.EOF

    def peek(self):
        """Look at the current token without moving forward."""
        return self.tokens[self.current]

    def previous(self):
        """Return the last token we read."""
        return self.tokens[self.current - 1]

    def advance(self):
        """Move to the next token."""
        if not self.at_end():
            self.current += 1
        return self.previous()

    def check(self, token_type):
        """Check if the current token matches a type."""
        if self.at_end():
            return False
        return self.peek().token_type == token_type

    def match(self, *types):
        """Check for a matching token and move past it."""
        for token_type in types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def primary(self):
        """Handle numbers, strings, yes, no, and parentheses."""
        if self.match(TokenType.YES):
            return Literal(True)
        if self.match(TokenType.NO):
            return Literal(False)
        if self.match(TokenType.NIL):
            return Literal(None)
        if self.match(TokenType.NUMBER, TokenType.STRING):
            value = self.previous().literal
            return Literal(value)
        if self.match(TokenType.IDENTIFIER):
            return Variable(self.previous())
        if self.match(TokenType.LEFT_PAREN):
            expression = self.expression()
            if not self.match(TokenType.RIGHT_PAREN):
                raise SyntaxError(f"Line {self.peek().line}: Missing closing parenthesis.")
            return Grouping(expression)
        raise SyntaxError(f"Line {self.peek().line}: Expected an expression.")

    def unary(self):
        """Handle negative numbers and the ! operator."""
        if self.match(TokenType.BANG, TokenType.MINUS):
            operator = self.previous()
            right = self.unary()
            return Unary(operator, right)
        return self.primary()

    def factor(self):
        """Handle multiplication and division."""
        expression = self.unary()
        while self.match(TokenType.STAR, TokenType.SLASH):
            operator = self.previous()
            right = self.unary()
            expression = Binary(expression, operator, right)
        return expression

    def term(self):
        """Handle addition and subtraction."""
        expression = self.factor()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous()
            right = self.factor()
            expression = Binary(expression, operator, right)
        return expression

    def comparison(self):
        """Handle comparison operators."""
        expression = self.term()
        while self.match(TokenType.GREATER, TokenType.GREATER_EQUAL, TokenType.LESS, TokenType.LESS_EQUAL):
            operator = self.previous()
            right = self.term()
            expression = Binary(expression, operator, right)
        return expression

    def equality(self):
        """Handle equality operators."""
        expression = self.comparison()
        while self.match(TokenType.EQUAL_EQUAL, TokenType.BANG_EQUAL):
            operator = self.previous()
            right = self.comparison()
            expression = Binary(expression, operator, right)
        return expression
