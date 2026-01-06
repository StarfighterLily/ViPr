from nodes.base import Node
from type_system import IntType, FloatType, TypedValue, ErrorType, create_error_value
import math


class AddNode(Node):
    """Node for addition operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Add")
        self.add_inputs(
            ("A", [IntType(), FloatType()]),
            ("B", [IntType(), FloatType()])
        )
        self.add_output("sum", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["sum"] = error
            return
        
        result = val_a + val_b
        result_type = FloatType() if isinstance(val_a, float) or isinstance(val_b, float) else IntType()
        self.set_output_safely("sum", result, result_type)

    def get_code_variable_name(self):
        """Generate semantic variable name for addition result."""
        return "sum_result"
    
    def get_code_comment(self):
        """Generate comment describing the addition operation."""
        return "Add operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a + b"""
        return self._generate_binary_op("+", indent_level, variable_map)

class SubtractNode(Node):
    """Node for subtraction operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Subtract")
        self.add_inputs(
            ("A", [IntType(), FloatType()]),
            ("B", [IntType(), FloatType()])
        )
        self.add_output("difference", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["difference"] = error
            return
        
        result = val_a - val_b
        result_type = FloatType() if isinstance(val_a, float) or isinstance(val_b, float) else IntType()
        self.set_output_safely("difference", result, result_type)

    def get_code_variable_name(self):
        """Generate semantic variable name for subtraction result."""
        return "difference_result"
    
    def get_code_comment(self):
        """Generate comment describing the subtraction operation."""
        return "Subtract operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a - b"""
        return self._generate_binary_op("-", indent_level, variable_map)

class MultiplyNode(Node):
    """Node for multiplication operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Multiply")
        self.add_inputs(
            ("A", [IntType(), FloatType()]),
            ("B", [IntType(), FloatType()])
        )
        self.add_output("product", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[0, 0])
        if error:
            self.values["product"] = error
            return
        
        result = val_a * val_b
        result_type = FloatType() if isinstance(val_a, float) or isinstance(val_b, float) else IntType()
        self.set_output_safely("product", result, result_type)

    def get_code_variable_name(self):
        """Generate semantic variable name for multiplication result."""
        return "product_result"
    
    def get_code_comment(self):
        """Generate comment describing the multiplication operation."""
        return "Multiply operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a * b"""
        return self._generate_binary_op("*", indent_level, variable_map)

class FullDivideNode(Node):
    """Node for full division (float) operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Full Divide")
        self.add_inputs(
            ("A", [IntType(), FloatType()]),
            ("B", [IntType(), FloatType()])
        )
        self.add_output("quotient", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[1, 1])
        if error:
            self.values["quotient"] = error
            return
        
        if val_b != 0:
            self.set_output_safely("quotient", val_a / val_b, FloatType())
        else:
            self.values["quotient"] = create_error_value("Division by zero", self)

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a / b"""
        return self._generate_binary_op("/", indent_level, variable_map)

class ModDivideNode(Node):
    """Node for modulo division operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Mod Divide")
        self.add_inputs(
            ("A", [IntType(), FloatType()]),
            ("B", [IntType(), FloatType()])
        )
        self.add_output("remainder", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=[1, 1])
        if error:
            self.values["remainder"] = error
            return
        
        if val_b != 0:
            result = val_a % val_b
            result_type = FloatType() if isinstance(val_a, float) or isinstance(val_b, float) else IntType()
            self.set_output_safely("remainder", result, result_type)
        else:
            self.values["remainder"] = create_error_value("Division by zero", self)

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a % b"""
        return self._generate_binary_op("%", indent_level, variable_map)

class IntDivideNode(Node):
    """Node for integer division operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Int Divide")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("B", [IntType(), FloatType()])
        self.add_output("quotient", [IntType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(1, IntType()))
        typed_b = self._get_input_value(1, TypedValue(1, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["quotient"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["quotient"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, 1)
        val_b = self._unwrap_value(typed_b, 1)
        
        if val_b != 0:
            self.values["quotient"] = TypedValue(int(val_a // val_b), IntType())
        else:
            self.values["quotient"] = create_error_value("Division by zero", self)

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a // b"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        
        output_var = f"_v{id(self)}"
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = {input_a_var} // {input_b_var}"
        
        return code

class ExponentNode(Node):
    """Node for exponentiation operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Exponent")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("B", [IntType(), FloatType()])
        self.add_output("out", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(1, IntType()))
        typed_b = self._get_input_value(1, TypedValue(1, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, 1)
        val_b = self._unwrap_value(typed_b, 1)
        
        result = val_a ** val_b
        # Determine output type based on inputs
        if isinstance(val_a, float) or isinstance(val_b, float) or isinstance(result, float):
            self.values["out"] = TypedValue(result, FloatType())
        else:
            self.values["out"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for exponent result."""
        return "power_result"
    
    def get_code_comment(self):
        """Generate comment describing the exponent operation."""
        return "Exponent operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a ** b"""
        return self._generate_binary_op("**", indent_level, variable_map)

class AbsNode(Node):
    """Node for absolute value operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 130, 50, title="Absolute Value")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("out", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(1, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 1)
        result = abs(val_a)
        
        # Preserve type
        if isinstance(val_a, float):
            self.values["out"] = TypedValue(result, FloatType())
        else:
            self.values["out"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for absolute value result."""
        return "abs_result"
    
    def get_code_comment(self):
        """Generate comment describing the absolute value operation."""
        return "Absolute value operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = abs(x)"""
        return self._generate_function_call("abs", indent_level, variable_map, 0)

class MinNode(Node):
    """Node for minimum operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Min")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("B", [IntType(), FloatType()])
        self.add_output("min", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["min"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["min"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        val_b = self._unwrap_value(typed_b, 0)
        
        result = min(val_a, val_b)
        # Determine output type based on inputs
        if isinstance(val_a, float) or isinstance(val_b, float):
            self.values["min"] = TypedValue(result, FloatType())
        else:
            self.values["min"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for minimum result."""
        return "min_result"
    
    def get_code_comment(self):
        """Generate comment describing the minimum operation."""
        return "Minimum operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = min(a, b)"""
        return self._generate_function_call("min", indent_level, variable_map, 0, 1)

class MaxNode(Node):
    """Node for maximum operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Max")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("B", [IntType(), FloatType()])
        self.add_output("max", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["max"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["max"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        val_b = self._unwrap_value(typed_b, 0)
        
        result = max(val_a, val_b)
        # Determine output type based on inputs
        if isinstance(val_a, float) or isinstance(val_b, float):
            self.values["max"] = TypedValue(result, FloatType())
        else:
            self.values["max"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for maximum result."""
        return "max_result"
    
    def get_code_comment(self):
        """Generate comment describing the maximum operation."""
        return "Maximum operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = max(a, b)"""
        return self._generate_function_call("max", indent_level, variable_map, 0, 1)

class SqrtNode(Node):
    """Node for square root operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Sqrt")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("square_root", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["square_root"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = math.sqrt(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["square_root"] = TypedValue(result, FloatType())
        else:
            self.values["square_root"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for square root result."""
        return "sqrt_result"
    
    def get_code_comment(self):
        """Generate comment describing the square root operation."""
        return "Square root operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.sqrt(x)"""
        return self._generate_function_call("math.sqrt", indent_level, variable_map, 0)

class CubertNode(Node):
    """Node for cube root operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Cubert")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("cube_root", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["cube_root"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = val_a ** (1/3)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["cube_root"] = TypedValue(result, FloatType())
        else:
            self.values["cube_root"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for cube root result."""
        return "cbrt_result"
    
    def get_code_comment(self):
        """Generate comment describing the cube root operation."""
        return "Cube root operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = x ** (1/3)"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {input_var} ** (1/3)"

class IpartNode(Node):
    """Node for extracting the integer part of a number"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Ipart")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("integer_part", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["integer_part"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = int(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["integer_part"] = TypedValue(result, IntType())
        else:
            self.values["integer_part"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for integer part result."""
        return "int_part_result"
    
    def get_code_comment(self):
        """Generate comment describing the integer part operation."""
        return "Integer part operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = int(x)"""
        return self._generate_function_call("int", indent_level, variable_map, 0)

class FpartNode(Node):
    """Node for extracting the fractional part of a number"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Fpart")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("fractional_part", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["fractional_part"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = val_a - int(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["fractional_part"] = TypedValue(result, FloatType())
        else:
            self.values["fractional_part"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for fractional part result."""
        return "frac_part_result"
    
    def get_code_comment(self):
        """Generate comment describing the fractional part operation."""
        return "Fractional part operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = x - int(x)"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {input_var} - int({input_var})"

class CeilNode(Node):
    """Node for rounding a number up to the nearest integer"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Ceiling")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("rounded_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["rounded_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = round(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["rounded_value"] = TypedValue(result, FloatType())
        else:
            self.values["rounded_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for ceiling result."""
        return "ceil_result"
    
    def get_code_comment(self):
        """Generate comment describing the ceiling operation."""
        return "Ceiling operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.ceil(x)"""
        return self._generate_function_call("math.ceil", indent_level, variable_map, 0)

class FloorNode(Node):
    """Node for returning the largest integer less than or equal to a number
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Floor")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("floor_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["floor_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = math.floor(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["floor_value"] = TypedValue(result, FloatType())
        else:
            self.values["floor_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for floor result."""
        return "floor_result"
    
    def get_code_comment(self):
        """Generate comment describing the floor operation."""
        return "Floor operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.floor(x)"""
        return self._generate_function_call("math.floor", indent_level, variable_map, 0)

class LerpNode(Node):
    """Node for performing linear interpolation between two values based on a factor
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Lerp")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("B", [IntType(), FloatType()])
        self.add_input("Factor", [FloatType()])
        self.add_output("lerp_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))
        typed_factor = self._get_input_value(2, TypedValue(0.0, FloatType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["lerp_value"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["lerp_value"] = typed_b
            return
        if isinstance(typed_factor, TypedValue) and typed_factor.is_error():
            self.values["lerp_value"] = typed_factor
            return
        
        
        val_a = self._unwrap_value(typed_a, 0)
        val_b = self._unwrap_value(typed_b, 0)
        val_factor = self._unwrap_value(typed_factor, 0)
        
        result = val_a + (val_b - val_a) * val_factor
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["lerp_value"] = TypedValue(result, FloatType())
        else:
            self.values["lerp_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for lerp result."""
        return "lerp_result"
    
    def get_code_comment(self):
        """Generate comment describing the lerp operation."""
        return "Linear interpolation operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a + (b - a) * factor"""
        a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        factor_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {a_var} + ({b_var} - {a_var}) * {factor_var}"

class NegateNode(Node):
    """Node for negating a number
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Negate")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("negated_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["negated_value"] = typed_a
            return        
        
        val_a = self._unwrap_value(typed_a, 0)
        
        result = -val_a
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["negated_value"] = TypedValue(result, FloatType())
        else:
            self.values["negated_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for negation result."""
        return "neg_result"
    
    def get_code_comment(self):
        """Generate comment describing the negation operation."""
        return "Negate operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = -x"""
        return self._generate_unary_op("-", indent_level, variable_map)

class RoundNode(Node):
    """Node for rounding a number to a specified decimal place
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Round")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("Decimals", [IntType()])
        self.add_output("rounded_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_decimals = self._get_input_value(1, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["rounded_value"] = typed_a
            return
        if isinstance(typed_decimals, TypedValue) and typed_decimals.is_error():
            self.values["rounded_value"] = typed_decimals
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        val_decimals = self._unwrap_value(typed_decimals, 0)
        
        result = round(val_a, val_decimals)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["rounded_value"] = TypedValue(result, FloatType())
        else:
            self.values["rounded_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for round result."""
        return "round_result"
    
    def get_code_comment(self):
        """Generate comment describing the round operation."""
        return "Round operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = round(x, decimals)"""
        return self._generate_function_call("round", indent_level, variable_map, 0, 1)

class ClampNode(Node):
    """Node for clamping a number between a minimum and maximum value
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Clamp")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("Min", [IntType(), FloatType()])
        self.add_input("Max", [IntType(), FloatType()])
        self.add_output("clamped_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))
        typed_c = self._get_input_value(2, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["clamped_value"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["clamped_value"] = typed_b
            return
        if isinstance(typed_c, TypedValue) and typed_c.is_error():
            self.values["clamped_value"] = typed_c
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        val_b = self._unwrap_value(typed_b, 0)
        val_c = self._unwrap_value(typed_c, 0)
        
        result = max(val_b, min(val_a, val_c))
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["clamped_value"] = TypedValue(result, FloatType())
        else:
            self.values["clamped_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for clamp result."""
        return "clamp_result"
    
    def get_code_comment(self):
        """Generate comment describing the clamp operation."""
        return "Clamp operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = max(min_val, min(x, max_val))"""
        val_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        min_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        max_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = max({min_var}, min({val_var}, {max_var}))"

class RescaleNode(Node):
    """Node for scaling a number between a minimum and maximum value
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Rescale")
        self.add_input("A", [IntType(), FloatType()])
        self.add_input("Min", [IntType(), FloatType()])
        self.add_input("Max", [IntType(), FloatType()])
        self.add_output("rescaled_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))
        typed_c = self._get_input_value(2, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["clamped_value"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["clamped_value"] = typed_b
            return
        if isinstance(typed_c, TypedValue) and typed_c.is_error():
            self.values["clamped_value"] = typed_c
            return
        
        val_a = self._unwrap_value(typed_a, 0)
        val_b = self._unwrap_value(typed_b, 0)
        val_c = self._unwrap_value(typed_c, 0)
        
        result = (val_a - val_b) / (val_c - val_b) if (val_c - val_b) != 0 else 0
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["rescaled_value"] = TypedValue(result, FloatType())
        else:
            self.values["rescaled_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for rescale result."""
        return "rescale_result"
    
    def get_code_comment(self):
        """Generate comment describing the rescale operation."""
        return "Rescale operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = (x - min) / (max - min) if (max - min) != 0 else 0"""
        val_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        min_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        max_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = ({val_var} - {min_var}) / ({max_var} - {min_var}) if ({max_var} - {min_var}) != 0 else 0"

class SineNode(Node):
    """Node for sine operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Sine")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("sine_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["sine_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.sin(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["sine_value"] = TypedValue(result, FloatType())
        else:
            self.values["sine_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for sine result."""
        return "sin_result"
    
    def get_code_comment(self):
        """Generate comment describing the sine operation."""
        return "Sine operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.sin(x)"""
        return self._generate_function_call("math.sin", indent_level, variable_map, 0)

class CosineNode(Node):
    """Node for cosine operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Cosine")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("cosine_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["cosine_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.cos(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["cosine_value"] = TypedValue(result, FloatType())
        else:
            self.values["cosine_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for cosine result."""
        return "cos_result"
    
    def get_code_comment(self):
        """Generate comment describing the cosine operation."""
        return "Cosine operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.cos(x)"""
        return self._generate_function_call("math.cos", indent_level, variable_map, 0)

class TangentNode(Node):
    """Node for tangent operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Tangent")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("tangent_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["tangent_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.tan(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["tangent_value"] = TypedValue(result, FloatType())
        else:
            self.values["tangent_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for tangent result."""
        return "tan_result"
    
    def get_code_comment(self):
        """Generate comment describing the tangent operation."""
        return "Tangent operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.tan(x)"""
        return self._generate_function_call("math.tan", indent_level, variable_map, 0)

class ArcsineNode(Node):
    """Node for arcsine operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Arcsine")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("arcsine_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["arcsine_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.asin(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["arcsine_value"] = TypedValue(result, FloatType())
        else:
            self.values["arcsine_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for arcsine result."""
        return "asin_result"
    
    def get_code_comment(self):
        """Generate comment describing the arcsine operation."""
        return "Arcsine operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.asin(x)"""
        return self._generate_function_call("math.asin", indent_level, variable_map, 0)

class ArccosineNode(Node):
    """Node for arccosine operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Arccosine")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("arccosine_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["arccosine_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.acos(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["arccosine_value"] = TypedValue(result, FloatType())
        else:
            self.values["arccosine_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for arccosine result."""
        return "acos_result"
    
    def get_code_comment(self):
        """Generate comment describing the arccosine operation."""
        return "Arccosine operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.acos(x)"""
        return self._generate_function_call("math.acos", indent_level, variable_map, 0)

class ArctangentNode(Node):
    """Node for tangent operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Arctangent")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("arctangent_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["arctangent_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.atan(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["arctangent_value"] = TypedValue(result, FloatType())
        else:
            self.values["arctangent_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for arctangent result."""
        return "atan_result"
    
    def get_code_comment(self):
        """Generate comment describing the arctangent operation."""
        return "Arctangent operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.atan(x)"""
        return self._generate_function_call("math.atan", indent_level, variable_map, 0)

class LogNode(Node):
    """Node for logarithm operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Logarithm")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("logarithm_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["logarithm_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = math.log(val_a)
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["logarithm_value"] = TypedValue(result, FloatType())
        else:
            self.values["logarithm_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for logarithm result."""
        return "log_result"
    
    def get_code_comment(self):
        """Generate comment describing the logarithm operation."""
        return "Natural logarithm operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.log(x)"""
        return self._generate_function_call("math.log", indent_level, variable_map, 0)

class Pow2Node(Node):
    """Node for powers of two operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Powers of Two")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("pow2_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["pow2_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = 2 ** val_a
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["pow2_value"] = TypedValue(result, FloatType())
        else:
            self.values["pow2_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for power of 2 result."""
        return "pow2_result"
    
    def get_code_comment(self):
        """Generate comment describing the power of 2 operation."""
        return "Power of 2 operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = 2 ** x"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = 2 ** {input_var}"

class Pow10Node(Node):
    """Node for powers of ten operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Powers of Ten")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("pow10_value", [IntType(), FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["pow10_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 0)

        result = 10 ** val_a
        # Determine output type based on inputs
        if isinstance(val_a, float):
            self.values["pow10_value"] = TypedValue(result, FloatType())
        else:
            self.values["pow10_value"] = TypedValue(result, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name for power of 10 result."""
        return "pow10_result"
    
    def get_code_comment(self):
        """Generate comment describing the power of 10 operation."""
        return "Power of 10 operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = 10 ** x"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = 10 ** {input_var}"

class DegreesToRadiansNode(Node):
    """Node for converting degrees to radians"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 50, title="Degrees to Radians")
        self.add_input("degrees", [IntType(), FloatType()])
        self.add_output("radians", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_degrees = self._get_input_value(0, TypedValue(0, FloatType()))
        
        # Check for errors
        if isinstance(typed_degrees, TypedValue) and typed_degrees.is_error():
            self.values["radians"] = typed_degrees
            return
        
        degrees = self._unwrap_value(typed_degrees, 0)
        result = math.radians(degrees)
        self.values["radians"] = TypedValue(result, FloatType())

    def get_code_variable_name(self):
        """Generate semantic variable name for radians result."""
        return "radians_result"
    
    def get_code_comment(self):
        """Generate comment describing the degrees to radians conversion."""
        return "Convert degrees to radians"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.radians(x)"""
        return self._generate_function_call("math.radians", indent_level, variable_map, 0)

class RadiansToDegreesNode(Node):
    """Node for converting radians to degrees"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 50, title="Radians to Degrees")
        self.add_input("radians", [IntType(), FloatType()])
        self.add_output("degrees", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_radians = self._get_input_value(0, TypedValue(0, FloatType()))
        
        # Check for errors
        if isinstance(typed_radians, TypedValue) and typed_radians.is_error():
            self.values["degrees"] = typed_radians
            return
        
        radians = self._unwrap_value(typed_radians, 0)
        result = math.degrees(radians)
        self.values["degrees"] = TypedValue(result, FloatType())

    def get_code_variable_name(self):
        """Generate semantic variable name for degrees result."""
        return "degrees_result"
    
    def get_code_comment(self):
        """Generate comment describing the radians to degrees conversion."""
        return "Convert radians to degrees"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.degrees(x)"""
        return self._generate_function_call("math.degrees", indent_level, variable_map, 0)

class LnNode(Node):
    """Node for natural logarithm operation (alias for LogNode)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Ln")
        self.add_input("A", [IntType(), FloatType()])
        self.add_output("ln_value", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(1, FloatType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["ln_value"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, 1)
        
        if val_a <= 0:
            self.values["ln_value"] = create_error_value("Natural log requires positive input", self)
            return
        
        result = math.log(val_a)
        self.values["ln_value"] = TypedValue(result, FloatType())

    def get_code_variable_name(self):
        """Generate semantic variable name for natural log result."""
        return "ln_result"
    
    def get_code_comment(self):
        """Generate comment describing the natural logarithm operation."""
        return "Natural logarithm (ln) operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = math.log(x)"""
        return self._generate_function_call("math.log", indent_level, variable_map, 0)