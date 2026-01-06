"""Tests for base node class type support"""

import pytest
from nodes.base import Node
from type_system import (
    IntType, FloatType, StringType, AnyType, TypedValue, ErrorType
)


class SimpleNode(Node):
    """Simple test node for testing type support"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Test")
        self.compute_count = 0
    
    def compute(self):
        self.compute_count += 1


def test_add_input_with_types():
    """Test that add_input accepts type parameters"""
    node = SimpleNode(0, 0)
    node.add_input("test_input", [IntType(), FloatType()])
    
    assert len(node.input_sockets) == 1
    assert node.input_sockets[0]['name'] == "test_input"
    assert len(node.input_sockets[0]['accepted_types']) == 2
    assert isinstance(node.input_sockets[0]['accepted_types'][0], IntType)
    assert isinstance(node.input_sockets[0]['accepted_types'][1], FloatType)


def test_add_input_defaults_to_any_type():
    """Test that add_input defaults to AnyType when no types specified"""
    node = SimpleNode(0, 0)
    node.add_input("test_input")
    
    assert len(node.input_sockets) == 1
    assert len(node.input_sockets[0]['accepted_types']) == 1
    assert isinstance(node.input_sockets[0]['accepted_types'][0], AnyType)


def test_add_output_with_types():
    """Test that add_output accepts type parameters"""
    node = SimpleNode(0, 0)
    node.add_output("test_output", [StringType()])
    
    assert len(node.output_sockets) == 1
    assert node.output_sockets[0]['name'] == "test_output"
    assert len(node.output_sockets[0]['output_types']) == 1
    assert isinstance(node.output_sockets[0]['output_types'][0], StringType)


def test_add_output_defaults_to_any_type():
    """Test that add_output defaults to AnyType when no types specified"""
    node = SimpleNode(0, 0)
    node.add_output("test_output")
    
    assert len(node.output_sockets) == 1
    assert len(node.output_sockets[0]['output_types']) == 1
    assert isinstance(node.output_sockets[0]['output_types'][0], AnyType)


def test_add_output_initializes_typed_value():
    """Test that add_output initializes values with TypedValue"""
    node = SimpleNode(0, 0)
    node.add_output("test_output", [IntType()])
    
    assert "test_output" in node.values
    assert isinstance(node.values["test_output"], TypedValue)
    assert node.values["test_output"].value is None
    assert isinstance(node.values["test_output"].type, AnyType)


def test_get_input_value_with_no_connection():
    """Test _get_input_value returns default when no connection"""
    node = SimpleNode(0, 0)
    node.add_input("test_input", [IntType()])
    
    result = node._get_input_value(0, 42)
    
    assert isinstance(result, TypedValue)
    assert result.value == 42
    assert isinstance(result.type, IntType)


def test_get_input_value_with_connection():
    """Test _get_input_value retrieves value from connected node"""
    source_node = SimpleNode(0, 0)
    source_node.add_output("out", [IntType()])
    source_node.values["out"] = TypedValue(100, IntType())
    
    target_node = SimpleNode(100, 0)
    target_node.add_input("in", [IntType()])
    
    # Simulate connection
    target_node.input_sockets[0]['connection'] = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0]
    }
    
    result = target_node._get_input_value(0, 0)
    
    assert isinstance(result, TypedValue)
    assert result.value == 100
    assert isinstance(result.type, IntType)


def test_get_input_value_wraps_raw_values():
    """Test _get_input_value wraps raw values in TypedValue"""
    source_node = SimpleNode(0, 0)
    source_node.add_output("out", [IntType()])
    source_node.values["out"] = 42  # Raw value, not TypedValue
    
    target_node = SimpleNode(100, 0)
    target_node.add_input("in", [IntType()])
    
    # Simulate connection
    target_node.input_sockets[0]['connection'] = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0]
    }
    
    result = target_node._get_input_value(0, 0)
    
    assert isinstance(result, TypedValue)
    assert result.value == 42
    assert isinstance(result.type, IntType)


def test_get_input_value_type_mismatch_creates_error():
    """Test _get_input_value creates error for type mismatch"""
    source_node = SimpleNode(0, 0)
    source_node.add_output("out", [StringType()])
    source_node.values["out"] = TypedValue("hello", StringType())
    
    target_node = SimpleNode(100, 0)
    target_node.add_input("in", [IntType()])  # Expects Int, gets String
    
    # Simulate connection
    target_node.input_sockets[0]['connection'] = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0]
    }
    
    result = target_node._get_input_value(0, 0)
    
    assert isinstance(result, TypedValue)
    assert result.is_error()
    assert isinstance(result.type, ErrorType)
    assert "Type mismatch" in result.value['message']


def test_get_input_value_compatible_types():
    """Test _get_input_value accepts compatible types (Int -> Float)"""
    source_node = SimpleNode(0, 0)
    source_node.add_output("out", [IntType()])
    source_node.values["out"] = TypedValue(42, IntType())
    
    target_node = SimpleNode(100, 0)
    target_node.add_input("in", [FloatType()])  # Accepts Float, Int is compatible
    
    # Simulate connection
    target_node.input_sockets[0]['connection'] = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0]
    }
    
    result = target_node._get_input_value(0, 0)
    
    assert isinstance(result, TypedValue)
    assert result.value == 42
    assert isinstance(result.type, IntType)
    assert not result.is_error()


def test_get_input_value_any_type_accepts_all():
    """Test _get_input_value with AnyType accepts any value"""
    source_node = SimpleNode(0, 0)
    source_node.add_output("out", [StringType()])
    source_node.values["out"] = TypedValue("test", StringType())
    
    target_node = SimpleNode(100, 0)
    target_node.add_input("in", [AnyType()])  # Accepts anything
    
    # Simulate connection
    target_node.input_sockets[0]['connection'] = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0]
    }
    
    result = target_node._get_input_value(0, 0)
    
    assert isinstance(result, TypedValue)
    assert result.value == "test"
    assert not result.is_error()


def test_get_input_value_error_propagation():
    """Test _get_input_value propagates error values without type checking"""
    source_node = SimpleNode(0, 0)
    source_node.add_output("out", [IntType()])
    from type_system import create_error_value
    source_node.values["out"] = create_error_value("Test error")
    
    target_node = SimpleNode(100, 0)
    target_node.add_input("in", [IntType()])
    
    # Simulate connection
    target_node.input_sockets[0]['connection'] = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[0]
    }
    
    result = target_node._get_input_value(0, 0)
    
    assert isinstance(result, TypedValue)
    assert result.is_error()
    assert result.value['message'] == "Test error"
