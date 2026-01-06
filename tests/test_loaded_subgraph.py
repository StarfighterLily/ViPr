#!/usr/bin/env python
"""Test realistic scenario: Load subgraph, connect output to Display, execute"""

from execution.serialization import GraphSerializer
from execution.engine import ExecutionEngine
from nodes.registry import get_node_registry
from nodes.output_nodes import DisplayNode
from nodes.subgraph_node import SubGraphNode

def test_loaded_subgraph_to_display():
    """Test loading a saved subgraph and connecting to Display"""
    
    # Load a saved graph
    serializer = GraphSerializer()
    serializer.set_node_registry(get_node_registry())
    
    try:
        nodes, connections = serializer.load_graph('default')
    except FileNotFoundError:
        print("Graph 'default' not found. Creating a test scenario instead...")
        
        # Fall back to manual test
        from nodes.input_nodes import IntegerNode
        from nodes.arithmetic_nodes import AddNode
        
        # Create subgraph
        int1 = IntegerNode(0, 0, value=5)
        int2 = IntegerNode(100, 0, value=10)
        add = AddNode(200, 0)
        
        sg_nodes = [int1, int2, add]
        sg_conns = [
            {
                'source_node': int1,
                'source_socket': int1.output_sockets[0],
                'target_node': add,
                'target_socket': add.input_sockets[0]
            },
            {
                'source_node': int2,
                'source_socket': int2.output_sockets[0],
                'target_node': add,
                'target_socket': add.input_sockets[1]
            }
        ]
        for conn in sg_conns:
            conn['target_socket']['connection'] = conn
        
        sgnode = SubGraphNode(300, 0, "LoadedSubGraph", 
                              subgraph_nodes=sg_nodes,
                              subgraph_connections=sg_conns)
        sgnode._rebuild_interfaces()
        
        nodes = [sgnode]
        connections = []
    
    # Find or create a SubGraphNode
    sgnode = None
    for node in nodes:
        if isinstance(node, SubGraphNode):
            sgnode = node
            break
    
    if sgnode is None:
        print("No SubGraphNode found in loaded graph")
        # Create one
        sgnode = SubGraphNode(300, 0, "TestSubGraph")
        nodes.append(sgnode)
    
    print(f"SubGraphNode title: {sgnode.title}")
    print(f"Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    print(f"Output sockets: {[s['name'] for s in sgnode.output_sockets]}")
    
    # Create external Display node
    display = DisplayNode(500, 0)
    nodes.append(display)
    
    print(f"\nDisplay input sockets: {[s['name'] for s in display.input_sockets]}")
    
    # Connect SubGraphNode output to Display
    if sgnode.output_sockets:
        output_sock = sgnode.output_sockets[0]
        input_sock = display.input_sockets[0]
        
        conn = {
            'source_node': sgnode,
            'source_socket': output_sock,
            'target_node': display,
            'target_socket': input_sock
        }
        
        connections.append(conn)
        input_sock['connection'] = conn
        
        print(f"\n✓ Connected: {output_sock['name']} → Display.in")
    else:
        print("ERROR: SubGraphNode has no output sockets!")
        return
    
    # Execute the full graph
    print("\n=== Executing graph ===")
    engine = ExecutionEngine()
    
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    if success:
        print("✓ Execution succeeded")
        print(f"  SubGraphNode values: {sgnode.values}")
        print(f"  Display value: {display.display_value}")
        
        # Check if Display got the value
        first_output = sgnode.output_sockets[0]['name']
        expected_value = sgnode.values.get(first_output)
        
        if display.display_value == 15 or str(display.display_value) == str(expected_value):
            print(f"✓ SUCCESS: Display shows {display.display_value}")
        else:
            print(f"✗ ISSUE: Display shows {display.display_value}, SubGraphNode output was {expected_value}")
    else:
        print(f"✗ Execution failed: {error_msg}")
        if error_node:
            print(f"  Error in: {error_node.title}")

if __name__ == '__main__':
    test_loaded_subgraph_to_display()
