from token_type import TokenType
from quill_ast import Binary, Unary, Literal, Grouping, ExpressionStatement, ShowStatement, Variable, Assign, \
    DeclareVariable, Block, WhileStatement, IfStatement, Logical, BreakStatement, FunctionDeclaration, Call, ReturnStatement



class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        #Tracks nesting to reject break or return outside the correct context
        self.loop_depth = 0
        self.function_depth = 0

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
        if self.match(TokenType.FUN):
            return self.function_declaration()
        if self.match(TokenType.RETURN):
            return self.return_statement()
        if self.match(TokenType.IF):
            return self.if_statement()
        if self.match(TokenType.WHILE):
            return self.while_statement()
        if self.match(TokenType.FOR):
            return self.for_statement()
        if self.match(TokenType.BREAK):
            return self.break_statement()

        #The LET token tells the parser to build a variable declaration
        if self.match(TokenType.LET):
            return self.declare_variable()

        if self.match(TokenType.SHOW):
            return self.show_statement()
        if self.match(TokenType.LEFT_BRACE):
            return self.block()
        if self.check(TokenType.RIGHT_BRACE):
            raise SyntaxError(f"Line {self.peek().line}: Unmatched closing brace.")
        return self.expression_statement()

    def function_declaration(self):
        """Parses a function declaration."""
        #Reads the function name before its parameter list
        if not self.match(TokenType.IDENTIFIER):
            raise SyntaxError(f"Line {self.peek().line}: Expected function name.")
        name = self.previous()
        if not self.match(TokenType.LEFT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected '('.")
        # Get the parameters
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if not self.match(TokenType.IDENTIFIER):
                    raise SyntaxError(f"Line {self.peek().line}: Expected parameter name.")
                parameters.append(self.previous())
                if not self.match(TokenType.COMMA):
                    break
        if not self.match(TokenType.RIGHT_PAREN):
            raise SyntaxError(f"Line {self.peek().line}: Expected ')'.")
        if not self.match(TokenType.LEFT_BRACE):
            raise SyntaxError(f"Line {self.peek().line}: Expected opening brace.")
        # Parse the function body
        # A function cannot break out of a loop that surrounds its declaration.
        old_loop_depth = self.loop_depth
        self.loop_depth = 0
        self.function_depth += 1
        try:
            body = self.block()
        finally:
            self.function_depth -= 1
            self.loop_depth = old_loop_depth
        return FunctionDeclaration(name, parameters, body.statements)

    def call(self):
        """Parses a function call."""
        # Parses the callee first, parentheses after it indicates a function call.
        expression = self.primary()
        if self.match(TokenType.LEFT_PAREN):
            arguments = []
            if not self.check(TokenType.RIGHT_PAREN):
                while True:
                    # Arguments are expressions, unlike parameter names in a declaration
                    arguments.append(self.expression())
                    if not self.match(TokenType.COMMA):
                        break
            if not self.match(TokenType.RIGHT_PAREN):
                raise SyntaxError(f"Line {self.peek().line}: Expected ')'.")
            return Call(expression, self.previous(), arguments)
        return expression

    def return_statement(self):
        """Parses a return statement."""
        keyword = self.previous()
        # Return is only valid while parsing a function body
        if self.function_depth == 0:
            raise SyntaxError(f"Line {keyword.line}: Return must be inside a function.")
        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.expression()
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected ';' after return.")
        return ReturnStatement(keyword, value)

    def if_statement(self):
        """Parses the if statement and optional else statement."""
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
        # Requires a block around declarations used as control flow bodies.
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
        # Desugar the for loop: run the increment after each iteration
        if increment is not None:
            body = Block([
                body,
                ExpressionStatement(increment)
            ])
        # An omitted condition is always true
        if condition is None:
            condition = Literal(True)
        body = WhileStatement(condition, body)
        #Runs the initializer once before entering the while loop.
        if initializer is not None:
            body = Block([initializer, body])
        return body

    def declare_variable(self):
        """Parse a variable declaration."""
        #After let, require an identifier such as x
        if not self.match(TokenType.IDENTIFIER):
            raise SyntaxError(f"Line {self.peek().line}: Expected a variable name.")
        name = self.previous()
        #The initializer is optional. No initializer is represented by None
        initial_value = None
        if self.match(TokenType.EQUAL):
            #Parses 5 + 3 into a Binary node without calculating its value.
            initial_value = self.expression()
        if not self.match(TokenType.SEMICOLON):
            raise SyntaxError(f"Line {self.peek().line}: Expected a semicolon after variable declaration.")
        #Builds the AST node with the name token and initializer expression.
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
        #Parses the expression to display, such as the variable x.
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
        #Start at the lowest-precedence expression rule.
        return self.assignment()

    def assignment(self):
        """Parses variable assignments and check for valid assignment targets."""
        expression = self.logical_or()
        if self.match(TokenType.EQUAL):
            equals = self.previous()
            value = self.assignment()
            #Only a variable can be the target of an assignment.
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
        #Converts number and string tokens into Literal AST nodes
        if self.match(TokenType.NUMBER, TokenType.STRING):
            value = self.previous().literal
            return Literal(value)
        #An identifier used in an expression becomes a Variable node.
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
        #Function calls bind more tightly than unary operators.
        return self.call()

    def factor(self):
        """Handle multiplication, division and modulo."""
        expression = self.unary()
        #Modulo has the same precedence as multiplication and division.
        while self.match(TokenType.STAR, TokenType.SLASH, TokenType.MODULO):
            operator = self.previous()
            right = self.unary()
            expression = Binary(expression, operator, right)
        return expression

    def term(self):
        """Handle addition and subtraction."""
        #Parse higher precedence operations before addition or subtraction.
        expression = self.factor()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous()
            right = self.factor()
            #Builds a Binary node for an expression such as 5 + 3.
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
