"""
Visual test script to verify coordinate system behavior after zoom/pan.
Run this script and try the following:
1. Zoom in/out with mouse wheel
2. Pan with middle mouse button
3. Right-click to open context menu at different zoom/pan levels
4. Create nodes from the menu - they should appear at the cursor position
5. Drag nodes - they should move smoothly regardless of zoom/pan
6. Create connections - they should snap properly to sockets
7. Click the BoolNode - the toggle should work correctly at any zoom level
"""
import pygame
from main import ViPrApplication
from nodes.input_nodes import IntegerNode, BoolNode
from nodes.arithmetic_nodes import AddNode
from nodes.output_nodes import DisplayNode


def setup_test_graph(app):
    """Set up a test graph with various node types"""
    # Create some nodes at different positions
    int_node = IntegerNode(100, 100, value=5)
    bool_node = BoolNode(100, 200, value=True)
    add_node = AddNode(350, 150)
    display_node = DisplayNode(600, 150)
    
    # Add nodes to the application
    app.nodes = [int_node, bool_node, add_node, display_node]
    
    # Create some connections
    conn1 = {
        'source_node': int_node,
        'source_socket': int_node.output_sockets[0],
        'target_node': add_node,
        'target_socket': add_node.input_sockets[0]
    }
    add_node.input_sockets[0]['connection'] = conn1
    
    conn2 = {
        'source_node': bool_node,
        'source_socket': bool_node.output_sockets[0],
        'target_node': add_node,
        'target_socket': add_node.input_sockets[1]
    }
    add_node.input_sockets[1]['connection'] = conn2
    
    conn3 = {
        'source_node': add_node,
        'source_socket': add_node.output_sockets[0],
        'target_node': display_node,
        'target_socket': display_node.input_sockets[0]
    }
    display_node.input_sockets[0]['connection'] = conn3
    
    app.connections = [conn1, conn2, conn3]
    
    return app


def print_instructions():
    """Print test instructions"""
    print("=" * 80)
    print("COORDINATE SYSTEM VERIFICATION TEST")
    print("=" * 80)
    print()
    print("INSTRUCTIONS:")
    print("1. Use MOUSE WHEEL to zoom in/out")
    print("2. Use MIDDLE MOUSE BUTTON to pan the canvas")
    print("3. RIGHT-CLICK empty space to open context menu")
    print("4. Create new nodes - they should appear at cursor position")
    print("5. LEFT-CLICK and DRAG nodes - they should move smoothly")
    print("6. DRAG from sockets to create connections")
    print("7. CLICK the BoolNode (True/False) to toggle - should work at any zoom")
    print("8. Try selection rectangle with RIGHT-CLICK DRAG")
    print("9. Press DELETE to remove selected nodes")
    print()
    print("WHAT TO VERIFY:")
    print("- Nodes stay at their world positions when zooming/panning")
    print("- Context menu appears at cursor position")
    print("- New nodes are created at cursor position in world space")
    print("- All interactions work correctly regardless of zoom/pan")
    print("- Connections snap properly to sockets")
    print("- BoolNode toggle works correctly at any zoom level")
    print("=" * 80)
    print()


if __name__ == "__main__":
    print_instructions()
    
    # Initialize and run the application with test graph
    pygame.init()
    app = ViPrApplication()
    app = setup_test_graph(app)
    
    # Start with a slight zoom to make testing more obvious
    app.zoom_level = 1.0
    
    print("Application starting... Follow the instructions above to test.")
    print("Close the window when done testing.")
    print()
    
    app.run()
