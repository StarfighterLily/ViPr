#!/usr/bin/env python
"""Test loading test_subgraph.json into a SubGraphNode"""

from execution.serialization import GraphSerializer
from execution.engine import ExecutionEngine
from nodes.registry import get_node_registry
from nodes.output_nodes import DisplayNode
from nodes.subgraph_node import SubGraphNode

def test_load_test_subgraph():
    """Test loading test_subgraph.json and connecting to Display"""
    
    # Load the saved subgraph
    serializer = GraphSerializer()
    serializer.set_node_registry(get_node_registry())
    
    try:
        sg_nodes, sg_conns = serializer.load_graph('test_subgraph')
    except Exception as e:
        print(f"Failed to load: {e}")
        return
    
    print(f"Loaded subgraph nodes: {[n.title for n in sg_nodes]}")
    print(f"Loaded subgraph connections: {len(sg_conns)}")
    
    # Create SubGraphNode with the loaded graph
    sgnode = SubGraphNode(400, 0, "TestSubGraphNode",
                          subgraph_nodes=sg_nodes,
                          subgraph_connections=sg_conns)
    
    print(f"\nBefore rebuild:")
    print(f"  Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    print(f"  Output sockets: {[s['name'] for s in sgnode.output_sockets]}")
    
    # Rebuild interfaces
    sgnode._rebuild_interfaces()
    
    print(f"\nAfter rebuild:")
    print(f"  Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    print(f"  Output sockets: {[s['name'] for s in sgnode.output_sockets]}")
    
    # Create external Display
    display = DisplayNode(600, 0)
    
    # Connect output to Display
    if sgnode.output_sockets:
        out_sock = sgnode.output_sockets[0]
        in_sock = display.input_sockets[0]
        
        conn = {
            'source_node': sgnode,
            'source_socket': out_sock,
            'target_node': display,
            'target_socket': in_sock
        }
        
        in_sock['connection'] = conn
        print(f"\n✓ Connected: {out_sock['name']} → Display.in")
        
        # Execute
        nodes = [sgnode, display]
        connections = [conn]
        
        engine = ExecutionEngine()
        success, error_msg, error_node = engine.execute(nodes, connections)
        
        if success:
            print(f"\n✓ Execution succeeded")
            print(f"  SubGraphNode values: {sgnode.values}")
            print(f"  Display value: {display.display_value}")
            
            # The test_subgraph has no connections, so AddNode won't have inputs
            # It will try to compute with None values
            print("\nNote: test_subgraph has no internal connections.")
            print("      The AddNode will fail unless we connect the Integer nodes to it.")
        else:
            print(f"\n✗ Execution failed: {error_msg}")
            if error_node:
                print(f"   Error in: {error_node.title}")
    else:
        print("ERROR: No output sockets to connect!")

if __name__ == '__main__':
    test_load_test_subgraph()
