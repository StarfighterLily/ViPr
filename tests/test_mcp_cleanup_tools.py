"""Tests for MCP server cleanup and reset tools."""
import pytest
from mcp_server.session import GraphSession
from nodes.arithmetic_nodes import AddNode
from nodes.input_nodes import IntegerNode
from nodes.output_nodes import DisplayNode


def test_clear_graph():
    """Test clearing all nodes and connections."""
    session = GraphSession()
    
    # Create some nodes
    node1 = IntegerNode(0, 0)
    node1.id = "node1"
    node2 = IntegerNode(100, 0)
    node2.id = "node2"
    add_node = AddNode(200, 0)
    add_node.id = "add"
    
    session.nodes = [node1, node2, add_node]
    session.connections = [
        {
            "source_node": node1,
            "source_socket": node1.output_sockets[0],
            "target_node": add_node,
            "target_socket": add_node.input_sockets[0],
        }
    ]
    session.active_graph = "test.json"
    
    # Clear the graph
    result = session.clear_graph()
    
    assert result["success"] is True
    assert result["cleared_nodes"] == 3
    assert result["cleared_connections"] == 1
    assert result["previous_graph"] == "test.json"
    assert len(session.nodes) == 0
    assert len(session.connections) == 0
    assert session.active_graph is None


def test_clear_connections():
    """Test clearing connections while preserving nodes."""
    session = GraphSession()
    
    # Create some nodes
    node1 = IntegerNode(0, 0)
    node1.id = "node1"
    node2 = IntegerNode(100, 0)
    node2.id = "node2"
    add_node = AddNode(200, 0)
    add_node.id = "add"
    
    session.nodes = [node1, node2, add_node]
    session.connections = [
        {
            "source_node": node1,
            "source_socket": node1.output_sockets[0],
            "target_node": add_node,
            "target_socket": add_node.input_sockets[0],
        },
        {
            "source_node": node2,
            "source_socket": node2.output_sockets[0],
            "target_node": add_node,
            "target_socket": add_node.input_sockets[1],
        }
    ]
    add_node.input_sockets[0]["connection"] = session.connections[0]
    add_node.input_sockets[1]["connection"] = session.connections[1]
    session.active_graph = "test.json"
    
    # Clear connections
    result = session.clear_connections()
    
    assert result["success"] is True
    assert result["cleared_connections"] == 2
    assert result["node_count"] == 3
    assert len(session.nodes) == 3  # Nodes preserved
    assert len(session.connections) == 0  # Connections cleared
    # Check that socket connections are cleared
    assert add_node.input_sockets[0]["connection"] is None
    assert add_node.input_sockets[1]["connection"] is None


def test_clear_connections_requires_graph():
    """Test that clear_connections requires a loaded graph."""
    session = GraphSession()
    
    with pytest.raises(ValueError, match="No graph loaded"):
        session.clear_connections()


def test_new_graph():
    """Test creating a new empty graph."""
    session = GraphSession()
    
    # Set up some existing state
    node1 = IntegerNode(0, 0)
    node1.id = "node1"
    session.nodes = [node1]
    session.active_graph = "old.json"
    
    # Create new graph
    result = session.new_graph()
    
    assert result["success"] is True
    assert result["cleared_nodes"] == 1
    assert result["previous_graph"] == "old.json"
    assert result["active_graph"] == "untitled.json"
    assert len(session.nodes) == 0
    assert len(session.connections) == 0
    assert session.active_graph == "untitled.json"


def test_reinitialize_session():
    """Test reinitializing the entire session."""
    session = GraphSession()
    
    # Set up some existing state
    node1 = IntegerNode(0, 0)
    node1.id = "node1"
    node2 = AddNode(100, 0)
    node2.id = "add"
    session.nodes = [node1, node2]
    session.connections = [
        {
            "source_node": node1,
            "source_socket": node1.output_sockets[0],
            "target_node": node2,
            "target_socket": node2.input_sockets[0],
        }
    ]
    session.active_graph = "test.json"
    
    # Add some dirty state to the engine
    session.engine.dirty_nodes.add("node1")
    session.engine.execution_order_valid = False
    
    # Reinitialize
    result = session.reinitialize_session()
    
    assert result["success"] is True
    assert result["cleared_nodes"] == 2
    assert result["cleared_connections"] == 1
    assert result["previous_graph"] == "test.json"
    assert len(session.nodes) == 0
    assert len(session.connections) == 0
    assert session.active_graph is None
    # Verify engine is fresh
    assert len(session.engine.dirty_nodes) == 0
    assert len(session.engine.change_detector.node_hashes) == 0


def test_clear_graph_when_empty():
    """Test clearing an already empty graph."""
    session = GraphSession()
    
    result = session.clear_graph()
    
    assert result["success"] is True
    assert result["cleared_nodes"] == 0
    assert result["cleared_connections"] == 0
    assert result["previous_graph"] is None
