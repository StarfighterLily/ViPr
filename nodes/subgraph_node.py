"""
Sub-Graph Node for ViPr

Allows encapsulation of an entire graph as a reusable node component.
A SubGraphNode can contain its own internal graph and expose selected nodes
as input/output interfaces.
"""

import pygame
from nodes.base import Node
from execution.serialization import GraphSerializer
from type_system import AnyType, TypedValue
from typing import Optional


class SubGraphNode(Node):
    """Node that encapsulates and executes an entire sub-graph
    
    A SubGraphNode wraps a complete graph (nodes and connections) and
    exposes selected nodes as input/output interfaces. This enables
    creating reusable, composable graph components.
    """
    
    def __init__(self, x: int, y: int, subgraph_name: str = "SubGraph", 
                 subgraph_nodes: Optional[list] = None, subgraph_connections: Optional[list] = None,
                 graph_filename: Optional[str] = None):
        """Initialize a SubGraphNode
        
        Args:
            x: X position of the node
            y: Y position of the node
            subgraph_name: Name of the sub-graph
            subgraph_nodes: List of nodes in the sub-graph (None for empty)
            subgraph_connections: List of connections in the sub-graph (None for empty)
            graph_filename: Optional filename to load a graph from the graphs directory
        """
        super().__init__(x, y, 120, 80, title=subgraph_name)
        
        self.subgraph_name = subgraph_name
        self.graph_filename = graph_filename  # Track which file this graph came from
        self.subgraph_nodes = subgraph_nodes or []
        self.subgraph_connections = subgraph_connections or []
        
        # For tracking which nodes are input/output interfaces
        self.input_interface_nodes = []  # Nodes that receive external inputs
        self.input_interface_mappings = []  # Maps input socket -> (node, socket_name)
        self.output_interface_nodes = []  # Nodes that produce outputs
        
        # For execution
        self.serializer = GraphSerializer()
        self._execution_engine = None
        self.graph_menu = None  # Dropdown menu for graph selection
        self.show_graph_view = False  # Flag to signal opening graph view popup
        # Mapping for interface sockets: outputs -> (node, socket_name)
        self.output_interface_mappings = []
        
        # Load from file if filename provided
        if graph_filename:
            self.load_graph_file(graph_filename)
    
    def load_graph_file(self, filename: str) -> bool:
        """Load a graph from a saved template file
        
        Args:
            filename: Name of the template file to load (without .json extension)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure node registry is set
            from nodes.registry import get_node_registry
            self.serializer.set_node_registry(get_node_registry())
            
            nodes, connections = self.serializer.load_graph(filename)
            self.subgraph_nodes = nodes
            self.subgraph_connections = connections
            self.graph_filename = filename
            self.title = filename.replace('_', ' ')  # Update title
            self.subgraph_name = filename
            # Rebuild sockets and interface mappings now that graph is loaded
            try:
                self._rebuild_interfaces()
            except Exception as e:
                print(f"Warning: Error rebuilding interfaces: {e}")
                pass
            return True
        except Exception as e:
            print(f"Error: Failed to load graph file {filename}: {e}")
            return False
    
    def get_available_graphs(self) -> list:
        """Get list of available saved graphs from the graphs directory
        
        Returns:
            List of graph filenames (without .json extension)
        """
        return self.serializer.list_saved_graphs()
    
    def set_input_interface(self, node_in_subgraph):
        """Mark a node in the sub-graph as an input interface
        
        Args:
            node_in_subgraph: Node object from subgraph_nodes to use as input interface
        """
        if node_in_subgraph in self.subgraph_nodes:
            if node_in_subgraph not in self.input_interface_nodes:
                self.input_interface_nodes.append(node_in_subgraph)
    
    def set_output_interface(self, node_in_subgraph):
        """Mark a node in the sub-graph as an output interface
        
        Args:
            node_in_subgraph: Node object from subgraph_nodes to use as output interface
        """
        if node_in_subgraph in self.subgraph_nodes:
            # Keep backward-compatible behavior by appending node
            if node_in_subgraph not in self.output_interface_nodes:
                self.output_interface_nodes.append(node_in_subgraph)
    
    def expose_input(self, subgraph_node_name: str, socket_name: Optional[str] = None):
        """Expose an input socket from a sub-graph node as this node's input
        
        Args:
            subgraph_node_name: The title/name of the node in the sub-graph
            socket_name: The specific input socket name (uses first input if None)
        """
        # Find the node by name
        for node in self.subgraph_nodes:
            if node.title == subgraph_node_name:
                self.set_input_interface(node)
                
                # Add an input socket to this SubGraphNode
                if socket_name is None and node.input_sockets:
                    socket_name = node.input_sockets[0]['name']
                
                if socket_name:
                    input_name = f"{subgraph_node_name}.{socket_name}"
                    self.add_input(input_name, [AnyType()])
                break
    
    def expose_output(self, subgraph_node_name: str, socket_name: Optional[str] = None):
        """Expose an output socket from a sub-graph node as this node's output
        
        Args:
            subgraph_node_name: The title/name of the node in the sub-graph
            socket_name: The specific output socket name (uses first output if None)
        """
        # Find the node by name
        for node in self.subgraph_nodes:
            if node.title == subgraph_node_name:
                self.set_output_interface(node)
                
                # Add an output socket to this SubGraphNode
                if socket_name is None and node.output_sockets:
                    socket_name = node.output_sockets[0]['name']
                
                if socket_name:
                    output_name = f"{subgraph_node_name}.{socket_name}"
                    self.add_output(output_name, [AnyType()])
                break

    def _rebuild_interfaces(self):
        """Inspect the loaded sub-graph and create input/output sockets

        - Input sockets on this SubGraphNode map to input node outputs
          inside the sub-graph (so external inputs set internal input node values).
        - Output sockets are created for Display/Preview nodes' inputs/outputs
          and for any unconnected output sockets inside the sub-graph.
        """
        # Reset existing sockets and interface mappings
        self.input_sockets = []
        self.output_sockets = []
        self.values = {}
        self.input_interface_nodes = []
        self.input_interface_mappings = []  # Maps input socket -> (node, socket_name)
        self.output_interface_nodes = []
        self.output_interface_mappings = []

        # Import specific node classes to identify types
        from nodes import input_nodes as inp_mod
        from nodes.output_nodes import DisplayNode, PreviewNode
        from type_system import AnyType

        # Helper to determine if an output socket is connected inside subgraph
        def is_output_connected(source_node, source_sock):
            for conn in self.subgraph_connections:
                if conn.get('source_node') == source_node and conn.get('source_socket') == source_sock:
                    return True
            return False

        # Build input sockets from input nodes (nodes defined in input_nodes)
        for node in self.subgraph_nodes:
            # Treat nodes from the input_nodes module as input nodes
            if node.__class__.__module__ == inp_mod.__name__:
                # For each output socket of the input node, expose an input
                for out_sock in getattr(node, 'output_sockets', []):
                    socket_name = out_sock.get('name')
                    # Use the internal node title + socket name for clarity
                    input_name = f"{node.title}.{socket_name}"
                    # Mirror the output types as accepted types for this input
                    accepted = out_sock.get('output_types', [AnyType()])
                    self.add_input(input_name, accepted)
                    # Track mapping: this input socket corresponds to the input node
                    self.input_interface_nodes.append(node)
                    self.input_interface_mappings.append({'node': node, 'socket_name': socket_name})

        # Build outputs: display/preview nodes and unconnected outputs
        for node in self.subgraph_nodes:
            # DisplayNode: expose its input(s) as outputs of the subgraph
            if isinstance(node, DisplayNode):
                for in_sock in getattr(node, 'input_sockets', []):
                    # Use node ID to ensure unique names when multiple instances exist
                    out_name = f"{node.title}.{in_sock.get('name')}.{node.id}"
                    self.add_output(out_name, [AnyType()])
                    self.output_interface_nodes.append(node)
                    # Map to the input socket name so compute can read from node
                    self.output_interface_mappings.append({'node': node, 'socket_name': in_sock.get('name')})

            # PreviewNode: use its output(s)
            elif isinstance(node, PreviewNode):
                for out_sock in getattr(node, 'output_sockets', []):
                    # Use node ID to ensure unique names when multiple instances exist
                    out_name = f"{node.title}.{out_sock.get('name')}.{node.id}"
                    self.add_output(out_name, out_sock.get('output_types', [AnyType()]))
                    self.output_interface_nodes.append(node)
                    self.output_interface_mappings.append({'node': node, 'socket_name': out_sock.get('name')})

            # Unconnected outputs: any node output socket not used inside subgraph
            for out_sock in getattr(node, 'output_sockets', []):
                # Skip if already mapped (e.g., preview handled it)
                already_mapped = any(
                    (m['node'] == node and m['socket_name'] == out_sock.get('name'))
                    for m in self.output_interface_mappings
                )
                if already_mapped:
                    continue

                if not is_output_connected(node, out_sock):
                    # Use node ID to ensure unique names when multiple instances exist
                    out_name = f"{node.title}.{out_sock.get('name')}.{node.id}"
                    self.add_output(out_name, out_sock.get('output_types', [AnyType()]))
                    self.output_interface_nodes.append(node)
                    self.output_interface_mappings.append({'node': node, 'socket_name': out_sock.get('name')})

        # Update socket positions now that sockets are rebuilt
        self._update_socket_positions()
    
    def compute(self):
        """Execute the sub-graph and compute outputs based on inputs
        
        This method:
        1. Transfers input values to interface nodes in the sub-graph
        2. Executes the sub-graph
        3. Collects output values from interface nodes (Display/Preview/Unconnected outputs)
        4. Stores them in this node's output sockets
        """
        from execution.engine import ExecutionEngine
        from type_system import TypedValue
        
        if not self.subgraph_nodes:
            # Empty sub-graph, no computation
            return
        
        # Create execution engine if needed
        if self._execution_engine is None:
            self._execution_engine = ExecutionEngine()
        
        # Transfer input values to interface nodes
        for input_idx, input_mapping in enumerate(self.input_interface_mappings):
            interface_node = input_mapping.get('node')
            input_socket = self.input_sockets[input_idx]
            
            # Only override the internal node's value if there's an external connection
            if input_socket.get('connection') is not None:
                input_value = self._get_input_value(input_idx)
                
                # Set the value on the interface node
                # For input nodes, set their 'value' attribute
                if hasattr(interface_node, 'value'):
                    if isinstance(input_value, TypedValue):
                        interface_node.value = input_value.value
                    else:
                        interface_node.value = input_value
        
        # Build execution order for the sub-graph
        success = self._execution_engine.build_execution_order(
            self.subgraph_nodes,
            self.subgraph_connections
        )[0]
        
        if success:
            # Execute all nodes in topological order
            for node in self._execution_engine.sorted_nodes:
                node.compute()
        
        # Collect output values from interface nodes
        for output_idx, output_socket in enumerate(self.output_sockets):
            if output_idx < len(self.output_interface_mappings):
                mapping = self.output_interface_mappings[output_idx]
                interface_node = mapping.get('node')
                socket_name = mapping.get('socket_name')

                output_value = None
                
                # Import node types for checking
                from nodes.output_nodes import DisplayNode, PreviewNode

                # For DisplayNode, the value is in display_value (it's a terminal node)
                if isinstance(interface_node, DisplayNode):
                    output_value = getattr(interface_node, 'display_value', None)
                
                # For PreviewNode, get from output socket in values
                elif isinstance(interface_node, PreviewNode):
                    if hasattr(interface_node, 'values') and 'out' in interface_node.values:
                        output_value = interface_node.values.get('out')
                
                # For other nodes (unconnected outputs), get from values
                else:
                    if hasattr(interface_node, 'values') and socket_name in getattr(interface_node, 'values', {}):
                        output_value = interface_node.values.get(socket_name)

                # Store the value on this SubGraphNode
                self.values[output_socket['name']] = output_value
    
    def handle_event(self, event, global_state, connections, app):
        """Handle events for SubGraphNode, including graph selection dropdown
        
        Args:
            event: Pygame event
            global_state: Global connection state
            connections: List of all connections
            app: The main application instance
            
        Returns:
            True if event was handled, False otherwise
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:  # Right-click
            # Check if clicking on the node body (not a socket)
            if self.rect.collidepoint(event.pos):
                # Check that we're not clicking on a socket
                clicked_on_socket = False
                for sock in self.input_sockets + self.output_sockets:
                    if sock['rect'] and sock['rect'].collidepoint(event.pos):
                        clicked_on_socket = True
                        break
                
                if not clicked_on_socket:
                    # Import here to avoid circular imports
                    from ui.context_menu import ContextMenu
                    
                    # Create options dict for the dropdown
                    graph_options = {}
                    
                    # Add "View Internal Graph" option
                    graph_options["View Internal Graph"] = self._create_view_graph_action()
                    
                    # Add available graphs for loading
                    available_graphs = self.get_available_graphs()
                    if available_graphs:
                        # Add a separator-like label (we'll make it non-clickable)
                        graph_options["--- Load Graph ---"] = lambda: None
                        for graph_name in available_graphs:
                            # Create a closure to capture the graph_name variable correctly
                            graph_options[graph_name] = self._create_load_graph_action(graph_name)
                    
                    # Store the menu in the node so it can be accessed by the app
                    self.graph_menu = ContextMenu(event.pos, graph_options, [])
                    return True
        
        # Fall back to parent class event handling
        return super().handle_event(event, global_state, connections, app)
    
    def _create_load_graph_action(self, graph_name):
        """Create a callable action to load a specific graph
        
        Args:
            graph_name: Name of the graph to load
            
        Returns:
            Callable that loads the graph
        """
        def load_action(pos):
            self.load_graph_file(graph_name)
            return False  # Don't add a new node
        
        return load_action

    def _create_view_graph_action(self):
        """Create a callable action to view the internal graph
        
        Returns:
            Callable that signals to show the graph view popup
        """
        def view_action(pos):
            # Signal that we want to open the graph view
            # This will be handled by the main application
            self.show_graph_view = True
            return False  # Don't add a new node
        
        return view_action
    
    def to_dict(self) -> dict:
        """Serialize the sub-graph node to a dictionary
        
        Returns:
            Dictionary representation of the sub-graph node with its internal graph
        """
        return {
            "type": "SubGraphNode",
            "name": self.subgraph_name,
            "position": {"x": self.rect.x, "y": self.rect.y},
            "subgraph": self.serializer.serialize_graph(
                self.subgraph_nodes,
                self.subgraph_connections
            )
        }
    
    @classmethod
    def from_dict(cls, data: dict, serializer: Optional['GraphSerializer'] = None) -> "SubGraphNode":
        """Create a SubGraphNode from a dictionary representation
        
        Args:
            data: Dictionary representation created by to_dict()
            serializer: GraphSerializer instance for deserializing the sub-graph
            
        Returns:
            SubGraphNode instance
        """
        if serializer is None:
            serializer = GraphSerializer()
        
        name = data.get("name", "SubGraph")
        pos = data.get("position", {})
        x = pos.get("x", 0)
        y = pos.get("y", 0)
        
        # Deserialize the sub-graph
        subgraph_data = data.get("subgraph", {})
        nodes, connections = serializer.deserialize_graph(subgraph_data)

        # Create the SubGraphNode and rebuild interfaces
        node = cls(x, y, name, nodes, connections)
        try:
            node._rebuild_interfaces()
        except Exception:
            pass
        return node
    
    def save_as_template(self, filename: str) -> str:
        """Save this sub-graph as a reusable template
        
        Args:
            filename: Name of the file to save to
            
        Returns:
            Path to the saved template file
        """
        return self.serializer.save_graph(
            self.subgraph_nodes,
            self.subgraph_connections,
            filename
        )
    
    @classmethod
    def load_from_template(cls, filename: str, x: int, y: int, 
                          serializer: Optional['GraphSerializer'] = None) -> "SubGraphNode":
        """Load a sub-graph from a saved template file
        
        Args:
            filename: Name of the template file to load
            x: X position for the new node
            y: Y position for the new node
            serializer: GraphSerializer instance (creates new if None)
            
        Returns:
            SubGraphNode instance populated with the template graph
        """
        if serializer is None:
            serializer = GraphSerializer()
        
        nodes, connections = serializer.load_graph(filename)
        node = cls(x, y, filename.replace('.json', ''), nodes, connections)
        try:
            node._rebuild_interfaces()
        except Exception:
            pass
        return node

    def generate_code(self, indent_level, variable_map):
        """SubGraphNode does not support code generation - requires runtime execution"""
        # SubGraphNodes execute at runtime with dynamic graphs, so they cannot
        # be converted to static Python code. A SubGraphNode would need to either:
        # 1. Inline the entire subgraph (complex and error-prone)
        # 2. Import/load the subgraph at runtime (requires separate files)
        # Instead, return a comment explaining the limitation
        indent = "    " * indent_level
        return f"{indent}# SubGraphNode '{self.subgraph_name}' requires runtime execution and cannot be exported as static code\n"
