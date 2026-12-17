import sys
from scanner import Scanner
from parser import Parser
from evaluator import Evaluator

def run(source, evaluator=None):
    """Scan, parse, and evaluate the source code."""
    try:
        # Phase 1: turn the source code into tokens.
        scanner = Scanner(source)
        tokens = scanner.scan_tokens()
        # Phase 2: turn the tokens into AST statements.
        parser = Parser(tokens)
        statements = parser.parse()
        if evaluator is None:
            evaluator = Evaluator()
        # Phase 3: execute the AST using the evaluator.
        evaluator.run_all_statements(statements)
    except SyntaxError as error:
        print(f"Syntax Error: {error}")
    except (RuntimeError, ZeroDivisionError) as error:
        print(f"Runtime Error: {error}")

def run_file(path):
    """Read and scan Quill code from a source file."""
    with open(path, "r") as file:
        source = file.read()
    run(source)

def run_prompt():
    """Run Quill in interactive terminal mode."""
    print("Quill Interactive Shell")
    # Reuse the evaluator so variables and functions persist between inputs.
    evaluator = Evaluator()
    while True:
        try:
            # Interactive mode reads one line at a time.
            line = input("> ")
            run(line, evaluator)
        except (EOFError, KeyboardInterrupt):
            print()
            break

def main():
    """Choose file mode or interactive mode based on command-line arguments."""
    if len(sys.argv) > 2:
        print("Usage: python src/quill.py [script]")
        sys.exit(1)
    # A command-line filename selects file mode.
    elif len(sys.argv) == 2:
        run_file(sys.argv[1])
    else:
        run_prompt()

if __name__ == "__main__":
    main()