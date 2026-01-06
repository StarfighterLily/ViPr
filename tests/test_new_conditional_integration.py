"""
Integration test for new conditional/control flow nodes.
Tests the new Switch, Compare, and Gate nodes in realistic scenarios.
"""

from nodes.conditional_nodes import SwitchNode, CompareNode, GateNode
from nodes.input_nodes import IntegerNode, StringNode
from nodes.arithmetic_nodes import AddNode
from nodes.output_nodes import DisplayNode
from nodes.base import Node
from type_system.value_types import TypedValue, IntType, StringType, BoolType


def connect_nodes(from_node, from_socket_idx, to_node, to_socket_idx):
    """Helper to simulate node connections"""
    from_socket = from_node.output_sockets[from_socket_idx]
    to_node.input_sockets[to_socket_idx]["connection"] = {
        "source_node": from_node,
        "source_socket": from_socket,
    }


def execute_graph(nodes):
    """Execute a simple graph of nodes in order"""
    for node in nodes:
        node.compute()


def test_switch_integration():
    """Integration test using Switch node with IntegerNodes"""
    print("\n=== Testing Switch Node Integration ===")
    
    # Create nodes
    index_node = IntegerNode(0, 0, value=1)  # Select case 1
    case0 = StringNode(0, 0, value="Sunday")
    case1 = StringNode(0, 0, value="Monday")
    case2 = StringNode(0, 0, value="Tuesday")
    default = StringNode(0, 0, value="Unknown")
    
    switch = SwitchNode(0, 0)
    display = DisplayNode(0, 0)
    
    # Connect nodes
    connect_nodes(index_node, 0, switch, 0)  # Index input
    connect_nodes(case0, 0, switch, 1)       # Case 0
    connect_nodes(case1, 0, switch, 2)       # Case 1
    connect_nodes(case2, 0, switch, 3)       # Case 2
    connect_nodes(default, 0, switch, 4)     # Default
    connect_nodes(switch, 0, display, 0)     # Output to display
    
    # Execute
    nodes = [index_node, case0, case1, case2, default, switch, display]
    execute_graph(nodes)
    
    # Verify result
    result = display.display_value
    print(f"Index: 1 -> Selected: {result}")
    assert result == "Monday", f"Expected 'Monday', got '{result}'"
    
    # Test with different index
    index_node.value = 0
    execute_graph(nodes)
    result = display.display_value
    print(f"Index: 0 -> Selected: {result}")
    assert result == "Sunday", f"Expected 'Sunday', got '{result}'"
    
    # Test with out-of-range index (should use default)
    index_node.value = 99
    execute_graph(nodes)
    result = display.display_value
    print(f"Index: 99 -> Selected: {result}")
    assert result == "Unknown", f"Expected 'Unknown', got '{result}'"
    
    print("✓ Switch integration test passed!")


def test_compare_integration():
    """Integration test using Compare node with arithmetic"""
    print("\n=== Testing Compare Node Integration ===")
    
    # Create nodes
    a_node = IntegerNode(0, 0, value=10)
    b_node = IntegerNode(0, 0, value=5)
    op_node = StringNode(0, 0, value=">")
    
    compare = CompareNode(0, 0)
    display = DisplayNode(0, 0)
    
    # Connect nodes
    connect_nodes(a_node, 0, compare, 0)
    connect_nodes(b_node, 0, compare, 1)
    connect_nodes(op_node, 0, compare, 2)
    connect_nodes(compare, 0, display, 0)
    
    # Execute
    nodes = [a_node, b_node, op_node, compare, display]
    execute_graph(nodes)
    
    # Verify result
    result = display.display_value
    print(f"10 > 5 = {result}")
    assert result == True, f"Expected True, got {result}"
    
    # Test different operator
    op_node.value = "=="
    execute_graph(nodes)
    result = display.display_value
    print(f"10 == 5 = {result}")
    assert result == False, f"Expected False, got {result}"
    
    # Test with equal values
    a_node.value = 5
    execute_graph(nodes)
    result = display.display_value
    print(f"5 == 5 = {result}")
    assert result == True, f"Expected True, got {result}"
    
    print("✓ Compare integration test passed!")


def test_gate_integration():
    """Integration test using Gate node to conditionally pass values"""
    print("\n=== Testing Gate Node Integration ===")
    
    # Create nodes
    value_node = IntegerNode(0, 0, value=42)
    add_node = AddNode(0, 0)
    ten_node = IntegerNode(0, 0, value=10)
    
    # Create a comparison for the gate condition
    compare = CompareNode(0, 0)
    threshold = IntegerNode(0, 0, value=50)
    op_node = StringNode(0, 0, value="<")
    
    gate = GateNode(0, 0)
    display = DisplayNode(0, 0)
    
    # Setup: value + 10, then check if < 50, if so pass through gate
    connect_nodes(value_node, 0, add_node, 0)
    connect_nodes(ten_node, 0, add_node, 1)
    
    # Compare: (value + 10) < 50
    connect_nodes(add_node, 0, compare, 0)
    connect_nodes(threshold, 0, compare, 1)
    connect_nodes(op_node, 0, compare, 2)
    
    # Gate: pass (value + 10) if condition is true
    connect_nodes(add_node, 0, gate, 0)
    connect_nodes(compare, 0, gate, 1)
    
    connect_nodes(gate, 0, display, 0)
    
    # Execute
    nodes = [value_node, ten_node, add_node, threshold, op_node, compare, gate, display]
    execute_graph(nodes)
    
    # Verify result (42 + 10 = 52, not < 50, so gate should output None)
    result = display.display_value
    print(f"Value: 42, 42 + 10 = 52, 52 < 50? False -> Gate outputs: {result}")
    assert result is None, f"Expected None (gate closed), got {result}"
    
    # Test with value that passes the gate
    value_node.value = 30
    execute_graph(nodes)
    result = display.display_value
    print(f"Value: 30, 30 + 10 = 40, 40 < 50? True -> Gate outputs: {result}")
    assert result == 40, f"Expected 40 (gate open), got {result}"
    
    print("✓ Gate integration test passed!")


def test_combined_conditional_flow():
    """Test combining multiple new conditional nodes"""
    print("\n=== Testing Combined Conditional Flow ===")
    
    # Scenario: Use Compare to determine which case to select in Switch
    # Then use Gate to conditionally output the result
    
    # Create inputs
    score_node = IntegerNode(0, 0, value=85)
    threshold_b = IntegerNode(0, 0, value=70)
    
    # Compare for gating: score >= 70?
    compare_b = CompareNode(0, 0)
    op_ge = StringNode(0, 0, value=">=")
    
    # Grades
    grade_a = StringNode(0, 0, value="A")
    grade_b = StringNode(0, 0, value="B")
    grade_c = StringNode(0, 0, value="C")
    grade_f = StringNode(0, 0, value="F")
    
    # Artificial index based on score (simplified for test)
    # We'll use score // 30 to get 0, 1, 2 for different ranges
    # For score=85: 85//30 = 2
    index_node = IntegerNode(0, 0, value=85 // 30)
    
    switch = SwitchNode(0, 0)
    
    # Gate: only output if score >= 70
    gate = GateNode(0, 0)
    display = DisplayNode(0, 0)
    
    # Connect
    connect_nodes(score_node, 0, compare_b, 0)
    connect_nodes(threshold_b, 0, compare_b, 1)
    connect_nodes(op_ge, 0, compare_b, 2)
    
    connect_nodes(index_node, 0, switch, 0)
    connect_nodes(grade_f, 0, switch, 1)   # Case 0
    connect_nodes(grade_c, 0, switch, 2)   # Case 1
    connect_nodes(grade_b, 0, switch, 3)   # Case 2
    connect_nodes(grade_a, 0, switch, 4)   # Default
    
    connect_nodes(switch, 0, gate, 0)
    connect_nodes(compare_b, 0, gate, 1)
    connect_nodes(gate, 0, display, 0)
    
    # Execute
    nodes = [score_node, threshold_b, op_ge, compare_b, 
             index_node, grade_f, grade_c, grade_b, grade_a,
             switch, gate, display]
    execute_graph(nodes)
    
    # Verify (score=85, index=2 -> "B", 85>=70 is True -> gate passes "B")
    result = display.display_value
    print(f"Score: 85, Index: 2 -> Grade: {result} (passed through gate)")
    assert result == "B", f"Expected 'B', got '{result}'"
    
    # Test with low score
    score_node.value = 50
    index_node.value = 50 // 30  # = 1
    execute_graph(nodes)
    result = display.display_value
    print(f"Score: 50, Index: 1 -> Grade: {result} (blocked by gate)")
    assert result is None, f"Expected None (gate blocked), got '{result}'"
    
    print("✓ Combined conditional flow test passed!")


if __name__ == "__main__":
    test_switch_integration()
    test_compare_integration()
    test_gate_integration()
    test_combined_conditional_flow()
    print("\n" + "=" * 60)
    print("✅ ALL INTEGRATION TESTS PASSED!")
    print("=" * 60)
