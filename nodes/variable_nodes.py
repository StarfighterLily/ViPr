import pygame
from nodes.base import Node
from constants import WHITE
from type_system import AnyType, TypedValue, BoolType
from nodes.input_nodes import EditableNodeMixin

class VariableNode(Node):
    """Node for holding values while passing them through"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Variable")
        self.add_input("in", [AnyType()])
        self.add_input("hold", [BoolType()])
        self.add_output("out", [AnyType()])
        self.display_value = "None"
        self._update_socket_positions()
        self.memory_value = None

    def compute(self):
        error, typed_in, hold_value = self.get_inputs_safely(0, 1, defaults=["None", False])
        if error:
            self.values["out"] = error
            self.display_value = "Error"
            return

        if hold_value:
            self.memory_value = typed_in
        
        current_out_value = self.memory_value
        self.display_value = self.format_display_value(current_out_value) if current_out_value is not None else "None"
        self.values["out"] = self.memory_value

    def get_code_variable_name(self):
        return "variable_value"
    
    def get_code_comment(self):
        return "Variable node (hold value conditionally)"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for variable node"""
        in_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        hold_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}if {hold_var}:\n"
        code += f"{indent}    {output_var} = {in_var}"
        return code

    def draw(self, surface, font):
        super().draw(surface, font)
        display_text = str(self.display_value)
        if isinstance(self.display_value, float):
            display_text = f"{self.display_value}"
        self.draw_content_area(surface, font, display_text)