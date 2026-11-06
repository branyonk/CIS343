# CIS 343 Lab 4: Quill Statements and Error Recovery

## 1. Introduction

For this lab, I updated my programming language, Quill, so it can handle multiple statements instead of just one expression at a time. I also added error recovery so the parser can find syntax errors and continue reading the rest of the program.

I used the scanner, parser, and AST classes from my previous labs and made changes to support the new statement types.

## 2. Statement Grammar

I added two types of statements to Quill: expression statements and show statements.

The grammar I used is:

    program → statement* EOF ;
    statement → showStatement | expressionStatement ;
    showStatement → "show" expression ";" ;
    expressionStatement → expression ";" ;

An expression statement evaluates an expression but does not print anything. A show statement evaluates the expression and prints the result.

For example:

    4 + 2;
    show "one";
    show 1 + 2;

The first statement does not print anything, but the other two print their results.

I kept the expression grammar from Lab 3, so Quill still supports arithmetic, comparisons, equality, unary operators, and parentheses.

## 3. Differences From Lox

Quill is similar to Lox, but I use `show` instead of `print` and `yes` and `no` instead of `true` and `false`.

I also added `nil` for this lab because it was included in one of the example test cases. I updated the scanner, token types, and parser so Quill could recognize it.

I have not added support for statements like `let`, `if`, or `else` yet.

## 4. Statement Classes

I updated `quill_ast.py` by adding classes for the new statements.

The classes I added are:

- `Statement`: The main class for statements.
- `ExpressionStatement`: Stores an expression that does not need to be printed.
- `ShowStatement`: Stores an expression that should be printed.

For example, my `ShowStatement` class looks like this:

    class ShowStatement(Statement):
        def __init__(self, expression):
            self.expression = expression

This stores the expression so the evaluator can use it later.

I kept my original expression classes from Lab 2.

## 5. Parser Implementation

I updated `parser.py` so it can read multiple statements from a program.

The methods I added or changed are:

- `parse()`: Goes through all the statements in the program.
- `statement()`: Checks what type of statement is being used.
- `show_statement()`: Parses a show statement.
- `expression_statement()`: Parses an expression statement.
- `synchronize()`: Helps the parser continue after an error.

For example, my `statement()` method is:

    def statement(self):
        if self.match(TokenType.SHOW):
            return self.show_statement()
        return self.expression_statement()

This checks if the statement starts with `show`. If it does, it calls `show_statement()`. Otherwise, it treats it as a regular expression statement.

I also made both types of statements require a semicolon at the end.

The rest of my expression parsing methods stayed mostly the same from Lab 3.

## 6. Evaluating Statements

I updated `evaluator.py` so Quill can run the statements after the parser reads them.

I added two methods called `run_statement()` and `run_all_statements()`.

My `run_statement()` method is:

    def run_statement(self, statement):
        if isinstance(statement, ShowStatement):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))

        elif isinstance(statement, ExpressionStatement):
            self.evaluate(statement.expression)

This checks which type of statement is being used.

If it is a show statement, the evaluator calculates the expression and prints the result. If it is an expression statement, it calculates the expression without printing anything.

I also added error handling to `run_all_statements()` so runtime errors can be reported without stopping the remaining statements.

## 7. Connecting the Scanner, Parser, and Evaluator

I updated `quill.py` so the scanner, parser, and evaluator work together with the new statements.

The scanner turns the source code into tokens. The parser reads those tokens and creates a list of statements. The evaluator then goes through the list and runs each statement.

The main part of my updated `run()` method is:

    scanner = Scanner(source)
    tokens = scanner.scan_tokens()

    parser = Parser(tokens)
    statements = parser.parse()

    evaluator = Evaluator()
    evaluator.run_all_statements(statements)

For example:

Input:

    show 3 + 4;
    5 * 2;
    show "hello";

Output:

    7
    hello

This shows that Quill can handle multiple statements and only prints something when `show` is used.

I also kept the file and interactive modes from my previous labs.

## 8. Panic-Mode Error Recovery

For this part of the lab, I added panic-mode error recovery to the parser.

Before this, the parser would stop as soon as it found a syntax error. Now, it can report an error and try to continue reading the rest of the program.

I changed `parse()` to use `try` and `except`. When a syntax error happens, the parser prints the error and calls `synchronize()`.

The `synchronize()` method skips over tokens until it finds a semicolon or another place where parsing can continue.

For example:

Input:

    show 3 + ;
    show 10;
    show 5 * ;
    show 20;

Expected output:

    Syntax Error: Line 1: Expected an expression.
    Syntax Error: Line 3: Expected an expression.
    10
    20

The first and third statements are missing values after their operators. Instead of stopping, Quill reports the errors and continues to the valid statements.

The errors print first because the parser finishes reading the program before the evaluator runs the statements.

## 9. Tests

I created test files in `test/lab4/` to check that statements and error recovery work correctly.

### Test 1: Multiple Statements

This test checks that Quill can run multiple statements and only print the ones using `show`.

Input:

    show 3 + 4;
    5 * 2;
    show "hello";
    show yes;
    show no;

Expected output:

    7
    hello
    yes
    no

The `5 * 2;` statement does not print anything because it does not use `show`.

### Test 2: Required Statement Examples

This test checks different values, including strings, Boolean values, numbers, and `nil`.

Input:

    4 + 2;
    show "one";
    show yes;
    show 1 + 2;
    show nil;

Expected output:

    one
    yes
    3
    nil

The first expression does not print anything.

### Test 3: Syntax Errors

This test checks how Quill handles missing semicolons and incomplete expressions.

Input:

    "one"
    yes;
    show 2 +

Expected output:

    Syntax Error: Line 2: Expected ';' after expression.
    Syntax Error: Line 3: Expected an expression.

Actual output:

    Syntax Error: Line 2: Expected ';' after expression.
    Syntax Error: Line 3: Expected an expression.

Result: Passed

The first error happens because `"one"` is missing a semicolon. The second happens because `show 2 +` is missing a value after the plus sign.

Quill was able to report both errors instead of stopping after the first one.

### Test 4: Error Recovery

This test checks whether Quill can continue running valid statements after finding errors.

Input:

    show 3 + ;
    show 10;
    show 5 * ;
    show 20;

Expected output:

    Syntax Error: Line 1: Expected an expression.
    Syntax Error: Line 3: Expected an expression.
    10
    20

This checks that the parser can skip the invalid statements and still process the valid ones.

### Test Results

I used these commands to test my program:

    python src/quill.py test/lab4/statements_test.quill

    python src/quill.py test/lab4/required_statements.quill

    python src/quill.py test/lab4/required_errors.quill

    python src/quill.py test/lab4/recovery_check.quill

The syntax-error test gave the expected error messages. The other tests check statement execution and recovery.

## 10. Testing File and Interactive Input

I kept the file and interactive modes from my earlier labs.

For file input, I created `.quill` files containing multiple statements.

For example:

    show 3 + 4;
    show "hello";

Expected output:

    7
    hello

I can also start the interactive shell by running:

    python src/quill.py

Then I can enter statements directly into the terminal.

For example:

Input:

    show 5 * 2;

Expected output:

    10

This makes it easier to test individual statements without creating a new file every time.

## 12. Limitations

Quill can now handle expression statements and show statements, but it still does not support everything a full programming language would need.

I have not added variable declarations, if statements, loops, or functions yet.

The error recovery also has some limitations. It works for the errors I tested, but there could still be situations where the parser skips a valid statement or does not recover correctly.

Some of my older Lab 3 tests may also need to be updated because statements now require semicolons.

These are things I could improve in future labs.

## 13. Conclusion

For this lab, I added statement parsing and error recovery to Quill. I updated the AST classes, parser, evaluator, and main program so Quill can read and run multiple statements.

I also added support for `nil` and tested different statements and syntax errors.

Quill can now run multiple statements, print results using `show`, and continue parsing after certain syntax errors. This builds on the scanner and parser I created in my previous labs.