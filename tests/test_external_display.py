#!/usr/bin/env python
"""Test end-to-end propagation: internal graph → SubGraphNode output → external Display"""

from execution.engine import ExecutionEngine
from nodes.output_nodes import DisplayNode
from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode

def test_external_display_connection():
    """Test connecting SubGraphNode output to external Display node"""
    
    # Create internal subgraph: Integer(5) + Integer(10) → Add
    int_node = IntegerNode(0, 0, value=5)
    int_node2 = IntegerNode(100, 0, value=10)
    add_node = AddNode(200, 0)
    
    subgraph_nodes = [int_node, int_node2, add_node]
    
    # Create connections inside subgraph
    connections = [
        {
            'source_node': int_node,
            'source_socket': int_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[0]
        },
        {
            'source_node': int_node2,
            'source_socket': int_node2.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[1]
        }
    ]
    
    # Link the connection in the socket itself
    for conn in connections:
        conn['target_socket']['connection'] = conn
    
    # Create the subgraph node
    sgnode = SubGraphNode(400, 0, "TestSubgraph", 
                          subgraph_nodes=subgraph_nodes,
                          subgraph_connections=connections)
    sgnode._rebuild_interfaces()
    
    print(f"SubGraphNode input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    print(f"SubGraphNode output sockets: {[s['name'] for s in sgnode.output_sockets]}")
    
    # Create external display node
    external_display = DisplayNode(600, 0)
    
    print(f"External Display input sockets: {[s['name'] for s in external_display.input_sockets]}")
    
    # Create connection from SubGraphNode output to external Display
    output_socket = sgnode.output_sockets[0]  # Should be "Add.sum"
    input_socket = external_display.input_sockets[0]
    
    external_connection = {
        'source_node': sgnode,
        'source_socket': output_socket,
        'target_node': external_display,
        'target_socket': input_socket
    }
    
    # Link the connection in the socket itself
    input_socket['connection'] = external_connection
    
    print(f"\n✓ Created connection: {output_socket['name']} → Display.in")
    
    # Now execute the subgraph node
    print("\n=== Executing SubGraphNode ===")
    sgnode.compute()
    
    print(f"SubGraphNode output values: {sgnode.values}")
    print(f"Output value to Display: {sgnode.values.get(output_socket['name'])}")
    
    # Now execute the external display node
    print("\n=== Executing External Display ===")
    print(f"Display input connection: {input_socket['connection'] is not None}")
    external_display.compute()
    
    print(f"Display received value: {external_display.display_value}")
    print(f"Display values: {external_display.values}")
    
    # The expected result
    if external_display.display_value == 15:
        print("\n✓ SUCCESS: External Display received 15 from SubGraphNode")
    else:
        print(f"\n✗ FAILURE: External Display shows {external_display.display_value}, expected 15")

if __name__ == '__main__':
    test_external_display_connection()
