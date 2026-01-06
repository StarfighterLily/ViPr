from nodes.base import Node
from type_system.value_types import BoolType, AnyType, IntType, FloatType, StringType
from type_system.value_types import TypedValue
from type_system.value_types import create_error_value, infer_type


class EqualNode(Node):
    """Checks equality between two values"""

    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Equal")
        self.add_input("A", [AnyType()])
        self.add_input("B", [AnyType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(None, AnyType()))
        typed_b = self._get_input_value(1, TypedValue(None, AnyType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)

        try:
            result = val_a == val_b
            self.values["out"] = TypedValue(bool(result), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Equality error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for equality check."""
        return "equal_check"
    
    def get_code_comment(self):
        """Generate comment describing the equality operation."""
        return "Equality check"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a == b"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {input_a_var} == {input_b_var}"
        
        return code


class GreaterThanNode(Node):
    """Checks if A > B for numeric (and string) values"""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 50, title="Greater Than")
        self.add_input("A", [IntType(), FloatType(), StringType()])
        self.add_input("B", [IntType(), FloatType(), StringType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)

        try:
            if val_a is None or val_b is None:
                raise ValueError("Cannot compare None values")
            self.values["out"] = TypedValue(bool(val_a > val_b), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Comparison error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for greater than check."""
        return "greater_than_check"
    
    def get_code_comment(self):
        """Generate comment describing the greater than operation."""
        return "Greater than check"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a > b"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {input_a_var} > {input_b_var}"
        
        return code


class LessThanNode(Node):
    """Checks if A < B for numeric (and string) values"""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 50, title="Less Than")
        self.add_input("A", [IntType(), FloatType(), StringType()])
        self.add_input("B", [IntType(), FloatType(), StringType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)

        try:
            if val_a is None or val_b is None:
                raise ValueError("Cannot compare None values")
            self.values["out"] = TypedValue(bool(val_a < val_b), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Comparison error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for less than check."""
        return "less_than_check"
    
    def get_code_comment(self):
        """Generate comment describing the less than operation."""
        return "Less than check"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a < b"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {input_a_var} < {input_b_var}"
        
        return code


class NotEqualNode(Node):
    """Checks inequality between two values"""

    def __init__(self, x, y):
        super().__init__(x, y, 120, 50, title="Not Equal")
        self.add_input("A", [AnyType()])
        self.add_input("B", [AnyType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(None, AnyType()))
        typed_b = self._get_input_value(1, TypedValue(None, AnyType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)

        try:
            result = val_a != val_b
            self.values["out"] = TypedValue(bool(result), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Inequality error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for not equal result."""
        return "not_equal_result"
    
    def get_code_comment(self):
        """Generate comment describing the not equal operation."""
        return "Not equal comparison"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a != b"""
        return self._generate_binary_op("!=", indent_level, variable_map)


class GreaterOrEqualNode(Node):
    """Checks if A >= B for numeric (and string) values"""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 50, title="Greater Or Equal")
        self.add_input("A", [IntType(), FloatType(), StringType()])
        self.add_input("B", [IntType(), FloatType(), StringType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)

        try:
            if val_a is None or val_b is None:
                raise ValueError("Cannot compare None values")
            self.values["out"] = TypedValue(bool(val_a >= val_b), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Comparison error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for greater or equal result."""
        return "greater_equal_result"
    
    def get_code_comment(self):
        """Generate comment describing the greater or equal operation."""
        return "Greater than or equal comparison"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a >= b"""
        return self._generate_binary_op(">=", indent_level, variable_map)


class LessOrEqualNode(Node):
    """Checks if A <= B for numeric (and string) values"""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 50, title="Less Or Equal")
        self.add_input("A", [IntType(), FloatType(), StringType()])
        self.add_input("B", [IntType(), FloatType(), StringType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)

        try:
            if val_a is None or val_b is None:
                raise ValueError("Cannot compare None values")
            self.values["out"] = TypedValue(bool(val_a <= val_b), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Comparison error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for less or equal result."""
        return "less_equal_result"
    
    def get_code_comment(self):
        """Generate comment describing the less or equal operation."""
        return "Less than or equal comparison"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a <= b"""
        return self._generate_binary_op("<=", indent_level, variable_map)


class IfNode(Node):
    """Select between two values based on a boolean condition"""

    def __init__(self, x, y):
        super().__init__(x, y, 160, 60, title="If")
        self.add_input("Condition", [BoolType()])
        self.add_input("True", [AnyType()])
        self.add_input("False", [AnyType()])
        self.add_output("out", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        typed_cond = self._get_input_value(0, TypedValue(False, BoolType()))

        if isinstance(typed_cond, TypedValue) and typed_cond.is_error():
            self.values["out"] = typed_cond
            return

        cond_val = None
        if isinstance(typed_cond, TypedValue):
            cond_val = bool(typed_cond.value)
        else:
            cond_val = bool(typed_cond)

        # Choose which input to read
        chosen_index = 1 if cond_val else 2
        chosen = self._get_input_value(chosen_index, TypedValue(None, AnyType()))

        # Propagate errors directly
        if isinstance(chosen, TypedValue) and chosen.is_error():
            self.values["out"] = chosen
            return

        # If the chosen value is a TypedValue, pass it through
        if isinstance(chosen, TypedValue):
            self.values["out"] = chosen
            return

        # Wrap raw value
        self.values["out"] = TypedValue(chosen, infer_type(chosen))

    def get_code_variable_name(self):
        """Generate semantic variable name for conditional result."""
        return "conditional_result"
    
    def get_code_comment(self):
        """Generate comment describing the conditional operation."""
        return "Conditional (ternary) operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = true_val if condition else false_val"""
        cond_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        true_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        false_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {true_var} if {cond_var} else {false_var}"
        
        return code


class SwitchNode(Node):
    """Multi-way branching - selects one of multiple values based on an integer index"""

    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Switch")
        self.add_input("Index", [IntType()])
        self.add_input("Case 0", [AnyType()])
        self.add_input("Case 1", [AnyType()])
        self.add_input("Case 2", [AnyType()])
        self.add_input("Default", [AnyType()])
        self.add_output("out", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        typed_index = self._get_input_value(0, TypedValue(0, IntType()))

        if isinstance(typed_index, TypedValue) and typed_index.is_error():
            self.values["out"] = typed_index
            return

        index_val = self._unwrap_value(typed_index)

        # Select the appropriate case input (1-3) or default (4)
        # Index 0 -> Case 0 (input 1), Index 1 -> Case 1 (input 2), etc.
        if isinstance(index_val, int) and 0 <= index_val <= 2:
            chosen_index = index_val + 1
        else:
            chosen_index = 4  # Default case

        chosen = self._get_input_value(chosen_index, TypedValue(None, AnyType()))

        # Propagate errors directly
        if isinstance(chosen, TypedValue) and chosen.is_error():
            self.values["out"] = chosen
            return

        # If the chosen value is a TypedValue, pass it through
        if isinstance(chosen, TypedValue):
            self.values["out"] = chosen
            return

        # Wrap raw value
        self.values["out"] = TypedValue(chosen, infer_type(chosen))

    def get_code_variable_name(self):
        """Generate semantic variable name for switch result."""
        return "switch_result"
    
    def get_code_comment(self):
        """Generate comment describing the switch operation."""
        return "Switch/case selection"

    def generate_code(self, indent_level, variable_map):
        """Generate code using dictionary-based switch pattern"""
        index_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        case0_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        case1_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        case2_var = variable_map.get(self.input_sockets[3].get('connected_to'), "None")
        default_var = variable_map.get(self.input_sockets[4].get('connected_to'), "None")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}{output_var} = {{0: {case0_var}, 1: {case1_var}, 2: {case2_var}}}.get({index_var}, {default_var})"
        
        return code


class CompareNode(Node):
    """Generic comparison node with selectable operation"""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Compare")
        self.add_input("A", [AnyType()])
        self.add_input("B", [AnyType()])
        self.add_input("Op", [StringType()])  # "==", "!=", "<", ">", "<=", ">="
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(0, IntType()))
        typed_b = self._get_input_value(1, TypedValue(0, IntType()))
        typed_op = self._get_input_value(2, TypedValue("==", StringType()))

        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        if isinstance(typed_op, TypedValue) and typed_op.is_error():
            self.values["out"] = typed_op
            return

        val_a = self._unwrap_value(typed_a)
        val_b = self._unwrap_value(typed_b)
        op = self._unwrap_value(typed_op)

        try:
            if op == "==":
                result = val_a == val_b
            elif op == "!=":
                result = val_a != val_b
            elif op == "<":
                result = val_a < val_b
            elif op == ">":
                result = val_a > val_b
            elif op == "<=":
                result = val_a <= val_b
            elif op == ">=":
                result = val_a >= val_b
            else:
                raise ValueError(f"Unknown comparison operator: {op}")
            
            self.values["out"] = TypedValue(bool(result), BoolType())
        except Exception as e:
            self.values["out"] = create_error_value(f"Comparison error: {e}", self)

    def get_code_variable_name(self):
        """Generate semantic variable name for comparison result."""
        return "compare_result"
    
    def get_code_comment(self):
        """Generate comment describing the compare operation."""
        return "Generic comparison"

    def generate_code(self, indent_level, variable_map):
        """Generate code with dynamic operator"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        op_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'=='")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        # Generate a safe comparison using eval-like pattern
        code = f"{indent}# {comment}\n"
        code += f"{indent}if {op_var} == '==':\n"
        code += f"{indent}    {output_var} = {input_a_var} == {input_b_var}\n"
        code += f"{indent}elif {op_var} == '!=':\n"
        code += f"{indent}    {output_var} = {input_a_var} != {input_b_var}\n"
        code += f"{indent}elif {op_var} == '<':\n"
        code += f"{indent}    {output_var} = {input_a_var} < {input_b_var}\n"
        code += f"{indent}elif {op_var} == '>':\n"
        code += f"{indent}    {output_var} = {input_a_var} > {input_b_var}\n"
        code += f"{indent}elif {op_var} == '<=':\n"
        code += f"{indent}    {output_var} = {input_a_var} <= {input_b_var}\n"
        code += f"{indent}elif {op_var} == '>=':\n"
        code += f"{indent}    {output_var} = {input_a_var} >= {input_b_var}\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = False"
        
        return code


class GateNode(Node):
    """Pass through input value if condition is true, otherwise output None"""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 60, title="Gate")
        self.add_input("Value", [AnyType()])
        self.add_input("Condition", [BoolType()])
        self.add_output("out", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        typed_value = self._get_input_value(0, TypedValue(None, AnyType()))
        typed_cond = self._get_input_value(1, TypedValue(False, BoolType()))

        if isinstance(typed_cond, TypedValue) and typed_cond.is_error():
            self.values["out"] = typed_cond
            return
        if isinstance(typed_value, TypedValue) and typed_value.is_error():
            self.values["out"] = typed_value
            return

        cond_val = self._unwrap_value(typed_cond)

        if bool(cond_val):
            # Condition is true, pass through the value
            if isinstance(typed_value, TypedValue):
                self.values["out"] = typed_value
            else:
                self.values["out"] = TypedValue(typed_value, infer_type(typed_value))
        else:
            # Condition is false, output None
            self.values["out"] = TypedValue(None, AnyType())

    def get_code_variable_name(self):
        """Generate semantic variable name for gate result."""
        return "gate_result"
    
    def get_code_comment(self):
        """Generate comment describing the gate operation."""
        return "Conditional gate"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = value if condition else None"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        cond_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {value_var} if {cond_var} else None"
        
        return code
