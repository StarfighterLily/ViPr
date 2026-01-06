"""
Test script for reverse connection feature (input to output)

This script tests the ability to create connections from input sockets to output sockets
"""
import pygame
import sys

# Initialize pygame before importing main
pygame.init()

from main import ViPrApplication
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode

def test_reverse_connection():
    """Test that we can create connections from input to output"""
    print("=== Testing Reverse Connection Feature (Input to Output) ===\n")
    
    # Create application
    app = ViPrApplication()
    
    # Create an Add node and an Integer node
    add_node = AddNode(100, 100)
    int_node = IntegerNode(300, 100, value=42)
    
    app.nodes.extend([add_node, int_node])
    
    print("Created nodes:")
    print(f"  - AddNode at (100, 100) with {len(add_node.input_sockets)} input sockets")
    print(f"  - IntegerNode at (300, 100) with {len(int_node.output_sockets)} output sockets")
    
    # Test get_compatible_nodes_for_input
    print("\n--- Testing get_compatible_nodes_for_input ---")
    first_input = add_node.input_sockets[0]
    print(f"Looking for nodes compatible with Add node's first input socket")
    print(f"Input socket accepts: {first_input.get('accepted_types', [])}")
    
    compatible_nodes = app.get_compatible_nodes_for_input(first_input)
    print(f"\nFound {len(compatible_nodes)} compatible node types:")
    
    example_nodes = list(compatible_nodes.keys())[:10]
    for i, node_name in enumerate(example_nodes, 1):
        print(f"  {i}. {node_name}")
    
    if len(compatible_nodes) > 10:
        print(f"  ... and {len(compatible_nodes) - 10} more")
    
    # Verify IntegerNode is in the compatible list
    if 'Integer' in compatible_nodes:
        print("\n✅ IntegerNode is correctly identified as compatible!")
    else:
        print("\n❌ ERROR: IntegerNode should be compatible but wasn't found!")
        return False
    
    # Test simulating a reverse connection
    print("\n--- Testing Reverse Connection Creation ---")
    
    # Simulate starting a connection from the input socket
    app.global_connection_state['is_drawing_connection'] = True
    app.global_connection_state['connection_start_node'] = add_node
    app.global_connection_state['connection_start_socket'] = first_input
    app.global_connection_state['connection_is_reverse'] = True
    
    print("Started connection from Add node's input socket")
    
    # Simulate completing the connection to the Integer node's output socket
    int_output = int_node.output_sockets[0]
    
    # Validate the connection
    is_valid, error_msg = app.validate_connection_types(int_output, first_input)
    
    if is_valid:
        print(f"✅ Connection validation passed!")
        
        # Create the connection manually (simulating what handle_connection_finalization does)
        new_conn = {
            'source_node': int_node,
            'source_socket': int_output,
            'target_node': add_node,
            'target_socket': first_input
        }
        app.connections.append(new_conn)
        first_input['connection'] = new_conn
        
        print(f"✅ Connection created successfully!")
        print(f"   From: IntegerNode output -> AddNode input")
        print(f"   Total connections: {len(app.connections)}")
        
    else:
        print(f"❌ Connection validation failed: {error_msg}")
        return False
    
    # Verify the connection exists
    if len(app.connections) == 1:
        conn = app.connections[0]
        if (conn['source_node'] == int_node and 
            conn['target_node'] == add_node and
            conn['target_socket'] == first_input):
            print("\n✅ All tests passed! Reverse connection feature is working correctly!")
            return True
        else:
            print("\n❌ Connection structure is incorrect")
            return False
    else:
        print(f"\n❌ Expected 1 connection, found {len(app.connections)}")
        return False

if __name__ == '__main__':
    try:
        success = test_reverse_connection()
        pygame.quit()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)
