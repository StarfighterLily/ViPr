"""
Test for the graph view popup functionality with SubGraphNode
"""
import pygame
import sys
import os

# Add the parent directory to the path to import modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')

from nodes.subgraph_node import SubGraphNode
from nodes.arithmetic_nodes import AddNode
from nodes.input_nodes import IntegerNode
from ui.graph_view_popup import GraphViewPopup


def test_graph_view_popup_creation():
    """Test that GraphViewPopup can be created with a SubGraphNode"""
    pygame.init()
    pygame.font.init()
    
    # Create a simple subgraph with some nodes
    int_node1 = IntegerNode(10, 10, value=5)
    int_node2 = IntegerNode(10, 100, value=10)
    add_node = AddNode(150, 50)
    
    nodes = [int_node1, int_node2, add_node]
    connections = [
        {
            'source_node': int_node1,
            'source_socket': 'out',
            'dest_node': add_node,
            'dest_socket': 'a'
        },
        {
            'source_node': int_node2,
            'source_socket': 'out',
            'dest_node': add_node,
            'dest_socket': 'b'
        }
    ]
    
    # Create a SubGraphNode with this graph
    subgraph = SubGraphNode(100, 100, "Test SubGraph", nodes, connections)
    
    # Create GraphViewPopup
    popup = GraphViewPopup(subgraph, pos=(100, 100))
    
    assert popup is not None
    assert popup.subgraph_node == subgraph
    assert popup.width == 700
    assert popup.height == 600
    
    print("✓ GraphViewPopup can be created successfully")


def test_subgraph_view_action():
    """Test that SubGraphNode creates a view action"""
    pygame.init()
    
    subgraph = SubGraphNode(100, 100, "Test SubGraph")
    
    # Create the view action
    view_action = subgraph._create_view_graph_action()
    
    assert callable(view_action)
    
    # Call the action (should set show_graph_view flag)
    assert subgraph.show_graph_view == False
    view_action((0, 0))
    assert subgraph.show_graph_view == True
    
    print("✓ SubGraphNode view action works correctly")


def test_empty_subgraph_display():
    """Test that empty subgraphs can be viewed"""
    pygame.init()
    
    # Create an empty SubGraphNode
    subgraph = SubGraphNode(100, 100, "Empty SubGraph")
    
    # Create GraphViewPopup with empty graph
    popup = GraphViewPopup(subgraph, pos=(100, 100))
    
    assert popup is not None
    assert len(subgraph.subgraph_nodes) == 0
    
    print("✓ Empty subgraph can be displayed")


if __name__ == '__main__':
    print("Testing Graph View Popup functionality...")
    print()
    
    test_graph_view_popup_creation()
    test_subgraph_view_action()
    test_empty_subgraph_display()
    
    print()
    print("All tests passed! ✓")
