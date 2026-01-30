"""
Main application module for ViPr - Visual Programmer
Handles the main game loop, event processing, and rendering.
"""
import pygame
import sys
import os
from tkinter import Tk, filedialog
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FONT_SIZE, SMALL_FONT_SIZE,
    FPS, WINDOW_TITLE, GREY, CONNECTION_COLOR, WHITE, RED,
    PIN_PROXIMITY_THRESHOLD, PROXIMITY_VALID_COLOR, PROXIMITY_INVALID_COLOR,
    FONT_NAME
)
from ui.context_menu import ContextMenu
from ui.code_view_popup import CodeViewPopup
from ui.graph_view_popup import GraphViewPopup
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode
from nodes.output_nodes import DisplayNode
from nodes.registry import get_node_registry, get_categorized_menu
from execution.engine import ExecutionEngine
from execution.serialization import GraphSerializer


class ViPrApplication:
    """Main application class for ViPr"""
    
    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)
        self.small_font = pygame.font.SysFont(FONT_NAME, SMALL_FONT_SIZE)
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        
        # Initialize default nodes
        self.nodes = [
        ]
        self.connections = []
        
        self.global_connection_state = {
            'is_drawing_connection': False,
            'connection_start_node': None,
            'connection_start_socket': None,
        }
        
        # Initialize execution engine
        self.execution_engine = ExecutionEngine()
        self.execution_error = None
        self.error_node = None
        
        # Initialize graph serializer
        self.serializer = GraphSerializer()
        self.serializer.set_node_registry(get_node_registry())
        self.last_saved_filename = None
        self.save_status_message = None
        self.save_status_timer = 0
        
        # Type validation feedback
        self.type_error_message = None
        self.type_error_timer = 0
        
        self.context_menu = None
        self.code_view_popup = None
        self.graph_view_popup = None
        self.running = True
        self.clock = pygame.time.Clock()
        # FPS tracking
        self.frame_count = 0
        self.last_fps_update_time = pygame.time.get_ticks()
        self.current_fps = 0
        # Selection state for nodes
        self.selection_dragging = False
        self.selection_start_pos = None
        self.selection_rect = None
        
        # Group dragging state
        self.group_dragging = False
        self.group_drag_nodes = []
        self.group_drag_offsets = []
        
        # Canvas zoom and pan state
        self.zoom_level = 1.0
        self.pan_offset = [0, 0]  # [x_offset, y_offset]
        self.min_zoom = 0.2
        self.max_zoom = 3.0
        self.zoom_speed = 0.1
        self.panning = False
        self.pan_start_pos = None
        
        # Performance optimization: cache surfaces to avoid recreating every frame
        self._canvas_surface = None
        self._canvas_dimensions = None
        
        # Pending connection for auto-connecting newly created nodes
        self.pending_connection = None
    
    def get_editing_node(self):
        """Determine which node is currently being edited"""
        from nodes.input_nodes import (
            IntegerNode, FloatNode, StringNode, ArrayNode
        )
        for n in self.nodes:
            if isinstance(n, (IntegerNode, FloatNode, StringNode, ArrayNode)) and n.editing:
                return n
        return None

    
    def screen_to_world(self, screen_pos):
        """Convert screen coordinates to world coordinates based on zoom and pan"""
        x, y = screen_pos
        world_x = (x + self.pan_offset[0]) / self.zoom_level
        world_y = (y + self.pan_offset[1]) / self.zoom_level
        return (world_x, world_y)
    
    def world_to_screen(self, world_pos):
        """Convert world coordinates to screen coordinates based on zoom and pan"""
        x, y = world_pos
        screen_x = x * self.zoom_level - self.pan_offset[0]
        screen_y = y * self.zoom_level - self.pan_offset[1]
        return (screen_x, screen_y)
    
    
    def _convert_event_coords(self, event):
        """Create a modified event with world coordinates instead of screen coordinates"""
        # For MOUSEBUTTONDOWN, MOUSEBUTTONUP, MOUSEMOTION events, convert pos to world coords
        if hasattr(event, 'pos'):
            class ModifiedEvent:
                def __init__(self, original, new_pos):
                    for attr in ['type', 'button', 'key']:
                        if hasattr(original, attr):
                            setattr(self, attr, getattr(original, attr))
                    self.pos = new_pos
            return ModifiedEvent(event, self.screen_to_world(event.pos))
        return event
    
    
    def _convert_event_coords(self, event):
        """Create a modified event with world coordinates instead of screen coordinates"""
        # For MOUSEBUTTONDOWN, MOUSEBUTTONUP, MOUSEMOTION events, convert pos to world coords
        if hasattr(event, 'pos'):
            class ModifiedEvent:
                def __init__(self, original, new_pos):
                    for attr in ['type', 'button', 'key']:
                        if hasattr(original, attr):
                            setattr(self, attr, getattr(original, attr))
                    self.pos = new_pos
            return ModifiedEvent(event, self.screen_to_world(event.pos))
        return event
    
    def validate_connection_types(self, source_socket, target_socket):
        """Validate that source and target socket types are compatible
        
        Args:
            source_socket: The output socket being connected from
            target_socket: The input socket being connected to
            
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
        """
        from type_system import AnyType
        
        # Get the output types from the source socket
        source_types = source_socket.get('output_types', [AnyType()])
        
        # Get the accepted types from the target socket
        target_types = target_socket.get('accepted_types', [AnyType()])
        
        # Check if any source type is compatible with any target type
        for source_type in source_types:
            for target_type in target_types:
                if source_type.is_compatible_with(target_type):
                    return (True, None)
        
        # No compatible types found
        source_type_names = [t.name for t in source_types]
        target_type_names = [t.name for t in target_types]
        
        error_msg = (
            f"Type mismatch: Cannot connect {source_type_names} "
            f"to {target_type_names}"
        )
        
        return (False, error_msg)

    def get_compatible_nodes_for_output(self, source_socket):
        """Get a filtered node registry containing only nodes that can accept 
        connections from the given output socket.
        
        Args:
            source_socket: The output socket to find compatible nodes for
            
        Returns:
            dict: Filtered node registry with only compatible node types
        """
        from nodes.registry import get_node_registry
        from type_system import AnyType
        
        full_registry = get_node_registry()
        compatible_nodes = {}
        
        # Get the output types from the source socket
        source_types = source_socket.get('output_types', [AnyType()])
        
        # Test each node type in the registry
        for node_name, node_factory in full_registry.items():
            # Create a temporary node instance at origin to check its sockets
            try:
                temp_node = node_factory((0, 0))
                
                # Check if this node has any input socket compatible with source
                has_compatible_input = False
                for input_socket in temp_node.input_sockets:
                    target_types = input_socket.get('accepted_types', [AnyType()])
                    
                    # Check if any source type is compatible with any target type
                    for source_type in source_types:
                        for target_type in target_types:
                            if source_type.is_compatible_with(target_type):
                                has_compatible_input = True
                                break
                        if has_compatible_input:
                            break
                    if has_compatible_input:
                        break
                
                if has_compatible_input:
                    compatible_nodes[node_name] = node_factory
                    
            except Exception:
                # If node creation fails, skip it
                pass
        
        return compatible_nodes
    
    def get_compatible_nodes_for_input(self, target_socket):
        """Get a filtered node registry containing only nodes that can provide
        connections to the given input socket.
        
        Args:
            target_socket: The input socket to find compatible nodes for
            
        Returns:
            dict: Filtered node registry with only compatible node types
        """
        from nodes.registry import get_node_registry
        from type_system import AnyType
        
        full_registry = get_node_registry()
        compatible_nodes = {}
        
        # Get the accepted types from the target socket
        target_types = target_socket.get('accepted_types', [AnyType()])
        
        # Test each node type in the registry
        for node_name, node_factory in full_registry.items():
            # Create a temporary node instance at origin to check its sockets
            try:
                temp_node = node_factory((0, 0))
                
                # Check if this node has any output socket compatible with target
                has_compatible_output = False
                for output_socket in temp_node.output_sockets:
                    source_types = output_socket.get('output_types', [AnyType()])
                    
                    # Check if any source type is compatible with any target type
                    for source_type in source_types:
                        for target_type in target_types:
                            if source_type.is_compatible_with(target_type):
                                has_compatible_output = True
                                break
                        if has_compatible_output:
                            break
                    if has_compatible_output:
                        break
                
                if has_compatible_output:
                    compatible_nodes[node_name] = node_factory
                    
            except Exception:
                # If node creation fails, skip it
                pass
        
        return compatible_nodes
    
    def find_nearest_socket(self, mouse_pos, socket_list, max_distance=PIN_PROXIMITY_THRESHOLD):
        """Find the nearest socket to mouse position within max_distance
        
        Args:
            mouse_pos: (x, y) tuple of mouse position
            socket_list: List of sockets to search
            max_distance: Maximum distance in pixels to consider
            
        Returns:
            Tuple of (socket, node, distance) or (None, None, float('inf'))
        """
        nearest_socket = None
        nearest_node = None
        nearest_distance = float('inf')
        
        for node in self.nodes:
            for sock in socket_list(node):
                # Get center of socket rect
                sock_center_x = sock['rect'].centerx
                sock_center_y = sock['rect'].centery
                
                # Calculate distance
                dx = mouse_pos[0] - sock_center_x
                dy = mouse_pos[1] - sock_center_y
                distance = (dx * dx + dy * dy) ** 0.5
                
                if distance < nearest_distance and distance <= max_distance:
                    nearest_distance = distance
                    nearest_socket = sock
                    nearest_node = node
        
        return nearest_socket, nearest_node, nearest_distance

    def _get_hovered_socket_info(self):
        """Return socket info when the cursor is over a pin.

        Returns:
            Dict with node, socket, is_input keys or None if not hovering a pin.
        """
        mouse_pos = pygame.mouse.get_pos()
        world_mouse_pos = self.screen_to_world(mouse_pos)

        for node in reversed(self.nodes):
            for sock in node.input_sockets:
                rect = sock.get('rect')
                if rect and rect.collidepoint(world_mouse_pos):
                    return {'node': node, 'socket': sock, 'is_input': True}
            for sock in node.output_sockets:
                rect = sock.get('rect')
                if rect and rect.collidepoint(world_mouse_pos):
                    return {'node': node, 'socket': sock, 'is_input': False}
        return None

    def _format_socket_value_for_tooltip(self, node, socket, is_input):
        """Format the pin value for tooltip display without mutating state."""
        value = None
        try:
            if is_input:
                idx = node.input_sockets.index(socket)
                value = node._get_input_value(idx)
            else:
                value = node.values.get(socket['name'])

            text = node.format_display_value(value)
            if text is None:
                text = "None"
        except Exception:
            text = "Unavailable"

        max_len = 120
        if len(text) > max_len:
            text = text[: max_len - 3] + "..."
        return text

    def _render_socket_tooltip(self):
        """Draw tooltip near the cursor when hovering a pin."""
        info = self._get_hovered_socket_info()
        if not info:
            return

        node = info['node']
        socket = info['socket']
        is_input = info['is_input']

        value_text = self._format_socket_value_for_tooltip(node, socket, is_input)
        label = "Input" if is_input else "Output"
        tooltip_text = f"{label} {socket['name']}: {value_text}"

        text_surf = self.small_font.render(tooltip_text, True, WHITE)
        padding = 6
        bg_rect = text_surf.get_rect()
        bg_rect.inflate_ip(padding * 2, padding * 2)

        mouse_x, mouse_y = pygame.mouse.get_pos()
        bg_rect.topleft = (mouse_x + 12, mouse_y + 12)

        # Keep tooltip inside the window bounds
        if bg_rect.right > SCREEN_WIDTH - 5:
            bg_rect.right = SCREEN_WIDTH - 5
        if bg_rect.bottom > SCREEN_HEIGHT - 5:
            bg_rect.bottom = SCREEN_HEIGHT - 5

        text_rect = text_surf.get_rect()
        text_rect.topleft = (bg_rect.x + padding, bg_rect.y + padding)

        pygame.draw.rect(self.screen, (30, 30, 30), bg_rect, border_radius=4)
        pygame.draw.rect(self.screen, WHITE, bg_rect, 1, border_radius=4)
        self.screen.blit(text_surf, text_rect)
    
    def handle_delete_node(self, mouse_pos):
        """Handle node deletion with Delete key"""
        # If any nodes are selected, delete all selected nodes
        selected_nodes = [n for n in self.nodes if getattr(n, 'selected', False)]
        if selected_nodes:
            for node_to_delete in selected_nodes:
                # Remove connections associated with this node
                self.connections[:] = [
                    c for c in self.connections
                    if c['source_node'] != node_to_delete and c['target_node'] != node_to_delete
                ]

                # Unlink from any nodes that were targeting it
                for n in self.nodes:
                    if n == node_to_delete:
                        continue
                    for s in n.input_sockets:
                        if s['connection'] and s['connection']['source_node'] == node_to_delete:
                            s['connection'] = None

                if node_to_delete in self.nodes:
                    self.nodes.remove(node_to_delete)

            # Invalidate execution order since graph structure changed
            self.execution_engine.invalidate_execution_order()
            return True

        # Fallback: delete node under mouse position
        node_to_delete = None
        for node in self.nodes:
            if node.rect.collidepoint(mouse_pos):
                node_to_delete = node
                break

        if node_to_delete:
            # Remove connections associated with this node
            self.connections[:] = [
                c for c in self.connections
                if c['source_node'] != node_to_delete and c['target_node'] != node_to_delete
            ]

            # Unlink from any nodes that were targeting it
            for n in self.nodes:
                if n == node_to_delete:
                    continue
                for s in n.input_sockets:
                    if s['connection'] and s['connection']['source_node'] == node_to_delete:
                        s['connection'] = None

            self.nodes.remove(node_to_delete)

            # Invalidate execution order since graph structure changed
            self.execution_engine.invalidate_execution_order()

            return True
        return False
    
    def handle_connection_finalization(self, mouse_pos):
        """Handle finalizing a connection when mouse button is released"""
        if not self.global_connection_state['is_drawing_connection']:
            return False
        
        # Check if this is a reverse connection (from input to output)
        is_reverse = self.global_connection_state.get('connection_is_reverse', False)
        
        target_found = False
        target_socket = None
        target_node = None
        
        if is_reverse:
            # Reverse connection: from input socket to output socket
            # The start socket is an input, we're looking for an output to connect to
            start_socket = self.global_connection_state['connection_start_socket']
            start_node = self.global_connection_state['connection_start_node']
            
            # First check for exact collision
            for node in self.nodes:
                for sock in node.output_sockets:
                    if sock['rect'].collidepoint(mouse_pos):
                        target_socket = sock
                        target_node = node
                        break
                if target_socket:
                    break
            
            # If no exact match, try proximity-based connection
            if not target_socket:
                target_socket, target_node, _ = self.find_nearest_socket(
                    mouse_pos, 
                    lambda n: n.output_sockets
                )
            
            # If we found a target socket (exact or proximity)
            if target_socket:
                # Validate type compatibility (output to input)
                is_valid, error_msg = self.validate_connection_types(target_socket, start_socket)
                
                if not is_valid:
                    # Show type error message
                    self.type_error_message = error_msg
                    self.type_error_timer = 180  # Show for 3 seconds at 60 FPS
                    target_found = True
                else:
                    # Check if the input socket already has a connection
                    if start_socket['connection'] is not None:
                        # Disconnect the existing connection first
                        for conn in self.connections[:]:
                            if conn['target_socket'] == start_socket:
                                self.connections.remove(conn)
                                break
                    
                    # Create connection (output to input)
                    new_conn = {
                        'source_node': target_node,
                        'source_socket': target_socket,
                        'target_node': start_node,
                        'target_socket': start_socket
                    }
                    self.connections.append(new_conn)
                    start_socket['connection'] = new_conn  # Link locally
                    
                    # Mark target node as dirty since it has a new input
                    self.execution_engine.mark_dirty(start_node, self.nodes, self.connections)
                    
                    # Invalidate execution order since graph structure changed
                    self.execution_engine.invalidate_execution_order()
                    
                    target_found = True
            
            # If no target was found, open a filtered context menu with compatible nodes
            if not target_found:
                compatible_nodes = self.get_compatible_nodes_for_input(start_socket)
                
                if compatible_nodes:
                    # Convert mouse position to screen coordinates for the menu
                    screen_pos = self.world_to_screen(mouse_pos)
                    
                    # Store pending connection info for auto-connection after node creation
                    self.pending_connection = {
                        'target_node': start_node,
                        'target_socket': start_socket,
                        'is_reverse': True,
                        'target_pos': mouse_pos  # World coordinates for the new node
                    }
                    
                    # Create context menu with only compatible nodes
                    menu_options = {
                        'Place Compatible Node': compatible_nodes
                    }
                    
                    self.context_menu = ContextMenu(
                        screen_pos, menu_options, self.nodes, world_pos=mouse_pos
                    )
                    
                    # Don't reset connection state yet - we'll do it after menu closes
                    return True
        else:
            # Normal connection: from output socket to input socket
            source_socket = self.global_connection_state['connection_start_socket']
            source_node = self.global_connection_state['connection_start_node']
            
            # First check for exact collision with input sockets
            for node in self.nodes:
                for sock in node.input_sockets:
                    if sock['rect'].collidepoint(mouse_pos):
                        target_socket = sock
                        target_node = node
                        break
                if target_socket:
                    break
            
            # If no exact match, try proximity-based connection
            if not target_socket:
                nearest_socket, nearest_node, _ = self.find_nearest_socket(
                    mouse_pos,
                    lambda n: n.input_sockets
                )
                # Use the nearest socket even if already connected (will override)
                if nearest_socket:
                    target_socket = nearest_socket
                    target_node = nearest_node
            
            # If we found a target socket (exact or proximity)
            if target_socket:
                # Validate type compatibility before creating connection
                is_valid, error_msg = self.validate_connection_types(source_socket, target_socket)
                
                if not is_valid:
                    # Show type error message
                    self.type_error_message = error_msg
                    self.type_error_timer = 180  # Show for 3 seconds at 60 FPS
                    target_found = True
                else:
                    # Check if the input socket already has a connection
                    if target_socket['connection'] is not None:
                        # Disconnect the existing connection first
                        for conn in self.connections[:]:
                            if conn['target_socket'] == target_socket:
                                self.connections.remove(conn)
                                break
                    
                    # Create connection
                    new_conn = {
                        'source_node': source_node,
                        'source_socket': source_socket,
                        'target_node': target_node,
                        'target_socket': target_socket
                    }
                    self.connections.append(new_conn)
                    target_socket['connection'] = new_conn  # Link locally
                    
                    # Mark target node as dirty since it has a new input
                    self.execution_engine.mark_dirty(target_node, self.nodes, self.connections)
                    
                    # Invalidate execution order since graph structure changed
                    self.execution_engine.invalidate_execution_order()
                    
                    target_found = True
            
            # If no target was found, open a filtered context menu with compatible nodes
            if not target_found:
                compatible_nodes = self.get_compatible_nodes_for_output(source_socket)
                
                if compatible_nodes:
                    # Convert mouse position to screen coordinates for the menu
                    screen_pos = self.world_to_screen(mouse_pos)
                    
                    # Store pending connection info for auto-connection after node creation
                    self.pending_connection = {
                        'source_node': source_node,
                        'source_socket': source_socket,
                        'target_pos': mouse_pos  # World coordinates for the new node
                    }
                    
                    # Create context menu with only compatible nodes
                    menu_options = {
                        'Place Compatible Node': compatible_nodes
                    }
                    
                    self.context_menu = ContextMenu(
                        screen_pos, menu_options, self.nodes, world_pos=mouse_pos
                    )
                    
                    # Don't reset connection state yet - we'll do it after menu closes
                    return True
        
        # Reset connection drawing state
        self.global_connection_state['is_drawing_connection'] = False
        self.global_connection_state['connection_start_node'] = None
        self.global_connection_state['connection_start_socket'] = None
        self.global_connection_state['connection_is_reverse'] = False
        return True
    
    def handle_context_menu_open(self, screen_pos):
        """Handle opening the context menu on right-click
        
        Args:
            screen_pos: Position in screen coordinates where menu was triggered
        """
        # Convert screen position to world for socket collision detection
        world_pos = self.screen_to_world(screen_pos)
        
        # Prevent menu if clicking on a node's socket
        on_socket = False
        for node in self.nodes:
            for sock in node.input_sockets + node.output_sockets:
                if sock['rect'].collidepoint(world_pos):
                    on_socket = True
                    break
            if on_socket:
                break
        
        if not on_socket:
            # Build the context menu with nested structure
            menu_options = get_categorized_menu()
            
            # Add workflow options
            menu_options['Save Selection'] = lambda p: self.save_selection(p)
            menu_options['Export to Python'] = lambda p: self.export_code_to_file(p)
            
            # Open menu at screen position but pass world position for node creation
            self.context_menu = ContextMenu(
                screen_pos, menu_options, self.nodes, world_pos=world_pos
            )
            return True
        return False
    
    def save_selection(self, pos):
        """Save the currently selected nodes as a subgraph
        
        Args:
            pos: Position where the context menu was opened (for feedback)
        
        Returns:
            True if successful, False otherwise
        """
        selected_nodes = [n for n in self.nodes if getattr(n, 'selected', False)]
        if not selected_nodes:
            self.save_status_message = "No nodes selected"
            self.save_status_timer = 120
            return False
        
        # Find all connections that connect selected nodes
        selected_connections = []
        for conn in self.connections:
            source_in_selection = conn['source_node'] in selected_nodes
            target_in_selection = conn['target_node'] in selected_nodes
            if source_in_selection and target_in_selection:
                selected_connections.append(conn)
        
        try:
            # Open file dialog for save
            root = Tk()
            root.withdraw()  # Hide the main window
            root.attributes('-topmost', True)  # Bring dialog to front
            
            initialdir = os.path.join(os.getcwd(), "graphs")
            filename = filedialog.asksaveasfilename(
                title="Save Subgraph",
                initialdir=initialdir,
                initialfile="subgraph.json",
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            root.destroy()
            
            if not filename:  # User cancelled
                return False
            
            filepath = self.serializer.save_graph_to_path(selected_nodes, selected_connections, filename)
            basename = os.path.basename(filepath)
            self.save_status_message = f"Saved subgraph: {basename}"
            self.save_status_timer = 120
            return True
        except Exception as e:
            self.save_status_message = f"Subgraph save failed: {str(e)}"
            self.save_status_timer = 120
            return False
    
    def export_code_to_file(self, pos):
        """Export the current graph as Python code to a file
        
        Args:
            pos: Position where the context menu was opened (for feedback)
        
        Returns:
            True if successful, False otherwise
        """
        if not self.nodes:
            self.save_status_message = "No nodes to export"
            self.save_status_timer = 120
            return False
        
        try:
            from execution.code_generator import CodeGenerator
            
            # Convert connections to the format expected by CodeGenerator
            code_gen_connections = []
            for conn in self.connections:
                # Find indices of sockets
                from_node = conn['source_node']
                to_node = conn['target_node']
                from_socket = conn['source_socket']
                to_socket = conn['target_socket']
                
                from_socket_idx = from_node.output_sockets.index(from_socket)
                to_socket_idx = to_node.input_sockets.index(to_socket)
                
                code_gen_connections.append({
                    'from_node': id(from_node),
                    'from_socket': from_socket_idx,
                    'to_node': id(to_node),
                    'to_socket': to_socket_idx
                })
            
            # Create code generator and generate code
            generator = CodeGenerator(self.nodes, code_gen_connections)
            generated_code = generator.generate()
            
            # Open file dialog for save
            root = Tk()
            root.withdraw()  # Hide the main window
            root.attributes('-topmost', True)  # Bring dialog to front
            
            filename = filedialog.asksaveasfilename(
                title="Export Python Code",
                initialdir=os.getcwd(),
                initialfile="generated_code.py",
                defaultextension=".py",
                filetypes=[("Python files", "*.py"), ("All files", "*.*")]
            )
            root.destroy()
            
            if not filename:  # User cancelled
                return False
            
            # Write to file
            import time
            with open(filename, 'w') as f:
                f.write("# Generated by ViPr Visual Programmer\n")
                f.write(f"# Generated at: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(generated_code)
            
            basename = os.path.basename(filename)
            self.save_status_message = f"Exported: {basename}"
            self.save_status_timer = 120
            return True
            
        except Exception as e:
            self.save_status_message = f"Export failed: {str(e)}"
            self.save_status_timer = 120
            return False
    
    def save_graph(self, filename=None):
        """Save the current graph to a file
        
        Args:
            filename: Full path to save to. If None, opens a file dialog.
        
        Returns:
            Path to the saved file
        """
        if filename is None:
            # Open file dialog for save
            root = Tk()
            root.withdraw()  # Hide the main window
            root.attributes('-topmost', True)  # Bring dialog to front
            
            # Set initial directory and filename
            initialdir = os.path.join(os.getcwd(), "graphs")
            initialfile = "graph.json"
            if self.last_saved_filename:
                initialdir = os.path.dirname(self.last_saved_filename)
                initialfile = os.path.basename(self.last_saved_filename)
            
            filename = filedialog.asksaveasfilename(
                title="Save Graph",
                initialdir=initialdir,
                initialfile=initialfile,
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            root.destroy()
            
            if not filename:  # User cancelled
                return None
        
        try:
            filepath = self.serializer.save_graph_to_path(self.nodes, self.connections, filename)
            self.last_saved_filename = filepath
            basename = os.path.basename(filepath)
            self.save_status_message = f"Saved: {basename}"
            self.save_status_timer = 120  # Show for 2 seconds at 60 FPS
            return filepath
        except Exception as e:
            self.save_status_message = f"Save failed: {str(e)}"
            self.save_status_timer = 120
            return None
    
    def load_graph(self, filename):
        """Load a graph from a file
        
        Args:
            filename: Full path to the file to load from
        
        Returns:
            True if successful, False otherwise
        """
        try:
            nodes, connections = self.serializer.load_graph_from_path(filename)
            self.nodes = nodes
            self.connections = connections
            
            # Reconnect the socket references in connections
            for conn in self.connections:
                target_node = conn['target_node']
                target_socket = conn['target_socket']
                
                # Find the actual socket object in the node
                for sock in target_node.input_sockets:
                    if sock['name'] == target_socket['name']:
                        sock['connection'] = conn
                        break
            
            self.last_saved_filename = filename
            basename = os.path.basename(filename)
            self.save_status_message = f"Loaded: {basename}"
            self.save_status_timer = 120
            
            # Invalidate execution order since graph structure changed
            self.execution_engine.invalidate_execution_order()
            
            return True
        except Exception as e:
            self.save_status_message = f"Load failed: {str(e)}"
            self.save_status_timer = 120
            return False
    
    def handle_delete_node(self, mouse_pos):
        """Handle deletion of nodes at the given mouse position or selected nodes
        
        Args:
            mouse_pos: Mouse position in world coordinates
            
        Returns:
            True if a node was deleted, False otherwise
        """
        # If nodes are selected, delete all selected nodes
        selected_nodes = [n for n in self.nodes if getattr(n, 'selected', False)]
        if selected_nodes:
            for node_to_delete in selected_nodes:
                # Remove connections associated with this node
                self.connections[:] = [
                    c for c in self.connections
                    if c['source_node'] != node_to_delete and c['target_node'] != node_to_delete
                ]

                # Unlink from any nodes that were targeting it
                for n in self.nodes:
                    if n == node_to_delete:
                        continue
                    for s in n.input_sockets:
                        if s.get('connection') and s['connection']['source_node'] == node_to_delete:
                            s['connection'] = None

                if node_to_delete in self.nodes:
                    self.nodes.remove(node_to_delete)

            # Invalidate execution order since graph structure changed
            self.execution_engine.invalidate_execution_order()
            return True

        # Fallback: delete node under mouse position
        node_to_delete = None
        for node in self.nodes:
            if node.rect.collidepoint(mouse_pos):
                node_to_delete = node
                break

        if node_to_delete:
            # Remove connections associated with this node
            self.connections[:] = [
                c for c in self.connections
                if c['source_node'] != node_to_delete and c['target_node'] != node_to_delete
            ]

            # Unlink from any nodes that were targeting it
            for n in self.nodes:
                if n == node_to_delete:
                    continue
                for s in n.input_sockets:
                    if s.get('connection') and s['connection']['source_node'] == node_to_delete:
                        s['connection'] = None

            self.nodes.remove(node_to_delete)

            # Invalidate execution order since graph structure changed
            self.execution_engine.invalidate_execution_order()

            return True
        return False
    
    def duplicate_selected_nodes(self):
        """Duplicate all selected nodes and their internal connections"""
        selected_nodes = [n for n in self.nodes if getattr(n, 'selected', False)]
        if not selected_nodes:
            return

        # Create a mapping from old nodes to new nodes
        node_map = {}
        new_nodes = []

        # Calculate offset for duplicated nodes (shift them down and right)
        offset_x = 50
        offset_y = 50

        for old_node in selected_nodes:
            # Serialize the node
            serialized = self.serializer._serialize_node(old_node)
            # Modify position
            serialized['x'] += offset_x
            serialized['y'] += offset_y
            # Deserialize to create new node
            new_node = self.serializer._deserialize_node(serialized)
            node_map[old_node] = new_node
            new_nodes.append(new_node)

        # Add new nodes to the node list
        self.nodes.extend(new_nodes)

        # Copy connections between selected nodes
        for conn in self.connections:
            source_node = conn['source_node']
            target_node = conn['target_node']
            if source_node in selected_nodes and target_node in selected_nodes:
                # Both nodes are selected, create connection between copies
                new_source = node_map[source_node]
                new_target = node_map[target_node]
                
                # Find corresponding sockets in new nodes
                source_socket_idx = source_node.output_sockets.index(conn['source_socket'])
                target_socket_idx = target_node.input_sockets.index(conn['target_socket'])
                
                new_source_socket = new_source.output_sockets[source_socket_idx]
                new_target_socket = new_target.input_sockets[target_socket_idx]
                
                new_conn = {
                    'source_node': new_source,
                    'source_socket': new_source_socket,
                    'target_node': new_target,
                    'target_socket': new_target_socket
                }
                self.connections.append(new_conn)
                # Update socket connections
                new_target_socket['connection'] = new_conn

        # Select the new nodes
        for node in self.nodes:
            node.selected = False
        for new_node in new_nodes:
            new_node.selected = True

        # Invalidate execution order since new nodes were added
        self.execution_engine.invalidate_execution_order()
    
    def process_events(self):
        """Process all pygame events"""
        mouse_pos = pygame.mouse.get_pos()
        # Convert screen coordinates to world coordinates for event handling
        world_mouse_pos = self.screen_to_world(mouse_pos)
        editing_node = self.get_editing_node()
        
        for event in pygame.event.get():
            # Handle graph view popup events first (uses screen coordinates)
            if self.graph_view_popup:
                if self.graph_view_popup.handle_event(event):
                    self.graph_view_popup = None
                    continue
            
            # Handle code view popup events (uses screen coordinates)
            if self.code_view_popup:
                if self.code_view_popup.handle_event(event):
                    self.code_view_popup = None
                    continue
            
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            # ZOOM with mouse wheel (skip if context menu is open and mouse is over it)
            if event.type == pygame.MOUSEWHEEL:
                # Don't zoom if context menu is open and mouse is hovering over it
                should_skip_zoom = False
                if self.context_menu:
                    if self.context_menu.menu_rect.collidepoint(mouse_pos):
                        should_skip_zoom = True
                    # Also check submenus
                    elif self.context_menu.submenu:
                        if self.context_menu.submenu.menu_rect.collidepoint(mouse_pos):
                            should_skip_zoom = True
                
                # Don't zoom if code view popup is open and mouse is hovering over it
                if self.code_view_popup and self.code_view_popup.rect.collidepoint(mouse_pos):
                    should_skip_zoom = True
                
                if not should_skip_zoom and event.y != 0:  # Scroll up (positive) or down (negative)
                    # Get the old zoom level
                    old_zoom = self.zoom_level
                    
                    # Calculate new zoom level
                    zoom_factor = 1 + (event.y * self.zoom_speed)
                    self.zoom_level = max(self.min_zoom, min(self.max_zoom, self.zoom_level * zoom_factor))
                    
                    # Adjust pan to keep the mouse position fixed during zoom
                    # This makes zooming feel more natural (zoom towards mouse cursor)
                    world_pos = self.screen_to_world(mouse_pos)
                    new_pan_x = mouse_pos[0] - world_pos[0] * self.zoom_level
                    new_pan_y = mouse_pos[1] - world_pos[1] * self.zoom_level
                    self.pan_offset[0] = new_pan_x
                    self.pan_offset[1] = new_pan_y
                    continue
            
            # PAN with middle mouse button drag
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 2:  # Middle mouse button
                    self.panning = True
                    self.pan_start_pos = event.pos
                    continue
            
            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == 2:  # Middle mouse button
                    self.panning = False
                    continue
            
            if event.type == pygame.MOUSEMOTION and self.panning:
                # Calculate pan offset change (inverted for physical grabbing feel)
                dx = event.pos[0] - self.pan_start_pos[0]
                dy = event.pos[1] - self.pan_start_pos[1]
                self.pan_offset[0] -= dx
                self.pan_offset[1] -= dy
                self.pan_start_pos = event.pos
                continue
            
            # Pass keyboard events to the editing node FIRST
            if editing_node:
                # Let the editing node handle the event
                editing_node.handle_event(
                    event, self.global_connection_state, self.connections, self
                )

                # If the editing node's value changed, mark it dirty so changes
                # propagate immediately through the graph
                if hasattr(editing_node, 'value_changed') and editing_node.value_changed:
                    self.execution_engine.mark_dirty(editing_node, self.nodes, self.connections)
                    editing_node.value_changed = False

                # If a click happens, check if it's outside the editing node to close it
                if (event.type == pygame.MOUSEBUTTONDOWN and
                        not editing_node.rect.collidepoint(world_mouse_pos)):
                    editing_node.editing = False
                    editing_node.input_text = str(editing_node.value)  # revert
                continue  # Skip other handlers if we are editing
            
            # DELETE / SAVE / LOAD keyboard shortcuts
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DELETE:
                    if self.handle_delete_node(world_mouse_pos):
                        continue

                # SAVE GRAPH with Ctrl+S
                if event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self.save_graph()
                    continue

                # LOAD GRAPH with Ctrl+L
                if event.key == pygame.K_l and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    # Open file dialog for load
                    root = Tk()
                    root.withdraw()  # Hide the main window
                    root.attributes('-topmost', True)  # Bring dialog to front
                    
                    # Set initial directory
                    initialdir = os.path.join(os.getcwd(), "graphs")
                    if self.last_saved_filename:
                        initialdir = os.path.dirname(self.last_saved_filename)
                    
                    filename = filedialog.askopenfilename(
                        title="Load Graph",
                        initialdir=initialdir,
                        defaultextension=".json",
                        filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
                    )
                    root.destroy()
                    
                    if filename:  # User selected a file
                        self.load_graph(filename)
                    continue

                # DUPLICATE SELECTED NODES with Ctrl+D
                if event.key == pygame.K_d and pygame.key.get_mods() & pygame.KMOD_CTRL:
                    self.duplicate_selected_nodes()
                    continue

            # If a context menu is open, let it handle the event first
            if self.context_menu:
                # Handle mouse motion for submenu hover
                if event.type == pygame.MOUSEMOTION:
                    self.context_menu.handle_motion(event.pos)
                
                # Track node count before menu action
                nodes_before = len(self.nodes)
                
                if self.context_menu.handle_event(event):
                    # Check if a new node was created
                    node_was_created = len(self.nodes) > nodes_before
                    
                    if node_was_created:
                        # Invalidate execution order since a new node was added
                        self.execution_engine.invalidate_execution_order()
                        
                        # Check if we need to auto-connect a newly created node
                        if self.pending_connection:
                            # Get the most recently added node (should be the one just created)
                            new_node = self.nodes[-1]
                            
                            if self.pending_connection.get('is_reverse', False):
                                # Reverse connection: new node's output to existing input
                                target_node = self.pending_connection['target_node']
                                target_socket = self.pending_connection['target_socket']
                                
                                # Find the first compatible output socket on the new node
                                for output_socket in new_node.output_sockets:
                                    is_valid, _ = self.validate_connection_types(output_socket, target_socket)
                                    if is_valid:
                                        # Check if target socket already has a connection
                                        if target_socket['connection'] is not None:
                                            # Disconnect the existing connection
                                            for conn in self.connections[:]:
                                                if conn['target_socket'] == target_socket:
                                                    self.connections.remove(conn)
                                                    break
                                        
                                        # Create the connection
                                        new_conn = {
                                            'source_node': new_node,
                                            'source_socket': output_socket,
                                            'target_node': target_node,
                                            'target_socket': target_socket
                                        }
                                        self.connections.append(new_conn)
                                        target_socket['connection'] = new_conn
                                        
                                        # Mark target node as dirty
                                        self.execution_engine.mark_dirty(target_node, self.nodes, self.connections)
                                        break
                            else:
                                # Normal connection: existing output to new node's input
                                source_node = self.pending_connection['source_node']
                                source_socket = self.pending_connection['source_socket']
                                
                                # Find the first compatible input socket on the new node
                                for input_socket in new_node.input_sockets:
                                    if input_socket['connection'] is None:
                                        is_valid, _ = self.validate_connection_types(source_socket, input_socket)
                                        if is_valid:
                                            # Create the connection
                                            new_conn = {
                                                'source_node': source_node,
                                                'source_socket': source_socket,
                                                'target_node': new_node,
                                                'target_socket': input_socket
                                            }
                                            self.connections.append(new_conn)
                                            input_socket['connection'] = new_conn
                                            
                                            # Mark new node as dirty
                                            self.execution_engine.mark_dirty(new_node, self.nodes, self.connections)
                                            break
                    
                    # Clear pending connection and connection state when menu closes
                    if self.pending_connection:
                        self.pending_connection = None
                        self.global_connection_state['is_drawing_connection'] = False
                        self.global_connection_state['connection_start_node'] = None
                        self.global_connection_state['connection_start_socket'] = None
                        self.global_connection_state['connection_is_reverse'] = False
                    
                    self.context_menu = None  # Close menu after action
                    continue  # Skip other event handling
            
            # Handle graph menu for SubGraphNode
            for node in self.nodes:
                if hasattr(node, 'graph_menu') and node.graph_menu:
                    # Handle mouse motion for submenu hover
                    if event.type == pygame.MOUSEMOTION:
                        node.graph_menu.handle_motion(event.pos)
                    
                    if node.graph_menu.handle_event(event):
                        # Menu was used, close it
                        node.graph_menu = None
                        
                        # Check if we should open graph view popup
                        if hasattr(node, 'show_graph_view') and node.show_graph_view:
                            # Position popup near the center of the screen
                            popup_x = (SCREEN_WIDTH - 700) // 2
                            popup_y = (SCREEN_HEIGHT - 600) // 2
                            self.graph_view_popup = GraphViewPopup(node, pos=(popup_x, popup_y))
                            node.show_graph_view = False  # Reset flag
                        continue

            # Finalize Connection on left button release
            if (event.type == pygame.MOUSEBUTTONUP and event.button == 1):
                if self.handle_connection_finalization(world_mouse_pos):
                    continue

            # LEFT-CLICK selection handling (clicking body selects)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Ignore selection when clicking on sockets (they start connections)
                clicked_on_socket = False
                for node in self.nodes:
                    for sock in node.input_sockets + node.output_sockets:
                        if sock['rect'].collidepoint(world_mouse_pos):
                            clicked_on_socket = True
                            break
                    if clicked_on_socket:
                        break

                if not clicked_on_socket:
                    # Find top-most node under cursor
                    hit_node = None
                    for node in reversed(self.nodes):
                        if node.rect.collidepoint(world_mouse_pos):
                            hit_node = node
                            break

                    mods = pygame.key.get_mods()
                    if hit_node:
                        if mods & pygame.KMOD_CTRL:
                            # Ctrl+Click: Show code generation data popup
                            # Position popup near the click location (in screen coordinates)
                            popup_x = min(event.pos[0] + 20, SCREEN_WIDTH - 620)
                            popup_y = min(event.pos[1] + 20, SCREEN_HEIGHT - 520)
                            self.code_view_popup = CodeViewPopup(
                                hit_node, 
                                self.connections,
                                pos=(popup_x, popup_y)
                            )
                        else:
                            # Check if hit_node is already selected and there are multiple selected
                            selected_count = sum(1 for n in self.nodes if getattr(n, 'selected', False))
                            if hit_node.selected and selected_count > 1:
                                # Don't change selection, allow group dragging
                                pass
                            else:
                                # Clear others and select this node
                                for n in self.nodes:
                                    n.selected = False
                                hit_node.selected = True
                    else:
                        # Clicked empty space -> clear selection unless ctrl held
                        if not (mods & pygame.KMOD_CTRL):
                            for n in self.nodes:
                                n.selected = False

            # RIGHT-CLICK: try node-specific right-click first (disconnects)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                handled = False
                for node in reversed(self.nodes):
                    prev_connections = len(self.connections)
                    # Convert event coords to world space for node handling
                    world_event = self._convert_event_coords(event)
                    if node.handle_event(world_event, self.global_connection_state, self.connections, self):
                        # If a connection was removed, mark dirty
                        if len(self.connections) < prev_connections:
                            self.execution_engine.mark_dirty(node, self.nodes, self.connections)
                            self.execution_engine.invalidate_execution_order()
                        handled = True
                        break
                if handled:
                    continue

                # Start a right-button drag to create a selection rectangle. We'll open
                # the context menu on mouse-up if there was no drag.
                self.selection_dragging = True
                self.selection_start_pos = world_mouse_pos
                self.selection_rect = pygame.Rect(world_mouse_pos[0], world_mouse_pos[1], 0, 0)
                continue

            # Mouse motion: update selection rectangle if dragging with right button
            if event.type == pygame.MOUSEMOTION and self.selection_dragging:
                x0, y0 = self.selection_start_pos
                x1, y1 = world_mouse_pos
                rect = pygame.Rect(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))
                self.selection_rect = rect
                # Mark nodes intersecting the rectangle as selected
                for n in self.nodes:
                    n.selected = rect.colliderect(n.rect)
                continue

            # Finish right-button drag / context menu
            if event.type == pygame.MOUSEBUTTONUP and event.button == 3 and self.selection_dragging:
                # If movement was tiny treat as a click -> open context menu
                x0, y0 = self.selection_start_pos
                x1, y1 = world_mouse_pos
                if abs(x1 - x0) < 5 and abs(y1 - y0) < 5:
                    # If not clicking on a socket, open context menu
                    on_socket = False
                    for node in self.nodes:
                        for sock in node.input_sockets + node.output_sockets:
                            if sock['rect'].collidepoint(world_mouse_pos):
                                on_socket = True
                                break
                        if on_socket:
                            break
                    if not on_socket:
                        if self.handle_context_menu_open(mouse_pos):
                            # reset selection dragging state
                            self.selection_dragging = False
                            self.selection_rect = None
                            continue

                # Otherwise selection_rect already updated on motion; finalize
                self.selection_dragging = False
                self.selection_start_pos = None
                self.selection_rect = None
                continue

            # Pass remaining events to nodes
            for node in reversed(self.nodes):
                # Track if a connection was removed
                prev_connections = len(self.connections)
                # Convert event coords to world space for node handling
                world_event = self._convert_event_coords(event)
                if node.handle_event(world_event, self.global_connection_state, self.connections, self):
                    # Check if a connection was removed (right-click disconnect)
                    if len(self.connections) < prev_connections:
                        # Mark the node as dirty since its input changed
                        self.execution_engine.mark_dirty(node, self.nodes, self.connections)
                        # Invalidate execution order
                        self.execution_engine.invalidate_execution_order()
                    
                    # Check if an input node's value changed
                    if hasattr(node, 'value_changed') and node.value_changed:
                        # Mark the node as dirty since its value changed
                        self.execution_engine.mark_dirty(node, self.nodes, self.connections)
                        node.value_changed = False  # Reset flag
                    
                    break

            # Handle group dragging
            if self.group_dragging and event.type == pygame.MOUSEMOTION:
                for i, node in enumerate(self.group_drag_nodes):
                    offset_x, offset_y = self.group_drag_offsets[i]
                    node.rect.x = world_mouse_pos[0] + offset_x
                    node.rect.y = world_mouse_pos[1] + offset_y
                    node._update_socket_positions()
                continue

            # Handle group drag end
            if self.group_dragging and event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.group_dragging = False
                self.group_drag_nodes = []
                self.group_drag_offsets = []
                continue
    
    def update(self):
        """Update node computations using the execution engine"""
        # Update FPS counter
        self.frame_count += 1
        current_time = pygame.time.get_ticks()
        elapsed_time = current_time - self.last_fps_update_time
        if elapsed_time >= 1000:  # Update FPS every second
            self.current_fps = self.frame_count * 1000 / elapsed_time
            self.frame_count = 0
            self.last_fps_update_time = current_time
        
        # Clear any previous errors
        self.execution_error = None
        self.error_node = None
        
        # Execute the graph using the optimized execution engine
        success, error_message, error_node = self.execution_engine.execute(
            self.nodes, 
            self.connections
        )
        
        # Handle execution errors
        if not success:
            self.execution_error = error_message
            self.error_node = error_node
        
        # Update type error timer
        if self.type_error_timer > 0:
            self.type_error_timer -= 1
            if self.type_error_timer == 0:
                self.type_error_message = None
        
        # Update save status timer
        if self.save_status_timer > 0:
            self.save_status_timer -= 1
            if self.save_status_timer == 0:
                self.save_status_message = None
    
    def render(self):
        """Render all graphics"""
        self.screen.fill(GREY)
        
        # Create a temporary surface for the zoomed canvas
        # Size it based on the area we'll actually draw to
        canvas_width = int(SCREEN_WIDTH / self.zoom_level) + 100
        canvas_height = int(SCREEN_HEIGHT / self.zoom_level) + 100
        
        # Performance: reuse canvas surface when dimensions haven't changed
        new_dims = (canvas_width, canvas_height)
        if self._canvas_dimensions != new_dims:
            self._canvas_surface = pygame.Surface(new_dims)
            self._canvas_dimensions = new_dims
            # Invalidate scaled canvas cache when dimensions change
            self._scaled_canvas_cache = None
        canvas_surface = self._canvas_surface
        canvas_surface.fill(GREY)
        
        # Offset for drawing on the canvas (pan offset converted to canvas space)
        canvas_offset_x = -self.pan_offset[0] / self.zoom_level
        canvas_offset_y = -self.pan_offset[1] / self.zoom_level
        
        # Draw established connections
        for conn in self.connections:
            start_pos = conn['source_socket']['pos']
            end_pos = conn['target_socket']['pos']
            # Adjust for canvas offset
            start_pos_canvas = (start_pos[0] + canvas_offset_x, start_pos[1] + canvas_offset_y)
            end_pos_canvas = (end_pos[0] + canvas_offset_x, end_pos[1] + canvas_offset_y)
            # Performance: use single antialiased line instead of two draws
            line_width = max(1, int(2 / self.zoom_level))
            pygame.draw.line(canvas_surface, WHITE, start_pos_canvas, end_pos_canvas, line_width)
        
        # Draw temporary connection line with type validation feedback
        if self.global_connection_state['is_drawing_connection']:
            start_pos = self.global_connection_state['connection_start_socket']['pos']
            mouse_pos = pygame.mouse.get_pos()
            world_mouse_pos = self.screen_to_world(mouse_pos)
            
            start_pos_canvas = (start_pos[0] + canvas_offset_x, start_pos[1] + canvas_offset_y)
            mouse_pos_canvas = (world_mouse_pos[0] + canvas_offset_x, world_mouse_pos[1] + canvas_offset_y)
            
            # Check if hovering over a valid target socket
            connection_color = CONNECTION_COLOR
            hovering_valid_socket = False
            proximity_socket = None
            proximity_socket_valid = False
            
            # Check if this is a reverse connection (from input to output)
            is_reverse = self.global_connection_state.get('connection_is_reverse', False)
            
            if is_reverse:
                # Reverse connection: looking for output sockets to connect to
                for node in self.nodes:
                    for sock in node.output_sockets:
                        if sock['rect'].collidepoint(world_mouse_pos):
                            # Check type compatibility (output to input)
                            start_socket = self.global_connection_state['connection_start_socket']
                            is_valid, _ = self.validate_connection_types(sock, start_socket)
                            
                            if is_valid:
                                connection_color = (100, 255, 100)  # Green for valid
                                hovering_valid_socket = True
                            else:
                                connection_color = RED  # Red for invalid
                                hovering_valid_socket = True
                            break
                    if hovering_valid_socket:
                        break
                
                # If not hovering directly, check proximity
                if not hovering_valid_socket:
                    nearest_sock, nearest_node, distance = self.find_nearest_socket(
                        world_mouse_pos,
                        lambda n: n.output_sockets
                    )
                    if nearest_sock:
                        proximity_socket = nearest_sock
                        start_socket = self.global_connection_state['connection_start_socket']
                        is_valid, _ = self.validate_connection_types(nearest_sock, start_socket)
                        proximity_socket_valid = is_valid
                        if is_valid:
                            connection_color = (100, 200, 100)  # Lighter green for proximity
            else:
                # Normal connection: looking for input sockets to connect to
                for node in self.nodes:
                    for sock in node.input_sockets:
                        if sock['rect'].collidepoint(world_mouse_pos):
                            # Check type compatibility
                            source_socket = self.global_connection_state['connection_start_socket']
                            is_valid, _ = self.validate_connection_types(source_socket, sock)
                            
                            if is_valid:
                                connection_color = (100, 255, 100)  # Green for valid
                                hovering_valid_socket = True
                            else:
                                connection_color = RED  # Red for invalid
                                hovering_valid_socket = True
                            break
                    if hovering_valid_socket:
                        break
                
                # If not hovering directly, check proximity
                if not hovering_valid_socket:
                    nearest_sock, nearest_node, distance = self.find_nearest_socket(
                        world_mouse_pos,
                        lambda n: n.input_sockets
                    )
                    if nearest_sock:
                        proximity_socket = nearest_sock
                        source_socket = self.global_connection_state['connection_start_socket']
                        is_valid, _ = self.validate_connection_types(source_socket, nearest_sock)
                        proximity_socket_valid = is_valid
                        if is_valid:
                            connection_color = (100, 200, 100)  # Lighter green for proximity
            
            # Draw the connection line
            pygame.draw.line(canvas_surface, connection_color, start_pos_canvas, mouse_pos_canvas, max(1, int(3 / self.zoom_level)))
            
            # If there's a proximity socket, highlight it with a pulsing effect
            if proximity_socket:
                sock_center_canvas = (
                    proximity_socket['rect'].centerx + canvas_offset_x,
                    proximity_socket['rect'].centery + canvas_offset_y
                )
                # Pulsing radius effect based on time
                import time
                pulse = abs((time.time() % 1.0) - 0.5) * 2  # Value between 0 and 1
                radius = int((8 + pulse * 4) / self.zoom_level)
                
                # Draw outer glow
                highlight_color = PROXIMITY_VALID_COLOR if proximity_socket_valid else PROXIMITY_INVALID_COLOR
                pygame.draw.circle(canvas_surface, highlight_color, 
                                 (int(sock_center_canvas[0]), int(sock_center_canvas[1])), 
                                 radius, max(1, int(2 / self.zoom_level)))
                # Draw inner highlight
                pygame.draw.circle(canvas_surface, (255, 255, 255), 
                                 (int(sock_center_canvas[0]), int(sock_center_canvas[1])), 
                                 max(1, int(radius * 0.6)), 0)

        # Draw selection rectangle (right-click drag) on canvas
        if self.selection_rect:
            # Selection rect is in world coordinates, convert to canvas space
            rect_canvas = pygame.Rect(
                self.selection_rect.x + canvas_offset_x,
                self.selection_rect.y + canvas_offset_y,
                self.selection_rect.width,
                self.selection_rect.height
            )
            pygame.draw.rect(canvas_surface, WHITE, rect_canvas, max(1, int(2 / self.zoom_level)))
        
        # Draw all nodes on the canvas
        for node in self.nodes:
            # Store original positions
            orig_x, orig_y = node.rect.x, node.rect.y
            offset_x = int(canvas_offset_x)
            offset_y = int(canvas_offset_y)
            
            # Adjust node rect for drawing
            node.rect.x = orig_x + offset_x
            node.rect.y = orig_y + offset_y
            
            # Adjust resize handle rect
            orig_resize_x, orig_resize_y = node.resize_handle_rect.x, node.resize_handle_rect.y
            node.resize_handle_rect.x = orig_resize_x + offset_x
            node.resize_handle_rect.y = orig_resize_y + offset_y
            
            # Adjust all socket rects
            orig_socket_rects = {}
            all_sockets = node.input_sockets + node.output_sockets
            for i, sock in enumerate(all_sockets):
                orig_socket_rects[i] = (sock['rect'].x, sock['rect'].y)
                sock['rect'].x += offset_x
                sock['rect'].y += offset_y
            
            # Store button_rect if it exists (will be updated by draw)
            orig_button_rect = None
            if hasattr(node, 'button_rect'):
                orig_button_rect = (node.button_rect.x, node.button_rect.y, node.button_rect.w, node.button_rect.h)
            
            # Draw the node (this may update button_rect based on adjusted rect)
            node.draw(canvas_surface, self.font)
            
            # Restore original positions
            node.rect.x, node.rect.y = orig_x, orig_y
            node.resize_handle_rect.x, node.resize_handle_rect.y = orig_resize_x, orig_resize_y
            for i, sock in enumerate(all_sockets):
                sock['rect'].x, sock['rect'].y = orig_socket_rects[i]
            
            # Restore button_rect to world coordinates (it was calculated with canvas offset)
            if hasattr(node, 'button_rect'):
                # button_rect was calculated during draw() with adjusted rect coordinates
                # We need to unadjust it back to world coordinates
                node.button_rect.x -= offset_x
                node.button_rect.y -= offset_y
        
        # Highlight error node if there is one
        if self.error_node:
            error_rect = pygame.Rect(
                self.error_node.rect.x + canvas_offset_x,
                self.error_node.rect.y + canvas_offset_y,
                self.error_node.rect.width,
                self.error_node.rect.height
            )
            error_rect = error_rect.inflate(6, 6)
            pygame.draw.rect(canvas_surface, RED, error_rect, 3, border_radius=5)
        
        # Scale and blit the canvas to the screen
        # Note: We must scale every frame because canvas_surface content changes
        scaled_canvas = pygame.transform.scale(canvas_surface, (
            int(canvas_width * self.zoom_level),
            int(canvas_height * self.zoom_level)
        ))
        self.screen.blit(scaled_canvas, (0, 0))
        
        # Draw UI elements on top (these should not be zoomed/panned)
        # Draw execution error message if present
        if self.execution_error:
            error_surf = self.small_font.render(self.execution_error, True, RED)
            error_rect = error_surf.get_rect(center=(SCREEN_WIDTH // 2, 20))
            # Draw background for better readability
            bg_rect = error_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, (50, 50, 50), bg_rect, border_radius=5)
            pygame.draw.rect(self.screen, RED, bg_rect, 2, border_radius=5)
            self.screen.blit(error_surf, error_rect)
        
        # Draw type error message if present
        if self.type_error_message:
            type_error_surf = self.small_font.render(self.type_error_message, True, RED)
            type_error_rect = type_error_surf.get_rect(center=(SCREEN_WIDTH // 2, 50))
            # Draw background for better readability
            bg_rect = type_error_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, (50, 50, 50), bg_rect, border_radius=5)
            pygame.draw.rect(self.screen, RED, bg_rect, 2, border_radius=5)
            self.screen.blit(type_error_surf, type_error_rect)
        
        # Draw save status message if present
        if self.save_status_message:
            status_surf = self.small_font.render(self.save_status_message, True, WHITE)
            status_rect = status_surf.get_rect(center=(SCREEN_WIDTH // 2, 80))
            # Draw background for better readability
            bg_rect = status_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, (50, 50, 50), bg_rect, border_radius=5)
            pygame.draw.rect(self.screen, (100, 200, 100), bg_rect, 2, border_radius=5)
            self.screen.blit(status_surf, status_rect)

        # Tooltip for sockets (pins)
        self._render_socket_tooltip()
        
        # Draw context menu if active
        if self.context_menu:
            self.context_menu.draw(self.screen, self.small_font)
        
        # Draw zoom and pan help text at the bottom
        zoom_text = f"FPS: {self.current_fps:.1f} | Zoom: {self.zoom_level:.1f}x | Scroll: Zoom | Middle Mouse: Pan | Ctrl+D: Duplicate | Right-click drag: Select"
        help_surf = self.small_font.render(zoom_text, True, (180, 180, 180))
        help_rect = help_surf.get_rect(bottomleft=(10, SCREEN_HEIGHT - 5))
        self.screen.blit(help_surf, help_rect)
        
        # Draw graph menu for SubGraphNode if active
        for node in self.nodes:
            if hasattr(node, 'graph_menu') and node.graph_menu:
                node.graph_menu.draw(self.screen, self.small_font)
        
        # Draw code view popup if active
        if self.code_view_popup:
            self.code_view_popup.draw(self.screen, self.small_font)
        
        # Draw graph view popup if active (drawn last to be on top)
        if self.graph_view_popup:
            self.graph_view_popup.draw(self.screen, self.small_font)
        
        # Update Display
        pygame.display.flip()
    
    def run(self):
        """Main application loop"""
        while self.running:
            self.process_events()
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        # Cleanup
        pygame.font.quit()
        pygame.quit()
        sys.exit()


def main():
    """Entry point for the application"""
    app = ViPrApplication()
    app.run()


if __name__ == '__main__':
    main()