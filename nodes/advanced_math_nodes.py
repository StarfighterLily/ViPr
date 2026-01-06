"""
Advanced mathematical function nodes for ViPr.
Category 2: Advanced Math & Specialized Functions
"""
from nodes.base import Node
from type_system import IntType, FloatType, TypedValue, create_error_value
import math


class GCDNode(Node):
    """Node for computing Greatest Common Divisor"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="GCD")
        self.add_inputs(
            ("A", [IntType()]),
            ("B", [IntType()])
        )
        self.add_output("gcd", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["gcd"] = error
            return
        
        try:
            # Convert to int if needed
            a = int(val_a)
            b = int(val_b)
            result = math.gcd(a, b)
            self.set_output_safely("gcd", result, IntType())
        except Exception as e:
            self.values["gcd"] = create_error_value(f"GCD error: {str(e)}")

    def get_code_variable_name(self):
        return "gcd_result"
    
    def get_code_comment(self):
        return "Calculate greatest common divisor"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.gcd(a, b)"""
        id_a = self._get_input_source_id(0)
        id_b = self._get_input_source_id(1)
        
        input_a_var = variable_map.get(id_a, "0")
        input_b_var = variable_map.get(id_b, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.gcd(int({input_a_var}), int({input_b_var}))"
        
        return code


class LCMNode(Node):
    """Node for computing Least Common Multiple"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="LCM")
        self.add_inputs(
            ("A", [IntType()]),
            ("B", [IntType()])
        )
        self.add_output("lcm", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[1, 1])
        if error:
            self.values["lcm"] = error
            return
        
        try:
            # Convert to int if needed
            a = int(val_a)
            b = int(val_b)
            result = math.lcm(a, b)
            self.set_output_safely("lcm", result, IntType())
        except Exception as e:
            self.values["lcm"] = create_error_value(f"LCM error: {str(e)}")

    def get_code_variable_name(self):
        return "lcm_result"
    
    def get_code_comment(self):
        return "Calculate least common multiple"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.lcm(a, b)"""
        id_a = self._get_input_source_id(0)
        id_b = self._get_input_source_id(1)
        
        input_a_var = variable_map.get(id_a, "1")
        input_b_var = variable_map.get(id_b, "1")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.lcm(int({input_a_var}), int({input_b_var}))"
        
        return code


class FactorialNode(Node):
    """Node for computing factorial (n!)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Factorial")
        self.add_input("N", [IntType()])
        self.add_output("result", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["result"] = error
            return
        
        try:
            n = int(val)
            if n < 0:
                self.values["result"] = create_error_value("Factorial requires non-negative integer")
                return
            if n > 170:  # Factorial overflow limit
                self.values["result"] = create_error_value("Factorial too large (n > 170)")
                return
            result = math.factorial(n)
            self.set_output_safely("result", result, IntType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Factorial error: {str(e)}")

    def get_code_variable_name(self):
        return "factorial_result"
    
    def get_code_comment(self):
        return "Calculate factorial"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.factorial(n)"""
        id_n = self._get_input_source_id(0)
        input_n_var = variable_map.get(id_n, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.factorial(int({input_n_var}))"
        
        return code


class CombinationNode(Node):
    """Node for computing combinations (nCr)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Combination")
        self.add_inputs(
            ("N", [IntType()]),
            ("R", [IntType()])
        )
        self.add_output("nCr", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_n, val_r = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["nCr"] = error
            return
        
        try:
            n = int(val_n)
            r = int(val_r)
            if n < 0 or r < 0:
                self.values["nCr"] = create_error_value("n and r must be non-negative")
                return
            if r > n:
                self.values["nCr"] = create_error_value("r cannot be greater than n")
                return
            result = math.comb(n, r)
            self.set_output_safely("nCr", result, IntType())
        except Exception as e:
            self.values["nCr"] = create_error_value(f"Combination error: {str(e)}")

    def get_code_variable_name(self):
        return "combination_result"
    
    def get_code_comment(self):
        return "Calculate combination (nCr)"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.comb(n, r)"""
        id_n = self._get_input_source_id(0)
        id_r = self._get_input_source_id(1)
        
        input_n_var = variable_map.get(id_n, "0")
        input_r_var = variable_map.get(id_r, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.comb(int({input_n_var}), int({input_r_var}))"
        
        return code


class PermutationNode(Node):
    """Node for computing permutations (nPr)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Permutation")
        self.add_inputs(
            ("N", [IntType()]),
            ("R", [IntType()])
        )
        self.add_output("nPr", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_n, val_r = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["nPr"] = error
            return
        
        try:
            n = int(val_n)
            r = int(val_r)
            if n < 0 or r < 0:
                self.values["nPr"] = create_error_value("n and r must be non-negative")
                return
            if r > n:
                self.values["nPr"] = create_error_value("r cannot be greater than n")
                return
            result = math.perm(n, r)
            self.set_output_safely("nPr", result, IntType())
        except Exception as e:
            self.values["nPr"] = create_error_value(f"Permutation error: {str(e)}")

    def get_code_variable_name(self):
        return "permutation_result"
    
    def get_code_comment(self):
        return "Calculate permutation (nPr)"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.perm(n, r)"""
        id_n = self._get_input_source_id(0)
        id_r = self._get_input_source_id(1)
        
        input_n_var = variable_map.get(id_n, "0")
        input_r_var = variable_map.get(id_r, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.perm(int({input_n_var}), int({input_r_var}))"
        
        return code


class SinhNode(Node):
    """Node for hyperbolic sine function"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Sinh")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("sinh", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["sinh"] = error
            return
        
        try:
            result = math.sinh(float(val))
            self.set_output_safely("sinh", result, FloatType())
        except Exception as e:
            self.values["sinh"] = create_error_value(f"Sinh error: {str(e)}")

    def get_code_variable_name(self):
        return "sinh_result"
    
    def get_code_comment(self):
        return "Calculate hyperbolic sine"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.sinh(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.sinh({input_x_var})"
        
        return code


class CoshNode(Node):
    """Node for hyperbolic cosine function"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Cosh")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("cosh", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["cosh"] = error
            return
        
        try:
            result = math.cosh(float(val))
            self.set_output_safely("cosh", result, FloatType())
        except Exception as e:
            self.values["cosh"] = create_error_value(f"Cosh error: {str(e)}")

    def get_code_variable_name(self):
        return "cosh_result"
    
    def get_code_comment(self):
        return "Calculate hyperbolic cosine"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.cosh(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.cosh({input_x_var})"
        
        return code


class TanhNode(Node):
    """Node for hyperbolic tangent function"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Tanh")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("tanh", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["tanh"] = error
            return
        
        try:
            result = math.tanh(float(val))
            self.set_output_safely("tanh", result, FloatType())
        except Exception as e:
            self.values["tanh"] = create_error_value(f"Tanh error: {str(e)}")

    def get_code_variable_name(self):
        return "tanh_result"
    
    def get_code_comment(self):
        return "Calculate hyperbolic tangent"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.tanh(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.tanh({input_x_var})"
        
        return code


class AsinhNode(Node):
    """Node for inverse hyperbolic sine function"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Asinh")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("asinh", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["asinh"] = error
            return
        
        try:
            result = math.asinh(float(val))
            self.set_output_safely("asinh", result, FloatType())
        except Exception as e:
            self.values["asinh"] = create_error_value(f"Asinh error: {str(e)}")

    def get_code_variable_name(self):
        return "asinh_result"
    
    def get_code_comment(self):
        return "Calculate inverse hyperbolic sine"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.asinh(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.asinh({input_x_var})"
        
        return code


class AcoshNode(Node):
    """Node for inverse hyperbolic cosine function"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Acosh")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("acosh", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[1])
        if error:
            self.values["acosh"] = error
            return
        
        try:
            x = float(val)
            if x < 1:
                self.values["acosh"] = create_error_value("Acosh requires x >= 1")
                return
            result = math.acosh(x)
            self.set_output_safely("acosh", result, FloatType())
        except Exception as e:
            self.values["acosh"] = create_error_value(f"Acosh error: {str(e)}")

    def get_code_variable_name(self):
        return "acosh_result"
    
    def get_code_comment(self):
        return "Calculate inverse hyperbolic cosine"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.acosh(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "1")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.acosh({input_x_var})"
        
        return code


class AtanhNode(Node):
    """Node for inverse hyperbolic tangent function"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Atanh")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("atanh", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["atanh"] = error
            return
        
        try:
            x = float(val)
            if abs(x) >= 1:
                self.values["atanh"] = create_error_value("Atanh requires -1 < x < 1")
                return
            result = math.atanh(x)
            self.set_output_safely("atanh", result, FloatType())
        except Exception as e:
            self.values["atanh"] = create_error_value(f"Atanh error: {str(e)}")

    def get_code_variable_name(self):
        return "atanh_result"
    
    def get_code_comment(self):
        return "Calculate inverse hyperbolic tangent"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.atanh(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.atanh({input_x_var})"
        
        return code


class Atan2Node(Node):
    """Node for two-argument arctangent (better angle calculation)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Atan2")
        self.add_inputs(
            ("Y", [IntType(), FloatType()]),
            ("X", [IntType(), FloatType()])
        )
        self.add_output("angle", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val_y, val_x = self.get_inputs_safely(0, 1, defaults=[0, 1])
        if error:
            self.values["angle"] = error
            return
        
        try:
            result = math.atan2(float(val_y), float(val_x))
            self.set_output_safely("angle", result, FloatType())
        except Exception as e:
            self.values["angle"] = create_error_value(f"Atan2 error: {str(e)}")

    def get_code_variable_name(self):
        return "atan2_result"
    
    def get_code_comment(self):
        return "Calculate two-argument arctangent"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.atan2(y, x)"""
        id_y = self._get_input_source_id(0)
        id_x = self._get_input_source_id(1)
        
        input_y_var = variable_map.get(id_y, "0")
        input_x_var = variable_map.get(id_x, "1")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.atan2({input_y_var}, {input_x_var})"
        
        return code


class SignNode(Node):
    """Node for sign function (returns -1, 0, or +1)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Sign")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("sign", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["sign"] = error
            return
        
        try:
            x = float(val)
            if x > 0:
                result = 1
            elif x < 0:
                result = -1
            else:
                result = 0
            self.set_output_safely("sign", result, IntType())
        except Exception as e:
            self.values["sign"] = create_error_value(f"Sign error: {str(e)}")

    def get_code_variable_name(self):
        return "sign_result"
    
    def get_code_comment(self):
        return "Calculate sign (-1, 0, or 1)"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = (x > 0) - (x < 0)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = (1 if {input_x_var} > 0 else -1 if {input_x_var} < 0 else 0)"
        
        return code


class StepNode(Node):
    """Node for Heaviside step function (returns 0 for x < 0, 1 for x >= 0)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Step")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("step", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["step"] = error
            return
        
        try:
            x = float(val)
            result = 1 if x >= 0 else 0
            self.set_output_safely("step", result, IntType())
        except Exception as e:
            self.values["step"] = create_error_value(f"Step error: {str(e)}")

    def get_code_variable_name(self):
        return "step_result"
    
    def get_code_comment(self):
        return "Calculate Heaviside step function"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = 1 if x >= 0 else 0"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = (1 if {input_x_var} >= 0 else 0)"
        
        return code


class SigmoidNode(Node):
    """Node for sigmoid function (S-curve: 1 / (1 + e^(-x)))"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Sigmoid")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("sigmoid", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["sigmoid"] = error
            return
        
        try:
            x = float(val)
            # Prevent overflow
            if x > 500:
                result = 1.0
            elif x < -500:
                result = 0.0
            else:
                result = 1.0 / (1.0 + math.exp(-x))
            self.set_output_safely("sigmoid", result, FloatType())
        except Exception as e:
            self.values["sigmoid"] = create_error_value(f"Sigmoid error: {str(e)}")

    def get_code_variable_name(self):
        return "sigmoid_result"
    
    def get_code_comment(self):
        return "Calculate sigmoid function"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = 1 / (1 + exp(-x))"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = 1.0 / (1.0 + math.exp(-{input_x_var}))"
        
        return code


class ErfNode(Node):
    """Node for error function (Gaussian error function)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Erf")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("erf", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["erf"] = error
            return
        
        try:
            result = math.erf(float(val))
            self.set_output_safely("erf", result, FloatType())
        except Exception as e:
            self.values["erf"] = create_error_value(f"Erf error: {str(e)}")

    def get_code_variable_name(self):
        return "erf_result"
    
    def get_code_comment(self):
        return "Calculate error function"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.erf(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.erf({input_x_var})"
        
        return code


class ErfcNode(Node):
    """Node for complementary error function (1 - erf(x))"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Erfc")
        self.add_input("X", [IntType(), FloatType()])
        self.add_output("erfc", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["erfc"] = error
            return
        
        try:
            result = math.erfc(float(val))
            self.set_output_safely("erfc", result, FloatType())
        except Exception as e:
            self.values["erfc"] = create_error_value(f"Erfc error: {str(e)}")

    def get_code_variable_name(self):
        return "erfc_result"
    
    def get_code_comment(self):
        return "Calculate complementary error function"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.erfc(x)"""
        id_x = self._get_input_source_id(0)
        input_x_var = variable_map.get(id_x, "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = math.erfc({input_x_var})"
        
        return code
