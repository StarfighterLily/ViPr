from nodes.base import Node
from type_system import BoolType, TypedValue


class AndNode(Node):
    """Node for logical AND operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="And")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        typed_b = self._get_input_value(1, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, False)
        val_b = self._unwrap_value(typed_b, False)
        
        self.values["out"] = TypedValue(bool(val_a and val_b), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for AND result."""
        return "and_result"
    
    def get_code_comment(self):
        """Generate comment describing the AND operation."""
        return "Logical AND operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a and b"""
        return self._generate_binary_op("and", indent_level, variable_map)


class OrNode(Node):
    """Node for logical OR operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Or")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        typed_b = self._get_input_value(1, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, False)
        val_b = self._unwrap_value(typed_b, False)
        
        self.values["out"] = TypedValue(bool(val_a or val_b), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for OR result."""
        return "or_result"
    
    def get_code_comment(self):
        """Generate comment describing the OR operation."""
        return "Logical OR operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = a or b"""
        return self._generate_binary_op("or", indent_level, variable_map)


class XorNode(Node):
    """Node for logical XOR operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Xor")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        typed_b = self._get_input_value(1, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, False)
        val_b = self._unwrap_value(typed_b, False)
        
        self.values["out"] = TypedValue(bool(val_a) ^ bool(val_b), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for XOR result."""
        return "xor_result"
    
    def get_code_comment(self):
        """Generate comment describing the XOR operation."""
        return "Logical XOR operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = bool(a) ^ bool(b)"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = bool({input_a_var}) ^ bool({input_b_var})"


class NotNode(Node):
    """Node for logical NOT operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Not")
        self.add_input("in", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        
        val_a = self._unwrap_value(typed_a, False)
        self.values["out"] = TypedValue(not bool(val_a), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for NOT result."""
        return "not_result"
    
    def get_code_comment(self):
        """Generate comment describing the NOT operation."""
        return "Logical NOT operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = not x"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = not {input_var}"

class NandNode(Node):
    """Node for logical NAND operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Nand")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        typed_b = self._get_input_value(1, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, False)
        val_b = self._unwrap_value(typed_b, False)
        
        self.values["out"] = TypedValue(not (bool(val_a) and bool(val_b)), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for NAND result."""
        return "nand_result"
    
    def get_code_comment(self):
        """Generate comment describing the NAND operation."""
        return "Logical NAND operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = not (a and b)"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = not ({input_a_var} and {input_b_var})"

class NorNode(Node):
    """Node for logical NOR operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Nor")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        typed_b = self._get_input_value(1, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, False)
        val_b = self._unwrap_value(typed_b, False)
        
        self.values["out"] = TypedValue(not (bool(val_a) or bool(val_b)), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for NOR result."""
        return "nor_result"
    
    def get_code_comment(self):
        """Generate comment describing the NOR operation."""
        return "Logical NOR operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = not (a or b)"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = not ({input_a_var} or {input_b_var})"

class XnorNode(Node):
    """Node for logical XNOR operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Xnor")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        typed_a = self._get_input_value(0, TypedValue(False, BoolType()))
        typed_b = self._get_input_value(1, TypedValue(False, BoolType()))
        
        # Check for errors
        if isinstance(typed_a, TypedValue) and typed_a.is_error():
            self.values["out"] = typed_a
            return
        if isinstance(typed_b, TypedValue) and typed_b.is_error():
            self.values["out"] = typed_b
            return
        
        val_a = self._unwrap_value(typed_a, False)
        val_b = self._unwrap_value(typed_b, False)
        
        self.values["out"] = TypedValue(not (bool(val_a) == bool(val_b)), BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for XNOR result."""
        return "xnor_result"
    
    def get_code_comment(self):
        """Generate comment describing the XNOR operation."""
        return "Logical XNOR operation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = not (bool(a) == bool(b))"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = not (bool({input_a_var}) == bool({input_b_var}))"