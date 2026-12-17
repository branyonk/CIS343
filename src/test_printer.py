from scanner import Scanner
from parser import Parser
from printer import AstPrinter
from evaluator import Evaluator

# Variable declaration example
source = """
let x = 5 + 3;
show x;
"""

# Scan the source and display its tokens.
scanner = Scanner(source)
tokens = scanner.scan_tokens()

print("SCANNING:")
for token in tokens:
    print(token)

# Parse the tokens into AST statements without executing them.
parser = Parser(tokens)
statements = parser.parse()

# Print the AST to show how the initializer is structured.
printer = AstPrinter()

print("\nABSTRACT SYNTAX TREE:")
for statement in statements:
    print(printer.to_string(statement))

# Execute the AST and display the final result.
print("\nINTERPRETATION:")
evaluator = Evaluator()
evaluator.run_all_statements(statements)