import pygame
from constants import (
    NODE_BODY_COLOR, NODE_BORDER_COLOR, SOCKET_COLOR, WHITE
)
from constants import SELECTED_NODE_BORDER_COLOR
from type_system import (
    ValueType, AnyType, TypedValue, ErrorType, infer_type
)


class Node:
    """Base class for all nodes in the visual programming environment"""
    
    def __init__(self, x, y, width, height, title="Node"):
        self.rect = pygame.Rect(x, y, len(title) * 10 + 10, height)
        self.min_width = 80
        self.min_height = 50
        self.auto_resize = True  # Enable auto-resizing based on content
        self.title = title
        self.is_dragging = False
        self.is_resizing = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        self.id = id(self)
        
        # Title editing state
        self.editing_title = False
        self.title_input_text = title
        self.last_title_click_time = 0
        
        # Performance: cache wrapped text results
        self._wrapped_text_cache = {}

        self.input_sockets = []
        self.output_sockets = []
        self.values = {}  # To store computed values for outputs

        # Handle for resizing
        self.resize_handle_rect = pygame.Rect(
            self.rect.right - 10, self.rect.bottom - 10, 10, 10
        )
        # Selection state (set by the application)
        self.selected = False

    def socket_type_coloring(self, value_type: ValueType):
        """Get color for a given value type"""
        from type_system.value_types import (
            IntType, FloatType, BoolType, StringType, BytesType,
            ArrayType, TupleType, MatrixType, ImageType
        )
        if isinstance(value_type, IntType):
            return (255, 50, 50)  # Red
        elif isinstance(value_type, FloatType):
            return (50, 200, 255)  # Blue
        elif isinstance(value_type, BoolType):
            return (0, 255, 0)  # Green
        elif isinstance(value_type, StringType):
            return (0, 191, 255)  # Deep Sky Blue
        elif isinstance(value_type, BytesType):
            return (255, 140, 0)  # Dark Orange
        elif isinstance(value_type, ArrayType):
            return (255, 255, 0)  # Yellow
        elif isinstance(value_type, TupleType):
            return (255, 20, 147)  # Deep Pink
        elif isinstance(value_type, MatrixType):
            return (138, 43, 226)  # Blue Violet
        elif isinstance(value_type, ImageType):
            return (220, 20, 60)  # Crimson (changed from Dark Orange)
        else:
            return (200, 200, 200)  # Grey for AnyType and others

    def handle_title_edit(self, event):
        """Handle keyboard input when editing title
        
        Args:
            event: Pygame event
            
        Returns:
            True if event was handled, False otherwise
        """
        if not self.editing_title:
            return False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Submit the title change
                self.title = self.title_input_text.strip()
                if not self.title:  # Don't allow empty titles
                    self.title = "Node"
                self.editing_title = False
                return True
            elif event.key == pygame.K_ESCAPE:
                # Cancel editing
                self.title_input_text = self.title
                self.editing_title = False
                return True
            elif event.key == pygame.K_BACKSPACE:
                self.title_input_text = self.title_input_text[:-1]
                return True
            else:
                # Add character to title (limit length to reasonable size)
                if len(self.title_input_text) < 50 and event.unicode.isprintable():
                    self.title_input_text += event.unicode
                return True
        
        return False
    
    def add_input(self, name, accepted_types=None):
        """Add an input socket with type information
        
        Args:
            name: Name of the input socket
            accepted_types: List of ValueType instances that this input accepts.
                          If None, defaults to [AnyType()]
        """
        if accepted_types is None:
            accepted_types = [AnyType()]
        
        self.input_sockets.append({
            'name': name,
            'accepted_types': accepted_types,
            'pos': (0, 0),
            'rect': None,
            'connection': None
        })

    def add_output(self, name, output_types=None):
        """Add an output socket with type information
        
        Args:
            name: Name of the output socket
            output_types: List of ValueType instances that this output can produce.
                         If None, defaults to [AnyType()]
        """
        if output_types is None:
            output_types = [AnyType()]
        
        self.output_sockets.append({
            'name': name,
            'output_types': output_types,
            'pos': (0, 0),
            'rect': None
        })
        # Initialize with a typed value
        self.values[name] = TypedValue(None, AnyType())

    def _get_input_value(self, input_index, default=None):
        """Get the value from an input socket with type checking
        
        Args:
            input_index: Index of the input socket
            default: Default value to return if no connection exists
            
        Returns:
            The value from the connected output socket, or default if not connected.
            Returns TypedValue instances when available, otherwise wraps raw values.
        """
        if input_index >= len(self.input_sockets):
            return default
        
        socket = self.input_sockets[input_index]
        connection = socket.get('connection')
        
        if connection is None:
            # No connection, return default
            if default is not None and not isinstance(default, TypedValue):
                # Wrap default in TypedValue
                return TypedValue(default, infer_type(default))
            return default
        
        # Get value from connected source node
        source_node = connection['source_node']
        source_socket = connection['source_socket']
        source_socket_name = source_socket['name']
        
        # Get the value from the source node
        value = source_node.values.get(source_socket_name)
        
        # If value is not a TypedValue, wrap it
        if value is not None and not isinstance(value, TypedValue):
            value = TypedValue(value, infer_type(value))
        
        # Type checking: verify the value type is compatible with accepted types
        if value is not None and isinstance(value, TypedValue):
            accepted_types = socket.get('accepted_types', [AnyType()])
            
            # Check if the value type is compatible with any accepted type
            is_compatible = any(
                value.type.is_compatible_with(accepted_type)
                for accepted_type in accepted_types
            )
            
            if not is_compatible and not isinstance(value.type, ErrorType):
                # Type mismatch - create an error value
                error_msg = (
                    f"Type mismatch: expected one of "
                    f"{[t.name for t in accepted_types]}, "
                    f"got {value.type.name}"
                )
                from type_system.value_types import create_error_value
                return create_error_value(error_msg, self)
        
        return value

    def _propagate_errors(self, *typed_values):
        """Check multiple inputs for errors, return first error found or None
        
        Args:
            *typed_values: Variable number of TypedValue instances to check
            
        Returns:
            First error TypedValue found, or None if no errors
        """
        for value in typed_values:
            if isinstance(value, TypedValue) and value.is_error():
                return value
        return None

    def _unwrap_value(self, typed_value, default=None):
        """Universal helper to unwrap TypedValue with error handling
        
        Args:
            typed_value: TypedValue instance or raw value
            default: Default value if typed_value is None or has no value
            
        Returns:
            Unwrapped value, or None if error detected, or default if no value
        """
        if typed_value is None:
            return default
        if isinstance(typed_value, TypedValue):
            if typed_value.is_error():
                return None  # Signal error
            return typed_value.value
        return typed_value

    def _unwrap_inputs(self, *input_indices, defaults=None):
        """Unwrap multiple inputs at once
        
        Args:
            *input_indices: Indices of input sockets to unwrap
            defaults: List of default values (optional)
            
        Returns:
            Tuple of unwrapped values, or None if any errors detected
        """
        if defaults is None:
            defaults = [None] * len(input_indices)
        
        values = []
        for i, idx in enumerate(input_indices):
            default = defaults[i] if i < len(defaults) else None
            typed_val = self._get_input_value(idx, default)
            
            # Check for error
            if isinstance(typed_val, TypedValue) and typed_val.is_error():
                return None  # Signal error condition
            
            unwrapped = self._unwrap_value(typed_val, default)
            values.append(unwrapped)
        
        return tuple(values)

    def _safe_compute(self, output_socket_name, compute_func, *input_indices, defaults=None):
        """Wrapper that handles error propagation and exception catching
        
        Args:
            output_socket_name: Name of the output socket to set
            compute_func: Function that takes unwrapped inputs and returns result
            *input_indices: Indices of input sockets to process
            defaults: List of default values for inputs
            
        Returns:
            True if computation succeeded, False if error occurred
        """
        # Get all inputs
        typed_inputs = []
        if defaults is None:
            defaults = [None] * len(input_indices)
            
        for i, idx in enumerate(input_indices):
            default = defaults[i] if i < len(defaults) else None
            typed_val = self._get_input_value(idx, default)
            typed_inputs.append(typed_val)
        
        # Check for errors in inputs
        error = self._propagate_errors(*typed_inputs)
        if error:
            self.values[output_socket_name] = error
            return False
        
        # Unwrap values
        unwrapped = [self._unwrap_value(tv, defaults[i] if i < len(defaults) else None) 
                     for i, tv in enumerate(typed_inputs)]
        
        # Execute computation with error handling
        try:
            result = compute_func(*unwrapped)
            # Result should already be a TypedValue
            if not isinstance(result, TypedValue):
                result = TypedValue(result, infer_type(result))
            self.values[output_socket_name] = result
            return True
        except Exception as e:
            from type_system.value_types import create_error_value
            self.values[output_socket_name] = create_error_value(str(e), self)
            return False

    def _update_socket_positions(self):
        # Input sockets on the left
        input_spacing = self.rect.height / (len(self.input_sockets) + 1)
        for i, sock in enumerate(self.input_sockets):
            sock['pos'] = (
                self.rect.left,
                self.rect.top + int(input_spacing * (i + 1))
            )
            sock['rect'] = pygame.Rect(
                sock['pos'][0] - 5, sock['pos'][1] - 5, 10, 10
            )

        # Output sockets on the right
        output_spacing = self.rect.height / (len(self.output_sockets) + 1)
        for i, sock in enumerate(self.output_sockets):
            sock['pos'] = (
                self.rect.right,
                self.rect.top + int(output_spacing * (i + 1))
            )
            sock['rect'] = pygame.Rect(
                sock['pos'][0] - 5, sock['pos'][1] - 5, 10, 10
            )

        # Update resize handle position
        self.resize_handle_rect.topleft = (
            self.rect.right - 10, self.rect.bottom - 10
        )

    def handle_event(self, event, global_state, connections, app):
        # Handle title editing events first
        if self.handle_title_edit(event):
            return True
        
        # Click outside while editing title - exit edit mode
        if self.editing_title and event.type == pygame.MOUSEBUTTONDOWN:
            if not self.rect.collidepoint(event.pos):
                self.title = self.title_input_text.strip()
                if not self.title:
                    self.title = "Node"
                self.editing_title = False
                return True
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left-click
                # Check for double-click on title area to edit
                title_rect = pygame.Rect(
                    self.rect.left,
                    self.rect.top,
                    self.rect.width,
                    30  # Title area height
                )
                if title_rect.collidepoint(event.pos) and not self.resize_handle_rect.collidepoint(event.pos):
                    current_time = pygame.time.get_ticks()
                    if current_time - self.last_title_click_time < 500:
                        # Double-click detected - enter title edit mode
                        self.editing_title = True
                        self.title_input_text = self.title
                        self.is_dragging = False
                        return True
                    self.last_title_click_time = current_time
                
                # Start resizing
                if self.resize_handle_rect.collidepoint(event.pos):
                    self.is_resizing = True
                    return True

                # Start a connection from an output socket
                for sock in self.output_sockets:
                    if sock['rect'].collidepoint(event.pos):
                        global_state['is_drawing_connection'] = True
                        global_state['connection_start_node'] = self
                        global_state['connection_start_socket'] = sock
                        global_state['connection_is_reverse'] = False
                        return True

                # Start a connection from an input socket (reverse direction)
                for sock in self.input_sockets:
                    if sock['rect'].collidepoint(event.pos):
                        global_state['is_drawing_connection'] = True
                        global_state['connection_start_node'] = self
                        global_state['connection_start_socket'] = sock
                        global_state['connection_is_reverse'] = True
                        return True

                # Start dragging the node
                if self.rect.collidepoint(event.pos):
                    # Check if this node is selected and there are multiple selected nodes
                    selected_nodes = [n for n in app.nodes if getattr(n, 'selected', False)]
                    if self.selected and len(selected_nodes) > 1:
                        # Start group dragging
                        app.group_dragging = True
                        app.group_drag_nodes = selected_nodes
                        app.group_drag_offsets = []
                        for node in selected_nodes:
                            offset_x = node.rect.x - event.pos[0]
                            offset_y = node.rect.y - event.pos[1]
                            app.group_drag_offsets.append((offset_x, offset_y))
                    else:
                        # Individual dragging
                        self.is_dragging = True
                        self.drag_offset_x = self.rect.x - event.pos[0]
                        self.drag_offset_y = self.rect.y - event.pos[1]
                    return True

            elif event.button == 3:  # Right-click
                # Disconnect an input socket
                for sock in self.input_sockets:
                    if sock['rect'].collidepoint(event.pos) and sock['connection'] is not None:
                        # Find and remove the connection from the global list
                        for conn in connections[:]:
                            if conn['target_node'] == self and conn['target_socket'] == sock:
                                connections.remove(conn)
                                break
                        sock['connection'] = None  # Clear local link
                        return True

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                if self.is_dragging:
                    self.is_dragging = False
                    return True
                if self.is_resizing:
                    self.is_resizing = False
                    return True

        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging:
                self.rect.x = event.pos[0] + self.drag_offset_x
                self.rect.y = event.pos[1] + self.drag_offset_y
                self._update_socket_positions()
                return True
            if self.is_resizing:
                new_width = event.pos[0] - self.rect.left
                new_height = event.pos[1] - self.rect.top
                self.rect.width = max(self.min_width, new_width)
                self.rect.height = max(self.min_height, new_height)
                self._update_socket_positions()
                return True
        return False

    def draw(self, surface, font):
        # Draw body
        pygame.draw.rect(surface, NODE_BODY_COLOR, self.rect, border_radius=5)
        border_color = SELECTED_NODE_BORDER_COLOR if getattr(self, 'selected', False) else NODE_BORDER_COLOR
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=5)
    
        # Draw title (with editing state)
        if self.editing_title:
            # Show title being edited with cursor
            title_text = self.title_input_text + "|"  # Add cursor
            title_surf = font.render(title_text, True, (255, 255, 100))  # Yellow when editing
        else:
            title_surf = font.render(self.title, True, WHITE)
        title_rect = title_surf.get_rect(center=(self.rect.centerx, self.rect.top + 12))
        surface.blit(title_surf, title_rect)
    
        # Draw sockets with type-based coloring
        for sock in self.input_sockets:
            # Use the first accepted type for coloring (fallback to AnyType)
            sock_type = sock.get('accepted_types', [AnyType()])[0]
            type_color = self.socket_type_coloring(sock_type)
            pygame.draw.rect(surface, type_color, sock['rect'], border_radius=2)
            pygame.draw.rect(surface, WHITE, sock['rect'], 1, border_radius=2)
    
        for sock in self.output_sockets:
            # Use the first output type for coloring (fallback to AnyType)
            sock_type = sock.get('output_types', [AnyType()])[0]
            type_color = self.socket_type_coloring(sock_type)
            pygame.draw.rect(surface, type_color, sock['rect'], border_radius=2)
            pygame.draw.rect(surface, WHITE, sock['rect'], 1, border_radius=2)
    
        # Draw resize handle
        pygame.draw.rect(surface, border_color, self.resize_handle_rect)

    def compute(self):
        """Override in subclasses to perform node-specific computation"""
        pass

    def calculate_content_height(self, text, font, max_width):
        """Calculate required height to display text with wrapping"""
        from nodes.input_nodes import wrap_text
        padding = 10
        # Performance: use cached wrapped text
        lines = wrap_text(str(text), font, max_width - padding * 2, cache=self._wrapped_text_cache)
        line_height = font.get_height() + 2
        # Title height (30) + text content + padding
        return 30 + len(lines) * line_height + 15

    def auto_resize_for_text(self, text, font):
        """Auto-resize node to fit text content if auto_resize is enabled"""
        if self.auto_resize:
            required_height = self.calculate_content_height(text, font, self.rect.width)
            if required_height > self.rect.height:
                self.rect.height = max(required_height, self.min_height)
                self._update_socket_positions()
                # Update resize handle position
                self.resize_handle_rect.topleft = (
                    self.rect.right - 10, self.rect.bottom - 10
                )

    def add_inputs(self, *socket_specs):
        """Add multiple input sockets in one call
        
        Args:
            *socket_specs: Tuples of (name, accepted_types) for each input
            
        Example:
            node.add_inputs(
                ('A', [IntType(), FloatType()]),
                ('B', [IntType(), FloatType()])
            )
        """
        for name, accepted_types in socket_specs:
            self.add_input(name, accepted_types)

    def get_inputs_safely(self, *indices, defaults=None):
        """Get multiple inputs with automatic error checking
        
        Args:
            *indices: Indices of input sockets
            defaults: List of default values
            
        Returns:
            Tuple of (error_value, *unwrapped_values)
            If error_value is not None, computation should stop
        """
        if defaults is None:
            defaults = [None] * len(indices)
        
        typed_inputs = []
        for i, idx in enumerate(indices):
            default = defaults[i] if i < len(defaults) else None
            typed_val = self._get_input_value(idx, default)
            typed_inputs.append(typed_val)
        
        # Check for errors
        error = self._propagate_errors(*typed_inputs)
        if error:
            return (error,) + (None,) * len(indices)
        
        # Unwrap all values
        unwrapped = tuple(self._unwrap_value(tv, defaults[i] if i < len(defaults) else None)
                         for i, tv in enumerate(typed_inputs))
        
        return (None,) + unwrapped

    def set_output_safely(self, socket_name, value, value_type=None):
        """Set output with automatic TypedValue wrapping
        
        Args:
            socket_name: Name of the output socket
            value: Value to set (can be raw value or TypedValue)
            value_type: Optional ValueType to use for wrapping
        """
        if isinstance(value, TypedValue):
            self.values[socket_name] = value
        else:
            if value_type is None:
                value_type = infer_type(value)
            self.values[socket_name] = TypedValue(value, value_type)

    def format_display_value(self, value):
        """Standard value formatting for display
        
        Args:
            value: Value to format (can be TypedValue or raw value)
            
        Returns:
            String representation suitable for display
        """
        if isinstance(value, TypedValue):
            if value.is_error():
                error_data = value.value
                if isinstance(error_data, dict):
                    return f"Error: {error_data.get('message', 'Unknown error')}"
                return "Error"
            value = value.value
        
        if value is None:
            return "None"
        if isinstance(value, float):
            return f"{value:.6g}"  # Smart float formatting
        return str(value)

    def draw_content_area(self, surface, font, text, y_offset=30, padding=10):
        """Standard content area rendering with text wrapping
        
        Args:
            surface: Pygame surface to draw on
            font: Font to use for rendering
            text: Text content to display
            y_offset: Y offset from top of node (default 30 for below title)
            padding: Horizontal padding
            
        Returns:
            Final y_offset after drawing (useful for multi-section drawing)
        """
        from nodes.input_nodes import wrap_text
        from constants import WHITE
        
        max_width = self.rect.width - padding * 2
        # Performance: use cached wrapped text
        lines = wrap_text(str(text), font, max_width, cache=self._wrapped_text_cache)
        
        line_height = font.get_height() + 2
        current_y = self.rect.y + y_offset
        
        for line in lines:
            if current_y + line_height > self.rect.bottom - 5:
                break  # Don't draw beyond node
            text_surf = font.render(line, True, WHITE)
            surface.blit(text_surf, (self.rect.x + padding, current_y))
            current_y += line_height
        
        return current_y - self.rect.y  # Return relative offset

    @property
    def has_errors(self):
        """Check if any output sockets contain errors
        
        Returns:
            True if any output contains an error TypedValue
        """
        for value in self.values.values():
            if isinstance(value, TypedValue) and value.is_error():
                return True
        return False

    @property
    def code_generation_supported(self):
        """Whether this node implements code generation
        
        Returns:
            True if generate_code is overridden from base implementation
        """
        return type(self).generate_code is not Node.generate_code

    def validate_connections(self):
        """Runtime validation of socket connections
        
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        # Check input connections
        for i, socket in enumerate(self.input_sockets):
            conn = socket.get('connection')
            if conn:
                source_node = conn.get('source_node')
                source_socket = conn.get('source_socket')
                if source_node is None or source_socket is None:
                    errors.append(f"Input socket {i} ({socket['name']}) has invalid connection")
        
        return errors

    def get_code_variable_name(self):
        """Get a semantic variable name for code generation.
        
        Returns a meaningful variable name based on node type and content.
        Override this in subclasses for better names.
        
        Returns:
            String containing a semantic variable name
        """
        # Default: use class name in snake_case
        class_name = self.__class__.__name__
        # Remove 'Node' suffix if present
        if class_name.endswith('Node'):
            class_name = class_name[:-4]
        # Convert CamelCase to snake_case
        import re
        name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', class_name)
        name = re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()
        return f"{name}_result"
    
    def get_code_comment(self):
        """Get a comment describing this node's operation.
        
        Returns:
            String containing a descriptive comment (without # prefix)
        """
        return f"{self.title} operation"

    def generate_code(self, indent_level, variable_map):
        """Generate Python code for this node.
        
        Args:
            indent_level: Current indentation depth (for nested scopes)
            variable_map: Dict mapping node IDs to their output variable names
            
        Returns:
            String containing the generated Python code for this node
        """
        raise NotImplementedError(f"Code generation not implemented for {self.__class__.__name__}")

    def _generate_binary_op(self, operator, indent_level, variable_map, input_a_idx=0, input_b_idx=1, output_name=None):
        """Template for binary operations (a + b, a - b, etc.)
        
        Args:
            operator: Python operator string ('+', '-', '*', '/', etc.)
            indent_level: Indentation level
            variable_map: Variable mapping dict
            input_a_idx: Index of first input socket (default 0)
            input_b_idx: Index of second input socket (default 1)
            output_name: Optional output variable name (default: semantic name)
            
        Returns:
            Generated code string
        """
        input_a_var = variable_map.get(self.input_sockets[input_a_idx].get('connected_to'), "0")
        input_b_var = variable_map.get(self.input_sockets[input_b_idx].get('connected_to'), "0")
        
        if output_name is None:
            output_var = self.get_code_variable_name()
        else:
            output_var = output_name
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {input_a_var} {operator} {input_b_var}"

    def _generate_unary_op(self, operator, indent_level, variable_map, input_idx=0, output_name=None, prefix=True):
        """Template for unary operations (abs(x), -x, not x, etc.)
        
        Args:
            operator: Python operator or function name
            indent_level: Indentation level
            variable_map: Variable mapping dict
            input_idx: Index of input socket (default 0)
            output_name: Optional output variable name
            prefix: If True, use prefix notation (abs(x)), else postfix
            
        Returns:
            Generated code string
        """
        input_var = variable_map.get(self.input_sockets[input_idx].get('connected_to'), "0")
        
        if output_name is None:
            output_var = self.get_code_variable_name()
        else:
            output_var = output_name
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        if prefix:
            if '(' in operator:  # Function call like abs(x)
                return f"{indent}# {comment}\n{indent}{output_var} = {operator.replace('(', f'({input_var}')}"
            else:  # Operator like -x
                return f"{indent}# {comment}\n{indent}{output_var} = {operator}{input_var}"
        else:
            return f"{indent}# {comment}\n{indent}{output_var} = {input_var}{operator}"

    def _generate_function_call(self, func_name, indent_level, variable_map, *input_indices, output_name=None):
        """Template for function calls (len(x), str(x), min(a, b), etc.)
        
        Args:
            func_name: Name of the Python function
            indent_level: Indentation level
            variable_map: Variable mapping dict
            *input_indices: Indices of input sockets (in order)
            output_name: Optional output variable name
            
        Returns:
            Generated code string
        """
        input_vars = []
        for idx in input_indices:
            var = variable_map.get(self.input_sockets[idx].get('connected_to'), "None")
            input_vars.append(var)
        
        if output_name is None:
            output_var = self.get_code_variable_name()
        else:
            output_var = output_name
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        args_str = ", ".join(input_vars)
        return f"{indent}# {comment}\n{indent}{output_var} = {func_name}({args_str})"




