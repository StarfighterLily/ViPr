#!/usr/bin/env python
"""Test SubGraphNode with the default graph that includes a Display node"""

from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode
from nodes.output_nodes import DisplayNode
from execution.engine import ExecutionEngine

def test_subgraph_with_display():
    """Test SubGraphNode loading default.json which has a Display node"""
    
    print("=== Creating SubGraphNode and loading default.json ===")
    sgnode = SubGraphNode(100, 100, graph_filename='default')
    
    print(f"\nSubGraphNode: {sgnode.title}")
    print(f"  Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    print(f"  Output sockets: {[s['name'] for s in sgnode.output_sockets]}")
    print(f"  Internal nodes: {[n.title for n in sgnode.subgraph_nodes]}")
    
    # Create external input nodes to feed the subgraph
    int1 = IntegerNode(0, 100, value=7)
    int2 = IntegerNode(0, 200, value=8)
    
    # Create external display to show subgraph output
    external_display = DisplayNode(400, 150)
    
    # Build connections
    connections = []
    
    # Connect external inputs to subgraph inputs
    if len(sgnode.input_sockets) >= 2:
        conn1 = {
            'source_node': int1,
            'source_socket': int1.output_sockets[0],
            'target_node': sgnode,
            'target_socket': sgnode.input_sockets[0]
        }
        sgnode.input_sockets[0]['connection'] = conn1
        connections.append(conn1)
        
        conn2 = {
            'source_node': int2,
            'source_socket': int2.output_sockets[0],
            'target_node': sgnode,
            'target_socket': sgnode.input_sockets[1]
        }
        sgnode.input_sockets[1]['connection'] = conn2
        connections.append(conn2)
        
        print(f"\n✓ Connected external inputs to subgraph")
    
    # Connect subgraph output to external display
    if sgnode.output_sockets:
        conn3 = {
            'source_node': sgnode,
            'source_socket': sgnode.output_sockets[0],
            'target_node': external_display,
            'target_socket': external_display.input_sockets[0]
        }
        external_display.input_sockets[0]['connection'] = conn3
        connections.append(conn3)
        
        print(f"✓ Connected subgraph output to external display")
    
    # Execute
    print("\n=== Executing graph ===")
    nodes = [int1, int2, sgnode, external_display]
    engine = ExecutionEngine()
    
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    if success:
        print("\n✓ Execution succeeded")
        print(f"\nSubGraphNode output values:")
        for sock_name, value in sgnode.values.items():
            print(f"  {sock_name}: {value}")
        
        print(f"\nExternal Display value: {external_display.display_value}")
        
        # The subgraph should compute 7 + 8 = 15
        if str(external_display.display_value) == "15":
            print("\n✓✓✓ SUCCESS! External display shows correct value (15)")
        else:
            print(f"\n✗ ISSUE: Expected 15, got {external_display.display_value}")
    else:
        print(f"\n✗ Execution failed: {error_msg}")
        if error_node:
            print(f"  Error in: {error_node.title}")

if __name__ == '__main__':
    test_subgraph_with_display()
