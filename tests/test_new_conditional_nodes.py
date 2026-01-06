"""
Tests for new conditional/control flow nodes: Switch, Compare, and Gate.
"""

from nodes.conditional_nodes import SwitchNode, CompareNode, GateNode
from nodes.base import Node
from type_system.value_types import TypedValue, IntType, StringType, BoolType, FloatType, AnyType


class SimpleSource(Node):
    """A tiny source node used in tests."""

    def __init__(self, x, y, name="out", value=None, vtype=None):
        super().__init__(x, y, 50, 30, title="src")
        self.add_output(name, [vtype if vtype is not None else AnyType()])

        if isinstance(value, TypedValue):
            self.values[name] = value
        else:
            self.values[name] = TypedValue(value, vtype if vtype is not None else AnyType())

    def compute(self):
        return


def connect(src, src_name, target, target_index):
    """Simulate connecting src output to target input socket index."""
    src_socket = src.output_sockets[0]
    target.input_sockets[target_index]["connection"] = {
        "source_node": src,
        "source_socket": src_socket,
    }


def test_switch_node():
    """Test the Switch node with different index values"""
    node = SwitchNode(0, 0)
    
    # Create source nodes
    index_src = SimpleSource(0, 0, "out", 0, IntType())
    case0_src = SimpleSource(0, 0, "out", "Case 0 Result", StringType())
    case1_src = SimpleSource(0, 0, "out", "Case 1 Result", StringType())
    case2_src = SimpleSource(0, 0, "out", "Case 2 Result", StringType())
    default_src = SimpleSource(0, 0, "out", "Default Result", StringType())
    
    # Connect sources to switch node
    connect(index_src, "out", node, 0)
    connect(case0_src, "out", node, 1)
    connect(case1_src, "out", node, 2)
    connect(case2_src, "out", node, 3)
    connect(default_src, "out", node, 4)
    
    # Test case 0
    index_src.values["out"] = TypedValue(0, IntType())
    node.compute()
    assert node.values["out"].value == "Case 0 Result"
    
    # Test case 1
    index_src.values["out"] = TypedValue(1, IntType())
    node.compute()
    assert node.values["out"].value == "Case 1 Result"
    
    # Test case 2
    index_src.values["out"] = TypedValue(2, IntType())
    node.compute()
    assert node.values["out"].value == "Case 2 Result"
    
    # Test default (out of range)
    index_src.values["out"] = TypedValue(10, IntType())
    node.compute()
    assert node.values["out"].value == "Default Result"
    
    # Test negative index (should use default)
    index_src.values["out"] = TypedValue(-1, IntType())
    node.compute()
    assert node.values["out"].value == "Default Result"
    
    print("✓ SwitchNode tests passed")


def test_compare_node():
    """Test the Compare node with different operators"""
    node = CompareNode(0, 0)
    
    # Create source nodes
    a_src = SimpleSource(0, 0, "out", 5, IntType())
    b_src = SimpleSource(0, 0, "out", 5, IntType())
    op_src = SimpleSource(0, 0, "out", "==", StringType())
    
    # Connect sources
    connect(a_src, "out", node, 0)
    connect(b_src, "out", node, 1)
    connect(op_src, "out", node, 2)
    
    # Test equality
    node.compute()
    assert node.values["out"].value == True
    
    # Test inequality
    op_src.values["out"] = TypedValue("!=", StringType())
    node.compute()
    assert node.values["out"].value == False
    
    # Test less than
    a_src.values["out"] = TypedValue(3, IntType())
    op_src.values["out"] = TypedValue("<", StringType())
    node.compute()
    assert node.values["out"].value == True
    
    # Test greater than
    op_src.values["out"] = TypedValue(">", StringType())
    node.compute()
    assert node.values["out"].value == False
    
    # Test less than or equal
    a_src.values["out"] = TypedValue(5, IntType())
    op_src.values["out"] = TypedValue("<=", StringType())
    node.compute()
    assert node.values["out"].value == True
    
    # Test greater than or equal
    op_src.values["out"] = TypedValue(">=", StringType())
    node.compute()
    assert node.values["out"].value == True
    
    # Test with floats
    a_src.values["out"] = TypedValue(3.5, FloatType())
    b_src.values["out"] = TypedValue(2.5, FloatType())
    op_src.values["out"] = TypedValue(">", StringType())
    node.compute()
    assert node.values["out"].value == True
    
    print("✓ CompareNode tests passed")


def test_gate_node():
    """Test the Gate node with true and false conditions"""
    node = GateNode(0, 0)
    
    # Create source nodes
    value_src = SimpleSource(0, 0, "out", 42, IntType())
    cond_src = SimpleSource(0, 0, "out", True, BoolType())
    
    # Connect sources
    connect(value_src, "out", node, 0)
    connect(cond_src, "out", node, 1)
    
    # Test with condition True - should pass through value
    node.compute()
    assert node.values["out"].value == 42
    
    # Test with condition False - should output None
    cond_src.values["out"] = TypedValue(False, BoolType())
    node.compute()
    assert node.values["out"].value is None
    
    # Test with string value and True condition
    value_src.values["out"] = TypedValue("Hello", StringType())
    cond_src.values["out"] = TypedValue(True, BoolType())
    node.compute()
    assert node.values["out"].value == "Hello"
    
    # Test with string value and False condition
    cond_src.values["out"] = TypedValue(False, BoolType())
    node.compute()
    assert node.values["out"].value is None
    
    print("✓ GateNode tests passed")


def test_switch_code_generation():
    """Test code generation for Switch node"""
    node = SwitchNode(0, 0)
    
    # Create source nodes and connect them
    index_src = SimpleSource(0, 0)
    case0_src = SimpleSource(0, 0)
    case1_src = SimpleSource(0, 0)
    case2_src = SimpleSource(0, 0)
    default_src = SimpleSource(0, 0)
    
    connect(index_src, "out", node, 0)
    connect(case0_src, "out", node, 1)
    connect(case1_src, "out", node, 2)
    connect(case2_src, "out", node, 3)
    connect(default_src, "out", node, 4)
    
    # Manually set up connected_to for code generation (simulates what CodeGenerator does)
    node.input_sockets[0]['connected_to'] = id(index_src)
    node.input_sockets[1]['connected_to'] = id(case0_src)
    node.input_sockets[2]['connected_to'] = id(case1_src)
    node.input_sockets[3]['connected_to'] = id(case2_src)
    node.input_sockets[4]['connected_to'] = id(default_src)
    
    variable_map = {
        id(index_src): "index_var",
        id(case0_src): "case0_value",
        id(case1_src): "case1_value",
        id(case2_src): "case2_value",
        id(default_src): "default_value",
    }
    
    code = node.generate_code(0, variable_map)
    assert "switch_result" in code
    assert "{0: case0_value, 1: case1_value, 2: case2_value}.get(index_var, default_value)" in code
    
    print("✓ SwitchNode code generation tests passed")


def test_compare_code_generation():
    """Test code generation for Compare node"""
    node = CompareNode(0, 0)
    
    # Create source nodes and connect them
    a_src = SimpleSource(0, 0)
    b_src = SimpleSource(0, 0)
    op_src = SimpleSource(0, 0)
    
    connect(a_src, "out", node, 0)
    connect(b_src, "out", node, 1)
    connect(op_src, "out", node, 2)
    
    # Manually set up connected_to for code generation
    node.input_sockets[0]['connected_to'] = id(a_src)
    node.input_sockets[1]['connected_to'] = id(b_src)
    node.input_sockets[2]['connected_to'] = id(op_src)
    
    variable_map = {
        id(a_src): "a_var",
        id(b_src): "b_var",
        id(op_src): "op_var",
    }
    
    code = node.generate_code(0, variable_map)
    assert "compare_result" in code
    assert "if op_var == '=='" in code
    assert "a_var == b_var" in code
    
    print("✓ CompareNode code generation tests passed")


def test_gate_code_generation():
    """Test code generation for Gate node"""
    node = GateNode(0, 0)
    
    # Create source nodes and connect them
    value_src = SimpleSource(0, 0)
    cond_src = SimpleSource(0, 0)
    
    connect(value_src, "out", node, 0)
    connect(cond_src, "out", node, 1)
    
    # Manually set up connected_to for code generation
    node.input_sockets[0]['connected_to'] = id(value_src)
    node.input_sockets[1]['connected_to'] = id(cond_src)
    
    variable_map = {
        id(value_src): "value_var",
        id(cond_src): "cond_var",
    }
    
    code = node.generate_code(0, variable_map)
    assert "gate_result" in code
    assert "value_var if cond_var else None" in code
    
    print("✓ GateNode code generation tests passed")


if __name__ == "__main__":
    test_switch_node()
    test_compare_node()
    test_gate_node()
    test_switch_code_generation()
    test_compare_code_generation()
    test_gate_code_generation()
    print("\n✅ All new conditional node tests passed!")
