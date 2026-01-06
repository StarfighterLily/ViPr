"""
Keyboard and Mouse Input Nodes for ViPr

These nodes capture real-time input from the user's keyboard and mouse,
allowing interactive programs to respond to user actions.

Implementation Notes:
- Nodes rely on the ViPrApplication event loop to receive Pygame events
- Each node maintains state (keys pressed, mouse position, etc.)
- Input events are dispatched through the node's handle_event() method
- Multiple input nodes can coexist in the same graph, receiving events simultaneously
- State is persistent across frames for stateful nodes
"""

import pygame
from nodes.base import Node
from type_system import (
    StringType,
    BoolType,
    IntType,
    ArrayType,
    DictType,
    TypedValue,
)


class KeyboardListenerNode(Node):
    """Captures keyboard events and emits key names when pressed or released.
    
    Outputs:
    - key_name: String name of the key pressed (e.g., "a", "space", "return")
    - key_code: Integer Pygame key code
    - pressed: Boolean indicating if key was pressed (True) or released (False)
    - is_pressed: Boolean, True if currently held down
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y):
        super().__init__(x, y, 160, 120, title="Keyboard Listener")
        self.add_output("key_name", [StringType()])
        self.add_output("key_code", [IntType()])
        self.add_output("pressed", [BoolType()])
        self.add_output("is_pressed", [BoolType()])
        self._update_socket_positions()
        
        # State tracking
        self.last_key_name = ""
        self.last_key_code = 0
        self.last_pressed = False
        self.keys_held = set()  # Set of currently held key codes
    
    def compute(self):
        """Update outputs with current keyboard state"""
        self.set_output_safely("key_name", self.last_key_name, StringType())
        self.set_output_safely("key_code", self.last_key_code, IntType())
        self.set_output_safely("pressed", self.last_pressed, BoolType())
        self.set_output_safely("is_pressed", self.last_key_code in self.keys_held, BoolType())
    
    def handle_event(self, event, global_state, connections):
        """Capture keyboard events"""
        if event.type == pygame.KEYDOWN:
            self.last_key_code = event.key
            self.last_key_name = pygame.key.name(event.key)
            self.last_pressed = True
            self.keys_held.add(event.key)
            return False  # Don't consume event; let other nodes handle it
        
        elif event.type == pygame.KEYUP:
            self.last_key_code = event.key
            self.last_key_name = pygame.key.name(event.key)
            self.last_pressed = False
            self.keys_held.discard(event.key)
            return False
        
        return super().handle_event(event, global_state, connections)
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for keyboard input simulation"""
        indent = "    " * indent_level
        code = []
        
        # In generated code, we can't capture real input, so document limitation
        code.append(f"{indent}# Note: Real keyboard input capture requires Pygame event loop")
        code.append(f"{indent}# This node cannot be simulated in standalone code generation")
        code.append(f"{indent}key_name = \"\"")
        code.append(f"{indent}key_code = 0")
        code.append(f"{indent}pressed = False")
        code.append(f"{indent}is_pressed = False")
        
        variable_map[id(self)] = "key_name"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        """Input nodes cannot be fully exported"""
        return False


class KeyPressNode(Node):
    """Detects if a specific key is currently pressed.
    
    Inputs:
    - key: String name of key to monitor (e.g., "a", "space", "return")
    
    Outputs:
    - pressed: Boolean True if key is currently held down
    - just_pressed: Boolean True if key just transitioned to pressed state
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y, key_name="space"):
        super().__init__(x, y, 140, 100, title="Key Press")
        self.add_input("key", [StringType()])
        self.add_output("pressed", [BoolType()])
        self.add_output("just_pressed", [BoolType()])
        self._update_socket_positions()
        
        self.monitored_key = key_name.lower()
        self.was_pressed_last_frame = False
        self.just_pressed_this_frame = False
    
    def compute(self):
        """Check if monitored key is pressed"""
        # Get key name from input if connected
        key_input = self._get_input_value(0)
        if key_input and not key_input.is_error():
            self.monitored_key = str(key_input.value).lower()
        
        # Get pygame key code for this key name
        try:
            key_code = pygame.key.key_code(self.monitored_key)
        except ValueError:
            # Unknown key name
            self.set_output_safely("pressed", False, BoolType())
            self.set_output_safely("just_pressed", False, BoolType())
            return
        
        # Get keyboard state
        keys = pygame.key.get_pressed()
        is_pressed = keys[key_code] if key_code < len(keys) else False
        
        # Detect transition
        self.just_pressed_this_frame = is_pressed and not self.was_pressed_last_frame
        self.was_pressed_last_frame = is_pressed
        
        self.set_output_safely("pressed", is_pressed, BoolType())
        self.set_output_safely("just_pressed", self.just_pressed_this_frame, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for key press detection"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Key press detection requires Pygame event loop")
        code.append(f"{indent}pressed = False")
        code.append(f"{indent}just_pressed = False")
        variable_map[id(self)] = "pressed"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class MousePositionNode(Node):
    """Outputs current mouse position in screen coordinates.
    
    Outputs:
    - x: Integer X coordinate (screen pixels)
    - y: Integer Y coordinate (screen pixels)
    - pos: Array [x, y] tuple
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Mouse Position")
        self.add_output("x", [IntType()])
        self.add_output("y", [IntType()])
        self.add_output("pos", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        """Update mouse position"""
        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.set_output_safely("x", mouse_x, IntType())
        self.set_output_safely("y", mouse_y, IntType())
        self.set_output_safely("pos", [mouse_x, mouse_y], ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for mouse position"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Note: Mouse position cannot be captured in generated code")
        code.append(f"{indent}x, y = 0, 0")
        code.append(f"{indent}pos = [x, y]")
        variable_map[id(self)] = "x"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class MouseClickNode(Node):
    """Detects mouse button clicks and releases.
    
    Inputs:
    - button: Integer button number (1=left, 2=middle, 3=right)
    
    Outputs:
    - clicked: Boolean True on button press
    - released: Boolean True on button release
    - is_pressed: Boolean True if button currently held
    - position: Array [x, y] position of click
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y, button=1):
        super().__init__(x, y, 140, 120, title="Mouse Click")
        self.add_input("button", [IntType()])
        self.add_output("clicked", [BoolType()])
        self.add_output("released", [BoolType()])
        self.add_output("is_pressed", [BoolType()])
        self.add_output("position", [ArrayType()])
        self._update_socket_positions()
        
        self.monitored_button = button
        self.last_clicked = False
        self.last_released = False
        self.last_click_pos = [0, 0]
        self.buttons_pressed = set()  # Track currently pressed buttons
    
    def compute(self):
        """Check mouse button state"""
        # Get button from input if connected
        button_input = self._get_input_value(0)
        if button_input and not button_input.is_error():
            self.monitored_button = int(button_input.value)
        
        mouse_buttons = pygame.mouse.get_pressed()
        is_pressed = self.monitored_button in self.buttons_pressed
        
        self.set_output_safely("clicked", self.last_clicked, BoolType())
        self.set_output_safely("released", self.last_released, BoolType())
        self.set_output_safely("is_pressed", is_pressed, BoolType())
        self.set_output_safely("position", self.last_click_pos, ArrayType())
        
        # Reset transient events
        self.last_clicked = False
        self.last_released = False
    
    def handle_event(self, event, global_state, connections):
        """Capture mouse button events"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == self.monitored_button:
                self.last_clicked = True
                self.last_click_pos = list(event.pos)
                self.buttons_pressed.add(event.button)
            return False
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == self.monitored_button:
                self.last_released = True
                self.last_click_pos = list(event.pos)
                self.buttons_pressed.discard(event.button)
            return False
        
        return super().handle_event(event, global_state, connections)
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for mouse click"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Mouse click detection requires Pygame event loop")
        code.append(f"{indent}clicked = False")
        code.append(f"{indent}released = False")
        code.append(f"{indent}is_pressed = False")
        code.append(f"{indent}position = [0, 0]")
        variable_map[id(self)] = "clicked"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class MouseMovementNode(Node):
    """Detects mouse movement and outputs delta (change) from last frame.
    
    Outputs:
    - delta_x: Integer change in X position
    - delta_y: Integer change in Y position
    - delta_magnitude: Float distance moved
    - position: Array [x, y] current position
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y):
        super().__init__(x, y, 160, 120, title="Mouse Movement")
        self.add_output("delta_x", [IntType()])
        self.add_output("delta_y", [IntType()])
        self.add_output("delta_magnitude", [IntType()])
        self.add_output("position", [ArrayType()])
        self._update_socket_positions()
        
        self.last_pos = [0, 0]
        self.last_delta_x = 0
        self.last_delta_y = 0
    
    def compute(self):
        """Update mouse movement"""
        current_pos = list(pygame.mouse.get_pos())
        delta_x = current_pos[0] - self.last_pos[0]
        delta_y = current_pos[1] - self.last_pos[1]
        magnitude = int((delta_x ** 2 + delta_y ** 2) ** 0.5)
        
        self.last_pos = current_pos
        self.last_delta_x = delta_x
        self.last_delta_y = delta_y
        
        self.set_output_safely("delta_x", delta_x, IntType())
        self.set_output_safely("delta_y", delta_y, IntType())
        self.set_output_safely("delta_magnitude", magnitude, IntType())
        self.set_output_safely("position", current_pos, ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for mouse movement"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Mouse movement detection requires Pygame event loop")
        code.append(f"{indent}delta_x = 0")
        code.append(f"{indent}delta_y = 0")
        code.append(f"{indent}delta_magnitude = 0")
        code.append(f"{indent}position = [0, 0]")
        variable_map[id(self)] = "delta_x"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class KeyboardStateNode(Node):
    """Returns a dictionary of all currently pressed keys.
    
    Outputs:
    - keys: Dictionary mapping key names to True (only includes pressed keys)
    - key_count: Integer count of pressed keys
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Keyboard State")
        self.add_output("keys", [DictType()])
        self.add_output("key_count", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        """Get current keyboard state"""
        keys = pygame.key.get_pressed()
        pressed_keys = {}
        
        # Map pressed key codes to key names
        for key_code in range(len(keys)):
            if keys[key_code]:
                try:
                    key_name = pygame.key.name(key_code)
                    pressed_keys[key_name] = True
                except (ValueError, IndexError):
                    pass
        
        self.set_output_safely("keys", pressed_keys, DictType())
        self.set_output_safely("key_count", len(pressed_keys), IntType())
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for keyboard state"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Keyboard state cannot be captured in generated code")
        code.append(f"{indent}keys = {{}}")
        code.append(f"{indent}key_count = 0")
        variable_map[id(self)] = "keys"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class MouseStateNode(Node):
    """Returns current mouse state including position and button states.
    
    Outputs:
    - position: Array [x, y] position
    - left_button: Boolean True if left button pressed
    - middle_button: Boolean True if middle button pressed
    - right_button: Boolean True if right button pressed
    - any_button: Boolean True if any button pressed
    - state_dict: Dictionary with all mouse state
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y):
        super().__init__(x, y, 140, 140, title="Mouse State")
        self.add_output("position", [ArrayType()])
        self.add_output("left_button", [BoolType()])
        self.add_output("middle_button", [BoolType()])
        self.add_output("right_button", [BoolType()])
        self.add_output("any_button", [BoolType()])
        self.add_output("state_dict", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        """Get current mouse state"""
        pos = list(pygame.mouse.get_pos())
        buttons = pygame.mouse.get_pressed()
        
        left = bool(buttons[0])
        middle = bool(buttons[1])
        right = bool(buttons[2])
        any_btn = left or middle or right
        
        state_dict = {
            "x": pos[0],
            "y": pos[1],
            "left": left,
            "middle": middle,
            "right": right,
        }
        
        self.set_output_safely("position", pos, ArrayType())
        self.set_output_safely("left_button", left, BoolType())
        self.set_output_safely("middle_button", middle, BoolType())
        self.set_output_safely("right_button", right, BoolType())
        self.set_output_safely("any_button", any_btn, BoolType())
        self.set_output_safely("state_dict", state_dict, DictType())
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for mouse state"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Mouse state cannot be captured in generated code")
        code.append(f"{indent}position = [0, 0]")
        code.append(f"{indent}left_button = False")
        code.append(f"{indent}middle_button = False")
        code.append(f"{indent}right_button = False")
        code.append(f"{indent}any_button = False")
        code.append(f"{indent}state_dict = {{}}")
        variable_map[id(self)] = "position"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class ScrollWheelNode(Node):
    """Detects mouse scroll wheel events.
    
    Outputs:
    - scrolled: Boolean True if wheel scrolled this frame
    - scroll_direction: Integer +1 (up), -1 (down), or 0 (no scroll)
    - scroll_amount: Integer accumulated scroll ticks
    - position: Array [x, y] position of scroll
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Scroll Wheel")
        self.add_output("scrolled", [BoolType()])
        self.add_output("scroll_direction", [IntType()])
        self.add_output("scroll_amount", [IntType()])
        self.add_output("position", [ArrayType()])
        self._update_socket_positions()
        
        self.last_scroll = 0
        self.last_scrolled = False
        self.scroll_pos = [0, 0]
    
    def compute(self):
        """Update scroll state"""
        self.set_output_safely("scrolled", self.last_scrolled, BoolType())
        self.set_output_safely("scroll_direction", 1 if self.last_scroll > 0 else (-1 if self.last_scroll < 0 else 0), IntType())
        self.set_output_safely("scroll_amount", self.last_scroll, IntType())
        self.set_output_safely("position", self.scroll_pos, ArrayType())
        
        # Reset transient state
        self.last_scroll = 0
        self.last_scrolled = False
    
    def handle_event(self, event, global_state, connections):
        """Capture scroll wheel events"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):
            # Button 4 = scroll up, Button 5 = scroll down
            self.last_scroll = 1 if event.button == 4 else -1
            self.last_scrolled = True
            self.scroll_pos = list(event.pos)
            return False
        
        return super().handle_event(event, global_state, connections)
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for scroll wheel"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Scroll wheel detection requires Pygame event loop")
        code.append(f"{indent}scrolled = False")
        code.append(f"{indent}scroll_direction = 0")
        code.append(f"{indent}scroll_amount = 0")
        code.append(f"{indent}position = [0, 0]")
        variable_map[id(self)] = "scrolled"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False


class GamepadInputNode(Node):
    """Detects gamepad/joystick input (if available).
    
    Inputs:
    - gamepad_id: Integer gamepad number to monitor (0, 1, 2, ...)
    
    Outputs:
    - connected: Boolean True if gamepad is connected
    - buttons: Dictionary mapping button names to pressed state
    - left_stick: Array [x, y] left analog stick position (-1.0 to 1.0)
    - right_stick: Array [x, y] right analog stick position
    - left_trigger: Float left trigger value (0.0 to 1.0)
    - right_trigger: Float right trigger value (0.0 to 1.0)
    
    Note: Requires pygame.joystick module and connected gamepad hardware
    """
    
    # Recompute every frame for real-time input
    always_recompute = True

    def __init__(self, x, y, gamepad_id=0):
        super().__init__(x, y, 160, 160, title="Gamepad Input")
        self.add_input("gamepad_id", [IntType()])
        self.add_output("connected", [BoolType()])
        self.add_output("buttons", [DictType()])
        self.add_output("left_stick", [ArrayType()])
        self.add_output("right_stick", [ArrayType()])
        self.add_output("left_trigger", [IntType()])
        self.add_output("right_trigger", [IntType()])
        self._update_socket_positions()
        
        self.gamepad_id = gamepad_id
        self.joystick = None
        self._initialize_joystick()
    
    def _initialize_joystick(self):
        """Initialize joystick if available"""
        pygame.joystick.init()
        joystick_count = pygame.joystick.get_count()
        if self.gamepad_id < joystick_count:
            self.joystick = pygame.joystick.Joystick(self.gamepad_id)
            self.joystick.init()
    
    def compute(self):
        """Update gamepad state"""
        # Get gamepad ID from input if connected
        gamepad_input = self._get_input_value(0)
        if gamepad_input and not gamepad_input.is_error():
            new_id = int(gamepad_input.value)
            if new_id != self.gamepad_id:
                self.gamepad_id = new_id
                self._initialize_joystick()
        
        if self.joystick is None or not self.joystick.get_init():
            self.set_output_safely("connected", False, BoolType())
            self.set_output_safely("buttons", {}, DictType())
            self.set_output_safely("left_stick", [0.0, 0.0], ArrayType())
            self.set_output_safely("right_stick", [0.0, 0.0], ArrayType())
            self.set_output_safely("left_trigger", 0, IntType())
            self.set_output_safely("right_trigger", 0, IntType())
            return
        
        # Get button states
        buttons = {}
        for i in range(self.joystick.get_numbuttons()):
            button_name = f"button_{i}"
            buttons[button_name] = self.joystick.get_button(i)
        
        # Get analog stick positions (first 2 axes = left stick, next 2 = right stick)
        left_stick = [0.0, 0.0]
        right_stick = [0.0, 0.0]
        if self.joystick.get_numaxes() >= 2:
            left_stick = [
                self.joystick.get_axis(0),
                self.joystick.get_axis(1)
            ]
        if self.joystick.get_numaxes() >= 4:
            right_stick = [
                self.joystick.get_axis(2),
                self.joystick.get_axis(3)
            ]
        
        # Get trigger values (axes 4 and 5, or buttons if not available)
        left_trigger = 0
        right_trigger = 0
        if self.joystick.get_numaxes() >= 6:
            left_trigger = int(self.joystick.get_axis(4) * 100)
            right_trigger = int(self.joystick.get_axis(5) * 100)
        
        self.set_output_safely("connected", True, BoolType())
        self.set_output_safely("buttons", buttons, DictType())
        self.set_output_safely("left_stick", left_stick, ArrayType())
        self.set_output_safely("right_stick", right_stick, ArrayType())
        self.set_output_safely("left_trigger", left_trigger, IntType())
        self.set_output_safely("right_trigger", right_trigger, IntType())
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for gamepad input"""
        indent = "    " * indent_level
        code = []
        code.append(f"{indent}# Gamepad input detection requires Pygame event loop and hardware")
        code.append(f"{indent}connected = False")
        code.append(f"{indent}buttons = {{}}")
        code.append(f"{indent}left_stick = [0.0, 0.0]")
        code.append(f"{indent}right_stick = [0.0, 0.0]")
        code.append(f"{indent}left_trigger = 0")
        code.append(f"{indent}right_trigger = 0")
        variable_map[id(self)] = "connected"
        return "\n".join(code) + "\n"
    
    def code_generation_supported(self):
        return False
