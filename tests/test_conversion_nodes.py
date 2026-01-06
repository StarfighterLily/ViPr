"""
Tests for conversion nodes: StringToIntNode, StringToFloatNode, BoolToStringNode
"""
import pytest
from nodes.conversion_nodes import StringToIntNode, StringToFloatNode, BoolToStringNode
from type_system import StringType, TypedValue, IntType, FloatType, BoolType

def test_string_to_int_true_false():
    # Test with "True" string
    node_true = StringToIntNode(0, 0)
    # Simulate input by setting up a mock connection with a value in the source
    from nodes.input_nodes import StringNode
    source_node = StringNode(0, 0)
    source_node.value = "True"
    source_node.compute()
    
    # Connect source to conversion node
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0],
        'target_node': node_true,
        'target_socket': node_true.input_sockets[0]
    }
    node_true.input_sockets[0]['connection'] = connection
    
    node_true.compute()
    result_true = node_true.values["result"]
    assert isinstance(result_true, TypedValue)
    assert result_true.value == 1
    assert isinstance(result_true.type, IntType)

    # Test with "False" string
    node_false = StringToIntNode(0, 0)
    source_node2 = StringNode(0, 0)
    source_node2.value = "False"
    source_node2.compute()
    
    connection2 = {
        'source_node': source_node2,
        'source_socket': source_node2.output_sockets[0],
        'target_node': node_false,
        'target_socket': node_false.input_sockets[0]
    }
    node_false.input_sockets[0]['connection'] = connection2
    
    node_false.compute()
    result_false = node_false.values["result"]
    assert isinstance(result_false, TypedValue)
    assert result_false.value == 0
    assert isinstance(result_false.type, IntType)

def test_string_to_float_true_false():
    # Test with "True" string
    node_true = StringToFloatNode(0, 0)
    from nodes.input_nodes import StringNode
    source_node = StringNode(0, 0)
    source_node.value = "True"
    source_node.compute()
    
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0],
        'target_node': node_true,
        'target_socket': node_true.input_sockets[0]
    }
    node_true.input_sockets[0]['connection'] = connection
    
    node_true.compute()
    result_true = node_true.values["result"]
    assert isinstance(result_true, TypedValue)
    assert result_true.value == 1.0
    assert isinstance(result_true.type, FloatType)

    # Test with "False" string
    node_false = StringToFloatNode(0, 0)
    source_node2 = StringNode(0, 0)
    source_node2.value = "False"
    source_node2.compute()
    
    connection2 = {
        'source_node': source_node2,
        'source_socket': source_node2.output_sockets[0],
        'target_node': node_false,
        'target_socket': node_false.input_sockets[0]
    }
    node_false.input_sockets[0]['connection'] = connection2
    
    node_false.compute()
    result_false = node_false.values["result"]
    assert isinstance(result_false, TypedValue)
    assert result_false.value == 0.0
    assert isinstance(result_false.type, FloatType)

def test_bool_to_string():
    # Test with True
    node_true = BoolToStringNode(0, 0)
    from nodes.input_nodes import BoolNode
    source_node = BoolNode(0, 0)
    source_node.value = True
    source_node.compute()
    
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0],
        'target_node': node_true,
        'target_socket': node_true.input_sockets[0]
    }
    node_true.input_sockets[0]['connection'] = connection
    
    node_true.compute()
    result_true = node_true.values["result"]
    assert isinstance(result_true, TypedValue)
    assert result_true.value == "True"
    assert isinstance(result_true.type, StringType)

    # Test with False
    node_false = BoolToStringNode(0, 0)
    source_node2 = BoolNode(0, 0)
    source_node2.value = False
    source_node2.compute()
    
    connection2 = {
        'source_node': source_node2,
        'source_socket': source_node2.output_sockets[0],
        'target_node': node_false,
        'target_socket': node_false.input_sockets[0]
    }
    node_false.input_sockets[0]['connection'] = connection2
    
    node_false.compute()
    result_false = node_false.values["result"]
    assert isinstance(result_false, TypedValue)
    assert result_false.value == "False"
    assert isinstance(result_false.type, StringType)
