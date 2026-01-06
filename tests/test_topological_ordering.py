#!/usr/bin/env python
"""Test topological ordering with SubGraphNode in main graph"""

from execution.engine import ExecutionEngine
from nodes.output_nodes import DisplayNode
from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode

def test_topological_ordering():
    """Test that SubGraphNode is executed before external Display in correct order"""
    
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
    
    # Create external display node
    external_display = DisplayNode(600, 0)
    
    # Create connection from SubGraphNode output to external Display
    output_socket = sgnode.output_sockets[0]
    input_socket = external_display.input_sockets[0]
    
    external_connection = {
        'source_node': sgnode,
        'source_socket': output_socket,
        'target_node': external_display,
        'target_socket': input_socket
    }
    
    input_socket['connection'] = external_connection
    
    # Now we have the main graph: SubGraphNode → DisplayNode
    main_nodes = [sgnode, external_display]
    main_connections = [external_connection]
    
    print("Main graph nodes:", [n.title for n in main_nodes])
    
    # Check topological ordering
    engine = ExecutionEngine()
    success, sorted_nodes, cycles = engine.build_execution_order(main_nodes, main_connections)
    
    print(f"Execution order success: {success}")
    print(f"Topological order: {[n.title for n in sorted_nodes]}")
    print(f"Cycles: {cycles}")
    
    # The order should be: SubGraphNode, then DisplayNode
    if len(sorted_nodes) == 2 and sorted_nodes[0] == sgnode and sorted_nodes[1] == external_display:
        print("✓ Correct order: SubGraphNode executes before DisplayNode")
    else:
        print("✗ Wrong order detected!")
    
    # Now execute
    print("\n=== Executing via engine.execute() ===")
    success, error_msg, error_node = engine.execute(main_nodes, main_connections)
    
    if success:
        print("✓ Execution succeeded")
        print(f"  SubGraphNode output: {sgnode.values}")
        print(f"  External Display value: {external_display.display_value}")
        
        if external_display.display_value == 15:
            print("✓ SUCCESS: Display shows 15")
        else:
            print(f"✗ FAILURE: Display shows {external_display.display_value}")
    else:
        print(f"✗ Execution failed: {error_msg}")
        if error_node:
            print(f"  Error in node: {error_node.title}")

if __name__ == '__main__':
    test_topological_ordering()
