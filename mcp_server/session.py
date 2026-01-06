"""Stateful helpers for the ViPr MCP server.

This module keeps a single GraphSession that can load graphs, run them
headlessly with the ExecutionEngine, export/share them, and generate
visual snapshots for inspection.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

from execution.engine import ExecutionEngine
from execution.serialization import GraphSerializer
from execution.code_generator import CodeGenerator
from nodes.registry import NODE_REGISTRY, CATEGORIZED_NODE_REGISTRY
from type_system import TypedValue


@dataclass
class SnapshotResult:
    path: Optional[str]
    width: int
    height: int
    image_base64: str


class GraphSession:
    """Manage a single in-memory graph for MCP clients."""

    def __init__(self, graphs_directory: str = "graphs"):
        self.graphs_directory = graphs_directory
        self.serializer = GraphSerializer()
        self.serializer.graphs_directory = graphs_directory
        # Ensure the directory exists after overriding the default
        self.serializer._ensure_graphs_directory()
        self.serializer.set_node_registry(NODE_REGISTRY)
        self.engine = ExecutionEngine()
        self.nodes: List[Any] = []
        self.connections: List[Dict[str, Any]] = []
        self.active_graph: Optional[str] = None

    # ----------------------------
    # Graph management helpers
    # ----------------------------
    def list_graphs(self) -> List[str]:
        graphs = self.serializer.list_saved_graphs()
        return sorted(graphs)

    def load_graph(self, filename: str) -> Dict[str, Any]:
        nodes, connections = self.serializer.load_graph(filename)
        self.nodes = nodes
        self.connections = self._rebuild_connections(connections)
        self.active_graph = filename if filename.endswith(".json") else f"{filename}.json"
        self._mark_all_dirty()
        return self.describe_graph()

    def describe_graph(self) -> Dict[str, Any]:
        return {
            "active_graph": self.active_graph,
            "node_count": len(self.nodes),
            "connection_count": len(self.connections),
            "nodes": [
                {
                    "id": node.id,
                    "title": getattr(node, "title", node.__class__.__name__),
                    "type": node.__class__.__name__,
                    "inputs": [sock.get("name") for sock in getattr(node, "input_sockets", [])],
                    "outputs": [sock.get("name") for sock in getattr(node, "output_sockets", [])],
                }
                for node in self.nodes
            ],
        }

    def export_graph(self) -> str:
        """Return the active graph as a pretty JSON string for sharing."""
        if not self.nodes:
            raise ValueError("No graph loaded")
        graph_dict = self.serializer.serialize_graph(self.nodes, self.connections)
        return json.dumps(graph_dict, indent=2)

    def save_graph(self, filename: str) -> str:
        if not self.nodes:
            raise ValueError("No graph loaded")
        safe_name = filename if filename.endswith(".json") else f"{filename}.json"
        return self.serializer.save_graph(self.nodes, self.connections, safe_name)

    # ----------------------------
    # Execution helpers
    # ----------------------------
    def run_graph(
        self,
        input_overrides: Optional[Dict[str, Any]] = None,
        max_iterations: int = 100,
        convergence_epsilon: float = 1e-6,
    ) -> Dict[str, Any]:
        if not self.nodes:
            raise ValueError("No graph loaded")

        applied_overrides = self._apply_overrides(input_overrides or {})
        self._mark_all_dirty()
        success, error_msg, error_node = self.engine.execute(
            self.nodes,
            self.connections,
            force_rebuild=True,
            max_iterations=max_iterations,
            convergence_epsilon=convergence_epsilon,
        )

        outputs = self._collect_outputs()
        response: Dict[str, Any] = {
            "success": success,
            "applied_overrides": applied_overrides,
            "outputs": outputs,
        }

        if not success:
            response.update(
                {
                    "error": error_msg,
                    "error_node": getattr(error_node, "title", None),
                }
            )

        return response

    # ----------------------------
    # Cleanup & validation
    # ----------------------------
    def cleanup_graph(self) -> Dict[str, Any]:
        if not self.nodes:
            raise ValueError("No graph loaded")
        before = len(self.connections)
        self.connections = self._rebuild_connections(self.connections)
        after = len(self.connections)
        return {
            "active_graph": self.active_graph,
            "removed_connections": before - after,
            "connection_count": after,
        }

    def clear_graph(self) -> Dict[str, Any]:
        """Clear all nodes and connections from the active graph."""
        node_count = len(self.nodes)
        connection_count = len(self.connections)
        previous_graph = self.active_graph
        
        self.nodes = []
        self.connections = []
        self.active_graph = None
        self.engine.dirty_nodes.clear()
        self.engine.change_detector.clear()
        self.engine.execution_order_valid = False
        
        return {
            "success": True,
            "previous_graph": previous_graph,
            "cleared_nodes": node_count,
            "cleared_connections": connection_count,
            "message": "All nodes and connections cleared"
        }

    def clear_connections(self) -> Dict[str, Any]:
        """Clear all connections while keeping nodes."""
        if not self.nodes:
            raise ValueError("No graph loaded")
        
        connection_count = len(self.connections)
        self.connections = []
        
        # Clear connection references from input sockets
        for node in self.nodes:
            for socket in getattr(node, "input_sockets", []):
                socket["connection"] = None
        
        self._mark_all_dirty()
        
        return {
            "success": True,
            "active_graph": self.active_graph,
            "node_count": len(self.nodes),
            "cleared_connections": connection_count,
            "message": "All connections cleared, nodes preserved"
        }

    def new_graph(self) -> Dict[str, Any]:
        """Create a new empty graph, clearing existing state."""
        previous_graph = self.active_graph
        node_count = len(self.nodes)
        connection_count = len(self.connections)
        
        self.nodes = []
        self.connections = []
        self.active_graph = "untitled.json"
        self.engine.dirty_nodes.clear()
        self.engine.change_detector.clear()
        self.engine.execution_order_valid = False
        
        return {
            "success": True,
            "previous_graph": previous_graph,
            "cleared_nodes": node_count,
            "cleared_connections": connection_count,
            "active_graph": self.active_graph,
            "message": "New empty graph created"
        }

    def reinitialize_session(self) -> Dict[str, Any]:
        """Reset the entire session to a fresh state."""
        previous_graph = self.active_graph
        node_count = len(self.nodes)
        connection_count = len(self.connections)
        
        # Clear all state
        self.nodes = []
        self.connections = []
        self.active_graph = None
        
        # Reinitialize engine
        self.engine = ExecutionEngine()
        
        return {
            "success": True,
            "previous_graph": previous_graph,
            "cleared_nodes": node_count,
            "cleared_connections": connection_count,
            "message": "Session reinitialized to fresh state"
        }

    # ----------------------------
    # Visualization
    # ----------------------------
    def snapshot_graph(self, output_path: Optional[str] = None) -> SnapshotResult:
        if not self.nodes:
            raise ValueError("No graph loaded")

        # Expand bounds to include all nodes
        min_x = min(node.rect.left for node in self.nodes)
        min_y = min(node.rect.top for node in self.nodes)
        max_x = max(node.rect.right for node in self.nodes)
        max_y = max(node.rect.bottom for node in self.nodes)
        margin = 40
        width = max(1, int(max_x - min_x) + margin * 2)
        height = max(1, int(max_y - min_y) + margin * 2)

        image = Image.new("RGB", (width, height), (28, 32, 38))
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()

        # Draw connections first
        for conn in self.connections:
            sx, sy = conn["source_socket"].get("pos", (0, 0))
            tx, ty = conn["target_socket"].get("pos", (0, 0))
            draw.line(
                [
                    (sx - min_x + margin, sy - min_y + margin),
                    (tx - min_x + margin, ty - min_y + margin),
                ],
                fill=(120, 132, 160),
                width=2,
            )

        # Draw nodes on top
        for node in self.nodes:
            x = node.rect.left - min_x + margin
            y = node.rect.top - min_y + margin
            w = node.rect.width
            h = node.rect.height
            draw.rounded_rectangle(
                [(x, y), (x + w, y + h)],
                radius=8,
                fill=(48, 58, 78),
                outline=(150, 168, 200),
                width=2,
            )
            title = getattr(node, "title", node.__class__.__name__)
            draw.text((x + 8, y + 6), title, fill=(238, 242, 255), font=font)

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")

        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(buffer.getvalue())

        return SnapshotResult(
            path=output_path,
            width=width,
            height=height,
            image_base64=encoded,
        )

    # ----------------------------
    # Internals
    # ----------------------------
    def _mark_all_dirty(self) -> None:
        self.engine.dirty_nodes = {node.id for node in self.nodes}
        self.engine.change_detector.clear()
        self.engine.execution_order_valid = False

    def _apply_overrides(self, overrides: Dict[str, Any]) -> Dict[str, Any]:
        applied: Dict[str, Any] = {}
        if not overrides:
            return applied

        for node in self.nodes:
            if not hasattr(node, "value"):
                continue
            title_key = str(getattr(node, "title", ""))
            node_id_key = str(node.id)
            if title_key in overrides:
                node.value = overrides[title_key]
                applied[title_key] = overrides[title_key]
            elif node_id_key in overrides:
                node.value = overrides[node_id_key]
                applied[node_id_key] = overrides[node_id_key]
        return applied

    def _collect_outputs(self) -> Dict[str, Any]:
        results: Dict[str, Any] = {}
        for node in self.nodes:
            node_outputs = {}
            for socket in getattr(node, "output_sockets", []):
                name = socket.get("name")
                value = node.values.get(name)
                node_outputs[name] = self._serialize_value(value)
            results[getattr(node, "title", node.__class__.__name__)] = node_outputs
        return results

    def _serialize_value(self, value: Any) -> Any:
        if isinstance(value, TypedValue):
            payload = {
                "type": getattr(value.type, "name", type(value.type).__name__),
                "is_error": value.is_error(),
                "value": self._json_safe(value.value),
            }
            return payload
        return self._json_safe(value)

    def _json_safe(self, value: Any) -> Any:
        if value is None or isinstance(value, (bool, int, float, str)):
            return value
        if isinstance(value, dict):
            return {str(k): self._json_safe(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [self._json_safe(v) for v in value]
        if hasattr(value, "tolist"):
            try:
                return value.tolist()
            except Exception:
                pass
        return repr(value)

    def _rebuild_connections(self, connections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        node_set = {node.id: node for node in self.nodes}
        cleaned: List[Dict[str, Any]] = []
        for conn in connections:
            source_node = conn.get("source_node")
            target_node = conn.get("target_node")
            if not source_node or not target_node:
                continue
            if source_node.id not in node_set or target_node.id not in node_set:
                continue
            source_socket = conn.get("source_socket")
            target_socket = conn.get("target_socket")
            if not source_socket or not target_socket:
                continue
            target_socket["connection"] = conn
            cleaned.append(conn)
        return cleaned

    # ----------------------------
    # Node Management
    # ----------------------------
    def create_node(
        self,
        node_type: str,
        title: Optional[str] = None,
        x: float = 100,
        y: float = 100,
        properties: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a new node and add it to the active graph.
        
        Args:
            node_type: Node type name from registry (e.g., "Integer", "Add") or class name (e.g., "IntegerNode", "AddNode")
            title: Custom title for the node (optional)
            x: X position
            y: Y position
            properties: Dictionary of properties to set on the node
        """
        # Try direct lookup first
        if node_type in NODE_REGISTRY:
            node_factory = NODE_REGISTRY[node_type]
        else:
            # Try stripping "Node" suffix for class names
            if node_type.endswith("Node"):
                # Try to find by removing "Node" suffix
                base_name = node_type[:-4]  # Remove "Node"
                # Search for matching registry entry
                found = None
                for key in NODE_REGISTRY.keys():
                    if key.replace(" ", "").lower() == base_name.lower():
                        found = key
                        break
                if found:
                    node_factory = NODE_REGISTRY[found]
                else:
                    raise ValueError(f"Unknown node type: {node_type}. Use list_node_types to see available types.")
            else:
                raise ValueError(f"Unknown node type: {node_type}. Use list_node_types to see available types.")
        
        # Create node instance
        node = node_factory((int(x), int(y)))
        
        # Set position
        node.rect.x = int(x)
        node.rect.y = int(y)
        
        # Set custom title if provided
        if title:
            node.title = title
        
        # Apply properties if provided
        if properties:
            for key, value in properties.items():
                if hasattr(node, key):
                    setattr(node, key, value)
        
        # Add to graph
        self.nodes.append(node)
        self._mark_all_dirty()
        
        return {
            "success": True,
            "node_id": str(node.id),
            "title": node.title,
            "type": node.__class__.__name__,
            "position": {"x": node.rect.x, "y": node.rect.y},
        }
    
    def delete_node(
        self,
        node_id: Optional[str] = None,
        node_title: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Remove a node and its connections from the active graph."""
        if not node_id and not node_title:
            raise ValueError("Must provide either node_id or node_title")
        
        # Find the node
        target_node = None
        for node in self.nodes:
            if node_id and str(node.id) == node_id:
                target_node = node
                break
            if node_title and getattr(node, "title", "") == node_title:
                target_node = node
                break
        
        if not target_node:
            raise ValueError(f"Node not found: {node_id or node_title}")
        
        # Remove connections involving this node
        removed_connections = 0
        self.connections = [
            conn for conn in self.connections
            if conn.get("source_node") != target_node and conn.get("target_node") != target_node
        ]
        
        # Remove the node
        self.nodes.remove(target_node)
        self._mark_all_dirty()
        
        return {
            "success": True,
            "removed_node_id": str(target_node.id),
            "removed_connections": removed_connections,
            "remaining_nodes": len(self.nodes),
        }
    
    def update_node(
        self,
        node_id: Optional[str] = None,
        node_title: Optional[str] = None,
        new_title: Optional[str] = None,
        x: Optional[float] = None,
        y: Optional[float] = None,
        properties: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Update properties of an existing node."""
        if not node_id and not node_title:
            raise ValueError("Must provide either node_id or node_title")
        
        # Find the node
        target_node = None
        for node in self.nodes:
            if node_id and str(node.id) == node_id:
                target_node = node
                break
            if node_title and getattr(node, "title", "") == node_title:
                target_node = node
                break
        
        if not target_node:
            raise ValueError(f"Node not found: {node_id or node_title}")
        
        # Apply updates
        updated_fields = []
        
        if new_title is not None:
            target_node.title = new_title
            updated_fields.append("title")
        
        if x is not None:
            target_node.rect.x = int(x)
            updated_fields.append("x")
        
        if y is not None:
            target_node.rect.y = int(y)
            updated_fields.append("y")
        
        if properties:
            for key, value in properties.items():
                if hasattr(target_node, key):
                    setattr(target_node, key, value)
                    updated_fields.append(key)
        
        self._mark_all_dirty()
        
        return {
            "success": True,
            "node_id": str(target_node.id),
            "updated_fields": updated_fields,
        }
    
    def query_nodes(
        self,
        node_type: Optional[str] = None,
        title_pattern: Optional[str] = None,
        has_property: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Search for nodes matching criteria."""
        matching_nodes = []
        
        for node in self.nodes:
            # Filter by type
            if node_type and node.__class__.__name__ != node_type:
                continue
            
            # Filter by title pattern
            if title_pattern:
                title = getattr(node, "title", "")
                if not re.search(title_pattern, title, re.IGNORECASE):
                    continue
            
            # Filter by property existence
            if has_property and not hasattr(node, has_property):
                continue
            
            # Node matches all criteria
            matching_nodes.append({
                "node_id": str(node.id),
                "title": getattr(node, "title", node.__class__.__name__),
                "type": node.__class__.__name__,
                "position": {"x": node.rect.x, "y": node.rect.y},
                "inputs": [sock.get("name") for sock in getattr(node, "input_sockets", [])],
                "outputs": [sock.get("name") for sock in getattr(node, "output_sockets", [])],
            })
        
        return {
            "success": True,
            "count": len(matching_nodes),
            "nodes": matching_nodes,
        }
    
    # ----------------------------
    # Connection Management
    # ----------------------------
    def connect_nodes(
        self,
        source_node_id: Optional[str] = None,
        source_node_title: Optional[str] = None,
        source_socket: Optional[str] = None,
        target_node_id: Optional[str] = None,
        target_node_title: Optional[str] = None,
        target_socket: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a connection between two nodes."""
        # Find source node
        source_node = None
        for node in self.nodes:
            if source_node_id and str(node.id) == source_node_id:
                source_node = node
                break
            if source_node_title and getattr(node, "title", "") == source_node_title:
                source_node = node
                break
        
        if not source_node:
            raise ValueError(f"Source node not found: {source_node_id or source_node_title}")
        
        # Find target node
        target_node = None
        for node in self.nodes:
            if target_node_id and str(node.id) == target_node_id:
                target_node = node
                break
            if target_node_title and getattr(node, "title", "") == target_node_title:
                target_node = node
                break
        
        if not target_node:
            raise ValueError(f"Target node not found: {target_node_id or target_node_title}")
        
        # Find sockets
        source_sock = None
        for sock in getattr(source_node, "output_sockets", []):
            if source_socket:
                if sock.get("name") == source_socket:
                    source_sock = sock
                    break
            else:
                source_sock = sock
                break
        
        if not source_sock:
            raise ValueError(f"Source socket not found: {source_socket}")
        
        target_sock = None
        for sock in getattr(target_node, "input_sockets", []):
            if target_socket:
                if sock.get("name") == target_socket:
                    target_sock = sock
                    break
            else:
                target_sock = sock
                break
        
        if not target_sock:
            raise ValueError(f"Target socket not found: {target_socket}")
        
        # Check type compatibility
        source_types = source_sock.get("output_types", [])
        target_types = target_sock.get("accepted_types", [])
        
        # Create connection
        connection = {
            "source_node": source_node,
            "source_socket": source_sock,
            "target_node": target_node,
            "target_socket": target_sock,
        }
        
        # Remove any existing connection to this input
        self.connections = [
            conn for conn in self.connections
            if conn.get("target_socket") != target_sock
        ]
        
        # Add new connection
        self.connections.append(connection)
        target_sock["connection"] = connection
        
        self._mark_all_dirty()
        
        return {
            "success": True,
            "source_node": getattr(source_node, "title", source_node.__class__.__name__),
            "source_socket": source_sock.get("name"),
            "target_node": getattr(target_node, "title", target_node.__class__.__name__),
            "target_socket": target_sock.get("name"),
        }
    
    # ----------------------------
    # Code Generation
    # ----------------------------
    def generate_code(self, include_imports: bool = True) -> str:
        """Generate standalone Python code from the active graph."""
        if not self.nodes:
            raise ValueError("No graph loaded")
        
        # Convert connections to the format expected by CodeGenerator
        converted_connections = []
        for conn in self.connections:
            source_node = conn.get("source_node")
            target_node = conn.get("target_node")
            source_socket = conn.get("source_socket")
            target_socket = conn.get("target_socket")
            
            if not all([source_node, target_node, source_socket, target_socket]):
                continue
            
            # Find socket indices
            source_socket_idx = None
            for idx, sock in enumerate(getattr(source_node, "output_sockets", [])):
                if sock == source_socket:
                    source_socket_idx = idx
                    break
            
            target_socket_idx = None
            for idx, sock in enumerate(getattr(target_node, "input_sockets", [])):
                if sock == target_socket:
                    target_socket_idx = idx
                    break
            
            if source_socket_idx is not None and target_socket_idx is not None:
                converted_connections.append({
                    "from_node": id(source_node),
                    "to_node": id(target_node),
                    "from_socket": source_socket_idx,
                    "to_socket": target_socket_idx,
                })
        
        generator = CodeGenerator(self.nodes, converted_connections)
        code = generator.generate()
        
        return code
    
    # ----------------------------
    # Validation
    # ----------------------------
    def validate_graph(self) -> Dict[str, Any]:
        """Validate the active graph for structural and type errors."""
        if not self.nodes:
            raise ValueError("No graph loaded")
        
        errors = []
        warnings = []
        
        # Check for disconnected input sockets
        for node in self.nodes:
            for sock in getattr(node, "input_sockets", []):
                if not sock.get("connection"):
                    # Check if this node type requires inputs
                    node_class = node.__class__.__name__
                    if node_class not in ["IntegerNode", "FloatNode", "StringNode", "CommentNode"]:
                        warnings.append({
                            "type": "disconnected_input",
                            "node": getattr(node, "title", node_class),
                            "socket": sock.get("name"),
                        })
        
        # Check for type compatibility issues
        for conn in self.connections:
            source_sock = conn.get("source_socket")
            target_sock = conn.get("target_socket")
            
            if source_sock and target_sock:
                source_types = source_sock.get("output_types", [])
                target_types = target_sock.get("accepted_types", [])
                
                # Check if types are compatible
                compatible = False
                for s_type in source_types:
                    for t_type in target_types:
                        if s_type.__class__.__name__ == t_type.__class__.__name__:
                            compatible = True
                            break
                        if t_type.__class__.__name__ == "AnyType":
                            compatible = True
                            break
                    if compatible:
                        break
                
                if not compatible and source_types and target_types:
                    source_node = conn.get("source_node")
                    target_node = conn.get("target_node")
                    errors.append({
                        "type": "type_mismatch",
                        "source_node": getattr(source_node, "title", "Unknown"),
                        "source_socket": source_sock.get("name"),
                        "source_types": [t.__class__.__name__ for t in source_types],
                        "target_node": getattr(target_node, "title", "Unknown"),
                        "target_socket": target_sock.get("name"),
                        "target_types": [t.__class__.__name__ for t in target_types],
                    })
        
        # Check for cycles (except through DelayNode)
        def has_cycle() -> bool:
            visited = set()
            in_path = set()
            
            def visit(node_id):
                if node_id in in_path:
                    return True
                if node_id in visited:
                    return False
                
                visited.add(node_id)
                in_path.add(node_id)
                
                # Find outgoing connections
                for conn in self.connections:
                    source_node = conn.get("source_node")
                    target_node = conn.get("target_node")
                    if source_node and source_node.id == node_id:
                        # Skip DelayNode connections in cycle detection
                        if target_node and target_node.__class__.__name__ != "DelayNode":
                            if visit(target_node.id):
                                return True
                
                in_path.remove(node_id)
                return False
            
            for node in self.nodes:
                if visit(node.id):
                    return True
            return False
        
        if has_cycle():
            errors.append({
                "type": "cycle_detected",
                "message": "Graph contains a cycle (use DelayNode to break feedback loops)",
            })
        
        return {
            "success": len(errors) == 0,
            "valid": len(errors) == 0,
            "error_count": len(errors),
            "warning_count": len(warnings),
            "errors": errors,
            "warnings": warnings,
        }
    
    # ----------------------------
    # Node Registry Query
    # ----------------------------
    def list_node_types(
        self,
        category: Optional[str] = None,
        search: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List available node types with their schemas."""
        result = {}
        
        if category:
            # Return nodes in a specific category
            if category in CATEGORIZED_NODE_REGISTRY:
                node_types = CATEGORIZED_NODE_REGISTRY[category]
                result[category] = [
                    self._get_node_schema(node_name)
                    for node_name in node_types
                    if not search or search.lower() in node_name.lower()
                ]
            else:
                return {
                    "success": False,
                    "error": f"Unknown category: {category}",
                    "available_categories": list(CATEGORIZED_NODE_REGISTRY.keys()),
                }
        else:
            # Return all nodes grouped by category
            for cat_name, node_types in CATEGORIZED_NODE_REGISTRY.items():
                filtered_nodes = [
                    self._get_node_schema(node_name)
                    for node_name in node_types
                    if not search or search.lower() in node_name.lower()
                ]
                if filtered_nodes:
                    result[cat_name] = filtered_nodes
        
        return {
            "success": True,
            "categories": result,
        }
    
    def _get_node_schema(self, node_name: str) -> Dict[str, Any]:
        """Get schema information for a node type."""
        if node_name not in NODE_REGISTRY:
            return {"name": node_name, "error": "Not found in registry"}
        
        try:
            # Create a temporary instance to inspect
            node_factory = NODE_REGISTRY[node_name]
            node = node_factory((0, 0))  # Dummy position for inspection
            
            inputs = []
            for sock in getattr(node, "input_sockets", []):
                inputs.append({
                    "name": sock.get("name"),
                    "types": [t.__class__.__name__ for t in sock.get("accepted_types", [])],
                })
            
            outputs = []
            for sock in getattr(node, "output_sockets", []):
                outputs.append({
                    "name": sock.get("name"),
                    "types": [t.__class__.__name__ for t in sock.get("output_types", [])],
                })
            
            return {
                "name": node_name,
                "title": getattr(node, "title", node_name),
                "inputs": inputs,
                "outputs": outputs,
                "description": getattr(node, "__doc__", "").strip() if hasattr(node, "__doc__") else "",
            }
        except Exception as e:
            return {
                "name": node_name,
                "error": f"Failed to inspect: {str(e)}",
            }
