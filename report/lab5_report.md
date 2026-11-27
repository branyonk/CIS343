# Lab 5: Variables and Scope

## Introduction

For Lab 5, I added variables, assignments, and block statements to my Quill interpreter. Before this lab, Quill could evaluate expressions and execute statements, but there was no way to store and reuse values.

I also added a scope system to keep track of where variables are declared and where they can be accessed.

## Grammar

I updated my grammar from the previous lab to include variable declarations, assignments, and blocks.

```
program              → statement* EOF ;

statement            → variableDeclaration
                     | showStatement
                     | block
                     | expressionStatement ;

variableDeclaration  → "let" IDENTIFIER ( "=" expression )? ";" ;
showStatement        → "show" expression ";" ;
block                → "{" statement* "}" ;
expressionStatement  → expression ";" ;

expression           → assignment ;
assignment           → IDENTIFIER "=" assignment | equality ;

equality             → comparison ( ( "!=" | "==" ) comparison )* ;
comparison           → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term                 → factor ( ( "-" | "+" ) factor )* ;
factor               → unary ( ( "/" | "*" ) unary )* ;
unary                → ( "!" | "-" ) unary | primary ;

primary              → NUMBER | STRING | "yes" | "no" | "nil"
                     | IDENTIFIER | "(" expression ")" ;
```

Assignment has the lowest precedence so that the expression on the right side of the equal sign is evaluated before the value is assigned.

Quill uses `let` instead of `var` to declare variables and `show` instead of `print`. I also continued using `yes`, `no`, and `#` for comments from my previous labs.

## Design Decisions

### Accessing a Variable Before Declaration

I decided that a variable must be declared before it can be accessed or assigned a value. If the variable does not exist, a runtime error is displayed. I thought this made more sense than automatically creating a variable because it could help catch mistakes such as misspelled variable names.

### Declaring a Variable Without an Initial Value

I decided to allow variables to be declared without an initial value. The value is stored as `None` in Python and displayed as `nil` in Quill. This allows someone to declare a variable and give it a value later.

### Redeclaring a Variable

I decided not to allow variables to be redeclared within the same scope. If someone wants to change the value of a variable, they can use an assignment instead of declaring it again.

However, a variable can have the same name as another variable if it is declared in a different scope. This allows for variable shadowing.

## Implementation

### Scanner

I did not need to make changes to `scanner.py` or `token_type.py` because they already recognized identifiers, the `let` keyword, equal signs, semicolons, and curly braces.

### AST

I added four new classes to `quill_ast.py`:

- `Variable` stores the name of a variable being accessed.
- `Assign` stores the variable name and the expression being assigned to it.
- `DeclareVariable` stores the variable name and its initial value.
- `Block` stores a list of statements inside a block.

### Scope

I created a new file called `scope.py` to keep track of variables and their values.

Each scope has a dictionary called `values` and a `parent` scope. The global scope does not have a parent.

I created three methods in the `Scope` class:

- `define()` adds a variable to the current scope and checks for redeclaration.
- `get()` finds the value of a variable.
- `assign()` changes the value of an existing variable.

If `get()` or `assign()` cannot find a variable in the current scope, it checks the parent scope. This continues until the variable is found or there are no more parent scopes to check.

### Parser

I updated the `statement()` method to recognize variable declarations and block statements.

The `declare_variable()` method checks for a variable name, an optional initial value, and a semicolon.

The `assignment()` method checks whether an equal sign follows an expression. If there is an equal sign, it checks that the left side is a variable and parses the value on the right side.

The `block()` method collects statements until it reaches a closing curly brace. If it reaches the end of the file without finding a closing brace, it produces a syntax error.

I also updated `primary()` to recognize identifiers and `expression()` to call the new `assignment()` method.

### Evaluator

I updated the evaluator to create a global scope when it is initialized.

When a variable is declared, the evaluator evaluates its initial value and stores it in the current scope. When a variable is accessed or assigned a new value, the evaluator uses the methods from the `Scope` class.

I added a `run_block()` method to handle block statements. When entering a block, the evaluator saves the current scope and switches to a new scope. Once the block finishes, the previous scope is restored.

I used `try` and `finally` so that the previous scope is restored even if an error occurs inside the block.

### AST Printer

I updated `printer.py` to recognize the `Variable` and `Assign` classes.

For example, the expression:

```
score = 5 + 2
```

Would be represented as:

```
(= score (+ 5.0 2.0))
```

### Interactive Shell

I changed `quill.py` so that the evaluator is created before the interactive shell loop. This allows the same evaluator to be used for each command so that variables are not lost between commands.

## Error Handling

I added error handling for undeclared variables, variable redeclaration, invalid assignment targets, missing variable names, missing semicolons, and unmatched curly braces.

I also updated the `synchronize()` method in the parser so that it can skip invalid tokens and continue parsing other statements when possible.

Runtime errors are caught by the evaluator so that the interpreter can continue running later top-level statements.

## Testing

I created 12 test files in `test/lab5` to test the new features and error handling.

### Test 1: Variable Declaration and Assignment

File: `variables.quill`

Input:

```
let score = 10;
show score;

let name = "Quill";
show name;

score = score + 5;
show score;
```

Expected Output:

```
10
Quill
15
```

Actual Output:

```
10
Quill
15
```

This test passed. I was able to declare variables, store different types of values, and update an existing variable.

### Test 2: No Initial Value

File: `initial_value.quill`

Input:

```
let score;
show score;

score = 25;
show score;
```

Expected Output:

```
nil
25
```

Actual Output:

```
nil
25
```

This test passed. The variable started with a value of `nil` and was updated to 25.

### Test 3: Nested Scopes

File: `nested_scope.quill`

For this test, I used the nested scope example from the textbook and changed it to use Quill's syntax.

Input:

```
let a = "global a";
let b = "global b";
let c = "global c";

{
    let a = "outer a";
    let b = "outer b";

    {
        let a = "inner a";
        show a;
        show b;
        show c;
    }

    show a;
    show b;
    show c;
}

show a;
show b;
show c;
```

Expected Output:

```
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

Actual Output:

```
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

This test passed. In the innermost block, `a` comes from the inner scope, `b` comes from the outer scope, and `c` comes from the global scope.

After leaving the inner block, the outer value of `a` is used again. Once both blocks are finished, all three variables return to their global values.

This shows that variables declared inside a block do not overwrite variables with the same name in an outer scope.

### Test 4: Assignment Inside a Block

File: `scope_assignment.quill`

Input:

```
let score = 10;

{
    score = 20;
    show score;
}

show score;
```

Expected Output:

```
20
20
```

Actual Output:

```
20
20
```

This test passed. Since I did not use `let` inside the block, the original variable in the global scope was updated.

### Test 5: Access Before Declaration

File: `undefined_variable.quill`

Input:

```
show score;
let score = 10;
show score;
```

Expected Output:

```
Runtime Error: Line 1: Undefined variable 'score'.
10
```

Actual Output:

```
Runtime Error: Line 1: Undefined variable 'score'.
10
```

This test passed. An error was displayed when trying to access the variable before declaring it, but the remaining statements still executed.

### Test 6: Variable Redeclaration

File: `redeclaration.quill`

Input:

```
let score = 10;
let score = 20;
show score;
```

Expected Output:

```
Runtime Error: Line 2: Variable 'score' is already declared.
10
```

Actual Output:

```
Runtime Error: Line 2: Variable 'score' is already declared.
10
```

This test passed. The second declaration produced an error, and the original value remained 10.

### Test 7: Invalid Assignment

File: `invalid_assignment.quill`

Input:

```
5 = 10;
show 20;
```

Expected Output:

```
Syntax Error: Line 1: Invalid assignment target.
20
```

Actual Output:

```
Syntax Error: Line 1: Invalid assignment target.
20
```

This test passed because 5 is not a variable and cannot be assigned a value.

### Test 8: Missing Closing Brace

File: `missing_brace.quill`

Input:

```
{
    show 10;
```

Expected Output:

```
Syntax Error: Line 2: Missing closing brace.
```

Actual Result:

A syntax error was displayed for the missing closing brace.

This test passed. The interpreter detected that the block was not closed. The reported line number can depend on whether there is a newline at the end of the file.

### Test 9: Extra Closing Brace

File: `extra_brace.quill`

Input:

```
}
show 10;
```

Expected Output:

```
Syntax Error: Line 1: Unmatched closing brace.
10
```

Actual Output:

```
Syntax Error: Line 1: Unmatched closing brace.
10
```

This test passed. The extra closing brace produced an error, but the next statement still executed.

### Test 10: Assignment Before Declaration

File: `undefined_assignment.quill`

Input:

```
score = 10;
show 20;
```

Expected Output:

```
Runtime Error: Line 1: Undefined variable 'score'.
20
```

Actual Output:

```
Runtime Error: Line 1: Undefined variable 'score'.
20
```

This test passed. A variable cannot be assigned a value if it has not been declared.

### Test 11: Access Outside of Scope

File: `outside_scope.quill`

Input:

```
{
    let score = 10;
    show score;
}
show score;
```

Expected Output:

```
10
Runtime Error: Line 5: Undefined variable 'score'.
```

Actual Output:

```
10
Runtime Error: Line 5: Undefined variable 'score'.
```

This test passed. The variable could be accessed inside the block but not after leaving it.

### Test 12: Invalid Variable Declaration

File: `invalid_declaration.quill`

Input:

```
let = 10;
let score = 5
```

Expected Output:

```
Syntax Error: Line 1: Expected a variable name.
Syntax Error: Line 2: Expected a semicolon after variable declaration.
```

Actual Result:

The interpreter displayed syntax errors for the missing variable name and missing semicolon.

This test passed. Both errors were detected by the parser.

## Test Results

All 12 tests passed. I was able to successfully test variable declarations, variable access, assignments, nested scopes, and the new error handling.

## How to Run

Python 3 is required to run the interpreter. No additional packages are needed.

To run the interactive shell, enter the following command from the root directory of the project:

```
python src/quill.py
```

To run a test file:

```
python src/quill.py test/lab5/variables.quill
```

To run the nested scope example:

```
python src/quill.py test/lab5/nested_scope.quill
```

The other tests can be run by replacing the file name with the desired test file.

## Limitations

The interactive shell only processes one line at a time, so multiline blocks should be run using a Quill file.

Another limitation is that if an error occurs inside a block during evaluation, the remaining statements inside that block are skipped. The previous scope is still restored, and the interpreter can continue with the next top-level statement.

Error recovery inside nested blocks could also be improved in the future.

## Conclusion

For this lab, I was able to add variables and block scopes to my Quill interpreter. I learned how to use dictionaries to store variables and how parent scopes can be used to find variables declared outside of the current block.

The nested scope test helped me understand how variable shadowing works and why it is important to restore the previous scope after leaving a block.

I also added error handling for the new features. All 12 tests passed, and the interpreter worked as expected for the cases I tested.