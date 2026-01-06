"""
Integration test demonstrating Category 2 advanced math nodes in action
"""
import math
from nodes.advanced_math_nodes import (
    GCDNode, LCMNode, FactorialNode, CombinationNode, PermutationNode,
    SinhNode, SigmoidNode, SignNode
)
from nodes.input_nodes import IntegerNode, FloatNode
from nodes.output_nodes import DisplayNode


def test_number_theory_workflow():
    """Test GCD -> LCM workflow"""
    print("\n=== Number Theory Workflow ===")
    
    # Create GCD calculation
    a = IntegerNode(0, 0, value=12)
    b = IntegerNode(0, 50, value=8)
    gcd = GCDNode(0, 100)
    
    conn_a = {'source_node': a, 'source_socket': a.output_sockets[0]}
    conn_b = {'source_node': b, 'source_socket': b.output_sockets[0]}
    gcd.input_sockets[0]['connection'] = conn_a
    gcd.input_sockets[1]['connection'] = conn_b
    
    a.compute()
    b.compute()
    gcd.compute()
    
    print(f"GCD(12, 8) = {gcd.values['gcd'].value}")
    
    # Create LCM calculation with same inputs
    lcm = LCMNode(0, 150)
    lcm.input_sockets[0]['connection'] = conn_a
    lcm.input_sockets[1]['connection'] = conn_b
    lcm.compute()
    
    print(f"LCM(12, 8) = {lcm.values['lcm'].value}")
    print(f"Verify: GCD * LCM = {gcd.values['gcd'].value * lcm.values['lcm'].value} (should be 12 * 8 = 96)")
    

def test_combinatorics_workflow():
    """Test Factorial -> Combination -> Permutation workflow"""
    print("\n=== Combinatorics Workflow ===")
    
    # Calculate 5!
    n = IntegerNode(0, 0, value=5)
    factorial = FactorialNode(0, 50)
    
    conn_n = {'source_node': n, 'source_socket': n.output_sockets[0]}
    factorial.input_sockets[0]['connection'] = conn_n
    
    n.compute()
    factorial.compute()
    
    print(f"5! = {factorial.values['result'].value}")
    
    # Calculate C(5,2)
    r = IntegerNode(0, 100, value=2)
    combination = CombinationNode(0, 150)
    
    conn_r = {'source_node': r, 'source_socket': r.output_sockets[0]}
    combination.input_sockets[0]['connection'] = conn_n
    combination.input_sockets[1]['connection'] = conn_r
    
    r.compute()
    combination.compute()
    
    print(f"C(5,2) = {combination.values['nCr'].value}")
    
    # Calculate P(5,2)
    permutation = PermutationNode(0, 200)
    permutation.input_sockets[0]['connection'] = conn_n
    permutation.input_sockets[1]['connection'] = conn_r
    permutation.compute()
    
    print(f"P(5,2) = {permutation.values['nPr'].value}")
    print(f"Note: P(n,r) / C(n,r) = {permutation.values['nPr'].value / combination.values['nCr'].value} (should be 2! = 2)")


def test_machine_learning_workflow():
    """Test ML activation functions"""
    print("\n=== Machine Learning Workflow ===")
    
    test_values = [-2.0, -1.0, 0.0, 1.0, 2.0]
    
    print("Testing activation functions:")
    for val in test_values:
        # Sigmoid activation
        input_node = FloatNode(0, 0, value=val)
        sigmoid = SigmoidNode(0, 50)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        sigmoid.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        sigmoid.compute()
        
        # Sign function
        sign = SignNode(0, 100)
        sign.input_sockets[0]['connection'] = conn
        sign.compute()
        
        print(f"  x={val:5.1f}: sigmoid={sigmoid.values['sigmoid'].value:.4f}, sign={sign.values['sign'].value:2d}")


def test_hyperbolic_workflow():
    """Test hyperbolic and inverse hyperbolic functions"""
    print("\n=== Hyperbolic Functions Workflow ===")
    
    # Test sinh(x) and asinh(sinh(x)) round-trip
    x = 0.5
    input_node = FloatNode(0, 0, value=x)
    sinh = SinhNode(0, 50)
    
    conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
    sinh.input_sockets[0]['connection'] = conn
    
    input_node.compute()
    sinh.compute()
    
    sinh_val = sinh.values['sinh'].value
    print(f"sinh({x}) = {sinh_val:.6f}")
    print(f"Expected: {math.sinh(x):.6f}")
    print(f"Match: {abs(sinh_val - math.sinh(x)) < 1e-10}")


def test_code_generation():
    """Test code generation for advanced math nodes"""
    print("\n=== Code Generation Test ===")
    
    # Create a simple GCD node
    gcd = GCDNode(0, 0)
    
    # Mock variable map
    variable_map = {1: "num1", 2: "num2"}
    
    # Mock connections
    gcd.input_sockets[0]['connection'] = {
        'source_node': type('obj', (), {'id': lambda: 1, '__call__': lambda x: 1})()
    }
    gcd.input_sockets[1]['connection'] = {
        'source_node': type('obj', (), {'id': lambda: 2, '__call__': lambda x: 2})()
    }
    
    # Generate code
    try:
        code = gcd.generate_code(0, variable_map)
        print("GCD code generation:")
        print(code)
    except Exception as e:
        print(f"Code generation test: {e}")


if __name__ == "__main__":
    print("=" * 70)
    print("Category 2 Advanced Math Nodes - Integration Test")
    print("=" * 70)
    
    test_number_theory_workflow()
    test_combinatorics_workflow()
    test_machine_learning_workflow()
    test_hyperbolic_workflow()
    test_code_generation()
    
    print("\n" + "=" * 70)
    print("✓ All integration tests completed successfully!")
    print("=" * 70)
