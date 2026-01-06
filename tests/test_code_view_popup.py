"""Test the code view popup functionality"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ui.code_view_popup import CodeViewPopup
from nodes.arithmetic_nodes import AddNode
from nodes.input_nodes import IntegerNode
from nodes.output_nodes import DisplayNode


def test_code_view_popup_creation():
    """Test that a code view popup can be created"""
    # Create a simple node
    node = AddNode(100, 100)
    
    # Create the popup
    popup = CodeViewPopup(node, [], pos=(200, 200))
    
    # Verify popup was created
    assert popup is not None
    assert popup.node == node
    assert popup.pos == (200, 200)
    assert popup.width == 600
    assert len(popup.code_lines) > 0
    
    print("✓ Code view popup creation test passed")


def test_code_view_with_connections():
    """Test code view popup with connected nodes"""
    # Create a simple graph: IntegerNode -> AddNode -> DisplayNode
    int_node1 = IntegerNode(0, 0)
    int_node1.value = 5
    
    int_node2 = IntegerNode(0, 100)
    int_node2.value = 10
    
    add_node = AddNode(200, 50)
    display_node = DisplayNode(400, 50)
    
    # Create connections
    connections = [
        {
            'source_node': int_node1,
            'source_socket': int_node1.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[0]
        },
        {
            'source_node': int_node2,
            'source_socket': int_node2.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[1]
        },
        {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': display_node,
            'target_socket': display_node.input_sockets[0]
        }
    ]
    
    # Create popup for add_node
    popup = CodeViewPopup(add_node, connections, pos=(100, 100))
    
    # Verify popup contains connection information
    code_text = '\n'.join(popup.code_lines)
    assert 'IntegerNode' in code_text or 'Integer' in code_text
    assert 'Inputs:' in code_text
    assert 'Outputs:' in code_text
    assert 'Generated Code:' in code_text
    
    print("✓ Code view with connections test passed")


def test_code_view_node_information():
    """Test that popup displays correct node information"""
    # Create a node
    node = AddNode(100, 100)
    node.title = "Test Add Node"
    
    # Create popup
    popup = CodeViewPopup(node, [], pos=(50, 50))
    
    # Check that node information is in the code lines
    code_text = '\n'.join(popup.code_lines)
    assert "Test Add Node" in code_text
    assert "AddNode" in code_text
    assert str(id(node)) in code_text
    
    print("✓ Node information test passed")


def test_code_view_scrolling():
    """Test that popup calculates scroll properly"""
    # Create a node
    node = AddNode(100, 100)
    
    # Create popup
    popup = CodeViewPopup(node, [], pos=(100, 100))
    
    # Check scroll properties
    assert popup.scroll_offset == 0
    assert popup.max_scroll >= 0
    assert popup.max_height == 500
    
    print("✓ Scrolling calculation test passed")


def test_code_generation_in_popup():
    """Test that the popup includes generated code"""
    # Create a node
    node = AddNode(100, 100)
    
    # Create popup
    popup = CodeViewPopup(node, [], pos=(100, 100))
    
    # Check that generated code section exists
    code_text = '\n'.join(popup.code_lines)
    assert "Generated Code:" in code_text
    assert "-" * 50 in code_text  # The separator line
    
    # The AddNode should have code generation
    assert "generate_code" in dir(node)
    
    print("✓ Code generation test passed")


if __name__ == "__main__":
    print("Running code view popup tests...")
    print()
    
    test_code_view_popup_creation()
    test_code_view_with_connections()
    test_code_view_node_information()
    test_code_view_scrolling()
    test_code_generation_in_popup()
    
    print()
    print("=" * 50)
    print("All tests passed! ✓")
    print("=" * 50)
