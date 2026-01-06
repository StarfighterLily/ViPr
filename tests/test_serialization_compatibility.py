"""Test serialization compatibility between MCP server and main application."""
import json
import os
import tempfile
from pathlib import Path

import pytest

from mcp_server.session import GraphSession
from execution.serialization import GraphSerializer
from nodes.registry import NODE_REGISTRY
from nodes.arithmetic_nodes import AddNode
from nodes.input_nodes import IntegerNode
from nodes.output_nodes import DisplayNode


def test_mcp_to_app_serialization():
    """Test that graphs created by MCP server can be loaded by the application."""
    # Create a graph using MCP session
    session = GraphSession()
    
    # Create nodes
    result1 = session.create_node("Integer", title="Input A", x=100, y=100, properties={"value": 5})
    result2 = session.create_node("Integer", title="Input B", x=100, y=200, properties={"value": 10})
    result3 = session.create_node("Add", title="Sum", x=300, y=150)
    result4 = session.create_node("Display", title="Output", x=500, y=150)
    
    assert result1["success"]
    assert result2["success"]
    assert result3["success"]
    assert result4["success"]
    
    # Get node IDs
    node_a_id = result1["node_id"]
    node_b_id = result2["node_id"]
    node_add_id = result3["node_id"]
    node_disp_id = result4["node_id"]
    
    # Create connections
    conn1 = session.connect_nodes(
        source_node_id=node_a_id,
        source_socket="out",
        target_node_id=node_add_id,
        target_socket="A"
    )
    conn2 = session.connect_nodes(
        source_node_id=node_b_id,
        source_socket="out",
        target_node_id=node_add_id,
        target_socket="B"
    )
    conn3 = session.connect_nodes(
        source_node_id=node_add_id,
        source_socket="sum",
        target_node_id=node_disp_id,
        target_socket="in"
    )
    
    assert conn1["success"]
    assert conn2["success"]
    assert conn3["success"]
    
    # Save using MCP session
    with tempfile.TemporaryDirectory() as tmpdir:
        session.serializer.graphs_directory = tmpdir
        save_path = session.save_graph("test_graph.json")
        
        assert os.path.exists(save_path)
        
        # Load using application serializer
        app_serializer = GraphSerializer()
        app_serializer.graphs_directory = tmpdir
        app_serializer.set_node_registry(NODE_REGISTRY)
        
        nodes, connections = app_serializer.load_graph("test_graph.json")
        
        # Verify nodes loaded correctly
        assert len(nodes) == 4
        assert len(connections) == 3
        
        # Find nodes by title
        nodes_by_title = {getattr(n, "title", ""): n for n in nodes}
        
        assert "Input A" in nodes_by_title
        assert "Input B" in nodes_by_title
        assert "Sum" in nodes_by_title
        assert "Output" in nodes_by_title
        
        # Verify node types
        assert nodes_by_title["Input A"].__class__.__name__ == "IntegerNode"
        assert nodes_by_title["Input B"].__class__.__name__ == "IntegerNode"
        assert nodes_by_title["Sum"].__class__.__name__ == "AddNode"
        assert nodes_by_title["Output"].__class__.__name__ == "DisplayNode"
        
        # Verify node values
        assert nodes_by_title["Input A"].value == 5
        assert nodes_by_title["Input B"].value == 10
        
        # Verify connections are valid
        for conn in connections:
            assert "source_node" in conn
            assert "target_node" in conn
            assert "source_socket" in conn
            assert "target_socket" in conn
            assert conn["source_node"] in nodes
            assert conn["target_node"] in nodes


def test_app_to_mcp_serialization():
    """Test that graphs created by the application can be loaded by MCP server."""
    # Create nodes using the application pattern
    node_a = IntegerNode(100, 100, 5)
    node_a.title = "Input A"
    
    node_b = IntegerNode(100, 200, 10)
    node_b.title = "Input B"
    
    node_add = AddNode(300, 150)
    node_add.title = "Sum"
    
    node_display = DisplayNode(500, 150)
    node_display.title = "Output"
    
    nodes = [node_a, node_b, node_add, node_display]
    
    # Create connections
    connections = [
        {
            "source_node": node_a,
            "source_socket": node_a.output_sockets[0],
            "target_node": node_add,
            "target_socket": node_add.input_sockets[0],
        },
        {
            "source_node": node_b,
            "source_socket": node_b.output_sockets[0],
            "target_node": node_add,
            "target_socket": node_add.input_sockets[1],
        },
        {
            "source_node": node_add,
            "source_socket": node_add.output_sockets[0],
            "target_node": node_display,
            "target_socket": node_display.input_sockets[0],
        },
    ]
    
    # Set connection references on target sockets
    for conn in connections:
        conn["target_socket"]["connection"] = conn
    
    # Save using application serializer
    with tempfile.TemporaryDirectory() as tmpdir:
        app_serializer = GraphSerializer()
        app_serializer.graphs_directory = tmpdir
        app_serializer.set_node_registry(NODE_REGISTRY)
        
        save_path = app_serializer.save_graph(nodes, connections, "test_graph.json")
        assert os.path.exists(save_path)
        
        # Load using MCP session
        mcp_session = GraphSession(graphs_directory=tmpdir)
        load_result = mcp_session.load_graph("test_graph.json")
        
        # Verify graph loaded correctly
        assert load_result["node_count"] == 4
        assert load_result["connection_count"] == 3
        
        # Verify nodes
        nodes_by_title = {getattr(n, "title", ""): n for n in mcp_session.nodes}
        
        assert "Input A" in nodes_by_title
        assert "Input B" in nodes_by_title
        assert "Sum" in nodes_by_title
        assert "Output" in nodes_by_title
        
        # Verify node types
        assert nodes_by_title["Input A"].__class__.__name__ == "IntegerNode"
        assert nodes_by_title["Input B"].__class__.__name__ == "IntegerNode"
        assert nodes_by_title["Sum"].__class__.__name__ == "AddNode"
        assert nodes_by_title["Output"].__class__.__name__ == "DisplayNode"
        
        # Verify node values
        assert nodes_by_title["Input A"].value == 5
        assert nodes_by_title["Input B"].value == 10


def test_serialization_format_consistency():
    """Test that both serializers produce identical JSON format."""
    # Create identical graphs using both methods
    
    # Method 1: MCP session
    mcp_session = GraphSession()
    mcp_session.create_node("Integer", title="A", x=100, y=100, properties={"value": 42})
    mcp_session.create_node("Display", title="Out", x=300, y=100)
    node_ids = [str(n.id) for n in mcp_session.nodes]
    mcp_session.connect_nodes(
        source_node_id=node_ids[0],
        source_socket="out",
        target_node_id=node_ids[1],
        target_socket="in"
    )
    
    mcp_graph_dict = mcp_session.serializer.serialize_graph(
        mcp_session.nodes,
        mcp_session.connections
    )
    
    # Method 2: Application pattern
    node1 = IntegerNode(100, 100, 42)
    node1.title = "A"
    
    node2 = DisplayNode(300, 100)
    node2.title = "Out"
    
    conn = {
        "source_node": node1,
        "source_socket": node1.output_sockets[0],
        "target_node": node2,
        "target_socket": node2.input_sockets[0],
    }
    node2.input_sockets[0]["connection"] = conn
    
    app_serializer = GraphSerializer()
    app_serializer.set_node_registry(NODE_REGISTRY)
    app_graph_dict = app_serializer.serialize_graph([node1, node2], [conn])
    
    # Both should have the same structure
    assert "version" in mcp_graph_dict
    assert "nodes" in mcp_graph_dict
    assert "connections" in mcp_graph_dict
    assert "metadata" in mcp_graph_dict
    
    assert mcp_graph_dict["version"] == app_graph_dict["version"]
    assert len(mcp_graph_dict["nodes"]) == len(app_graph_dict["nodes"])
    assert len(mcp_graph_dict["connections"]) == len(app_graph_dict["connections"])
    
    # Verify node structure
    for node_dict in mcp_graph_dict["nodes"]:
        assert "type" in node_dict
        assert "x" in node_dict
        assert "y" in node_dict
        assert "title" in node_dict
        assert "properties" in node_dict
    
    # Verify connection structure
    for conn_dict in mcp_graph_dict["connections"]:
        assert "source_node_idx" in conn_dict
        assert "source_socket_name" in conn_dict
        assert "target_node_idx" in conn_dict
        assert "target_socket_name" in conn_dict


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
