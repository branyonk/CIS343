# Lab 6: Control Flow

## Introduction

For this lab, I added if statements, while loops, for loops, and logical operators to Quill. I also implemented break statements for extra credit. A lot of the code from Lab 5 was reused, especially blocks and variable scope.

## Grammar

I updated my grammar from Lab 5 to include the new statements and operators.

```
program              → statement* EOF ;

statement            → variableDeclaration
                     | statementBody ;

statementBody        → ifStatement
                     | whileStatement
                     | forStatement
                     | breakStatement
                     | showStatement
                     | block
                     | expressionStatement ;

variableDeclaration  → "let" IDENTIFIER ( "=" expression )? ";" ;

ifStatement          → "if" "(" expression ")" statementBody
                       ( "else" statementBody )? ;

whileStatement       → "while" "(" expression ")" statementBody ;

forStatement         → "for" "("
                       ( variableDeclaration | expressionStatement | ";" )
                       expression? ";"
                       expression? ")" statementBody ;

breakStatement       → "break" ";" ;
showStatement        → "show" expression ";" ;
block                → "{" statement* "}" ;
expressionStatement  → expression ";" ;

expression           → assignment ;
assignment           → logicalOr ( "=" assignment )? ;
logicalOr            → logicalAnd ( "or" logicalAnd )* ;
logicalAnd           → equality ( "and" equality )* ;
equality             → comparison ( ( "!=" | "==" ) comparison )* ;
comparison           → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term                 → factor ( ( "-" | "+" ) factor )* ;
factor               → unary ( ( "/" | "*" ) unary )* ;
unary                → ( "!" | "-" ) unary | primary ;

primary              → NUMBER | STRING | "yes" | "no" | "nil"
                     | IDENTIFIER | "(" expression ")" ;
```

Assignment targets still have to be variables, and break statements can only be used inside loops.

## Implementation

### Scanner

I added `and`, `or`, `while`, `for`, and `break` to `token_type.py` and the keywords dictionary in `scanner.py`. I already had `if` and `else` from Lab 1.

### AST

I added four new classes to `quill_ast.py`:

- `IfStatement`
- `WhileStatement`
- `Logical`
- `BreakStatement`

The `IfStatement` class stores the condition, `ThenBranch`, and `ElseBranch`. The `WhileStatement` class stores the condition and body. The `Logical` class is similar to my `Binary` class since they both store a left expression, operator, and right expression.

I did not need a class for for loops because I used desugaring.

### Parser

I updated `statement()` to check for if statements, while loops, for loops, and break statements. I added a method for each of these statements.

I also added `statement_body()` to check for variable declarations without braces and added `logical_or()` and `logical_and()` for the new operators.

### Evaluator

I updated `run_statement()` to handle the new statements and reused `is_truthy()` from my previous labs to check conditions. I also updated `evaluate()` to handle logical operators.

### Other Changes

I updated `printer.py` so that logical expressions use the same printing logic as binary expressions.

In `scope.py`, I removed an unused import and fixed a missing quotation mark in one of my error messages.

## If Statements

The `if_statement()` method checks for parentheses around the condition and then parses the body. It also checks if there is an else statement.

**Test: IfStatement.quill**

```
let score = 85;

if (score >= 70) {
    show "Passed";
}

if (score >= 90) {
    show "A";
} else {
    show "Below an A";
}

if (no) {
    show "This should not print";
}
```

Output:

```
Passed
Below an A
```

This worked as expected since the score is greater than 70 but less than 90.

## While Loops

For while loops, the evaluator checks the condition before running the body. It keeps doing this until the condition is false or a break statement is reached.

**Test: WhileStatement.quill**

```
let count = 1;

while (count <= 5) {
    show count;
    count = count + 1;
}

show "Done";
```

Output:

```
1
2
3
4
5
Done
```

The loop stops once the count reaches 6.

## Variable Declarations Without Braces

I decided not to allow variable declarations directly inside an if statement without curly braces. I thought this could cause confusion with scope since a variable might only be declared if the condition is true.

I added `statement_body()` to check for this. This method is also used for while and for loops.

**Test: declare_variable.quill**

```
if (yes) let score = 10;

if (yes) {
    let score = 20;
    show score;
}
```

Output:

```
Syntax Error: Line 1: Variable declarations require braces.
20
```

The first declaration produces an error, but the second one works because it is inside a block.

## Dangling Else Problem

I decided to have an else statement belong to the closest unmatched if statement.

**Test: else.quill**

```
if (yes)
    if (no)
        show "Inner if";
    else
        show "Inner else";
```

Output:

```
Inner else
```

The inner if statement checks for an else before returning to the outer if statement. Because of this, the else belongs to the inner if.

## If and While Syntax Errors

I added syntax errors for missing parentheses in if statements and while loops.

**Test: if_paren_error.quill**

```
if yes show "Error";
```

Output:

```
Syntax Error: Line 1: Expected the '(' after the if condition.
Error
```

The syntax error was displayed, but `Error` was also printed. This happens because my `synchronize()` method starts parsing again when it reaches the show statement.

**Test: while_paren_erroe.quill**

```
while (no
```

Output:

```
Syntax Error: Line 1: Expected ')' after the while condition.
```

I also included error messages in my parser for a missing closing parenthesis in an if statement and a missing opening parenthesis in a while loop.

## For Loops

I used desugaring to implement for loops. Instead of creating another AST class and adding more code to the evaluator, I converted for loops into while loops and blocks.

For example:

```
for (let i = 0; i < 3; i = i + 1) {
    show i;
}
```

Would be converted into something like:

```
{
    let i = 0;

    while (i < 3) {
        {
            show i;
        }
        i = i + 1;
    }
}
```

The initializer goes before the while loop, and the increment goes at the end of the loop body. I used an outer block so that variables declared in the initializer cannot be accessed outside the loop.

### Parser Code

```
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
```

The method first gets the initializer, condition, increment, and body. If there is an increment, I add it to the end of the body using a block. If there is no condition, I set it to `Literal(True)`.

I then create a `WhileStatement` and put it inside another block with the initializer if there is one.

### Testing For Loops

**Test: for_statement.quill**

```
for (let i = 0; i < 5; i = i + 1) {
    show i;
}

show "Done";
```

Output:

```
0
1
2
3
4
Done
```

**Test: for_sum.quill**

```
let sum = 0;

for (let i = 1; i <= 5; i = i + 1) {
    sum = sum + i;
}

show sum;
```

Output:

```
15
```

Both tests worked as expected. I also wanted to make sure a for loop could update a variable declared outside of the loop.

### For Loop Scope

**Test: for_scope.quill**

```
for (let i = 0; i < 3; i = i + 1) {
    show i;
}

show i;
```

Output:

```
0
1
2
Runtime Error: Line 5: Undefined variable 'i'
```

The variable `i` is no longer accessible after the loop ends because of the block created during desugaring.

### For Loop Syntax Errors

**Test: for_no_paren_error.quill**

```
for let i = 0;
```

Output:

```
Syntax Error: Line 1: Expected '(' after for.
```

**Test: for_paren_error.quill**

```
for (let i = 0; i < 3; i = i + 1
```

Output:

```
Syntax Error: Line 1: Expected ')' after for clauses.
```

Both tests produced the errors I expected.

## Logical Operators

I added `logical_or()` and `logical_and()` to my parser and changed `assignment()` to call `logical_or()` instead of `equality()`.

I gave `and` a higher precedence than `or`.

**Test: logical_operator.quill**

```
show yes and yes;
show yes and no;
show no or yes;
show no or no;
show 5 > 3 and 10 < 20;
show yes or no and no;
show (yes or no) and no;
```

Output:

```
yes
no
yes
no
yes
yes
no
```

The last two expressions test the precedence of `and` and `or`. Without parentheses, `and` is evaluated first.

### Short-Circuit Evaluation

I also added short-circuit evaluation. If the left side of an `or` expression is true or the left side of an `and` expression is false, there is no need to evaluate the right side.

**Test: error.quill**

```
show yes or (10 / 0);
show no and (10 / 0);
```

Output:

```
yes
no
```

I used division by zero to test this. Since neither expression produced an error, I know the right side was not evaluated.

## Extra Credit: Break Statements

I added `loop_depth` to my parser to keep track of whether a statement is inside a loop. I increase it before parsing a loop body and decrease it afterward.

If a break statement is used when `loop_depth` is 0 or is missing a semicolon, a syntax error is produced.

I also created a `BreakException` class in my evaluator. When a break statement is reached, the exception is caught by the closest while loop. This also works for for loops because they are converted into while loops.

### Break in a While Loop

**Test: break_statement.quill**

```
let count = 0;

while (count < 10) {
    count = count + 1;

    if (count == 4) {
        break;
    }

    show count;
}

show "Done";
```

Output:

```
1
2
3
Done
```

The loop stops when the count reaches 4.

### Break in a For Loop

**Test: for_break.quill**

```
let i = 0;

for (; i < 10; i = i + 1) {
    if (i == 3) {
        break;
    }

    show i;
}

show i;
```

Output:

```
0
1
2
3
```

The last value of `i` is 3 because the increment does not run after the break statement.

### Break in Nested Loops

**Test: break_nested_loop.quill**

```
for (let i = 0; i < 3; i = i + 1) {
    let j = 0;

    while (j < 5) {
        if (j == 2) {
            break;
        }

        show j;
        j = j + 1;
    }

    show "Outer loop";
}
```

Output:

```
0
1
Outer loop
0
1
Outer loop
0
1
Outer loop
```

I wanted to make sure that a break statement would only exit the inner loop and not both loops. The outer loop continued to run as expected.

### Break Outside a Loop

**Test: break_error.quill**

```
break;
show "Done";
```

Output:

```
Syntax Error: Line 1: Break must be inside a loop.
Done
```

The parser produced a syntax error and continued to the next statement.

## Testing Previous Labs

I ran all 17 of my Lab 6 test files and got the expected results.

I also reran all 12 of my Lab 5 tests to make sure I did not break anything from the previous lab. All of those tests still worked, including variable declarations, assignments, nested scopes, and error handling.

## How to Run

Quill was written in Python 3.

To run a file:

```
python src/quill.py test/lab6/IfStatement.quill
```

To run the interactive shell:

```
python src/quill.py
```

## Conclusion

For this lab, I was able to add control flow to Quill while reusing a lot of my code from previous labs. Using desugaring made implementing for loops easier since I already had while loops and blocks. I also completed the extra credit by adding break statements.

All 17 Lab 6 tests and 12 Lab 5 tests worked as expected.