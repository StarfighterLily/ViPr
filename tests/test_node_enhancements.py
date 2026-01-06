"""
Test suite for the new base Node class enhancements
"""

import pytest
from nodes.base import Node
from type_system import IntType, FloatType, StringType, BoolType, TypedValue, create_error_value


class TestNodeEnhancements:
    """Test the new helper methods in the base Node class"""
    
    def test_propagate_errors_no_errors(self):
        """Test that _propagate_errors returns None when no errors present"""
        node = Node(0, 0, 100, 100, "Test")
        
        val1 = TypedValue(5, IntType())
        val2 = TypedValue(10, IntType())
        
        error = node._propagate_errors(val1, val2)
        assert error is None
    
    def test_propagate_errors_finds_error(self):
        """Test that _propagate_errors returns first error found"""
        node = Node(0, 0, 100, 100, "Test")
        
        val1 = TypedValue(5, IntType())
        error_val = create_error_value("Test error", node)
        val2 = TypedValue(10, IntType())
        
        result = node._propagate_errors(val1, error_val, val2)
        assert result is error_val
    
    def test_unwrap_value_with_typed_value(self):
        """Test _unwrap_value with TypedValue input"""
        node = Node(0, 0, 100, 100, "Test")
        
        typed_val = TypedValue(42, IntType())
        result = node._unwrap_value(typed_val)
        
        assert result == 42
    
    def test_unwrap_value_with_error(self):
        """Test _unwrap_value returns None for error values"""
        node = Node(0, 0, 100, 100, "Test")
        
        error_val = create_error_value("Test error", node)
        result = node._unwrap_value(error_val)
        
        assert result is None
    
    def test_unwrap_value_with_raw_value(self):
        """Test _unwrap_value with raw (non-TypedValue) input"""
        node = Node(0, 0, 100, 100, "Test")
        
        result = node._unwrap_value(42)
        assert result == 42
    
    def test_unwrap_value_with_none(self):
        """Test _unwrap_value with None input uses default"""
        node = Node(0, 0, 100, 100, "Test")
        
        result = node._unwrap_value(None, default=100)
        assert result == 100
    
    def test_add_inputs_multiple_sockets(self):
        """Test add_inputs creates multiple sockets at once"""
        node = Node(0, 0, 100, 100, "Test")
        
        node.add_inputs(
            ("A", [IntType()]),
            ("B", [FloatType()]),
            ("C", [StringType()])
        )
        
        assert len(node.input_sockets) == 3
        assert node.input_sockets[0]['name'] == "A"
        assert node.input_sockets[1]['name'] == "B"
        assert node.input_sockets[2]['name'] == "C"
    
    def test_set_output_safely_with_raw_value(self):
        """Test set_output_safely wraps raw values"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_output("result", [IntType()])
        
        node.set_output_safely("result", 42, IntType())
        
        assert "result" in node.values
        assert isinstance(node.values["result"], TypedValue)
        assert node.values["result"].value == 42
    
    def test_set_output_safely_with_typed_value(self):
        """Test set_output_safely passes through TypedValue"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_output("result", [IntType()])
        
        typed_val = TypedValue(42, IntType())
        node.set_output_safely("result", typed_val)
        
        assert node.values["result"] is typed_val
    
    def test_format_display_value_with_typed_value(self):
        """Test format_display_value with TypedValue"""
        node = Node(0, 0, 100, 100, "Test")
        
        typed_val = TypedValue(42, IntType())
        result = node.format_display_value(typed_val)
        
        assert result == "42"
    
    def test_format_display_value_with_error(self):
        """Test format_display_value with error value"""
        node = Node(0, 0, 100, 100, "Test")
        
        error_val = create_error_value("Test error", node)
        result = node.format_display_value(error_val)
        
        assert "Error" in result
    
    def test_format_display_value_with_float(self):
        """Test format_display_value formats floats nicely"""
        node = Node(0, 0, 100, 100, "Test")
        
        result = node.format_display_value(3.14159265359)
        assert result == "3.14159"
    
    def test_format_display_value_with_none(self):
        """Test format_display_value with None"""
        node = Node(0, 0, 100, 100, "Test")
        
        result = node.format_display_value(None)
        assert result == "None"
    
    def test_has_errors_property_no_errors(self):
        """Test has_errors property returns False when no errors"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_output("result", [IntType()])
        node.values["result"] = TypedValue(42, IntType())
        
        assert not node.has_errors
    
    def test_has_errors_property_with_error(self):
        """Test has_errors property returns True when errors present"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_output("result", [IntType()])
        node.values["result"] = create_error_value("Test error", node)
        
        assert node.has_errors
    
    def test_code_generation_supported_property(self):
        """Test code_generation_supported property"""
        node = Node(0, 0, 100, 100, "Test")
        
        # Base Node doesn't override generate_code
        assert not node.code_generation_supported
    
    def test_validate_connections_no_errors(self):
        """Test validate_connections with valid setup"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_input("test", [IntType()])
        
        errors = node.validate_connections()
        assert errors == []
    
    def test_generate_binary_op(self):
        """Test _generate_binary_op template method"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_inputs(
            ("A", [IntType()]),
            ("B", [IntType()])
        )
        node.add_output("result", [IntType()])
        
        variable_map = {}
        code = node._generate_binary_op("+", 0, variable_map)
        
        assert "+" in code
        assert f"_v{id(node)}" in code
        assert id(node) in variable_map
    
    def test_generate_unary_op(self):
        """Test _generate_unary_op template method"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_input("input", [IntType()])
        node.add_output("result", [IntType()])
        
        variable_map = {}
        code = node._generate_unary_op("abs()", 0, variable_map)
        
        assert "abs" in code
        assert f"_v{id(node)}" in code
    
    def test_generate_function_call(self):
        """Test _generate_function_call template method"""
        node = Node(0, 0, 100, 100, "Test")
        node.add_inputs(
            ("A", [IntType()]),
            ("B", [IntType()])
        )
        node.add_output("result", [IntType()])
        
        variable_map = {}
        code = node._generate_function_call("min", 0, variable_map, 0, 1)
        
        assert "min" in code
        assert f"_v{id(node)}" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
