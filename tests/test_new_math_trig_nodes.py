"""
Test the new math/trigonometric nodes.
"""
import math
import pytest
from nodes.arithmetic_nodes import DegreesToRadiansNode, RadiansToDegreesNode, LnNode
from nodes.input_nodes import FloatNode, IntegerNode
from type_system import TypedValue, FloatType, IntType


def test_degrees_to_radians():
    """Test degrees to radians conversion"""
    # Create nodes
    input_node = FloatNode(0, 0, value=180.0)
    deg_to_rad = DegreesToRadiansNode(100, 0)
    
    # Create connection
    connection = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': deg_to_rad,
        'target_socket': deg_to_rad.input_sockets[0]
    }
    deg_to_rad.input_sockets[0]['connection'] = connection
    
    # Compute
    input_node.compute()
    deg_to_rad.compute()
    
    # Check result
    result = deg_to_rad.values.get('radians')
    assert result is not None
    assert isinstance(result, TypedValue)
    assert abs(result.value - math.pi) < 0.0001  # 180 degrees = π radians


def test_radians_to_degrees():
    """Test radians to degrees conversion"""
    # Create nodes
    input_node = FloatNode(0, 0, value=math.pi)
    rad_to_deg = RadiansToDegreesNode(100, 0)
    
    # Create connection
    connection = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': rad_to_deg,
        'target_socket': rad_to_deg.input_sockets[0]
    }
    rad_to_deg.input_sockets[0]['connection'] = connection
    
    # Compute
    input_node.compute()
    rad_to_deg.compute()
    
    # Check result
    result = rad_to_deg.values.get('degrees')
    assert result is not None
    assert isinstance(result, TypedValue)
    assert abs(result.value - 180.0) < 0.0001  # π radians = 180 degrees


def test_ln_node():
    """Test natural logarithm node"""
    # Create nodes
    input_node = FloatNode(0, 0, value=math.e)
    ln_node = LnNode(100, 0)
    
    # Create connection
    connection = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': ln_node,
        'target_socket': ln_node.input_sockets[0]
    }
    ln_node.input_sockets[0]['connection'] = connection
    
    # Compute
    input_node.compute()
    ln_node.compute()
    
    # Check result
    result = ln_node.values.get('ln_value')
    assert result is not None
    assert isinstance(result, TypedValue)
    assert abs(result.value - 1.0) < 0.0001  # ln(e) = 1


def test_ln_node_with_positive_value():
    """Test natural logarithm with positive value"""
    # Create nodes
    input_node = FloatNode(0, 0, value=10.0)
    ln_node = LnNode(100, 0)
    
    # Create connection
    connection = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': ln_node,
        'target_socket': ln_node.input_sockets[0]
    }
    ln_node.input_sockets[0]['connection'] = connection
    
    # Compute
    input_node.compute()
    ln_node.compute()
    
    # Check result
    result = ln_node.values.get('ln_value')
    assert result is not None
    assert isinstance(result, TypedValue)
    assert abs(result.value - math.log(10.0)) < 0.0001


def test_ln_node_error_on_zero():
    """Test that ln(0) produces an error"""
    # Create nodes
    input_node = FloatNode(0, 0, value=0.0)
    ln_node = LnNode(100, 0)
    
    # Create connection
    connection = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': ln_node,
        'target_socket': ln_node.input_sockets[0]
    }
    ln_node.input_sockets[0]['connection'] = connection
    
    # Compute
    input_node.compute()
    ln_node.compute()
    
    # Check result is an error
    result = ln_node.values.get('ln_value')
    assert result is not None
    assert result.is_error()


def test_ln_node_error_on_negative():
    """Test that ln of negative number produces an error"""
    # Create nodes
    input_node = FloatNode(0, 0, value=-5.0)
    ln_node = LnNode(100, 0)
    
    # Create connection
    connection = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': ln_node,
        'target_socket': ln_node.input_sockets[0]
    }
    ln_node.input_sockets[0]['connection'] = connection
    
    # Compute
    input_node.compute()
    ln_node.compute()
    
    # Check result is an error
    result = ln_node.values.get('ln_value')
    assert result is not None
    assert result.is_error()


def test_round_trip_conversion():
    """Test converting degrees to radians and back"""
    # Create nodes
    input_node = FloatNode(0, 0, value=45.0)
    deg_to_rad = DegreesToRadiansNode(100, 0)
    rad_to_deg = RadiansToDegreesNode(200, 0)
    
    # Create connections
    connection1 = {
        'source_node': input_node,
        'source_socket': input_node.output_sockets[0],
        'target_node': deg_to_rad,
        'target_socket': deg_to_rad.input_sockets[0]
    }
    deg_to_rad.input_sockets[0]['connection'] = connection1
    
    connection2 = {
        'source_node': deg_to_rad,
        'source_socket': deg_to_rad.output_sockets[0],
        'target_node': rad_to_deg,
        'target_socket': rad_to_deg.input_sockets[0]
    }
    rad_to_deg.input_sockets[0]['connection'] = connection2
    
    # Compute
    input_node.compute()
    deg_to_rad.compute()
    rad_to_deg.compute()
    
    # Check result
    result = rad_to_deg.values.get('degrees')
    assert result is not None
    assert isinstance(result, TypedValue)
    assert abs(result.value - 45.0) < 0.0001  # Should get back to 45 degrees


def test_code_generation_degrees_to_radians():
    """Test code generation for degrees to radians node"""
    node = DegreesToRadiansNode(0, 0)
    variable_map = {node.input_sockets[0].get('connected_to'): 'degrees_input'}
    
    code = node.generate_code(0, variable_map)
    
    assert 'math.radians' in code
    assert 'radians_result' in code
    assert 'degrees_input' in code


def test_code_generation_radians_to_degrees():
    """Test code generation for radians to degrees node"""
    node = RadiansToDegreesNode(0, 0)
    variable_map = {node.input_sockets[0].get('connected_to'): 'radians_input'}
    
    code = node.generate_code(0, variable_map)
    
    assert 'math.degrees' in code
    assert 'degrees_result' in code
    assert 'radians_input' in code


def test_code_generation_ln():
    """Test code generation for natural logarithm node"""
    node = LnNode(0, 0)
    variable_map = {node.input_sockets[0].get('connected_to'): 'value_input'}
    
    code = node.generate_code(0, variable_map)
    
    assert 'math.log' in code
    assert 'ln_result' in code
    assert 'value_input' in code


if __name__ == "__main__":
    # Run tests
    test_degrees_to_radians()
    test_radians_to_degrees()
    test_ln_node()
    test_ln_node_with_positive_value()
    test_ln_node_error_on_zero()
    test_ln_node_error_on_negative()
    test_round_trip_conversion()
    test_code_generation_degrees_to_radians()
    test_code_generation_radians_to_degrees()
    test_code_generation_ln()
    print("All tests passed!")
