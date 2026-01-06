"""
Property-based tests for the Type System

These tests verify correctness properties of the type system using
hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from type_system.value_types import (
    ValueType, IntType, FloatType, StringType, BoolType,
    ArrayType, DictType, TupleType, AnyType, ErrorType,
    TypedValue, infer_type, create_error_value
)


# Strategies for generating types
@st.composite
def value_type_strategy(draw):
    """Generate random ValueType instances"""
    type_choice = draw(st.sampled_from([
        'int', 'float', 'string', 'bool', 'any', 'error',
        'list', 'dict', 'tuple'
    ]))
    
    if type_choice == 'int':
        return IntType()
    elif type_choice == 'float':
        return FloatType()
    elif type_choice == 'string':
        return StringType()
    elif type_choice == 'bool':
        return BoolType()
    elif type_choice == 'any':
        return AnyType()
    elif type_choice == 'error':
        return ErrorType()
    elif type_choice == 'list':
        # Simple list with AnyType elements to avoid infinite recursion
        return ArrayType(AnyType())
    elif type_choice == 'dict':
        # Simple dict with AnyType keys and values
        return DictType(AnyType(), AnyType())
    elif type_choice == 'tuple':
        # Simple tuple with 0-3 AnyType elements
        num_elements = draw(st.integers(min_value=0, max_value=3))
        return TupleType([AnyType()] * num_elements)


@st.composite
def typed_value_strategy(draw):
    """Generate random TypedValue instances with matching value and type"""
    type_choice = draw(st.sampled_from([
        'int', 'float', 'string', 'bool', 'list', 'dict', 'error'
    ]))
    
    if type_choice == 'int':
        value = draw(st.integers())
        return TypedValue(value, IntType())
    elif type_choice == 'float':
        value = draw(st.floats(allow_nan=False, allow_infinity=False))
        return TypedValue(value, FloatType())
    elif type_choice == 'string':
        value = draw(st.text())
        return TypedValue(value, StringType())
    elif type_choice == 'bool':
        value = draw(st.booleans())
        return TypedValue(value, BoolType())
    elif type_choice == 'list':
        value = draw(st.lists(st.integers(), max_size=5))
        return TypedValue(value, ArrayType(IntType()))
    elif type_choice == 'dict':
        value = draw(st.dictionaries(st.text(), st.integers(), max_size=5))
        return TypedValue(value, DictType(StringType(), IntType()))
    elif type_choice == 'error':
        message = draw(st.text())
        return create_error_value(message)


# Feature: visual-programming-expansion, Property 17: Output Type Tagging
@given(typed_value_strategy())
@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
def test_output_type_tagging(typed_value):
    """Test that node outputs are tagged with their runtime type
    
    For any node output, the value should be tagged with its runtime type.
    
    Validates: Requirements 5.2
    """
    # Verify the typed value has both value and type
    assert hasattr(typed_value, 'value'), "TypedValue should have a value attribute"
    assert hasattr(typed_value, 'type'), "TypedValue should have a type attribute"
    
    # Verify the type is a ValueType instance
    assert isinstance(typed_value.type, ValueType), \
        f"Type should be a ValueType instance, got {type(typed_value.type)}"
    
    # Verify the value matches the type
    if isinstance(typed_value.type, IntType):
        assert isinstance(typed_value.value, int) and not isinstance(typed_value.value, bool), \
            f"IntType should contain int value, got {type(typed_value.value)}"
    elif isinstance(typed_value.type, FloatType):
        assert isinstance(typed_value.value, float), \
            f"FloatType should contain float value, got {type(typed_value.value)}"
    elif isinstance(typed_value.type, StringType):
        assert isinstance(typed_value.value, str), \
            f"StringType should contain str value, got {type(typed_value.value)}"
    elif isinstance(typed_value.type, BoolType):
        assert isinstance(typed_value.value, bool), \
            f"BoolType should contain bool value, got {type(typed_value.value)}"
    elif isinstance(typed_value.type, ArrayType):
        assert isinstance(typed_value.value, list), \
            f"ArrayType should contain list value, got {type(typed_value.value)}"
    elif isinstance(typed_value.type, DictType):
        assert isinstance(typed_value.value, dict), \
            f"DictType should contain dict value, got {type(typed_value.value)}"
    elif isinstance(typed_value.type, ErrorType):
        # Error values can contain any data (typically a dict with message)
        assert typed_value.is_error(), "ErrorType should be identified as error"


# Test type inference
@given(st.one_of(
    st.integers(),
    st.floats(allow_nan=False, allow_infinity=False),
    st.text(),
    st.booleans(),
    st.lists(st.integers(), max_size=5),
    st.dictionaries(st.text(), st.integers(), max_size=5)
))
@settings(max_examples=100)
def test_type_inference(value):
    """Test that types can be inferred from Python values"""
    inferred_type = infer_type(value)
    
    # Verify we got a ValueType
    assert isinstance(inferred_type, ValueType), \
        f"infer_type should return ValueType, got {type(inferred_type)}"
    
    # Verify the inferred type matches the value
    if isinstance(value, bool):
        assert isinstance(inferred_type, BoolType)
    elif isinstance(value, int):
        assert isinstance(inferred_type, IntType)
    elif isinstance(value, float):
        assert isinstance(inferred_type, FloatType)
    elif isinstance(value, str):
        assert isinstance(inferred_type, StringType)
    elif isinstance(value, list):
        assert isinstance(inferred_type, ArrayType)
    elif isinstance(value, dict):
        assert isinstance(inferred_type, DictType)


# Feature: visual-programming-expansion, Property 16: Type Mismatch Prevention
@given(value_type_strategy(), value_type_strategy())
@settings(max_examples=100)
def test_type_mismatch_prevention(source_type, target_type):
    """Test that incompatible socket types cannot be connected
    
    For any attempt to connect incompatible socket types, the system 
    should prevent the connection.
    
    Validates: Requirements 5.1
    """
    # Test compatibility
    is_compatible = source_type.is_compatible_with(target_type)
    
    # Verify compatibility rules
    # AnyType should accept everything
    if isinstance(target_type, AnyType):
        assert is_compatible, "AnyType should accept all types"
    
    # Same types should be compatible (except for complex container types)
    if type(source_type) == type(target_type):
        if isinstance(source_type, (IntType, FloatType, StringType, BoolType, AnyType, ErrorType)):
            assert is_compatible, f"Same simple types should be compatible: {source_type} -> {target_type}"
    
    # Int should be compatible with Float
    if isinstance(source_type, IntType) and isinstance(target_type, FloatType):
        assert is_compatible, "IntType should be compatible with FloatType"
    
    # ErrorType should only be compatible with ErrorType or AnyType
    if isinstance(source_type, ErrorType):
        if not isinstance(target_type, (ErrorType, AnyType)):
            assert not is_compatible, "ErrorType should not be compatible with non-error types"
    
    # Incompatible primitive types should not be compatible
    primitive_types = (IntType, FloatType, StringType, BoolType)
    if (isinstance(source_type, primitive_types) and 
        isinstance(target_type, primitive_types) and
        type(source_type) != type(target_type)):
        # Special case: Int -> Float is allowed
        if not (isinstance(source_type, IntType) and isinstance(target_type, FloatType)):
            assert not is_compatible, \
                f"Incompatible primitive types should not be compatible: {source_type} -> {target_type}"


# Feature: visual-programming-expansion, Property 18: Connection Type Validation
@given(typed_value_strategy(), value_type_strategy())
@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
def test_connection_type_validation(typed_value, target_type):
    """Test that connections validate source type compatibility with target type
    
    For any connection, the source type should be compatible with the target type.
    
    Validates: Requirements 5.3
    """
    source_type = typed_value.type
    
    # Check if the connection would be valid
    is_valid = source_type.is_compatible_with(target_type)
    
    # If types are compatible, verify the connection would be allowed
    if is_valid:
        # The connection should be allowed
        # This is validated by the is_compatible_with method
        pass
    else:
        # The connection should be rejected
        # Verify that incompatible types are correctly identified
        
        # AnyType should always be compatible
        if isinstance(target_type, AnyType):
            assert False, "AnyType should accept all connections"
        
        # Same primitive types should be compatible
        if (type(source_type) == type(target_type) and 
            isinstance(source_type, (IntType, FloatType, StringType, BoolType))):
            assert False, "Same primitive types should be compatible"
        
        # Int -> Float should be compatible
        if isinstance(source_type, IntType) and isinstance(target_type, FloatType):
            assert False, "Int should be compatible with Float"


# Test type conversion checking
@given(value_type_strategy(), value_type_strategy())
@settings(max_examples=100)
def test_type_conversion(source_type, target_type):
    """Test that type conversion rules are correctly implemented"""
    can_convert = source_type.can_convert_to(target_type)
    
    # ErrorType cannot be converted (check this first, before AnyType)
    if isinstance(source_type, ErrorType) or isinstance(target_type, ErrorType):
        # Exception: AnyType can convert to/from anything
        if not (isinstance(source_type, AnyType) or isinstance(target_type, AnyType)):
            assert not can_convert, "ErrorType should not be convertible (except with AnyType)"
    
    # AnyType can convert to/from anything
    if isinstance(source_type, AnyType) or isinstance(target_type, AnyType):
        assert can_convert, "AnyType should be convertible to/from anything"
    
    # Same type is always convertible
    if type(source_type) == type(target_type):
        if isinstance(source_type, (IntType, FloatType, StringType, BoolType)):
            assert can_convert, "Same types should be convertible"
    
    # Everything can convert to string (except ErrorType without AnyType)
    if isinstance(target_type, StringType) and not isinstance(source_type, ErrorType):
        assert can_convert, "All types (except Error) should be convertible to String"
    
    # Numeric types can convert between each other
    if (isinstance(source_type, (IntType, FloatType)) and 
        isinstance(target_type, (IntType, FloatType))):
        assert can_convert, "Numeric types should be convertible to each other"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
