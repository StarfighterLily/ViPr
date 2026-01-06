#!/usr/bin/env python
"""Comprehensive test with detailed logging"""

from execution.serialization import GraphSerializer
from execution.engine import ExecutionEngine
from nodes.registry import get_node_registry
from nodes.output_nodes import DisplayNode
from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode

def test_input_pass_through():
    """Test that external inputs correctly override internal values"""
    
    # Create an internal subgraph with Integer nodes
    int1 = IntegerNode(0, 0, value=5)
    int2 = IntegerNode(100, 0, value=10)
    
    sgnode = SubGraphNode(300, 0, "Test",
                          subgraph_nodes=[int1, int2],
                          subgraph_connections=[])
    sgnode._rebuild_interfaces()
    
    print("=== Input Pass-Through Test ===")
    print(f"Internal Integer nodes: value=5, value=10")
    print(f"Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
    
    # Create an external Integer node to feed values
    external_int = IntegerNode(100, 0, value=100)
    
    # Create Display to show the output
    display = DisplayNode(500, 0)
    
    # SCENARIO 1: No external connection - should use internal values
    print(f"\n--- Scenario 1: No external input ---")
    print(f"Internal values: int1.value={int1.value}, int2.value={int2.value}")
    
    # Connect first Integer output to Display
    conn1 = {
        'source_node': sgnode,
        'source_socket': sgnode.output_sockets[0],
        'target_node': display,
        'target_socket': display.input_sockets[0]
    }
    display.input_sockets[0]['connection'] = conn1
    
    nodes = [sgnode, display]
    connections = [conn1]
    
    engine = ExecutionEngine()
    success, msg, node = engine.execute(nodes, connections)
    
    first_output_name = sgnode.output_sockets[0]['name']
    print(f"First output socket name: {first_output_name}")
    print(f"SubGraphNode.output_interface_mappings[0]: {sgnode.output_interface_mappings[0]}")
    print(f"SubGraphNode output[0]: {sgnode.values.get(first_output_name)}")
    print(f"Display shows: {display.display_value}")
    
    # SCENARIO 2: External connection - should override internal value
    print(f"\n--- Scenario 2: With external input connected ---")
    
    # Connect external Integer to first SubGraphNode input
    input_conn = {
        'source_node': external_int,
        'source_socket': external_int.output_sockets[0],
        'target_node': sgnode,
        'target_socket': sgnode.input_sockets[0]
    }
    sgnode.input_sockets[0]['connection'] = input_conn
    
    # Reset display
    display.display_value = "None"
    
    nodes = [external_int, sgnode, display]
    connections = [input_conn, conn1]
    
    engine = ExecutionEngine()
    success, msg, node = engine.execute(nodes, connections)
    
    print(f"External Integer value: {external_int.value}")
    print(f"SubGraphNode input_sockets[0] connection: {sgnode.input_sockets[0]['connection'] is not None}")
    print(f"Internal int1.value after compute: {int1.value}")
    print(f"Internal int2.value after compute: {int2.value}")
    
    # Debug output mappings
    first_output_name = sgnode.output_sockets[0]['name']
    print(f"First output socket name: {first_output_name}")
    if sgnode.output_interface_mappings:
        first_mapping = sgnode.output_interface_mappings[0]
        print(f"First output mapping: node={first_mapping['node'].title}, socket_name={first_mapping['socket_name']}")
        print(f"  That node's values: {first_mapping['node'].values}")
    
    print(f"SubGraphNode output[0]: {sgnode.values.get(first_output_name)}")
    print(f"Display shows: {display.display_value}")
    
    # Expected: Display should show 100 (from external), not 5 (internal default)
    if display.display_value == 100:
        print("✓ CORRECT: External input overrode internal value")
    else:
        print(f"✗ WRONG: Display shows {display.display_value}, expected 100")

if __name__ == '__main__':
    test_input_pass_through()
