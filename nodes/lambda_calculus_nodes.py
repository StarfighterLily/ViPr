"""
Lambda Calculus Nodes - Educational exploration of λ-calculus

These nodes implement lambda calculus operations for visual programming education.
Lambda calculus is a formal system for expressing computation based on function 
abstraction and application.

Core concepts:
- Lambda abstraction: λx.body (anonymous function)
- Application: (f arg) (function application)
- Beta reduction: (λx.body) arg → body[x := arg]
- Alpha conversion: Renaming bound variables
- Church encodings: Representing data as functions
"""

from nodes.base import Node
from type_system import StringType, IntType, BoolType, AnyType, create_error_value
import re


class LambdaAbstractionNode(Node):
    """Creates a lambda abstraction λx.body
    
    Input: variable name (x), body expression
    Output: Lambda expression string like "λx.body"
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="λ Abstraction")
        self.add_input("variable", [StringType()])
        self.add_input("body", [StringType()])
        self.add_output("lambda", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, var, body = self.get_inputs_safely(0, 1, defaults=["x", "y"])
        if error:
            self.values["lambda"] = error
            return
        
        # Validate variable name (simple identifier)
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', str(var)):
            self.values["lambda"] = create_error_value(
                f"Invalid variable name: {var}", self
            )
            return
        
        # Create lambda expression
        result = f"λ{var}.{body}"
        self.set_output_safely("lambda", result, StringType())
    
    def get_code_variable_name(self):
        return "lambda_expr"
    
    def generate_code(self, indent_level, variable_map):
        var_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"x"')
        body_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"y"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = f'λ{{{var_var}}}.{{{body_var}}}'"


class ApplicationNode(Node):
    """Applies a function to an argument: (f arg)
    
    Input: function expression, argument expression
    Output: Application string like "(f arg)"
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Apply")
        self.add_input("function", [StringType()])
        self.add_input("argument", [StringType()])
        self.add_output("application", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, func, arg = self.get_inputs_safely(0, 1, defaults=["f", "x"])
        if error:
            self.values["application"] = error
            return
        
        # Create application expression (add parens if needed)
        result = f"({func} {arg})"
        self.set_output_safely("application", result, StringType())
    
    def get_code_variable_name(self):
        return "application"
    
    def generate_code(self, indent_level, variable_map):
        func_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"f"')
        arg_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"x"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = f'({{{func_var}}} {{{arg_var}}})'"


class BetaReduceNode(Node):
    """Performs one step of beta reduction
    
    Beta reduction: (λx.body) arg → body[x := arg]
    Substitutes argument for variable in lambda body.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="β-Reduce")
        self.add_input("expression", [StringType()])
        self.add_output("reduced", [StringType()])
        self.add_output("changed", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, expr = self.get_inputs_safely(0, defaults=["x"])
        if error:
            self.values["reduced"] = error
            self.values["changed"] = error
            return
        
        expr_str = str(expr).strip()
        original = expr_str
        
        # Try to perform one beta reduction step
        reduced = self._beta_reduce_step(expr_str)
        changed = reduced != original
        
        self.set_output_safely("reduced", reduced, StringType())
        self.set_output_safely("changed", changed, BoolType())
    
    def _beta_reduce_step(self, expr):
        """Perform one step of beta reduction"""
        # Pattern: (λvar.body arg)
        # Match innermost reducible expression first
        pattern = r'\(λ([a-zA-Z_][a-zA-Z0-9_]*)\.([^()]+)\s+([^()]+)\)'
        
        def replace_var(body, var, arg):
            """Simple variable substitution (naive, no capture avoidance)"""
            # Replace whole word matches only
            pattern = r'\b' + re.escape(var) + r'\b'
            return re.sub(pattern, arg, body)
        
        # Find and reduce first match
        match = re.search(pattern, expr)
        if match:
            var = match.group(1)
            body = match.group(2)
            arg = match.group(3)
            
            # Perform substitution
            substituted = replace_var(body, var, arg)
            
            # Replace in original expression
            reduced = expr[:match.start()] + substituted + expr[match.end():]
            return reduced
        
        return expr
    
    def get_code_variable_name(self):
        return "beta_reduced"
    
    def generate_code(self, indent_level, variable_map):
        expr_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"x"')
        output_var = self.get_code_variable_name()
        changed_var = f"{output_var}_changed"
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}import re\n"
        code += f"{indent}def beta_reduce_step(expr):\n"
        code += f"{indent}    pattern = r'\\(λ([a-zA-Z_][a-zA-Z0-9_]*)\\.([^()]+)\\s+([^()]+)\\)'\n"
        code += f"{indent}    match = re.search(pattern, expr)\n"
        code += f"{indent}    if match:\n"
        code += f"{indent}        var, body, arg = match.groups()\n"
        code += f"{indent}        pattern = r'\\b' + re.escape(var) + r'\\b'\n"
        code += f"{indent}        substituted = re.sub(pattern, arg, body)\n"
        code += f"{indent}        return expr[:match.start()] + substituted + expr[match.end():]\n"
        code += f"{indent}    return expr\n"
        code += f"{indent}{output_var} = beta_reduce_step({expr_var})\n"
        code += f"{indent}{changed_var} = {output_var} != {expr_var}"
        return code


class NormalFormNode(Node):
    """Reduces expression to normal form (if it terminates)
    
    Repeatedly applies beta reduction until no more reductions possible.
    Has a maximum iteration limit to prevent infinite loops.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Normal Form")
        self.add_input("expression", [StringType()])
        self.add_input("max_steps", [IntType()])
        self.add_output("normal_form", [StringType()])
        self.add_output("steps", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, expr, max_steps = self.get_inputs_safely(0, 1, defaults=["x", 100])
        if error:
            self.values["normal_form"] = error
            self.values["steps"] = error
            return
        
        if max_steps <= 0 or max_steps > 10000:
            max_steps = 100
        
        current = str(expr).strip()
        steps = 0
        
        for i in range(max_steps):
            reduced = self._beta_reduce_step(current)
            steps += 1
            
            if reduced == current:
                # No more reductions possible
                break
            
            current = reduced
        
        self.set_output_safely("normal_form", current, StringType())
        self.set_output_safely("steps", steps, IntType())
    
    def _beta_reduce_step(self, expr):
        """Same as BetaReduceNode._beta_reduce_step"""
        pattern = r'\(λ([a-zA-Z_][a-zA-Z0-9_]*)\.([^()]+)\s+([^()]+)\)'
        
        def replace_var(body, var, arg):
            pattern = r'\b' + re.escape(var) + r'\b'
            return re.sub(pattern, arg, body)
        
        match = re.search(pattern, expr)
        if match:
            var = match.group(1)
            body = match.group(2)
            arg = match.group(3)
            substituted = replace_var(body, var, arg)
            reduced = expr[:match.start()] + substituted + expr[match.end():]
            return reduced
        
        return expr
    
    def get_code_variable_name(self):
        return "normal_form"
    
    def generate_code(self, indent_level, variable_map):
        expr_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"x"')
        max_var = variable_map.get(self.input_sockets[1].get('connected_to'), '100')
        output_var = self.get_code_variable_name()
        steps_var = f"{output_var}_steps"
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}import re\n"
        code += f"{indent}def reduce_to_normal_form(expr, max_steps):\n"
        code += f"{indent}    current = expr\n"
        code += f"{indent}    for i in range(max_steps):\n"
        code += f"{indent}        pattern = r'\\(λ([a-zA-Z_][a-zA-Z0-9_]*)\\.([^()]+)\\s+([^()]+)\\)'\n"
        code += f"{indent}        match = re.search(pattern, current)\n"
        code += f"{indent}        if not match:\n"
        code += f"{indent}            return current, i + 1\n"
        code += f"{indent}        var, body, arg = match.groups()\n"
        code += f"{indent}        pattern = r'\\b' + re.escape(var) + r'\\b'\n"
        code += f"{indent}        substituted = re.sub(pattern, arg, body)\n"
        code += f"{indent}        current = current[:match.start()] + substituted + current[match.end():]\n"
        code += f"{indent}    return current, max_steps\n"
        code += f"{indent}{output_var}, {steps_var} = reduce_to_normal_form({expr_var}, {max_var})"
        return code


class ChurchNumeralNode(Node):
    """Creates Church numeral encoding of a natural number
    
    Church numerals represent numbers as functions:
    0 = λf.λx.x
    1 = λf.λx.f x
    2 = λf.λx.f (f x)
    3 = λf.λx.f (f (f x))
    etc.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Church ℕ")
        self.add_input("n", [IntType()])
        self.add_output("church", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, n = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["church"] = error
            return
        
        if n < 0:
            self.values["church"] = create_error_value(
                "Church numerals only for non-negative integers", self
            )
            return
        
        if n > 100:
            self.values["church"] = create_error_value(
                "Church numeral too large (max 100)", self
            )
            return
        
        # Generate Church numeral
        if n == 0:
            church = "λf.λx.x"
        else:
            # Build nested applications: f (f (f ... x))
            body = "x"
            for _ in range(n):
                body = f"f ({body})"
            church = f"λf.λx.{body}"
        
        self.set_output_safely("church", church, StringType())
    
    def get_code_variable_name(self):
        return "church_numeral"
    
    def generate_code(self, indent_level, variable_map):
        n_var = variable_map.get(self.input_sockets[0].get('connected_to'), '0')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}def to_church_numeral(n):\n"
        code += f"{indent}    if n == 0:\n"
        code += f"{indent}        return 'λf.λx.x'\n"
        code += f"{indent}    body = 'x'\n"
        code += f"{indent}    for _ in range(n):\n"
        code += f"{indent}        body = f'f {{body}}'\n"
        code += f"{indent}    return f'λf.λx.{{body}}'\n"
        code += f"{indent}{output_var} = to_church_numeral({n_var})"
        return code


class ChurchBoolNode(Node):
    """Creates Church boolean encoding
    
    Church booleans:
    true = λx.λy.x (returns first argument)
    false = λx.λy.y (returns second argument)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Church Bool")
        self.add_input("bool", [BoolType()])
        self.add_output("church", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, b = self.get_inputs_safely(0, defaults=[True])
        if error:
            self.values["church"] = error
            return
        
        # Church encoding of booleans
        church = "λx.λy.x" if b else "λx.λy.y"
        self.set_output_safely("church", church, StringType())
    
    def get_code_variable_name(self):
        return "church_bool"
    
    def generate_code(self, indent_level, variable_map):
        bool_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'True')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = 'λx.λy.x' if {bool_var} else 'λx.λy.y'"


class ChurchArithmeticNode(Node):
    """Church arithmetic operations
    
    Provides successor, addition, and multiplication for Church numerals.
    Operations:
    - SUCC: λn.λf.λx.f (n f x)
    - ADD: λm.λn.λf.λx.m f (n f x)
    - MULT: λm.λn.λf.m (n f)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Church Arith")
        self.add_input("operation", [StringType()])  # "SUCC", "ADD", "MULT"
        self.add_output("function", [StringType()])
        self._update_socket_positions()
        
        # Store common operations
        self.operations = {
            "SUCC": "λn.λf.λx.f (n f x)",
            "ADD": "λm.λn.λf.λx.m f (n f x)",
            "MULT": "λm.λn.λf.m (n f)",
            "PRED": "λn.λf.λx.n (λg.λh.h (g f)) (λu.x) (λu.u)",
            "SUB": "λm.λn.n PRED m"
        }
    
    def compute(self):
        error, op = self.get_inputs_safely(0, defaults=["SUCC"])
        if error:
            self.values["function"] = error
            return
        
        op_str = str(op).upper().strip()
        
        if op_str not in self.operations:
            self.values["function"] = create_error_value(
                f"Unknown operation: {op_str}. Use SUCC, ADD, MULT, PRED, or SUB", self
            )
            return
        
        result = self.operations[op_str]
        self.set_output_safely("function", result, StringType())
    
    def get_code_variable_name(self):
        return "church_op"
    
    def generate_code(self, indent_level, variable_map):
        op_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"SUCC"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}church_operations = {{\n"
        for name, expr in self.operations.items():
            code += f"{indent}    '{name}': '{expr}',\n"
        code += f"{indent}}}\n"
        code += f"{indent}{output_var} = church_operations.get({op_var}.upper().strip(), 'λx.x')"
        return code


class VariableNode(Node):
    """Creates a variable reference
    
    Simple node for creating variable names to use in lambda expressions.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Variable")
        self.add_input("name", [StringType()])
        self.add_output("variable", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, name = self.get_inputs_safely(0, defaults=["x"])
        if error:
            self.values["variable"] = error
            return
        
        name_str = str(name).strip()
        
        # Validate variable name
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', name_str):
            self.values["variable"] = create_error_value(
                f"Invalid variable name: {name_str}", self
            )
            return
        
        self.set_output_safely("variable", name_str, StringType())
    
    def get_code_variable_name(self):
        return "var_name"
    
    def generate_code(self, indent_level, variable_map):
        name_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"x"')
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = str({name_var}).strip()"
