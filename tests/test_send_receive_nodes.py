"""Test for Send and Receive nodes"""
import pygame
from nodes.transmission_nodes import SendNode, ReceiveNode
from nodes.input_nodes import IntegerNode
from execution.engine import ExecutionEngine
from type_system.value_types import TypedValue, IntType


def test_send_receive_basic():
    """Test basic send/receive functionality"""
    pygame.init()
    
    # Create nodes
    int_node = IntegerNode(0, 0, value=42)
    send_node = SendNode(100, 0)
    receive_node = ReceiveNode(200, 0)
    
    # Set labels to match
    send_node.label = "TestLabel"
    receive_node.label = "TestLabel"
    
    # Create connections list (connect int to send)
    connections = [
        {
            'source_node': int_node,
            'source_socket': int_node.output_sockets[0],
            'target_node': send_node,
            'target_socket': send_node.input_sockets[0]
        }
    ]
    
    # Set up socket connections properly
    send_node.input_sockets[0]['connection'] = connections[0]
    
    # Execute graph
    engine = ExecutionEngine()
    nodes = [int_node, send_node, receive_node]
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    print(f"Execution success: {success}")
    if not success:
        print(f"Error: {error_msg}")
        print(f"Error node: {error_node}")
    else:
        # Check if value was transmitted
        print(f"Int node output: {int_node.values.get('out')}")
        print(f"Send node transmitted: {send_node.values.get('transmitted')}")
        print(f"Receive node output: {receive_node.values.get('value')}")
        
        # Verify the value was transmitted correctly
        transmitted_value = receive_node.values.get('value')
        if transmitted_value:
            print(f"Transmitted value type: {type(transmitted_value)}")
            if isinstance(transmitted_value, TypedValue):
                print(f"Transmitted raw value: {transmitted_value.value}")
                assert transmitted_value.value == 42, f"Expected 42, got {transmitted_value.value}"
                print("✓ Send/Receive test passed!")
            else:
                print(f"Warning: Expected TypedValue, got {type(transmitted_value)}")
        else:
            print("✗ No value received!")
    
    pygame.quit()


def test_send_receive_different_labels():
    """Test that different labels don't match"""
    pygame.init()
    
    # Create nodes
    int_node = IntegerNode(0, 0, value=42)
    send_node = SendNode(100, 0)
    receive_node = ReceiveNode(200, 0)
    
    # Set different labels
    send_node.label = "LabelA"
    receive_node.label = "LabelB"
    
    # Create connections list (connect int to send)
    connections = [
        {
            'source_node': int_node,
            'source_socket': int_node.output_sockets[0],
            'target_node': send_node,
            'target_socket': send_node.input_sockets[0]
        }
    ]
    
    # Set up socket connections properly
    send_node.input_sockets[0]['connection'] = connections[0]
    
    # Execute graph
    engine = ExecutionEngine()
    nodes = [int_node, send_node, receive_node]
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    print(f"\nExecution success: {success}")
    if not success:
        print(f"Error: {error_msg}")
    else:
        # Check that no value was transmitted (different labels)
        print(f"Send node transmitted (Label A): {send_node.values.get('transmitted')}")
        print(f"Receive node output (Label B): {receive_node.values.get('value')}")
        
        received_value = receive_node.values.get('value')
        if received_value is None:
            print("✓ Different labels correctly prevented transmission!")
        else:
            print(f"✗ Unexpected value received: {received_value}")
    
    pygame.quit()


def test_multiple_receivers():
    """Test one send node with multiple receive nodes"""
    pygame.init()
    
    # Create nodes
    int_node = IntegerNode(0, 0, value=99)
    send_node = SendNode(100, 0)
    receive_node1 = ReceiveNode(200, 0)
    receive_node2 = ReceiveNode(200, 100)
    
    # Set matching labels
    send_node.label = "Broadcast"
    receive_node1.label = "Broadcast"
    receive_node2.label = "Broadcast"
    
    # Create connections
    connections = [
        {
            'source_node': int_node,
            'source_socket': int_node.output_sockets[0],
            'target_node': send_node,
            'target_socket': send_node.input_sockets[0]
        }
    ]
    
    # Set up socket connections properly
    send_node.input_sockets[0]['connection'] = connections[0]
    
    # Execute graph
    engine = ExecutionEngine()
    nodes = [int_node, send_node, receive_node1, receive_node2]
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    print(f"\nExecution success: {success}")
    if not success:
        print(f"Error: {error_msg}")
    else:
        # Check that both receivers got the value
        print(f"Send node transmitted: {send_node.values.get('transmitted')}")
        print(f"Receive node 1 output: {receive_node1.values.get('value')}")
        print(f"Receive node 2 output: {receive_node2.values.get('value')}")
        
        val1 = receive_node1.values.get('value')
        val2 = receive_node2.values.get('value')
        
        if val1 and val2:
            if isinstance(val1, TypedValue) and isinstance(val2, TypedValue):
                if val1.value == 99 and val2.value == 99:
                    print("✓ Multiple receivers test passed!")
                else:
                    print(f"✗ Values incorrect: {val1.value}, {val2.value}")
            else:
                print(f"✗ Unexpected types: {type(val1)}, {type(val2)}")
        else:
            print("✗ Not all receivers got values!")
    
    pygame.quit()


if __name__ == "__main__":
    print("Testing Send and Receive nodes...")
    print("=" * 50)
    test_send_receive_basic()
    test_send_receive_different_labels()
    test_multiple_receivers()
    print("=" * 50)
    print("All tests completed!")
