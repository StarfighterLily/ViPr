import pygame
from nodes.base import Node
from constants import WHITE
from type_system import AnyType, TypedValue, ImageType, StringType
from nodes.input_nodes import EditableNodeMixin

try:
    from PIL import Image
except Exception:
    Image = None


class DisplayNode(Node):
    """Node for displaying computed values with text wrapping and height limits"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Display")
        self.add_input("in", [AnyType()])
        self.display_value = "None"
        self._update_socket_positions()

    def compute(self):
        typed_value = self._get_input_value(0, TypedValue("None", AnyType()))
        # Store the unwrapped value for display_value attribute
        if isinstance(typed_value, TypedValue):
            if typed_value.is_error():
                self.display_value = "Error"
            else:
                value = typed_value.value
                # Handle images specially
                if Image is not None and isinstance(value, Image.Image):
                    self.display_value = f"Image {value.mode} {value.width}x{value.height}"
                else:
                    self.display_value = value
        else:
            self.display_value = typed_value

    def get_code_comment(self):
        """Generate comment describing the display operation."""
        return "Display output"

    def generate_code(self, indent_level, variable_map):
        """Generate code: print(value)"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}print({input_var})"

    def draw(self, surface, font):
        super().draw(surface, font)
        display_text = self.format_display_value(self.display_value)
        self.draw_wrapped_content_with_ellipsis(surface, font, display_text)

    def draw_wrapped_content_with_ellipsis(self, surface, font, text):
        """Draw text with wrapping, height limit, and ellipsis for hidden content
        
        Args:
            surface: Pygame surface to draw on
            font: Font to use for rendering
            text: Text content to display
        """
        from nodes.input_nodes import wrap_text
        from constants import WHITE
        
        padding = 10
        max_width = self.rect.width - padding * 2
        
        # Wrap text to node width
        lines = wrap_text(str(text), font, max_width, cache=self._wrapped_text_cache)
        
        line_height = font.get_height() + 2
        available_height = self.rect.height - 35  # Account for title and padding
        max_lines_fit = max(1, available_height // line_height)
        
        current_y = self.rect.y + 30
        is_truncated = len(lines) > max_lines_fit
        
        # Draw lines that fit in the node (leaving room for ellipsis if needed)
        lines_to_draw = min(len(lines), max_lines_fit)
        if is_truncated and max_lines_fit > 0:
            # Reserve last line for ellipsis
            lines_to_draw = max_lines_fit - 1
        
        for i in range(lines_to_draw):
            text_surf = font.render(lines[i], True, WHITE)
            surface.blit(text_surf, (self.rect.x + padding, current_y))
            current_y += line_height
        
        # Draw ellipsis on a new line if content is truncated
        if is_truncated:
            ellipsis_surf = font.render("...", True, (180, 180, 180))  # Slightly dimmed
            surface.blit(ellipsis_surf, (self.rect.x + padding, current_y))


class PreviewNode(Node):
    """Node for previewing values while passing them through"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Preview")
        self.add_input("in", [AnyType()])
        self.add_output("out", [AnyType()])
        self.display_value = "None"
        self._update_socket_positions()

    def compute(self):
        typed_value = self._get_input_value(0, TypedValue("None", AnyType()))
        # Store the unwrapped value for display_value attribute
        if isinstance(typed_value, TypedValue):
            if typed_value.is_error():
                self.display_value = "Error"
            else:
                value = typed_value.value
                # Handle images specially
                if Image is not None and isinstance(value, Image.Image):
                    self.display_value = f"Image {value.mode} {value.width}x{value.height}"
                else:
                    self.display_value = value
        else:
            self.display_value = typed_value
        self.values["out"] = typed_value

    def get_code_comment(self):
        return "Preview value (pass-through)"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for pass-through: out = in"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {input_var}"

    def draw(self, surface, font):
        super().draw(surface, font)
        display_text = self.format_display_value(self.display_value)
        self.auto_resize_for_text(display_text, font)
        self.draw_content_area(surface, font, display_text)

class FileOutNode(Node):
    """Node for writing computed values to a file. For images, saves as file. For other types, writes text."""

    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="File Out")
        self.add_input("in", [AnyType()])
        self.add_input("filename", [StringType()])
        self.display_value = "None"
        self._update_socket_positions()

    def handle_event(self, event, global_state, connections):
        return super().handle_event(event, global_state, connections)

    def compute(self):
        # Get value from the first input connection (data to write)
        typed_value = self._get_input_value(0, TypedValue("None", AnyType()))
        
        # Get filename from the second input connection
        filename_typed = self._get_input_value(1, TypedValue("output.txt", StringType()))
        
        # Unwrap filename TypedValue
        if isinstance(filename_typed, TypedValue):
            filename = filename_typed.value if not filename_typed.is_error() else "output.txt"
        else:
            filename = filename_typed if filename_typed is not None else "output.txt"
        
        filename = str(filename)  # Ensure it's a string
        
        # Unwrap TypedValue for data
        if isinstance(typed_value, TypedValue):
            if typed_value.is_error():
                # Display error message
                error_data = typed_value.value
                if isinstance(error_data, dict):
                    self.display_value = f"Error: {error_data.get('message', 'Unknown error')}"
                else:
                    self.display_value = "Error"
            else:
                value = typed_value.value
                # Handle images specially
                if Image is not None and isinstance(value, Image.Image):
                    self.display_value = f"Image {value.mode} {value.width}x{value.height}"
                    # Save image to file
                    try:
                        value.save(filename)
                        self.display_value = f"Saved {filename}"
                    except Exception as e:
                        self.display_value = f"Error: {str(e)}"
                else:
                    self.display_value = value
                    # Write text to file
                    try:
                        with open(filename, 'w') as f:
                            f.write(str(value))
                    except Exception as e:
                        self.display_value = f"Error: {str(e)}"
        else:
            self.display_value = typed_value if typed_value is not None else "None"
            # Write text to file
            try:
                with open(filename, 'w') as f:
                    f.write(str(self.display_value))
            except Exception as e:
                self.display_value = f"Error: {str(e)}"

    def get_code_comment(self):
        return "Write to file"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: write value to file (handles both images and text)"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        filename_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"output.txt"')
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        # Generate code that handles both images and text with dynamic filename
        code = f"{indent}# {comment}\n"
        code += f"{indent}import os\n"
        code += f"{indent}if hasattr({input_var}, 'save'):  # Check if it's an image\n"
        code += f"{indent}    {input_var}.save({filename_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    with open({filename_var}, 'w') as f:\n"
        code += f"{indent}        f.write(str({input_var}))"
        return code

    def draw(self, surface, font):
        super().draw(surface, font)

class ConsoleNode(Node):
    """Node for outputting to the console"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Console")
        self.add_input("in", [AnyType()])
        self.display_value = "None"
        self._update_socket_positions()

    def compute(self):
        # Get value from the input connection
        typed_value = self._get_input_value(0, TypedValue("None", AnyType()))
        
        # Unwrap TypedValue
        if isinstance(typed_value, TypedValue):
            if typed_value.is_error():
                # Display error message
                error_data = typed_value.value
                if isinstance(error_data, dict):
                    self.display_value = f"Error: {error_data.get('message', 'Unknown error')}"
                else:
                    self.display_value = "Error"
            else:
                value = typed_value.value
                # Handle images specially
                if Image is not None and isinstance(value, Image.Image):
                    self.display_value = f"Image {value.mode} {value.width}x{value.height}"
                else:
                    self.display_value = value
        else:
            self.display_value = typed_value if typed_value is not None else "None"
        
        # Output to console
        print(f"ConsoleNode Output: {self.display_value}")

    def get_code_comment(self):
        return "Print to console"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: print(value)"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}print({input_var})"

    def draw(self, surface, font):
        super().draw(surface, font)
        # Display the computed value on the node with text wrapping if necessary
        display_text = str(self.display_value)
        if isinstance(self.display_value, float):
            display_text = f"{self.display_value}"  # Format floats nicely

        value_surf = font.render(display_text, True, WHITE)
        value_rect = value_surf.get_rect(center=self.rect.center)
        surface.blit(value_surf, value_rect)