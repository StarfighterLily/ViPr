"""Test code generation functionality.

This test creates a simple node graph and generates Python code from it.
"""

import sys
sys.path.insert(0, 'c:\\Code\\ViPr')

from nodes.input_nodes import IntegerNode, FloatNode, StringNode
from nodes.arithmetic_nodes import AddNode, SubtractNode, MultiplyNode
from nodes.conditional_nodes import GreaterThanNode, IfNode
from nodes.output_nodes import DisplayNode
from execution.code_generator import CodeGenerator


def test_simple_arithmetic():
    """Test code generation for simple arithmetic operations."""
    print("=" * 60)
    print("Test 1: Simple Arithmetic (a + b)")
    print("=" * 60)
    
    # Create nodes
    int_a = IntegerNode(100, 100, value=5)
    int_b = IntegerNode(100, 200, value=10)
    add = AddNode(300, 150)
    display = DisplayNode(500, 150)
    
    nodes = [int_a, int_b, add, display]
    
    # Create connections
    connections = [
        {'from_node': id(int_a), 'from_socket': 0, 'to_node': id(add), 'to_socket': 0},
        {'from_node': id(int_b), 'from_socket': 0, 'to_node': id(add), 'to_socket': 1},
        {'from_node': id(add), 'from_socket': 0, 'to_node': id(display), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    
    # Execute the generated code
    print("\nExecution Result:")
    exec(code)
    print()


def test_conditional():
    """Test code generation with conditional logic."""
    print("=" * 60)
    print("Test 2: Conditional Logic (if a > b then a else b)")
    print("=" * 60)
    
    # Create nodes
    int_a = IntegerNode(100, 100, value=15)
    int_b = IntegerNode(100, 200, value=10)
    gt = GreaterThanNode(300, 150)
    if_node = IfNode(500, 150)
    display = DisplayNode(700, 150)
    
    nodes = [int_a, int_b, gt, if_node, display]
    
    # Create connections
    connections = [
        # Compare a > b
        {'from_node': id(int_a), 'from_socket': 0, 'to_node': id(gt), 'to_socket': 0},
        {'from_node': id(int_b), 'from_socket': 0, 'to_node': id(gt), 'to_socket': 1},
        # If condition result
        {'from_node': id(gt), 'from_socket': 0, 'to_node': id(if_node), 'to_socket': 0},
        # True branch: return a
        {'from_node': id(int_a), 'from_socket': 0, 'to_node': id(if_node), 'to_socket': 1},
        # False branch: return b
        {'from_node': id(int_b), 'from_socket': 0, 'to_node': id(if_node), 'to_socket': 2},
        # Display result
        {'from_node': id(if_node), 'from_socket': 0, 'to_node': id(display), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    
    # Execute the generated code
    print("\nExecution Result:")
    exec(code)
    print()


def test_complex_expression():
    """Test code generation for a more complex expression."""
    print("=" * 60)
    print("Test 3: Complex Expression ((a + b) * (a - b))")
    print("=" * 60)
    
    # Create nodes
    int_a = IntegerNode(100, 100, value=8)
    int_b = IntegerNode(100, 200, value=3)
    add = AddNode(300, 100)
    sub = SubtractNode(300, 200)
    mult = MultiplyNode(500, 150)
    display = DisplayNode(700, 150)
    
    nodes = [int_a, int_b, add, sub, mult, display]
    
    # Create connections
    connections = [
        # a + b
        {'from_node': id(int_a), 'from_socket': 0, 'to_node': id(add), 'to_socket': 0},
        {'from_node': id(int_b), 'from_socket': 0, 'to_node': id(add), 'to_socket': 1},
        # a - b
        {'from_node': id(int_a), 'from_socket': 0, 'to_node': id(sub), 'to_socket': 0},
        {'from_node': id(int_b), 'from_socket': 0, 'to_node': id(sub), 'to_socket': 1},
        # (a + b) * (a - b)
        {'from_node': id(add), 'from_socket': 0, 'to_node': id(mult), 'to_socket': 0},
        {'from_node': id(sub), 'from_socket': 0, 'to_node': id(mult), 'to_socket': 1},
        # Display result
        {'from_node': id(mult), 'from_socket': 0, 'to_node': id(display), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    
    # Execute the generated code
    print("\nExecution Result:")
    exec(code)
    print("\n")


def test_function_generation():
    """Test generating a complete function."""
    print("=" * 60)
    print("Test 4: Function Generation")
    print("=" * 60)
    
    # Create a simple add function graph
    int_a = IntegerNode(100, 100, value=5)
    int_b = IntegerNode(100, 200, value=10)
    add = AddNode(300, 150)
    
    nodes = [int_a, int_b, add]
    
    connections = [
        {'from_node': id(int_a), 'from_socket': 0, 'to_node': id(add), 'to_socket': 0},
        {'from_node': id(int_b), 'from_socket': 0, 'to_node': id(add), 'to_socket': 1}
    ]
    
    # Generate function
    generator = CodeGenerator(nodes, connections)
    func_code = generator.generate_function("my_calculation")
    
    print("\nGenerated Function:")
    print("-" * 60)
    print(func_code)
    print("-" * 60)
    print()


if __name__ == "__main__":
    test_simple_arithmetic()
    test_conditional()
    test_complex_expression()
    test_function_generation()
    
    print("=" * 60)
    print("All tests completed!")
    print("=" * 60)
