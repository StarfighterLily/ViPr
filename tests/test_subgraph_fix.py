#!/usr/bin/env python
"""Comprehensive test to verify subgraph node fixes"""

from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode
from nodes.output_nodes import DisplayNode
from execution.engine import ExecutionEngine

def test_scenario_1():
    """Test: Load default.json and connect external inputs"""
    print("=" * 60)
    print("TEST 1: Load default.json with external inputs")
    print("=" * 60)
    
    sgnode = SubGraphNode(100, 100, graph_filename='default')
    
    # Create external inputs
    int1 = IntegerNode(0, 100, value=20)
    int2 = IntegerNode(0, 200, value=30)
    external_display = DisplayNode(400, 150)
    
    # Connect inputs to subgraph
    connections = []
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
    
    # Connect subgraph output to display
    if sgnode.output_sockets:
        conn3 = {
            'source_node': sgnode,
            'source_socket': sgnode.output_sockets[0],
            'target_node': external_display,
            'target_socket': external_display.input_sockets[0]
        }
        external_display.input_sockets[0]['connection'] = conn3
        connections.append(conn3)
    
    # Execute
    nodes = [int1, int2, sgnode, external_display]
    engine = ExecutionEngine()
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    if success and str(external_display.display_value) == "50":
        print("✓ PASS: External display shows 50 (20 + 30)")
        return True
    else:
        print(f"✗ FAIL: Expected 50, got {external_display.display_value}")
        return False

def test_scenario_2():
    """Test: Load default.json without external inputs (use defaults)"""
    print("\n" + "=" * 60)
    print("TEST 2: Load default.json with default values")
    print("=" * 60)
    
    sgnode = SubGraphNode(100, 100, graph_filename='default')
    external_display = DisplayNode(400, 150)
    
    # Connect only the output
    connections = []
    if sgnode.output_sockets:
        conn = {
            'source_node': sgnode,
            'source_socket': sgnode.output_sockets[0],
            'target_node': external_display,
            'target_socket': external_display.input_sockets[0]
        }
        external_display.input_sockets[0]['connection'] = conn
        connections.append(conn)
    
    # Execute
    nodes = [sgnode, external_display]
    engine = ExecutionEngine()
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    # Default values in default.json are 5 and 10, so result should be 15
    if success and str(external_display.display_value) == "15":
        print("✓ PASS: External display shows 15 (5 + 10 from defaults)")
        return True
    else:
        print(f"✗ FAIL: Expected 15, got {external_display.display_value}")
        return False

def test_scenario_3():
    """Test: Partial external inputs (one connected, one default)"""
    print("\n" + "=" * 60)
    print("TEST 3: Partial external inputs")
    print("=" * 60)
    
    sgnode = SubGraphNode(100, 100, graph_filename='default')
    
    # Create only one external input
    int1 = IntegerNode(0, 100, value=100)
    external_display = DisplayNode(400, 150)
    
    # Connect only first input
    connections = []
    if len(sgnode.input_sockets) >= 1:
        conn1 = {
            'source_node': int1,
            'source_socket': int1.output_sockets[0],
            'target_node': sgnode,
            'target_socket': sgnode.input_sockets[0]
        }
        sgnode.input_sockets[0]['connection'] = conn1
        connections.append(conn1)
    
    # Connect output
    if sgnode.output_sockets:
        conn2 = {
            'source_node': sgnode,
            'source_socket': sgnode.output_sockets[0],
            'target_node': external_display,
            'target_socket': external_display.input_sockets[0]
        }
        external_display.input_sockets[0]['connection'] = conn2
        connections.append(conn2)
    
    # Execute
    nodes = [int1, sgnode, external_display]
    engine = ExecutionEngine()
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    # First input is 100, second uses default 10, result should be 110
    if success and str(external_display.display_value) == "110":
        print("✓ PASS: External display shows 110 (100 + 10)")
        return True
    else:
        print(f"✗ FAIL: Expected 110, got {external_display.display_value}")
        return False

if __name__ == '__main__':
    results = []
    results.append(test_scenario_1())
    results.append(test_scenario_2())
    results.append(test_scenario_3())
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("\n✓✓✓ ALL TESTS PASSED ✓✓✓")
    else:
        print(f"\n✗ {total - passed} test(s) failed")
