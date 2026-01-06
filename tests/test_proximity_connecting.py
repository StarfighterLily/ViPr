"""
Test for pin proximity connecting feature with visual indicators
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pygame
from main import ViPrApplication
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode
from constants import PIN_PROXIMITY_THRESHOLD


def test_find_nearest_socket():
    """Test the find_nearest_socket method"""
    app = ViPrApplication()
    
    # Create two nodes
    node1 = IntegerNode(100, 100)
    node2 = AddNode(300, 100)
    
    app.nodes = [node1, node2]
    
    # Get the position of an output socket from node1
    output_socket = node1.output_sockets[0]
    socket_center = (output_socket['rect'].centerx, output_socket['rect'].centery)
    
    # Test exact position
    nearest, nearest_node, distance = app.find_nearest_socket(
        socket_center,
        lambda n: n.output_sockets
    )
    assert nearest is not None, "Should find socket at exact position"
    assert nearest == output_socket, "Should find the correct socket"
    assert distance == 0, "Distance should be 0 at exact position"
    
    # Test nearby position (within threshold)
    nearby_pos = (socket_center[0] + 15, socket_center[1] + 15)
    nearest, nearest_node, distance = app.find_nearest_socket(
        nearby_pos,
        lambda n: n.output_sockets
    )
    assert nearest is not None, "Should find socket within proximity threshold"
    assert nearest == output_socket, "Should find the correct socket"
    assert distance < PIN_PROXIMITY_THRESHOLD, "Distance should be within threshold"
    
    # Test far position (beyond threshold)
    far_pos = (socket_center[0] + 50, socket_center[1] + 50)
    nearest, nearest_node, distance = app.find_nearest_socket(
        far_pos,
        lambda n: n.output_sockets
    )
    assert nearest is None, "Should not find socket beyond proximity threshold"
    
    print("✓ All proximity connecting tests passed!")


def test_proximity_connection_with_input_sockets():
    """Test proximity connecting with input sockets"""
    app = ViPrApplication()
    
    # Create two nodes
    node1 = IntegerNode(100, 100)
    node2 = AddNode(300, 100)
    
    app.nodes = [node1, node2]
    
    # Get an input socket from node2
    input_socket = node2.input_sockets[0]
    socket_center = (input_socket['rect'].centerx, input_socket['rect'].centery)
    
    # Test with a position near the input socket - use smaller offset to ensure we get the right socket
    nearby_pos = (socket_center[0] + 5, socket_center[1] + 5)
    nearest, nearest_node, distance = app.find_nearest_socket(
        nearby_pos,
        lambda n: n.input_sockets
    )
    
    assert nearest is not None, "Should find input socket within proximity"
    # Check if it's the same socket by comparing the rect positions
    assert nearest['rect'].center == input_socket['rect'].center, "Should find the correct input socket"
    assert nearest_node == node2, "Should identify the correct node"
    
    print("✓ Input socket proximity test passed!")


def test_visual_indicator_detection():
    """Test that proximity sockets are detected during rendering logic"""
    app = ViPrApplication()
    
    # Create nodes
    node1 = IntegerNode(100, 100)
    node2 = AddNode(300, 100)
    app.nodes = [node1, node2]
    
    # Simulate starting a connection from node1's output
    output_socket = node1.output_sockets[0]
    app.global_connection_state['is_drawing_connection'] = True
    app.global_connection_state['connection_start_node'] = node1
    app.global_connection_state['connection_start_socket'] = output_socket
    app.global_connection_state['connection_is_reverse'] = False
    
    # Test proximity detection for input socket
    input_socket = node2.input_sockets[0]
    socket_center = (input_socket['rect'].centerx, input_socket['rect'].centery)
    nearby_pos = (socket_center[0] + 10, socket_center[1] + 10)
    
    # Find nearest should detect the socket
    nearest, nearest_node, distance = app.find_nearest_socket(
        nearby_pos,
        lambda n: n.input_sockets
    )
    
    assert nearest is not None, "Should detect proximity socket for visual indicator"
    assert distance <= PIN_PROXIMITY_THRESHOLD, "Socket should be within threshold"
    
    # Validate the connection would be valid
    is_valid, _ = app.validate_connection_types(output_socket, nearest)
    assert is_valid, "Connection should be type-compatible"
    
    print("✓ Visual indicator detection test passed!")


if __name__ == '__main__':
    pygame.init()
    
    try:
        test_find_nearest_socket()
        test_proximity_connection_with_input_sockets()
        test_visual_indicator_detection()
        print("\n✓ All tests passed successfully!")
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        pygame.quit()
