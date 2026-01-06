"""
Graph Serialization Module for ViPr

Provides functionality to serialize and deserialize ViPr computational graphs,
enabling saving, loading, and support for sub-graphs (reusable graph components).

Graph Format:
    - JSON-based serialization for human readability and platform independence
    - Stores node metadata, properties, and connections
    - Supports versioning for forward compatibility
    - Enables sub-graphs through graph references
"""

import json
import os
from typing import Dict, List, Any, Tuple, Optional
from pathlib import Path


class GraphSerializer:
    """Handles serialization and deserialization of ViPr graphs"""
    
    # Version for format compatibility
    FORMAT_VERSION = "1.0"
    
    def __init__(self):
        self.node_registry = None
        self.graphs_directory = "graphs"
        self._ensure_graphs_directory()
    
    def _ensure_graphs_directory(self):
        """Ensure the graphs directory exists"""
        os.makedirs(self.graphs_directory, exist_ok=True)
    
    def set_node_registry(self, registry: Dict[str, callable]):
        """Set the node registry for instantiating nodes during deserialization
        
        Args:
            registry: Dictionary mapping node type names to factory functions
        """
        self.node_registry = registry
    
    def serialize_graph(self, nodes: List[Any], connections: List[Dict]) -> Dict[str, Any]:
        """Convert a graph (nodes and connections) to a serializable dictionary
        
        Args:
            nodes: List of Node objects in the graph
            connections: List of connection dictionaries
            
        Returns:
            Dictionary representation of the graph
        """
        serialized_nodes = []
        node_id_map = {}  # Map from Python object id to serialization index
        
        # Serialize nodes
        for idx, node in enumerate(nodes):
            node_id_map[node.id] = idx
            serialized_node = self._serialize_node(node)
            serialized_nodes.append(serialized_node)
        
        # Serialize connections using the index mapping
        serialized_connections = []
        for conn in connections:
            serialized_conn = self._serialize_connection(conn, node_id_map)
            serialized_connections.append(serialized_conn)
        
        return {
            "version": self.FORMAT_VERSION,
            "nodes": serialized_nodes,
            "connections": serialized_connections,
            "metadata": {
                "node_count": len(nodes),
                "connection_count": len(connections)
            }
        }
    
    def deserialize_graph(self, graph_dict: Dict[str, Any]) -> Tuple[List[Any], List[Dict]]:
        """Convert a serialized graph dictionary back to nodes and connections
        
        Args:
            graph_dict: Dictionary representation of a graph
            
        Returns:
            Tuple of (nodes list, connections list)
            
        Raises:
            ValueError: If format version is incompatible or nodes can't be created
        """
        if graph_dict.get("version") != self.FORMAT_VERSION:
            raise ValueError(
                f"Incompatible graph format version: {graph_dict.get('version')}. "
                f"Expected: {self.FORMAT_VERSION}"
            )
        
        if self.node_registry is None:
            raise RuntimeError("Node registry not set. Call set_node_registry() first.")
        
        # Deserialize nodes
        nodes = []
        node_id_map = {}  # Map from serialization index to actual node object
        
        for idx, serialized_node in enumerate(graph_dict.get("nodes", [])):
            try:
                node = self._deserialize_node(serialized_node)
                nodes.append(node)
                node_id_map[idx] = node
            except Exception as e:
                raise ValueError(f"Failed to deserialize node {idx}: {e}")
        
        # Deserialize connections
        connections = []
        for serialized_conn in graph_dict.get("connections", []):
            try:
                conn = self._deserialize_connection(serialized_conn, node_id_map)
                connections.append(conn)
            except Exception as e:
                raise ValueError(f"Failed to deserialize connection: {e}")
        
        return nodes, connections
    
    def _serialize_node(self, node: Any) -> Dict[str, Any]:
        """Serialize a single node to a dictionary
        
        Args:
            node: Node object to serialize
            
        Returns:
            Dictionary representation of the node
        """
        # Determine node type from class name
        node_type = node.__class__.__name__
        
        # Get node position and size
        serialized = {
            "type": node_type,
            "x": node.rect.x,
            "y": node.rect.y,
            "width": node.rect.width,
            "height": node.rect.height,
            "title": node.title,
            "properties": {}
        }
        
        # Serialize node-specific properties
        # For input nodes, save their values
        if hasattr(node, 'value'):
            serialized["properties"]["value"] = node.value
        
        # For sub-graphs, save the graph reference and internal graph
        if hasattr(node, 'graph_path'):
            serialized["properties"]["graph_path"] = node.graph_path
        
        # Special handling for SubGraphNode - serialize the internal graph
        if node_type == "SubGraphNode" and hasattr(node, 'subgraph_nodes'):
            if node.subgraph_nodes:
                # Recursively serialize the subgraph
                subgraph_data = self.serialize_graph(
                    node.subgraph_nodes,
                    node.subgraph_connections
                )
                serialized["properties"]["subgraph"] = subgraph_data
                serialized["properties"]["subgraph_name"] = getattr(node, 'subgraph_name', 'SubGraph')
        
        return serialized
    
    def _deserialize_node(self, serialized_node: Dict[str, Any]) -> Any:
        """Deserialize a node from a dictionary
        
        Args:
            serialized_node: Dictionary representation of a node
            
        Returns:
            Node object
            
        Raises:
            ValueError: If node type is not found in registry
        """
        node_type = serialized_node.get("type")
        x = serialized_node.get("x", 0)
        y = serialized_node.get("y", 0)
        title = serialized_node.get("title")
        properties = serialized_node.get("properties", {})
        
        # Find the node factory function
        factory = None
        for registry_name, factory_func in self.node_registry.items():
            # Check if the registry name corresponds to this node type
            # This works because most node names in registry match the class name
            # For special cases, we handle them explicitly below
            if registry_name == node_type:
                factory = factory_func
                break
        
        if factory is None:
            # Try to find by matching class name patterns
            factory = self._find_node_factory_by_type(node_type)
        
        if factory is None:
            raise ValueError(f"Unknown node type: {node_type}")
        
        # Create the node
        node = factory((x, y))
        
        # Restore title if provided (and not for SubGraphNode, which sets it specially)
        if title and node_type != "SubGraphNode":
            node.title = title
        
        # Restore node-specific properties
        if "value" in properties and hasattr(node, 'value'):
            node.value = properties["value"]
        
        # Special handling for SubGraphNode - restore internal graph
        if node_type == "SubGraphNode" and "subgraph" in properties:
            subgraph_data = properties["subgraph"]
            subgraph_name = properties.get("subgraph_name", "SubGraph")
            
            try:
                # Deserialize the internal graph
                subgraph_nodes, subgraph_connections = self.deserialize_graph(subgraph_data)
                node.subgraph_nodes = subgraph_nodes
                node.subgraph_connections = subgraph_connections
                node.subgraph_name = subgraph_name
                node.title = subgraph_name
                # If the node exposes a rebuild helper, call it so sockets are created
                if hasattr(node, '_rebuild_interfaces'):
                    try:
                        node._rebuild_interfaces()
                    except Exception:
                        # Don't fail deserialization if rebuild fails
                        pass
            except Exception as e:
                # Log warning but don't fail - SubGraphNode can function with empty graph
                print(f"Warning: Failed to deserialize subgraph: {e}")
        
        # Restore position (in case factory placed it elsewhere)
        node.rect.x = x
        node.rect.y = y
        
        return node
    
    def _find_node_factory_by_type(self, node_type: str) -> Optional[callable]:
        """Find a node factory by matching the class name
        
        Args:
            node_type: The class name of the node
            
        Returns:
            Factory function if found, None otherwise
        """
        if self.node_registry is None:
            return None
        
        # Special mapping for GUI nodes: GuiWindowNode -> "GUI Window"
        gui_node_mapping = {
            "GuiWindowNode": "GUI Window",
            "GuiLabelNode": "GUI Label",
            "GuiButtonNode": "GUI Button",
            "GuiEntryNode": "GUI Entry",
            "GuiTextNode": "GUI Text",
            "GuiComboboxNode": "GUI Combobox",
            "GuiSpinboxNode": "GUI Spinbox",
            "GuiCheckboxNode": "GUI Checkbox",
            "GuiRadioButtonNode": "GUI RadioButton",
            "GuiSliderNode": "GUI Slider",
            "GuiFrameNode": "GUI Frame",
            "GuiProgressBarNode": "GUI ProgressBar",
            "GuiMessageBoxNode": "GUI MessageBox",
            "GuiFileDialogNode": "GUI FileDialog",
            "GuiStyleNode": "GUI Style",
            "GuiPackLayoutNode": "GUI Pack Layout",
            "GuiGridLayoutNode": "GUI Grid Layout",
            "GuiPlaceLayoutNode": "GUI Place Layout",
            "GuiListboxNode": "GUI Listbox",
            "GuiDataTableNode": "GUI DataTable",
            "GuiBindVariableNode": "GUI Bind Variable",
            "GuiFormNode": "GUI Form",
            "GuiNotebookNode": "GUI Notebook",
            "GuiCanvasNode": "GUI Canvas",
            "GuiCanvasDrawNode": "GUI Canvas Draw",
            "GuiCanvasImageNode": "GUI Canvas Image",
            "GuiKeyboardInputNode": "GUI Keyboard Input",
            "GuiMouseInputNode": "GUI Mouse Input",
            "GuiTimerNode": "GUI Timer",
            "GuiThemeNode": "GUI Theme",
            "GuiColorDialogNode": "GUI Color Dialog",
            "GuiMainLoopNode": "GUI Main Loop",
            "GuiTooltipNode": "GUI Tooltip",
            "GuiMaskedInputNode": "GUI Masked Input",
            "GuiFormExportNode": "GUI Form Export",
            "GuiAccessibilityNode": "GUI Accessibility",
            "GuiAutocompleteEntryNode": "GUI Autocomplete Entry",
            "GuiFormValidatorAdvancedNode": "GUI Form Validator Advanced",
            "GuiFormStepperNode": "GUI Form Stepper",
            "GuiFormHistoryNode": "GUI Form History",
            "GuiAutoFormNode": "GUI Auto Form",
            "GuiTagInputNode": "GUI Tag Input",
            "GuiSearchBoxNode": "GUI Search Box",
            "GuiResponsiveLayoutNode": "GUI Responsive Layout",
            "GuiFlexBoxNode": "GUI FlexBox",
            "GuiResponsiveTableNode": "GUI Responsive Table",
            "GuiSplitPaneNode": "GUI Split Pane",
            "GuiOverlayNode": "GUI Overlay",
            "GuiAspectRatioNode": "GUI Aspect Ratio",
        }
        
        # Special mapping for Slider nodes
        slider_node_mapping = {
            "SliderFloatNode": "Slider Float",
            "SliderIntegerNode": "Slider Integer",
        }
        
        # Check GUI node mapping first
        if node_type in gui_node_mapping:
            registry_key = gui_node_mapping[node_type]
            if registry_key in self.node_registry:
                return self.node_registry[registry_key]
        
        # Check slider node mapping
        if node_type in slider_node_mapping:
            registry_key = slider_node_mapping[node_type]
            if registry_key in self.node_registry:
                return self.node_registry[registry_key]
        
        # For nodes like "IntegerNode", try "Integer"
        # For nodes like "AddNode", try "Add"
        # Remove "Node" suffix and search
        if node_type.endswith("Node"):
            base_name = node_type[:-4]  # Remove "Node" suffix
            
            # Try exact match first
            for registry_name, factory_func in self.node_registry.items():
                if registry_name == base_name:
                    return factory_func
            
            # Try to convert CamelCase to space-separated words
            # e.g., FullDivideNode -> Full Divide
            import re
            # Insert space before capital letters (except the first one)
            spaced_name = re.sub(r'([A-Z])', r' \1', base_name).strip()
            
            for registry_name, factory_func in self.node_registry.items():
                if registry_name == spaced_name:
                    return factory_func
        
        return None
    
    def _serialize_connection(self, connection: Dict, node_id_map: Dict) -> Dict[str, Any]:
        """Serialize a single connection to a dictionary
        
        Args:
            connection: Connection dictionary
            node_id_map: Mapping from node object id to serialization index
            
        Returns:
            Dictionary representation of the connection
        """
        source_node = connection['source_node']
        target_node = connection['target_node']
        source_socket = connection['source_socket']
        target_socket = connection['target_socket']
        
        return {
            "source_node_idx": node_id_map[source_node.id],
            "source_socket_name": source_socket['name'],
            "target_node_idx": node_id_map[target_node.id],
            "target_socket_name": target_socket['name']
        }
    
    def _deserialize_connection(self, serialized_conn: Dict, node_id_map: Dict) -> Dict[str, Any]:
        """Deserialize a connection from a dictionary
        
        Args:
            serialized_conn: Dictionary representation of a connection
            node_id_map: Mapping from serialization index to node objects
            
        Returns:
            Connection dictionary
        """
        source_node_idx = serialized_conn['source_node_idx']
        target_node_idx = serialized_conn['target_node_idx']
        
        source_node = node_id_map[source_node_idx]
        target_node = node_id_map[target_node_idx]
        
        source_socket_name = serialized_conn['source_socket_name']
        target_socket_name = serialized_conn['target_socket_name']
        
        # Find the actual socket objects
        source_socket = None
        for sock in source_node.output_sockets:
            if sock['name'] == source_socket_name:
                source_socket = sock
                break
        
        target_socket = None
        for sock in target_node.input_sockets:
            if sock['name'] == target_socket_name:
                target_socket = sock
                break
        
        if source_socket is None:
            raise ValueError(
                f"Source socket '{source_socket_name}' not found in node "
                f"{source_node.__class__.__name__}"
            )
        
        if target_socket is None:
            raise ValueError(
                f"Target socket '{target_socket_name}' not found in node "
                f"{target_node.__class__.__name__}"
            )
        
        connection = {
            "source_node": source_node,
            "source_socket": source_socket,
            "target_node": target_node,
            "target_socket": target_socket
        }
        
        # CRITICAL: Set the connection reference on the target socket
        # This allows nodes to read input values via _get_input_value()
        target_socket['connection'] = connection
        
        return connection
    
    def save_graph(self, nodes: List[Any], connections: List[Dict], 
                   filename: str) -> str:
        """Save a graph to a JSON file
        
        Args:
            nodes: List of nodes in the graph
            connections: List of connections in the graph
            filename: Name of the file to save to (without path)
            
        Returns:
            Full path to the saved file
        """
        graph_dict = self.serialize_graph(nodes, connections)
        filepath = os.path.join(self.graphs_directory, filename)
        
        # Ensure .json extension
        if not filepath.endswith('.json'):
            filepath += '.json'
        
        with open(filepath, 'w') as f:
            json.dump(graph_dict, f, indent=2)
        
        return filepath
    
    def load_graph(self, filename: str) -> Tuple[List[Any], List[Dict]]:
        """Load a graph from a JSON file
        
        Args:
            filename: Name of the file to load from (without path)
            
        Returns:
            Tuple of (nodes list, connections list)
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is invalid
        """
        filepath = os.path.join(self.graphs_directory, filename)
        
        # Ensure .json extension
        if not filepath.endswith('.json'):
            filepath += '.json'
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Graph file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            graph_dict = json.load(f)
        
        return self.deserialize_graph(graph_dict)
    
    def list_saved_graphs(self) -> List[str]:
        """List all saved graph files
        
        Returns:
            List of graph filenames (without .json extension)
        """
        if not os.path.exists(self.graphs_directory):
            return []
        
        graphs = []
        for filename in os.listdir(self.graphs_directory):
            if filename.endswith('.json'):
                # Remove .json extension for display
                graphs.append(filename[:-5])
        
        return sorted(graphs)
    
    def delete_graph(self, filename: str) -> bool:
        """Delete a saved graph file
        
        Args:
            filename: Name of the file to delete (without path)
            
        Returns:
            True if deleted successfully, False if file didn't exist
        """
        filepath = os.path.join(self.graphs_directory, filename)
        
        if not filepath.endswith('.json'):
            filepath += '.json'
        
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        
        return False
    
    def export_graph(self, nodes: List[Any], connections: List[Dict], 
                     filepath: str) -> str:
        """Export a graph to an arbitrary location
        
        Args:
            nodes: List of nodes in the graph
            connections: List of connections in the graph
            filepath: Full path where to save the graph
            
        Returns:
            Full path to the exported file
        """
        graph_dict = self.serialize_graph(nodes, connections)
        
        # Ensure .json extension
        if not filepath.endswith('.json'):
            filepath += '.json'
        
        # Create directories if needed
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(graph_dict, f, indent=2)
        
        return filepath
    
    def import_graph(self, filepath: str) -> Tuple[List[Any], List[Dict]]:
        """Import a graph from an arbitrary location
        
        Args:
            filepath: Full path to the graph file
            
        Returns:
            Tuple of (nodes list, connections list)
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is invalid
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Graph file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            graph_dict = json.load(f)
        
        return self.deserialize_graph(graph_dict)
    
    def save_graph_to_path(self, nodes: List[Any], connections: List[Dict], 
                           filepath: str) -> str:
        """Save a graph to a specific file path (convenience method)
        
        Args:
            nodes: List of nodes in the graph
            connections: List of connections in the graph
            filepath: Full path where to save the graph
            
        Returns:
            Full path to the saved file
        """
        return self.export_graph(nodes, connections, filepath)
    
    def load_graph_from_path(self, filepath: str) -> Tuple[List[Any], List[Dict]]:
        """Load a graph from a specific file path (convenience method)
        
        Args:
            filepath: Full path to the graph file
            
        Returns:
            Tuple of (nodes list, connections list)
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is invalid
        """
        return self.import_graph(filepath)
