"""Error Handling & Validation Nodes

Category 12: Nodes for graceful error handling and data validation
"""

from nodes.base import Node
from type_system import (
    IntType, FloatType, StringType, BoolType, AnyType, 
    ArrayType, TypedValue, infer_type
)
import re


class TryCatchNode(Node):
    """Execute operation with graceful error handling"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Try/Catch")
        self.add_input("Try", [AnyType()])
        self.add_input("Catch", [AnyType()])
        self.add_output("result", [AnyType()])
        self.add_output("error", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        # Get try value - don't use defaults to detect errors
        try_val = self._get_input_value(0)
        
        # Check if there was an error
        if try_val is not None and isinstance(try_val, TypedValue) and try_val.is_error():
            # Error occurred - use catch value
            catch_val = self._get_input_value(1)
            
            # Even the catch value could be an error
            if catch_val is not None and isinstance(catch_val, TypedValue) and catch_val.is_error():
                self.values["result"] = catch_val
                self.set_output_safely("error", True, BoolType())
            else:
                # Use catch value as result
                if isinstance(catch_val, TypedValue):
                    self.values["result"] = catch_val
                else:
                    self.values["result"] = TypedValue(catch_val, infer_type(catch_val))
                self.set_output_safely("error", True, BoolType())
        else:
            # No error - use try value
            if try_val is None:
                self.values["result"] = TypedValue(None, AnyType())
            elif isinstance(try_val, TypedValue):
                self.values["result"] = try_val
            else:
                self.values["result"] = TypedValue(try_val, infer_type(try_val))
            self.set_output_safely("error", False, BoolType())

    def get_code_variable_name(self):
        return "try_result"
    
    def get_code_comment(self):
        return "Try/Catch error handling"

    def generate_code(self, indent_level, variable_map):
        """Generate try/except code block"""
        try_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        catch_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        
        output_var = self.get_code_variable_name()
        error_var = output_var + "_error"
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        code = f"{indent}# {comment}\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = {try_var}\n"
        code += f"{indent}    {error_var} = False\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = {catch_var}\n"
        code += f"{indent}    {error_var} = True"
        
        return code


class ValidateTypeNode(Node):
    """Check if value matches expected type"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Validate Type")
        self.add_input("value", [AnyType()])
        self.add_input("type", [StringType()])  # Type name as string
        self.add_output("valid", [BoolType()])
        self.add_output("value", [AnyType()])  # Pass-through
        self._update_socket_positions()

    def compute(self):
        error, value, type_name = self.get_inputs_safely(0, 1, defaults=[None, "int"])
        if error:
            self.values["valid"] = error
            self.values["value"] = error
            return
        
        # Map type name strings to Python types
        type_map = {
            "int": int,
            "float": float,
            "str": str,
            "string": str,
            "bool": bool,
            "list": list,
            "array": list,
            "dict": dict,
            "tuple": tuple,
            "set": set,
        }
        
        type_name_lower = str(type_name).lower()
        expected_type = type_map.get(type_name_lower, type(None))
        
        # Check if value is of expected type
        is_valid = isinstance(value, expected_type)
        
        self.set_output_safely("valid", is_valid, BoolType())
        self.set_output_safely("value", value, infer_type(value))

    def get_code_variable_name(self):
        return "type_is_valid"

    def generate_code(self, indent_level, variable_map):
        """Generate isinstance check"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        type_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'int'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# Validate type\n"
        code += f"{indent}type_map = {{'int': int, 'float': float, 'str': str, 'string': str, 'bool': bool, 'list': list, 'array': list, 'dict': dict, 'tuple': tuple, 'set': set}}\n"
        code += f"{indent}{output_var} = isinstance({value_var}, type_map.get({type_var}.lower(), type(None)))"
        
        return code


class ValidateRangeNode(Node):
    """Check if number is within a specified range"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Validate Range")
        self.add_input("value", [IntType(), FloatType()])
        self.add_input("min", [IntType(), FloatType()])
        self.add_input("max", [IntType(), FloatType()])
        self.add_output("valid", [BoolType()])
        self.add_output("value", [IntType(), FloatType()])  # Pass-through
        self._update_socket_positions()

    def compute(self):
        error, value, min_val, max_val = self.get_inputs_safely(0, 1, 2, defaults=[0, 0, 100])
        if error:
            self.values["valid"] = error
            self.values["value"] = error
            return
        
        # Check if value is in range [min, max]
        is_valid = min_val <= value <= max_val
        
        self.set_output_safely("valid", is_valid, BoolType())
        # Pass through the value with its original type
        if isinstance(value, float) or isinstance(min_val, float) or isinstance(max_val, float):
            self.set_output_safely("value", value, FloatType())
        else:
            self.set_output_safely("value", value, IntType())

    def get_code_variable_name(self):
        return "range_is_valid"

    def generate_code(self, indent_level, variable_map):
        """Generate range check"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        min_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        max_var = variable_map.get(self.input_sockets[2].get('connected_to'), "100")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        return f"{indent}# Validate range\n{indent}{output_var} = {min_var} <= {value_var} <= {max_var}"


class ValidateEmailNode(Node):
    """Check if string is a valid email format"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 60, title="Validate Email")
        self.add_input("email", [StringType()])
        self.add_output("valid", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, email = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["valid"] = error
            return
        
        # Simple email validation regex
        # Pattern: local-part@domain with basic constraints
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        try:
            is_valid = bool(re.match(email_pattern, str(email)))
            self.set_output_safely("valid", is_valid, BoolType())
        except Exception as e:
            self.values["valid"] = TypedValue(f"Validation error: {e}", StringType())

    def get_code_variable_name(self):
        return "email_is_valid"

    def generate_code(self, indent_level, variable_map):
        """Generate email validation code"""
        email_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# Validate email format\n"
        code += f"{indent}{output_var} = bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{{2,}}$', str({email_var})))"
        
        return code


class ValidateURLNode(Node):
    """Check if string is a valid URL format"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 60, title="Validate URL")
        self.add_input("url", [StringType()])
        self.add_output("valid", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, url = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["valid"] = error
            return
        
        # URL validation regex - supports http, https, ftp
        url_pattern = r'^(https?|ftp)://[^\s/$.?#].[^\s]*$'
        
        try:
            is_valid = bool(re.match(url_pattern, str(url), re.IGNORECASE))
            self.set_output_safely("valid", is_valid, BoolType())
        except Exception as e:
            self.values["valid"] = TypedValue(f"Validation error: {e}", StringType())

    def get_code_variable_name(self):
        return "url_is_valid"

    def generate_code(self, indent_level, variable_map):
        """Generate URL validation code"""
        url_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# Validate URL format\n"
        code += f"{indent}{output_var} = bool(re.match(r'^(https?|ftp)://[^\\s/$.?#].[^\\s]*$', str({url_var}), re.IGNORECASE))"
        
        return code


class AssertNode(Node):
    """Fail with error if condition is false"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Assert")
        self.add_input("condition", [BoolType()])
        self.add_input("message", [StringType()])
        self.add_input("value", [AnyType()])  # Pass-through on success
        self.add_output("result", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, condition, message, value = self.get_inputs_safely(0, 1, 2, defaults=[True, "Assertion failed", None])
        if error:
            self.values["result"] = error
            return
        
        if not condition:
            # Assertion failed - create error
            error_msg = str(message) if message else "Assertion failed"
            from type_system.value_types import create_error_value
            self.values["result"] = create_error_value(error_msg, self)
        else:
            # Assertion passed - pass through value
            self.set_output_safely("result", value, infer_type(value))

    def get_code_variable_name(self):
        return "assert_result"

    def generate_code(self, indent_level, variable_map):
        """Generate assert statement"""
        condition_var = variable_map.get(self.input_sockets[0].get('connected_to'), "True")
        message_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'Assertion failed'")
        value_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# Assert condition\n"
        code += f"{indent}assert {condition_var}, {message_var}\n"
        code += f"{indent}{output_var} = {value_var}"
        
        return code


class CoalesceNode(Node):
    """Return first non-null/non-error value from multiple inputs"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Coalesce")
        self.add_input("value1", [AnyType()])
        self.add_input("value2", [AnyType()])
        self.add_input("value3", [AnyType()])
        self.add_input("default", [AnyType()])
        self.add_output("result", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        # Check each input in order, return first valid non-None value
        for i in range(4):  # Check value1, value2, value3, default
            typed_val = self._get_input_value(i)
            
            # Skip errors
            if typed_val is not None and isinstance(typed_val, TypedValue):
                if typed_val.is_error():
                    continue
                # Found valid value
                if typed_val.value is not None:
                    self.values["result"] = typed_val
                    return
            elif typed_val is not None:
                # Raw value (shouldn't happen but handle it)
                self.values["result"] = TypedValue(typed_val, infer_type(typed_val))
                return
        
        # All values were None or errors - return None
        self.values["result"] = TypedValue(None, AnyType())

    def get_code_variable_name(self):
        return "coalesced_value"

    def generate_code(self, indent_level, variable_map):
        """Generate coalesce logic using or operators"""
        val1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        val2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        val3_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        default_var = variable_map.get(self.input_sockets[3].get('connected_to'), "None")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# Coalesce - return first non-None value\n"
        code += f"{indent}{output_var} = {val1_var} or {val2_var} or {val3_var} or {default_var}"
        
        return code
