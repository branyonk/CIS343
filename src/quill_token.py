class Token:
    def __init__(self, token_type, lexeme, literal, line):
        # The token type identifies its category, such as LET or NUMBER.
        self.token_type = token_type
        # The lexeme is the original source text, such as "5".
        self.lexeme =lexeme
        # The literal is the actual value, such as 5.0, when applicable.
        self.literal = literal
        # The line number helps locate errors in the source code.
        self.line = line

    def __str__(self):
        return f"{self.token_type} {self.lexeme} {self.literal}"