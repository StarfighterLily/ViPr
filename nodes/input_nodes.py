import random
import json
import pygame
from datetime import datetime
from tkinter import Tk, filedialog
from nodes.base import Node
from constants import WHITE, INPUT_BOX_COLOR
from type_system import (
    IntType,
    FloatType,
    StringType,
    BoolType,
    ArrayType,
    DictType,
    TupleType,
    SetType,
    MatrixType,
    AnyType,
    TypedValue,
)


def wrap_text(text, font, max_width, cache=None):
    """Wrap text to fit within max_width, returning list of lines
    
    Args:
        text: Text to wrap
        font: Pygame font object
        max_width: Maximum width in pixels
        cache: Optional dict for caching results (for performance)
    """
    # Check cache if provided
    if cache is not None:
        cache_key = (str(text), max_width)
        if cache_key in cache:
            return cache[cache_key]
    
    words = str(text).split(' ')
    lines = []
    current_line = ""
    
    for word in words:
        test_line = current_line + (" " if current_line else "") + word
        test_width = font.size(test_line)[0]
        
        if test_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    
    if current_line:
        lines.append(current_line)
    
    result = lines if lines else [""]
    
    # Store in cache if provided
    if cache is not None:
        cache[cache_key] = result
    
    return result


class EditableNodeMixin:
    """Mixin class for nodes that support inline editing"""
    
    def __init_editable__(self, value):
        self.editing = False
        self.input_text = str(value)
        self.last_click_time = 0
        self.value_changed = False

    def handle_editable_event(self, event, value_type, default_value):
        """Handle editing events for editable nodes
        
        Returns:
            True if event was handled by editing logic
            False if event should be passed to base class
        """
        # Don't interfere if title is being edited
        if getattr(self, 'editing_title', False):
            return False
        
        if self.editing:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    # For strings, Shift+Enter adds newline, Enter alone submits
                    if value_type == str and pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        self.input_text += "\n"
                        return True
                    
                    old_value = self.value
                    try:
                        if value_type == int:
                            self.value = int(self.input_text)
                        elif value_type == float:
                            self.value = float(self.input_text)
                        elif value_type == str:
                            self.value = str(self.input_text)
                        elif value_type == list:
                            self.value = self.input_text.split(",")
                    except ValueError:
                        self.value = default_value
                    
                    # Mark as value_changed if value actually changed
                    if old_value != self.value:
                        self.value_changed = True
                    
                    self.editing = False
                elif event.key == pygame.K_BACKSPACE:
                    self.input_text = self.input_text[:-1]
                else:
                    self.input_text += event.unicode
                return True

            if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
                self.editing = False
                self.input_text = str(self.value)
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                # Don't enter edit mode if clicking resize handle
                if self.resize_handle_rect.collidepoint(event.pos):
                    return False  # Let base class handle resize
                
                # Don't enter edit mode if clicking title area (top 30 pixels)
                title_rect = pygame.Rect(
                    self.rect.left,
                    self.rect.top,
                    self.rect.width,
                    30  # Title area height
                )
                if title_rect.collidepoint(event.pos):
                    return False  # Let base class handle title editing
                
                current_time = pygame.time.get_ticks()
                if current_time - self.last_click_time < 500:
                    self.editing = True
                    self.input_text = str(self.value)
                    self.is_dragging = False
                    return True
                self.last_click_time = current_time
        return False

    def draw_editable(self, surface, font):
        """Draw editable input box or value with text wrapping"""
        if self.editing:
            # Larger, multiline input area
            padding = 10
            max_width = self.rect.width - padding * 2
            lines = self.input_text.split('\n') if '\n' in self.input_text else wrap_text(self.input_text, font, max_width)
            
            line_height = font.get_height() + 2
            text_height = len(lines) * line_height
            
            input_rect = pygame.Rect(
                self.rect.x + padding,
                self.rect.y + 30,  # Below title
                max_width,
                min(text_height + 10, self.rect.height - 40)
            )
            
            pygame.draw.rect(surface, INPUT_BOX_COLOR, input_rect)
            pygame.draw.rect(surface, WHITE, input_rect, 1)

            # Draw each line of text
            y_offset = input_rect.y + 5
            for line in lines:
                if y_offset + line_height > input_rect.bottom:
                    break  # Don't draw beyond box
                text_surf = font.render(line, True, WHITE)
                surface.blit(text_surf, (input_rect.x + 5, y_offset))
                y_offset += line_height

            # Blinking cursor on last visible line
            if pygame.time.get_ticks() % 1000 < 500 and lines:
                last_line = lines[-1] if y_offset <= input_rect.bottom else lines[-2] if len(lines) > 1 else ""
                cursor_x = input_rect.x + font.size(last_line)[0] + 8
                cursor_y = y_offset - line_height
                pygame.draw.line(
                    surface, WHITE,
                    (cursor_x, cursor_y),
                    (cursor_x, cursor_y + line_height - 2)
                )
        else:
            # Display value with text wrapping
            padding = 10
            max_width = self.rect.width - padding * 2
            lines = wrap_text(str(self.value), font, max_width)
            
            line_height = font.get_height() + 2
            y_offset = self.rect.y + 30  # Below title
            
            for line in lines:
                if y_offset + line_height > self.rect.bottom - 5:
                    break  # Don't draw beyond node
                text_surf = font.render(line, True, WHITE)
                surface.blit(text_surf, (self.rect.x + padding, y_offset))
                y_offset += line_height


class IntegerNode(Node):
    """Node for integer input values"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, 100, 60, title="Integer")
        self.value = value
        self.add_output("out", [IntType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections, app):
        edit_result = EditableNodeMixin.handle_editable_event(
            self, event, int, 0
        )
        if edit_result:
            return True

        if not self.editing:
            return super().handle_event(event, global_state, connections, app)
        return False

    def compute(self):
        self.values["out"] = TypedValue(self.value, IntType())

    def get_code_variable_name(self):
        """Generate semantic variable name based on value."""
        return f"integer_{self.value}"
    
    def get_code_comment(self):
        """Generate comment describing this integer constant."""
        return f"Integer constant: {self.value}"

    def generate_code(self, indent_level, variable_map):
        """Generate code: var = <integer_value>"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {self.value}"
        
        return code

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(str(self.value), font)
        EditableNodeMixin.draw_editable(self, surface, font)


class RndIntegerNode(Node):
    """Node for random integer values"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, 100, 60, title="Rnd Integer")
        self.value = random.randint(0, 65535)
        self.add_output("out", [IntType()])
        self._update_socket_positions()

    def compute(self):
        self.values["out"] = TypedValue(self.value, IntType())

    def get_code_variable_name(self):
        return f"rnd_int_{id(self)}"
    
    def get_code_comment(self):
        return f"Random integer: {self.value}"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = value"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

    def draw(self, surface, font):
        super().draw(surface, font)
        value_surf = font.render(str(self.value), True, WHITE)
        value_rect = value_surf.get_rect(center=self.rect.center)
        surface.blit(value_surf, value_rect)


class FloatNode(Node):
    """Node for float input values"""
    
    def __init__(self, x, y, value=1.0):
        super().__init__(x, y, 100, 60, title="Float")
        self.value = value
        self.add_output("out", [FloatType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections, app):
        edit_result = EditableNodeMixin.handle_editable_event(
            self, event, float, 0.0
        )
        if edit_result:
            return True

        if not self.editing:
            return super().handle_event(event, global_state, connections, app)
        return False

    def compute(self):
        self.values["out"] = TypedValue(self.value, FloatType())

    def get_code_variable_name(self):
        """Generate semantic variable name based on value."""
        # Format float value for variable name (replace . with _)
        val_str = str(self.value).replace('.', '_').replace('-', 'neg_')
        return f"float_{val_str}"
    
    def get_code_comment(self):
        """Generate comment describing this float constant."""
        return f"Float constant: {self.value}"

    def generate_code(self, indent_level, variable_map):
        """Generate code: var = <float_value>"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {self.value}"
        
        return code

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(str(self.value), font)
        EditableNodeMixin.draw_editable(self, surface, font)


class RndFloatNode(Node):
    """Node for random float values"""
    
    def __init__(self, x, y, value=1.0):
        super().__init__(x, y, 100, 60, title="Rnd Float")
        self.value = random.uniform(0, 65535)
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        self.values["out"] = TypedValue(self.value, FloatType())

    def get_code_variable_name(self):
        return f"rnd_float_{id(self)}"
    
    def get_code_comment(self):
        return f"Random float: {self.value}"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = value"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

    def draw(self, surface, font):
        super().draw(surface, font)
        value_surf = font.render(str(self.value), True, WHITE)
        value_rect = value_surf.get_rect(center=self.rect.center)
        surface.blit(value_surf, value_rect)


class StringNode(Node):
    """Node for string input values"""
    
    def __init__(self, x, y, value=""):
        super().__init__(x, y, 100, 60, title="String")
        self.value = value
        self.add_output("out", [StringType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections, app):
        edit_result = EditableNodeMixin.handle_editable_event(
            self, event, str, ""
        )
        if edit_result:
            return True

        if not self.editing:
            return super().handle_event(event, global_state, connections, app)
        return False

    def compute(self):
        self.values["out"] = TypedValue(self.value, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name based on string content."""
        # Create a safe variable name from first few characters
        import re
        safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', self.value[:20])
        if safe_name and safe_name[0].isdigit():
            safe_name = 'str_' + safe_name
        elif not safe_name:
            safe_name = 'empty_string'
        return f"string_{safe_name}"
    
    def get_code_comment(self):
        """Generate comment describing this string constant."""
        # Truncate long strings for comment
        display_val = self.value if len(self.value) <= 30 else self.value[:27] + '...'
        return f'String constant: "{display_val}"'

    def generate_code(self, indent_level, variable_map):
        """Generate code: var = '<string_value>'"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # Escape the string properly for Python code
        escaped_str = repr(self.value)
        code = f"{indent}# {comment}\n{indent}{output_var} = {escaped_str}"
        
        return code

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(str(self.value), font)
        EditableNodeMixin.draw_editable(self, surface, font)


class TimestampNode(Node):
    """Node for timestamp string values"""
    
    def __init__(self, x, y, format_string="%Y-%m-%d %H:%M:%S"):
        super().__init__(x, y, 180, 60, title="Timestamp")
        self.format_string = format_string
        self.value = ""
        self.add_output("out", [StringType()])
        self._update_socket_positions()

    def compute(self):
        """Generate current timestamp using the format string"""
        try:
            self.value = datetime.now().strftime(self.format_string)
        except Exception:
            self.value = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.values["out"] = TypedValue(self.value, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for timestamp."""
        return f"timestamp_{id(self)}"
    
    def get_code_comment(self):
        """Generate comment describing this timestamp."""
        return f'Timestamp with format: "{self.format_string}"'

    def generate_code(self, indent_level, variable_map):
        """Generate code: var = datetime.now().strftime(format)"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        escaped_format = repr(self.format_string)
        code = f"{indent}# {comment}\n{indent}{output_var} = datetime.now().strftime({escaped_format})"
        
        return code

    def draw(self, surface, font):
        super().draw(surface, font)
        # Display current value or format string if not computed yet
        display_text = self.value if self.value else f"Format: {self.format_string}"
        self.auto_resize_for_text(display_text, font)
        
        # Display the current timestamp value
        padding = 10
        max_width = self.rect.width - padding * 2
        lines = wrap_text(display_text, font, max_width)
        
        line_height = font.get_height() + 2
        y_offset = self.rect.y + 30  # Below title
        
        for line in lines:
            if y_offset + line_height > self.rect.bottom - 5:
                break
            text_surf = font.render(line, True, WHITE)
            surface.blit(text_surf, (self.rect.x + padding, y_offset))
            y_offset += line_height


class ArrayNode(Node):
    """Node for array input values with optional element type specification"""
    
    def __init__(self, x, y, value=[0]):
        super().__init__(x, y, 100, 60, title="Array")
        self.value = value
        self.add_input("element_type", [StringType()])  # Optional: type name like "int", "float", "string"
        self.add_output("out", [ArrayType(AnyType())])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections, app):
        edit_result = EditableNodeMixin.handle_editable_event(
            self, event, list, []
        )
        if edit_result:
            return True

        if not self.editing:
            return super().handle_event(event, global_state, connections, app)
        return False

    def _parse_type_from_string(self, type_string):
        """Parse a type string into a ValueType object"""
        type_mapping = {
            "int": IntType(),
            "float": FloatType(),
            "string": StringType(),
            "str": StringType(),
            "bool": BoolType(),
            "any": AnyType(),
        }
        return type_mapping.get(type_string.lower(), AnyType())

    def _convert_element(self, element, element_type):
        """Convert a single element to the specified type"""
        try:
            if isinstance(element_type, IntType):
                return int(element)
            elif isinstance(element_type, FloatType):
                return float(element)
            elif isinstance(element_type, BoolType):
                # Handle bool conversion
                if isinstance(element, str):
                    return element.lower() in ('true', '1', 'yes')
                return bool(element)
            elif isinstance(element_type, StringType):
                return str(element)
            else:  # AnyType or unknown
                return element
        except (ValueError, TypeError):
            # If conversion fails, return as-is
            return element

    def compute(self):
        # Get element type if provided
        element_type = AnyType()
        type_input = self._get_input_value(0)  # element_type input
        if type_input is not None and not type_input.is_error():
            type_string = type_input.value
            element_type = self._parse_type_from_string(str(type_string))
        
        # Convert array elements to the specified type
        converted_value = [self._convert_element(elem, element_type) for elem in self.value]
        
        self.values["out"] = TypedValue(converted_value, ArrayType(element_type))

    def get_code_variable_name(self):
        return f"array_{id(self)}"
    
    def get_code_comment(self):
        return f"Array literal"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = [1, 2, 3]"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(str(self.value), font)
        EditableNodeMixin.draw_editable(self, surface, font)


class BoolNode(Node):
    """Node for boolean input values"""

    def __init__(self, x, y, value=False):
        super().__init__(x, y, 100, 60, title="Bool")
        self.value = bool(value)
        self.add_output("out", [BoolType()])
        self._update_socket_positions()
        # Rect that covers the clickable/toggle area (will be updated in draw)
        self.button_rect = pygame.Rect(0, 0, 0, 0)
        # Flag to signal value change so engine marks node dirty
        self.value_changed = False

    def handle_event(self, event, global_state, connections, app):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Toggle only when clicking the button area (not the whole node)
            try:
                if self.button_rect.collidepoint(event.pos):
                    if not self.resize_handle_rect.collidepoint(event.pos):
                        self.value = not self.value
                        self.value_changed = True  # Signal change to execution engine
                        return True
            except Exception:
                # Fallback to previous behavior if button_rect is not set
                if self.rect.collidepoint(event.pos) and not self.resize_handle_rect.collidepoint(event.pos):
                    self.value = not self.value
                    self.value_changed = True  # Signal change to execution engine
                    return True
        return super().handle_event(event, global_state, connections, app)

    def compute(self):
        self.values["out"] = TypedValue(self.value, BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name based on boolean value."""
        return f"bool_{str(self.value).lower()}"
    
    def get_code_comment(self):
        """Generate comment describing this boolean constant."""
        return f"Boolean constant: {self.value}"

    def generate_code(self, indent_level, variable_map):
        """Generate code: var = True/False"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = {self.value}"
        
        return code

    def draw(self, surface, font):
        super().draw(surface, font)
        value_surf = font.render(str(self.value), True, WHITE)
        value_rect = value_surf.get_rect(center=self.rect.center)
        surface.blit(value_surf, value_rect)
        # Update button_rect to tightly cover the displayed value with padding
        pad_x, pad_y = 8, 6
        self.button_rect = pygame.Rect(
            value_rect.left - pad_x // 2,
            value_rect.top - pad_y // 2,
            value_rect.width + pad_x,
            value_rect.height + pad_y
        )

class RndBoolNode(Node):
    """Node for random boolean values"""
    
    def __init__(self, x, y, value=1):
        super().__init__(x, y, 100, 60, title="Rnd Boolean")
        self.value = random.randint(0, 1)
        self.add_output("out", [IntType()])
        self._update_socket_positions()

    def compute(self):
        self.values["out"] = TypedValue(self.value, IntType())

    def get_code_variable_name(self):
        return f"rnd_bool_{id(self)}"
    
    def get_code_comment(self):
        return f"Random boolean: {self.value}"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = value"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {self.value}"

    def draw(self, surface, font):
        super().draw(surface, font)
        value_surf = font.render(str(self.value), True, WHITE)
        value_rect = value_surf.get_rect(center=self.rect.center)
        surface.blit(value_surf, value_rect)


class SliderIntegerNode(Node):
    """Integer input node intended to be controlled by a UI slider.

    This node mirrors `IntegerNode` semantics but exposes `set_value()` and
    min/max/step bounds commonly used by a slider control. Tests can set the
    value programmatically without needing Pygame events.
    """

    def __init__(self, x, y, min_value=0, max_value=100, value=0, step=1):
        super().__init__(x, y, 140, 60, title="Slider Integer")
        self.add_input("min", [IntType()])
        self.add_input("max", [IntType()])
        self.add_input("step", [IntType()])
        self.add_output("out", [IntType()])
        self._update_socket_positions()

        self.min = int(min_value)
        self.max = int(max_value)
        self.step = int(step) if step else 1
        self.value = int(value)
        self.value_changed = False  # Flag for execution engine to detect changes
        self._clamp_value()

    def _clamp_value(self):
        # Step rounding and clamping
        if self.step > 0:
            rel = self.value - self.min
            steps = round(rel / self.step)
            self.value = self.min + steps * self.step
        self.value = max(self.min, min(self.max, int(self.value)))

    def set_bounds(self, min_value: int, max_value: int):
        self.min = int(min_value)
        self.max = int(max_value)
        self._clamp_value()

    def set_step(self, step: int):
        self.step = int(step) if step else 1
        self._clamp_value()

    def set_value(self, value: int):
        old_value = self.value
        self.value = int(value)
        self._clamp_value()
        if self.value != old_value:
            self.value_changed = True  # Signal change to execution engine

    def compute(self):
        # Read min/max/step from input sockets if connected, otherwise use internal values
        min_input = self._get_input_value(0)
        if min_input and not min_input.is_error():
            self.min = int(min_input.value)
        
        max_input = self._get_input_value(1)
        if max_input and not max_input.is_error():
            self.max = int(max_input.value)
        
        step_input = self._get_input_value(2)
        if step_input and not step_input.is_error():
            self.step = int(step_input.value) if step_input.value else 1
        
        # Clamp value to current bounds
        self._clamp_value()
        self.values["out"] = TypedValue(int(self.value), IntType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        out_var = f"node_{self.id}_out"
        variable_map[id(self)] = out_var
        return f"{indent}{out_var} = {int(self.value)}\n"

    def _ensure_slider(self):
        """Create slider UI element if not present."""
        if not hasattr(self, '_slider'):
            from ui.node_ui_elements import NodeSlider
            slider_x = self.rect.x + 8
            slider_y = self.rect.y + 30
            slider_width = self.rect.width - 16
            self._slider = NodeSlider(
                slider_x, slider_y, slider_width,
                min_value=self.min, max_value=self.max, value=self.value,
                step=self.step, label="Value",
                on_change=self.set_value,
                enabled=True
            )
        else:
            # Update slider bounds and position if they changed
            self._slider.set_bounds(self.min, self.max)
            self._slider.set_step(self.step)
            self._slider.set_position(self.rect.x + 8, self.rect.y + 30)

    def draw(self, surface, font):
        super().draw(surface, font)
        self._ensure_slider()
        self._slider.draw(surface)

    def handle_event(self, event, global_state, connections):
        self._ensure_slider()
        # If slider is hit and event is mouse-related, let slider handle it exclusively
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            if self._slider.hit_test(event.pos):
                self._slider.handle_event(event)
                return True  # Consume event, prevent node dragging
        return super().handle_event(event, global_state, connections)


class SliderFloatNode(Node):
    """Float input node intended to be controlled by a UI slider.

    This node mirrors `FloatNode` semantics but exposes `set_value()` and
    min/max/step bounds commonly used by a slider control. Tests can set the
    value programmatically without needing Pygame events.
    """

    def __init__(self, x, y, min_value=0.0, max_value=1.0, value=0.0, step=0.01):
        super().__init__(x, y, 140, 60, title="Slider Float")
        self.add_input("min", [FloatType(), IntType()])
        self.add_input("max", [FloatType(), IntType()])
        self.add_input("step", [FloatType(), IntType()])
        self.add_output("out", [FloatType()])
        self._update_socket_positions()

        self.min = float(min_value)
        self.max = float(max_value)
        self.step = float(step) if step else 0.01
        self.value = float(value)
        self.value_changed = False  # Flag for execution engine to detect changes
        self._clamp_value()

    def _clamp_value(self):
        # Step rounding and clamping
        if self.step > 0:
            rel = self.value - self.min
            steps = round(rel / self.step)
            self.value = self.min + steps * self.step
        self.value = max(self.min, min(self.max, float(self.value)))

    def set_bounds(self, min_value: float, max_value: float):
        self.min = float(min_value)
        self.max = float(max_value)
        self._clamp_value()

    def set_step(self, step: float):
        self.step = float(step) if step else 0.01
        self._clamp_value()

    def set_value(self, value: float):
        old_value = self.value
        self.value = float(value)
        self._clamp_value()
        if self.value != old_value:
            self.value_changed = True  # Signal change to execution engine

    def compute(self):
        # Read min/max/step from input sockets if connected, otherwise use internal values
        min_input = self._get_input_value(0)
        if min_input and not min_input.is_error():
            self.min = float(min_input.value)
        
        max_input = self._get_input_value(1)
        if max_input and not max_input.is_error():
            self.max = float(max_input.value)
        
        step_input = self._get_input_value(2)
        if step_input and not step_input.is_error():
            self.step = float(step_input.value) if step_input.value else 0.01
        
        # Clamp value to current bounds
        self._clamp_value()
        self.values["out"] = TypedValue(float(self.value), FloatType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        out_var = f"node_{self.id}_out"
        variable_map[id(self)] = out_var
        return f"{indent}{out_var} = {float(self.value)}\n"

    def _ensure_slider(self):
        """Create slider UI element if not present."""
        if not hasattr(self, '_slider'):
            from ui.node_ui_elements import NodeSlider
            slider_x = self.rect.x + 8
            slider_y = self.rect.y + 30
            slider_width = self.rect.width - 16
            self._slider = NodeSlider(
                slider_x, slider_y, slider_width,
                min_value=self.min, max_value=self.max, value=self.value,
                step=self.step, label="Value",
                on_change=self.set_value,
                enabled=True
            )
        else:
            # Update slider bounds and position if they changed
            self._slider.set_bounds(self.min, self.max)
            self._slider.set_step(self.step)
            self._slider.set_position(self.rect.x + 8, self.rect.y + 30)

    def draw(self, surface, font):
        super().draw(surface, font)
        self._ensure_slider()
        self._slider.draw(surface)

    def handle_event(self, event, global_state, connections):
        self._ensure_slider()
        # If slider is hit and event is mouse-related, let slider handle it exclusively
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            if self._slider.hit_test(event.pos):
                self._slider.handle_event(event)
                return True  # Consume event, prevent node dragging
        return super().handle_event(event, global_state, connections)


class DictNode(Node):
    """Node for dictionary (JSON) input values"""

    def __init__(self, x, y, value="{}"):
        super().__init__(x, y, 140, 80, title="Dict")
        self.value = str(value)
        self.add_output("out", [DictType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, "{}")
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        parsed = {}
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
            elif isinstance(self.value, dict):
                parsed = self.value
        except Exception:
            parsed = {}
        self.values["out"] = TypedValue(parsed, DictType())

    def get_code_variable_name(self):
        return f"dict_{id(self)}"
    
    def get_code_comment(self):
        return "Dictionary literal"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = {...}"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # Parse the value if it's a string
        parsed = {}
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
            elif isinstance(self.value, dict):
                parsed = self.value
        except Exception:
            parsed = {}
        return f"{indent}# {comment}\n{indent}{output_var} = {parsed}"


class TupleNode(Node):
    """Node for tuple input values"""

    def __init__(self, x, y, value="[]"):
        super().__init__(x, y, 140, 80, title="Tuple")
        self.value = str(value)
        self.add_output("out", [TupleType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, "[]")
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        result = ()
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
                if isinstance(parsed, list):
                    result = tuple(parsed)
                else:
                    # attempt comma-separated
                    result = tuple(v.strip() for v in self.value.split(",") if v.strip() != "")
            elif isinstance(self.value, (list, tuple)):
                result = tuple(self.value)
        except Exception:
            try:
                result = tuple(v.strip() for v in self.value.split(",") if v.strip() != "")
            except Exception:
                result = ()
        self.values["out"] = TypedValue(result, TupleType())

    def get_code_variable_name(self):
        return f"tuple_{id(self)}"
    
    def get_code_comment(self):
        return "Tuple literal"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = (...)"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # Parse the value if it's a string
        result = ()
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
                if isinstance(parsed, list):
                    result = tuple(parsed)
            elif isinstance(self.value, (list, tuple)):
                result = tuple(self.value)
        except Exception:
            result = ()
        return f"{indent}# {comment}\n{indent}{output_var} = {result}"


class SetNode(Node):
    """Node for set input values"""

    def __init__(self, x, y, value="[]"):
        super().__init__(x, y, 140, 80, title="Set")
        self.value = str(value)
        self.add_output("out", [SetType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, "[]")
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        result = set()
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
                if isinstance(parsed, list):
                    result = set(parsed)
                else:
                    result = set(v.strip() for v in self.value.split(",") if v.strip() != "")
            elif isinstance(self.value, (list, set, tuple)):
                result = set(self.value)
        except Exception:
            try:
                result = set(v.strip() for v in self.value.split(",") if v.strip() != "")
            except Exception:
                result = set()
        self.values["out"] = TypedValue(result, SetType())

    def get_code_variable_name(self):
        return f"set_{id(self)}"
    
    def get_code_comment(self):
        return "Set literal"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = {...}"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # Parse the value if it's a string
        result = set()
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
                if isinstance(parsed, list):
                    result = set(parsed)
            elif isinstance(self.value, (list, set, tuple)):
                result = set(self.value)
        except Exception:
            result = set()
        return f"{indent}# {comment}\n{indent}{output_var} = {result}"


class MatrixNode(Node):
    """Node for matrix (2D list) input values"""

    def __init__(self, x, y, value="[]"):
        super().__init__(x, y, 160, 100, title="Matrix")
        self.value = str(value)
        self.add_output("out", [MatrixType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, "[]")
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        matrix = []
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
                if isinstance(parsed, list):
                    matrix = parsed
            elif isinstance(self.value, list):
                matrix = self.value
        except Exception:
            matrix = []
        self.values["out"] = TypedValue(matrix, MatrixType())

    def get_code_variable_name(self):
        return f"matrix_{id(self)}"
    
    def get_code_comment(self):
        return "Matrix (2D list) literal"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: var = [[...]]"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # Parse the value if it's a string
        matrix = []
        try:
            if isinstance(self.value, str):
                parsed = json.loads(self.value)
                if isinstance(parsed, list):
                    matrix = parsed
            elif isinstance(self.value, list):
                matrix = self.value
        except Exception:
            matrix = []
        return f"{indent}# {comment}\n{indent}{output_var} = {matrix}"

class CommentNode(Node):
    """Node for comments. Like a string input, but no calculation."""
    
    def __init__(self, x, y, value=""):
        super().__init__(x, y, 100, 60, title="Comment")
        self.value = value
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, value)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(
            self, event, str, ""
        )
        if edit_result:
            return True

        if not self.editing:
            return super().handle_event(event, global_state, connections)
        return False

    def draw(self, surface, font):
        super().draw(surface, font)
        EditableNodeMixin.draw_editable(self, surface, font)


class FileInputNode(Node):
    """Node that opens a file dialog and outputs the selected file path"""
    
    def __init__(self, x, y, value=""):
        super().__init__(x, y, 200, 80, title="Filename Input")
        self.value = value  # Store the selected file path
        self.add_output("path", [StringType()])
        self._update_socket_positions()
        
        # Button area for opening file dialog - initialize with default rect
        button_width = 80
        button_height = 25
        button_x = self.rect.x + (self.rect.width - button_width) // 2
        button_y = self.rect.y + 35
        self.button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        self.button_hovered = False

    def handle_event(self, event, global_state, connections):
        # Check if clicking the "Browse" button
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.button_rect and self.button_rect.collidepoint(event.pos):
                self._open_file_dialog()
                return True
        
        elif event.type == pygame.MOUSEMOTION:
            # Track button hover state
            if self.button_rect:
                self.button_hovered = self.button_rect.collidepoint(event.pos)
        
        return super().handle_event(event, global_state, connections)
    
    def _open_file_dialog(self):
        """Open a file dialog and store the selected path"""
        # Hide the tkinter root window
        root = Tk()
        root.withdraw()
        root.wm_attributes('-topmost', 1)
        
        # Open file dialog
        file_path = filedialog.askopenfilename(
            title="Select a file",
            filetypes=[
                ("All files", "*.*"),
                ("Text files", "*.txt"),
                ("Python files", "*.py"),
                ("JSON files", "*.json"),
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
            ]
        )
        
        root.destroy()
        
        # Update value if a file was selected
        if file_path:
            self.value = file_path
            self.value_changed = True

    def compute(self):
        """Output the selected file path as a string"""
        self.values["path"] = TypedValue(self.value, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name."""
        return f"file_path_{id(self)}"
    
    def get_code_comment(self):
        """Generate comment describing this file input."""
        if self.value:
            return f"File path: {self.value}"
        return "File path (not selected)"

    def generate_code(self, indent_level, variable_map):
        """Generate code: var = '<file_path>'"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        # Escape backslashes for Windows paths
        escaped_path = self.value.replace("\\", "\\\\")
        code = f"{indent}# {comment}\n{indent}{output_var} = r\"{self.value}\""
        
        return code

    def draw(self, surface, font):
        """Draw the node with a browse button and selected file path"""
        super().draw(surface, font)
        
        # Draw "Browse" button
        button_width = 80
        button_height = 25
        button_x = self.rect.x + (self.rect.width - button_width) // 2
        button_y = self.rect.y + 35
        
        self.button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        # Button color changes on hover
        button_color = (70, 130, 180) if self.button_hovered else (50, 100, 150)
        pygame.draw.rect(surface, button_color, self.button_rect)
        pygame.draw.rect(surface, WHITE, self.button_rect, 2)
        
        # Draw button text
        button_text = font.render("Browse...", True, WHITE)
        text_rect = button_text.get_rect(center=self.button_rect.center)
        surface.blit(button_text, text_rect)
        
        # Draw selected file path (if any) below the button
        if self.value:
            padding = 10
            max_width = self.rect.width - padding * 2
            
            # Wrap the file path text
            lines = wrap_text(self.value, font, max_width)
            
            line_height = font.get_height() + 2
            y_offset = button_y + button_height + 5
            
            for line in lines[:2]:  # Show max 2 lines
                if y_offset + line_height > self.rect.bottom - 5:
                    break
                text_surf = font.render(line, True, (200, 200, 200))
                surface.blit(text_surf, (self.rect.x + padding, y_offset))
                y_offset += line_height
