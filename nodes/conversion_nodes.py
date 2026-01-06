"""
Type conversion nodes for ViPr visual programming environment

This module provides nodes for explicit type conversions between different value types.
All conversion nodes handle errors gracefully and propagate error values.
"""

from nodes.base import Node
from type_system import (
    IntType, FloatType, StringType, BoolType, AnyType,
    TypedValue, create_error_value, infer_type
)


class IntToFloatNode(Node):
    """Convert integer to float"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Int to Float")
        self.add_input("value", [IntType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["result"] = error
            return
        self.set_output_safely("result", float(value), FloatType())

    def get_code_variable_name(self):
        return "float_result"
    
    def get_code_comment(self):
        return "Convert int to float"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = float(value)"""
        return self._generate_function_call("float", indent_level, variable_map, 0)


class FloatToIntNode(Node):
    """Convert float to integer (truncates decimal part)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Float to Int")
        self.add_input("value", [FloatType()])
        self.add_output("result", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[0.0])
        if error:
            self.values["result"] = error
            return
        self.set_output_safely("result", int(value), IntType())

    def get_code_variable_name(self):
        return "int_result"
    
    def get_code_comment(self):
        return "Convert float to int"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = int(value)"""
        return self._generate_function_call("int", indent_level, variable_map, 0)


class IntToStringNode(Node):
    """Convert integer to string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Int to String")
        self.add_input("value", [IntType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["result"] = error
            return
        self.set_output_safely("result", str(value), StringType())

    def get_code_variable_name(self):
        return "string_result"
    
    def get_code_comment(self):
        return "Convert int to string"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(value)"""
        return self._generate_function_call("str", indent_level, variable_map, 0)


class FloatToStringNode(Node):
    """Convert float to string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Float to String")
        self.add_input("value", [FloatType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[0.0])
        if error:
            self.values["result"] = error
            return
        self.set_output_safely("result", str(value), StringType())

    def get_code_variable_name(self):
        return "string_result"
    
    def get_code_comment(self):
        return "Convert float to string"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(value)"""
        return self._generate_function_call("str", indent_level, variable_map, 0)


class StringToIntNode(Node):
    """Convert string to integer with error handling for invalid strings"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="String to Int")
        self.add_input("value", [StringType()])
        self.add_output("result", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=["0"])
        if error:
            self.values["result"] = error
            return
        try:
            if value is None:
                raise ValueError("Cannot convert None to integer")
            if isinstance(value, str):
                v_lower = value.strip().lower()
                if v_lower == "true":
                    result = 1
                elif v_lower == "false":
                    result = 0
                else:
                    result = int(value)
            else:
                result = int(value)
            self.set_output_safely("result", result, IntType())
        except ValueError:
            self.values["result"] = create_error_value(
                f"Cannot convert '{value}' to integer",
                self
            )

    def get_code_variable_name(self):
        return "int_result"
    
    def get_code_comment(self):
        return "Convert string to int"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = int(value)"""
        return self._generate_function_call("int", indent_level, variable_map, 0)


class StringToFloatNode(Node):
    """Convert string to float with error handling for invalid strings"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="String to Float")
        self.add_input("value", [StringType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=["0.0"])
        if error:
            self.values["result"] = error
            return
        try:
            if value is None:
                raise ValueError("Cannot convert None to float")
            if isinstance(value, str):
                v_lower = value.strip().lower()
                if v_lower == "true":
                    result = 1.0
                elif v_lower == "false":
                    result = 0.0
                else:
                    result = float(value)
            else:
                result = float(value)
            self.set_output_safely("result", result, FloatType())
        except ValueError:
            self.values["result"] = create_error_value(
                f"Cannot convert '{value}' to float",
                self
            )

    def get_code_variable_name(self):
        return "float_result"
    
    def get_code_comment(self):
        return "Convert string to float"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = float(value)"""
        return self._generate_function_call("float", indent_level, variable_map, 0)


class BoolToStringNode(Node):
    """Convert boolean to string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Bool to String")
        self.add_input("value", [BoolType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[False])
        if error:
            self.values["result"] = error
            return
        if value is True:
            self.set_output_safely("result", "True", StringType())
        elif value is False:
            self.set_output_safely("result", "False", StringType())
        else:
            # Fallback for other truthy/falsy values
            self.set_output_safely("result", "True" if value else "False", StringType())
            self.values["result"] = TypedValue(str(value), StringType())

    def get_code_variable_name(self):
        return "string_result"
    
    def get_code_comment(self):
        return "Convert bool to string"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(value)"""
        return self._generate_function_call("str", indent_level, variable_map, 0)


class AnyToStringNode(Node):
    """Convert any value to string representation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Any to String")
        self.add_input("value", [AnyType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["result"] = error
            return
        if value is None:
            result_str = "None"
        else:
            result_str = str(value)
        self.set_output_safely("result", result_str, StringType())

    def get_code_variable_name(self):
        return "string_result"
    
    def get_code_comment(self):
        return "Convert any to string"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(value)"""
        return self._generate_function_call("str", indent_level, variable_map, 0)


class AnyToBoolNode(Node):
    """Convert any value to boolean with sensible rules for common types

    Rules implemented:
    - `None` -> False
    - `bool` -> pass-through
    - numeric (int/float) -> False if 0/0.0 else True
    - string -> parses common truthy/falsey tokens (case-insensitive), empty -> False
    - containers (list/tuple/dict/set) -> False if empty else True
    - other types -> Python `bool(value)`
    - on parse failures returns an error TypedValue
    """

    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Any to Bool")
        self.add_input("value", [AnyType()])
        self.add_output("result", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["result"] = error
            return
        try:
            if value is None:
                result_bool = False
            elif isinstance(value, bool):
                result_bool = value
            elif isinstance(value, (int, float)):
                result_bool = (value != 0)
            elif isinstance(value, str):
                s = value.strip().lower()
                if s == "":
                    result_bool = False
                elif s in ("true", "1", "yes", "y", "t", "on"):
                    result_bool = True
                elif s in ("false", "0", "no", "n", "f", "off"):
                    result_bool = False
                else:
                    self.values["result"] = create_error_value(
                        f"Cannot convert '{value}' to boolean",
                        self
                    )
                    return
            elif isinstance(value, (list, tuple, dict, set)):
                result_bool = len(value) > 0
            else:
                result_bool = bool(value)
            self.set_output_safely("result", result_bool, BoolType())
        except Exception as e:
            self.values["result"] = create_error_value(str(e), self)

    def get_code_variable_name(self):
        return "bool_result"
    
    def get_code_comment(self):
        return "Convert any to bool"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = bool(value)"""
        return self._generate_function_call("bool", indent_level, variable_map, 0)

class TypeNode(Node):
    """Check the type of a value and output as string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="IsType")
        self.add_input("value", [AnyType()])
        self.add_output("result", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["result"] = error
            return
        self.values["result"] = str(infer_type(value))

    def get_code_variable_name(self):
        return "type_result"
    
    def get_code_comment(self):
        return "Get type of value"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = type(value).__name__"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = type({input_var}).__name__"

class BaseConvertNode(Node):
    """Convert any value to a given base (e.g., binary, octal, hexadecimal)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Base Convert")
        self.add_input("value", [IntType()])
        self.add_input("base", [IntType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, value, base = self.get_inputs_safely(0, 1, defaults=[None, 10])
        if error:
            self.values["result"] = error
            return
        if value is None:
            result_val = "None"
        else:
            try:
                if base == 2:
                    result_val = bin(value)
                elif base == 8:
                    result_val = oct(value)
                elif base == 16:
                    result_val = hex(value)
                else:
                    if base < 2 or base > 36:
                        raise ValueError("Base must be between 2 and 36")
                    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                    negative = value < 0
                    value = abs(value)
                    result = ""
                    while value:
                        result = digits[value % base] + result
                        value //= base
                    if negative:
                        result = "-" + result
                    result_val = result
            except Exception as e:
                self.values["result"] = create_error_value(str(e), self)
                return
        self.set_output_safely("result", result_val, StringType())

    def get_code_variable_name(self):
        return "base_converted"
    
    def get_code_comment(self):
        return "Convert to base"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for base conversion"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        base_var = variable_map.get(self.input_sockets[1].get('connected_to'), "10")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # For simplicity, generate code that handles common bases
        code = f"{indent}# {comment}\n"
        code += f"{indent}if {base_var} == 2:\n"
        code += f"{indent}    {output_var} = bin({value_var})\n"
        code += f"{indent}elif {base_var} == 8:\n"
        code += f"{indent}    {output_var} = oct({value_var})\n"
        code += f"{indent}elif {base_var} == 16:\n"
        code += f"{indent}    {output_var} = hex({value_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = str({value_var})"
        return code


class ArrayToCommaStringNode(Node):
    """Convert array to comma-separated string (no spaces)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 50, title="Array to Comma String")
        self.add_input("array", [AnyType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, array_val = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        
        # Ensure it's iterable
        if not isinstance(array_val, (list, tuple)):
            self.values["result"] = create_error_value(
                f"Expected array/list, got {type(array_val).__name__}", self
            )
            return
        
        try:
            # Convert each element to string and join with commas
            result = ",".join(str(item) for item in array_val)
            self.set_output_safely("result", result, StringType())
        except Exception as e:
            self.values["result"] = create_error_value(str(e), self)

    def get_code_variable_name(self):
        return "comma_string"
    
    def get_code_comment(self):
        return "Convert array to comma-separated string"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = ",".join(str(x) for x in array)"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = \",\".join(str(x) for x in {array_var})"
        return code