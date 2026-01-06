#!/usr/bin/env python
"""Quick test to verify SubGraphNode execution and propagation"""

from execution.serialization import GraphSerializer
from execution.engine import ExecutionEngine
from nodes.registry import get_node_registry
from nodes.output_nodes import DisplayNode
from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode

def test_subgraph_execution():
    """Test that a subgraph can execute and propagate values"""
    
    # Create a simple subgraph: Integer -> Add -> Display
    int_node = IntegerNode(0, 0, value=5)
    int_node2 = IntegerNode(100, 0, value=10)
    add_node = AddNode(200, 0)
    display_node = DisplayNode(300, 0)
    
    subgraph_nodes = [int_node, int_node2, add_node, display_node]
    
    # Create connections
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
        },
        {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': display_node,
            'target_socket': display_node.input_sockets[0]
        }
    ]
    
    # Link the connection in the socket itself
    for conn in connections:
        conn['target_socket']['connection'] = conn
    
    # Create the subgraph node
    sgnode = SubGraphNode(400, 0, "TestSubgraph", 
                          subgraph_nodes=subgraph_nodes,
                          subgraph_connections=connections)
    
    # Manually trigger the rebuild to simulate loading from file
    sgnode._rebuild_interfaces()
    
    print(f"Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    print(f"Output sockets: {[s['name'] for s in sgnode.output_sockets]}")
    
    # Create engine and check sorted order
    engine = ExecutionEngine()
    success, sorted_nodes, cycles = engine.build_execution_order(
        sgnode.subgraph_nodes,
        sgnode.subgraph_connections
    )
    print(f"\nExecution order success: {success}")
    print(f"Sorted nodes: {[n.title for n in sorted_nodes]}")
    
    # Manually execute in order to trace the issue
    print("\nManual step-by-step execution:")
    for i, node in enumerate(sorted_nodes):
        print(f"\n{i}: Computing {node.title}")
        if "Integer" in node.title:
            print(f"   - node.value = {node.value}")
            print(f"   - Before compute: node.values['out'] = {node.values.get('out')}")
            node.compute()
            print(f"   - After compute: node.values['out'] = {node.values.get('out')}")
        elif node.title == "Add":
            print(f"   - Input A connection? {add_node.input_sockets[0]['connection'] is not None}")
            print(f"   - Input B connection? {add_node.input_sockets[1]['connection'] is not None}")
            val_a = add_node._get_input_value(0)
            val_b = add_node._get_input_value(1)
            print(f"   - val_a = {val_a}, val_b = {val_b}")
            try:
                node.compute()
                print(f"   - After compute: add_node.values['sum'] = {add_node.values.get('sum')}")
            except TypeError as e:
                print(f"   - ERROR: {e}")
                raise
        elif node.title == "Display":
            print(f"   - Input connection? {display_node.input_sockets[0]['connection'] is not None}")
            node.compute()
            print(f"   - After compute: display_value = {node.display_value}")
    
    print("\n\n=== Now testing sgnode.compute() ===")
    # Reset
    int_node.values["out"] = None
    int_node2.values["out"] = None
    add_node.values["sum"] = None
    display_node.display_value = "None"
    
    # Call the actual subgraph compute
    print("Calling sgnode.compute()...")
    sgnode.compute()
    print("Success!")
    print(f"Display node display_value: {display_node.display_value}")
    print(f"Subgraph output values: {sgnode.values}")
    
    # The display node should have received the value 15 (5 + 10)
    if display_node.display_value == 15:
        print("✓ Subgraph execution successful: display value is 15")
    else:
        print(f"✗ Subgraph execution failed: display value is {display_node.display_value}, expected 15")
    
    # Check if the subgraph node's output has the value
    output_sockets = sgnode.output_sockets
    if output_sockets:
        first_output = output_sockets[0]['name']
        output_value = sgnode.values.get(first_output)
        print(f"Subgraph output '{first_output}': {output_value}")

if __name__ == '__main__':
    test_subgraph_execution()
