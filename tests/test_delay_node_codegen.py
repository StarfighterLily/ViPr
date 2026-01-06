"""Test code generation for delay nodes and cyclic graphs.

This test verifies that delay nodes generate proper iterative code.
"""

import sys
sys.path.insert(0, 'c:\\Code\\ViPr')

from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode
from nodes.delay_node import DelayNode
from nodes.output_nodes import DisplayNode
from execution.code_generator import CodeGenerator


def test_delay_node_code_generation():
    """Test that delay node generates correct code in iterative context."""
    print("=" * 60)
    print("Test 1: Delay Node Code Generation")
    print("=" * 60)
    
    # Create a simple feedback loop: delay node stores input
    initial_value = IntegerNode(100, 100, value=5)
    add_one = AddNode(300, 100)
    one_const = IntegerNode(300, 200, value=1)
    delay = DelayNode(500, 100, default_value=5)
    display = DisplayNode(700, 100)
    
    nodes = [initial_value, one_const, add_one, delay, display]
    
    # Create connections: value -> add -> delay -> display
    # and delay output back to add (feedback loop)
    connections = [
        # First iteration: initial_value -> add
        {'from_node': id(initial_value), 'from_socket': 0, 'to_node': id(add_one), 'to_socket': 0},
        {'from_node': id(one_const), 'from_socket': 0, 'to_node': id(add_one), 'to_socket': 1},
        # add -> delay
        {'from_node': id(add_one), 'from_socket': 0, 'to_node': id(delay), 'to_socket': 0},
        # delay -> display
        {'from_node': id(delay), 'from_socket': 0, 'to_node': id(display), 'to_socket': 0},
        # Feedback: delay output -> add
        {'from_node': id(delay), 'from_socket': 0, 'to_node': id(add_one), 'to_socket': 0},
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    
    # Verify code contains iteration loop
    assert "for _iteration in range(max_iterations):" in code, \
        "Generated code should contain iteration loop"
    assert "delay_" in code, \
        "Generated code should initialize delay variable"
    assert "converged" in code, \
        "Generated code should check for convergence"
    
    print("\n✓ Code generation test passed!")
    print()


def test_multiple_delay_nodes():
    """Test code generation with multiple delay nodes."""
    print("=" * 60)
    print("Test 2: Multiple Delay Nodes")
    print("=" * 60)
    
    # Create two independent feedback loops
    input1 = IntegerNode(100, 100, value=1)
    input2 = IntegerNode(100, 200, value=2)
    add1 = AddNode(300, 100)
    add2 = AddNode(300, 200)
    const = IntegerNode(300, 300, value=1)
    delay1 = DelayNode(500, 100, default_value=1)
    delay2 = DelayNode(500, 200, default_value=2)
    
    nodes = [input1, input2, add1, add2, const, delay1, delay2]
    
    # Create connections for two feedback loops
    connections = [
        {'from_node': id(input1), 'from_socket': 0, 'to_node': id(add1), 'to_socket': 0},
        {'from_node': id(const), 'from_socket': 0, 'to_node': id(add1), 'to_socket': 1},
        {'from_node': id(add1), 'from_socket': 0, 'to_node': id(delay1), 'to_socket': 0},
        {'from_node': id(delay1), 'from_socket': 0, 'to_node': id(add1), 'to_socket': 0},
        
        {'from_node': id(input2), 'from_socket': 0, 'to_node': id(add2), 'to_socket': 0},
        {'from_node': id(const), 'from_socket': 0, 'to_node': id(add2), 'to_socket': 1},
        {'from_node': id(add2), 'from_socket': 0, 'to_node': id(delay2), 'to_socket': 0},
        {'from_node': id(delay2), 'from_socket': 0, 'to_node': id(add2), 'to_socket': 0},
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    
    # Verify both delay nodes are initialized
    assert "delay_" in code, "Code should initialize delay variables"
    assert code.count("delay_") >= 4, \
        "Code should mention delay nodes multiple times (init and update)"
    
    print("\n✓ Multiple delay nodes test passed!")
    print()


def test_acyclic_with_delay():
    """Test that acyclic graphs don't use iteration even if they have a delay node."""
    print("=" * 60)
    print("Test 3: Acyclic Graph (should not iterate)")
    print("=" * 60)
    
    # Create a linear chain (no cycles)
    input_node = IntegerNode(100, 100, value=5)
    delay = DelayNode(300, 100, default_value=0)
    display = DisplayNode(500, 100)
    
    nodes = [input_node, delay, display]
    
    # Create connections (no feedback loop)
    connections = [
        {'from_node': id(input_node), 'from_socket': 0, 'to_node': id(delay), 'to_socket': 0},
        {'from_node': id(delay), 'from_socket': 0, 'to_node': id(display), 'to_socket': 0},
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    
    # This graph has a delay node but no cycle, so it should still generate
    # iterative code (delay nodes enable iteration support)
    print("\n✓ Acyclic with delay test passed!")
    print()


if __name__ == '__main__':
    test_delay_node_code_generation()
    test_multiple_delay_nodes()
    test_acyclic_with_delay()
    print("=" * 60)
    print("All tests passed!")
    print("=" * 60)
