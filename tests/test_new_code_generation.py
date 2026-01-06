"""Test code generation for newly added nodes.

This test verifies that code generation works for the nodes that were
recently added with code generation support.
"""

import sys
sys.path.insert(0, 'c:\\Code\\ViPr')

from nodes.input_nodes import (
    RndIntegerNode, RndFloatNode, RndBoolNode,
    ArrayNode, DictNode, TupleNode, SetNode, MatrixNode
)
from nodes.output_nodes import PreviewNode, FileOutNode, ConsoleNode
from execution.code_generator import CodeGenerator


def test_random_nodes():
    """Test code generation for random value nodes."""
    print("=" * 60)
    print("Test 1: Random Value Nodes")
    print("=" * 60)
    
    # Create nodes
    rnd_int = RndIntegerNode(100, 100)
    rnd_float = RndFloatNode(100, 200)
    rnd_bool = RndBoolNode(100, 300)
    console1 = ConsoleNode(300, 100)
    console2 = ConsoleNode(300, 200)
    console3 = ConsoleNode(300, 300)
    
    nodes = [rnd_int, rnd_float, rnd_bool, console1, console2, console3]
    
    # Create connections
    connections = [
        {'from_node': id(rnd_int), 'from_socket': 0, 'to_node': id(console1), 'to_socket': 0},
        {'from_node': id(rnd_float), 'from_socket': 0, 'to_node': id(console2), 'to_socket': 0},
        {'from_node': id(rnd_bool), 'from_socket': 0, 'to_node': id(console3), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    print()


def test_collection_nodes():
    """Test code generation for collection nodes."""
    print("=" * 60)
    print("Test 2: Collection Nodes (Array, Dict, Tuple, Set)")
    print("=" * 60)
    
    # Create nodes
    array = ArrayNode(100, 100, value=[1, 2, 3, 4, 5])
    dict_node = DictNode(100, 200, value='{"a": 1, "b": 2}')
    tuple_node = TupleNode(100, 300, value='[10, 20, 30]')
    set_node = SetNode(100, 400, value='[1, 2, 3, 3, 2, 1]')
    console1 = ConsoleNode(300, 100)
    console2 = ConsoleNode(300, 200)
    console3 = ConsoleNode(300, 300)
    console4 = ConsoleNode(300, 400)
    
    nodes = [array, dict_node, tuple_node, set_node, 
             console1, console2, console3, console4]
    
    # Create connections
    connections = [
        {'from_node': id(array), 'from_socket': 0, 'to_node': id(console1), 'to_socket': 0},
        {'from_node': id(dict_node), 'from_socket': 0, 'to_node': id(console2), 'to_socket': 0},
        {'from_node': id(tuple_node), 'from_socket': 0, 'to_node': id(console3), 'to_socket': 0},
        {'from_node': id(set_node), 'from_socket': 0, 'to_node': id(console4), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    print()


def test_preview_node():
    """Test code generation for preview node (pass-through)."""
    print("=" * 60)
    print("Test 3: Preview Node (Pass-through)")
    print("=" * 60)
    
    # Create nodes
    array = ArrayNode(100, 100, value=[10, 20, 30])
    preview = PreviewNode(300, 100)
    console = ConsoleNode(500, 100)
    
    nodes = [array, preview, console]
    
    # Create connections
    connections = [
        {'from_node': id(array), 'from_socket': 0, 'to_node': id(preview), 'to_socket': 0},
        {'from_node': id(preview), 'from_socket': 0, 'to_node': id(console), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    print()


def test_matrix_node():
    """Test code generation for matrix node."""
    print("=" * 60)
    print("Test 4: Matrix Node")
    print("=" * 60)
    
    # Create nodes
    matrix = MatrixNode(100, 100, value='[[1, 2, 3], [4, 5, 6]]')
    console = ConsoleNode(300, 100)
    
    nodes = [matrix, console]
    
    # Create connections
    connections = [
        {'from_node': id(matrix), 'from_socket': 0, 'to_node': id(console), 'to_socket': 0}
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 60)
    print(code)
    print("-" * 60)
    print()


if __name__ == "__main__":
    test_random_nodes()
    test_collection_nodes()
    test_preview_node()
    test_matrix_node()
    print("All tests completed!")
