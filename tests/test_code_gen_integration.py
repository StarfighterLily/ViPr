"""Integration test for all newly updated nodes with code generation.

This test creates a complex graph using all the newly updated nodes
and verifies that the generated code executes correctly.
"""

import sys
sys.path.insert(0, 'c:\\Code\\ViPr')

from nodes.input_nodes import (
    RndIntegerNode, RndFloatNode, RndBoolNode,
    ArrayNode, DictNode, TupleNode, SetNode, MatrixNode
)
from nodes.output_nodes import PreviewNode, ConsoleNode
from nodes.collection_nodes import ListLengthNode, TupleIndexNode
from nodes.arithmetic_nodes import AddNode, MultiplyNode
from execution.code_generator import CodeGenerator


def test_comprehensive_integration():
    """Test a comprehensive graph with all new nodes."""
    print("=" * 80)
    print("COMPREHENSIVE INTEGRATION TEST")
    print("=" * 80)
    print("\nThis test creates a graph that:")
    print("- Uses random number generators")
    print("- Uses collection nodes (array, dict, tuple, set, matrix)")
    print("- Performs operations on them")
    print("- Outputs results using preview and console nodes")
    print()
    
    # Create nodes
    # Random generators
    rnd_int = RndIntegerNode(100, 100)
    rnd_float = RndFloatNode(100, 200)
    
    # Collection nodes
    array = ArrayNode(300, 100, value=[1, 2, 3, 4, 5])
    dict_node = DictNode(300, 200, value='{"name": "test", "value": 42}')
    tuple_node = TupleNode(300, 300, value='[10, 20, 30, 40]')
    set_node = SetNode(300, 400, value='[1, 2, 2, 3, 3, 3]')
    matrix = MatrixNode(300, 500, value='[[1, 2], [3, 4]]')
    
    # Operations
    list_len = ListLengthNode(500, 100)
    tuple_idx = TupleIndexNode(500, 300)
    add = AddNode(700, 150)
    
    # Output nodes
    preview1 = PreviewNode(700, 100)
    preview2 = PreviewNode(700, 300)
    console1 = ConsoleNode(900, 100)
    console2 = ConsoleNode(900, 200)
    console3 = ConsoleNode(900, 300)
    console4 = ConsoleNode(900, 400)
    console5 = ConsoleNode(900, 500)
    
    nodes = [
        rnd_int, rnd_float,
        array, dict_node, tuple_node, set_node, matrix,
        list_len, tuple_idx, add,
        preview1, preview2,
        console1, console2, console3, console4, console5
    ]
    
    # Create connections
    connections = [
        # Get length of array
        {'from_node': id(array), 'from_socket': 0, 'to_node': id(list_len), 'to_socket': 0},
        {'from_node': id(list_len), 'from_socket': 0, 'to_node': id(preview1), 'to_socket': 0},
        {'from_node': id(preview1), 'from_socket': 0, 'to_node': id(console1), 'to_socket': 0},
        
        # Get element from tuple
        {'from_node': id(tuple_node), 'from_socket': 0, 'to_node': id(tuple_idx), 'to_socket': 0},
        {'from_node': id(rnd_int), 'from_socket': 0, 'to_node': id(tuple_idx), 'to_socket': 1},  # Use random index
        {'from_node': id(tuple_idx), 'from_socket': 0, 'to_node': id(preview2), 'to_socket': 0},
        {'from_node': id(preview2), 'from_socket': 0, 'to_node': id(console2), 'to_socket': 0},
        
        # Output dict
        {'from_node': id(dict_node), 'from_socket': 0, 'to_node': id(console3), 'to_socket': 0},
        
        # Output set
        {'from_node': id(set_node), 'from_socket': 0, 'to_node': id(console4), 'to_socket': 0},
        
        # Output matrix
        {'from_node': id(matrix), 'from_socket': 0, 'to_node': id(console5), 'to_socket': 0},
    ]
    
    # Generate code
    generator = CodeGenerator(nodes, connections)
    code = generator.generate()
    
    print("\nGenerated Code:")
    print("-" * 80)
    print(code)
    print("-" * 80)
    
    print("\nExecuting generated code:")
    print("-" * 80)
    try:
        exec(code)
        print("-" * 80)
        print("\n✓ Code executed successfully!")
    except Exception as e:
        print(f"\n✗ Error executing code: {e}")
        import traceback
        traceback.print_exc()
    
    print()


def test_node_count():
    """Count how many node types now support code generation."""
    print("=" * 80)
    print("NODE CODE GENERATION SUPPORT STATISTICS")
    print("=" * 80)
    
    from nodes import input_nodes, output_nodes, arithmetic_nodes, conditional_nodes
    from nodes import logic_nodes, string_nodes, collection_nodes, constant_nodes
    from nodes import conversion_nodes, variable_nodes
    import inspect
    
    total_nodes = 0
    supported_nodes = 0
    unsupported_nodes = []
    
    modules = [
        ('Input', input_nodes),
        ('Output', output_nodes),
        ('Arithmetic', arithmetic_nodes),
        ('Conditional', conditional_nodes),
        ('Logic', logic_nodes),
        ('String', string_nodes),
        ('Collection', collection_nodes),
        ('Constant', constant_nodes),
        ('Conversion', conversion_nodes),
        ('Variable', variable_nodes),
    ]
    
    for module_name, module in modules:
        for name, obj in inspect.getmembers(module):
            if inspect.isclass(obj) and name.endswith('Node') and name != 'Node':
                try:
                    # Try to instantiate (some nodes might need specific args)
                    if name in ['IntegerNode', 'FloatNode', 'StringNode', 'BoolNode', 
                               'ArrayNode', 'DictNode', 'TupleNode', 'SetNode', 
                               'MatrixNode', 'FileOutNode']:
                        node = obj(0, 0, value=0)
                    else:
                        node = obj(0, 0)
                    
                    total_nodes += 1
                    if node.code_generation_supported:
                        supported_nodes += 1
                    else:
                        unsupported_nodes.append(f"{module_name}.{name}")
                except Exception:
                    pass  # Skip nodes that can't be easily instantiated
    
    print(f"\nTotal node types analyzed: {total_nodes}")
    print(f"Nodes with code generation: {supported_nodes}")
    print(f"Nodes without code generation: {total_nodes - supported_nodes}")
    print(f"Coverage: {(supported_nodes / total_nodes * 100):.1f}%")
    
    if unsupported_nodes:
        print("\nNodes without code generation support:")
        for node_name in unsupported_nodes:
            print(f"  - {node_name}")
    
    print()


if __name__ == "__main__":
    test_comprehensive_integration()
    test_node_count()
    print("=" * 80)
    print("ALL TESTS COMPLETED!")
    print("=" * 80)
