from scope import Scope

# Carries a return value out of nested statements and back to the caller.
class ReturnValue(Exception):
    def __init__(self, value):
        self.value = value

class QuillFunction:
    def __init__(self, declaration, scope):
        self.declaration = declaration
        # Remember the declaration scope so the function can access outer variables.
        self.scope = scope

    def call(self, evaluator, arguments):
        """Runs the function."""
        # Creates a local scope
        function_scope = Scope(self.scope)
        # Assign arguments to parameters
        for i in range(len(self.declaration.parameters)):
            parameter = self.declaration.parameters[i]
            # For isPrime(9), this binds the parameter n to the argument 9.
            function_scope.define(parameter, arguments[i])
        # Run the function body
        try:
            evaluator.run_block(self.declaration.body, function_scope)
            # Catch the return signal and pass its value back to the caller.
        except ReturnValue as result:
            return result.value
        # A function without an explicit return produces nil.
        return None
