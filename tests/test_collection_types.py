"""
Tests for collection types 

This module tests the new MatrixType and SetType classes, as well as
type compatibility and conversion rules for new collection types.
"""
import pytest
from type_system import (
    IntType, FloatType, StringType, BoolType, AnyType, ErrorType,
    ArrayType, SetType, TupleType, MatrixType,
    TypedValue, infer_type, create_error_value
)


class TestMatrixType:
    """Test MatrixType class"""
    
    def test_matrix_type_creation(self):
        """Test creating a MatrixType"""
        mt = MatrixType(IntType(), 3, 3)
        assert mt.element_type == IntType()
        assert mt.rows == 3
        assert mt.cols == 3
        assert "Matrix[Int][3x3]" in mt.name
    
    def test_matrix_type_without_dimensions(self):
        """Test creating a MatrixType without dimensions"""
        mt = MatrixType(FloatType())
        assert mt.element_type == FloatType()
        assert mt.rows is None
        assert mt.cols is None
        assert "Matrix[Float]" in mt.name
    
    def test_matrix_type_default_element(self):
        """Test MatrixType with default AnyType element"""
        mt = MatrixType()
        assert isinstance(mt.element_type, AnyType)
        assert mt.rows is None
        assert mt.cols is None
    
    def test_matrix_type_equality(self):
        """Test MatrixType equality"""
        mt1 = MatrixType(IntType(), 2, 2)
        mt2 = MatrixType(IntType(), 2, 2)
        mt3 = MatrixType(IntType(), 3, 3)
        
        assert mt1 == mt2
        assert mt1 != mt3
    
    def test_matrix_type_hash(self):
        """Test MatrixType is hashable"""
        mt1 = MatrixType(IntType(), 2, 2)
        mt2 = MatrixType(IntType(), 2, 2)
        
        # Same types should have same hash
        assert hash(mt1) == hash(mt2)
        
        # Should be usable in sets/dicts
        type_set = {mt1, mt2}
        assert len(type_set) == 1


class TestSetType:
    """Test SetType class"""
    
    def test_set_type_creation(self):
        """Test creating a SetType"""
        st = SetType(IntType())
        assert st.element_type == IntType()
        assert "Set[Int]" in st.name
    
    def test_set_type_default_element(self):
        """Test SetType with default AnyType element"""
        st = SetType()
        assert isinstance(st.element_type, AnyType)
    
    def test_set_type_equality(self):
        """Test SetType equality"""
        st1 = SetType(StringType())
        st2 = SetType(StringType())
        st3 = SetType(IntType())
        
        assert st1 == st2
        assert st1 != st3
    
    def test_set_type_hash(self):
        """Test SetType is hashable"""
        st1 = SetType(StringType())
        st2 = SetType(StringType())
        
        assert hash(st1) == hash(st2)
        
        # Should be usable in sets/dicts
        type_set = {st1, st2}
        assert len(type_set) == 1


class TestTypeCompatibilityWithCollections:
    """Test type compatibility checking with new collection types"""
    
    def test_matrix_compatibility_same_element_type(self):
        """Test MatrixType compatibility with same element type"""
        mt1 = MatrixType(IntType(), 2, 2)
        mt2 = MatrixType(IntType(), 2, 2)
        
        assert mt1.is_compatible_with(mt2)
        assert mt2.is_compatible_with(mt1)
    
    def test_matrix_compatibility_any_element(self):
        """Test MatrixType compatibility with AnyType element"""
        mt = MatrixType(IntType(), 2, 2)
        any_type = AnyType()
        
        assert mt.is_compatible_with(any_type)
    
    def test_matrix_compatibility_dimension_checking(self):
        """Test MatrixType compatibility with dimension checking"""
        mt1 = MatrixType(IntType(), 2, 3)
        mt2 = MatrixType(IntType(), 2, 3)
        mt3 = MatrixType(IntType(), 3, 2)
        
        assert mt1.is_compatible_with(mt2)
        assert not mt1.is_compatible_with(mt3)
    
    def test_set_compatibility(self):
        """Test SetType compatibility"""
        st1 = SetType(IntType())
        st2 = SetType(IntType())
        st3 = SetType(StringType())
        
        assert st1.is_compatible_with(st2)
        assert not st1.is_compatible_with(st3)
        assert st1.is_compatible_with(AnyType())


class TestTypeInferenceWithCollections:
    """Test type inference with new collection types"""
    
    def test_infer_set_type(self):
        """Test inferring SetType from Python set"""
        s = {1, 2, 3}
        inferred = infer_type(s)
        
        assert isinstance(inferred, SetType)
        assert isinstance(inferred.element_type, IntType)
    
    def test_infer_set_type_empty(self):
        """Test inferring SetType from empty set"""
        s = set()
        inferred = infer_type(s)
        
        assert isinstance(inferred, SetType)
        assert isinstance(inferred.element_type, AnyType)
    
    def test_infer_set_type_mixed_types(self):
        """Test inferring SetType from set with mixed types"""
        # Python set with strings
        s = {"a", "b", "c"}
        inferred = infer_type(s)
        
        assert isinstance(inferred, SetType)
        assert isinstance(inferred.element_type, StringType)


class TestCollectionOperationIntegration:
    """Integration tests for collection operations"""
    
    def test_list_to_set_conversion(self):
        """Test converting list to set"""
        list_type = ArrayType(IntType())
        set_type = SetType(IntType())
        
        # Array should be able to convert to Set
        assert list_type.can_convert_to(set_type)
    
    def test_list_to_tuple_conversion(self):
        """Test converting list to tuple"""
        list_type = ArrayType(IntType())
        tuple_type = TupleType([IntType(), IntType()])
        
        # Array of ints should be able to convert to tuple of ints
        assert list_type.can_convert_to(tuple_type)
    
    def test_tuple_to_list_conversion(self):
        """Test converting tuple to list"""
        tuple_type = TupleType([IntType(), IntType()])
        list_type = ArrayType(IntType())
        
        # Tuple of ints should be able to convert to array of ints
        assert tuple_type.can_convert_to(list_type)
    
    def test_matrix_dimension_compatibility(self):
        """Test matrix dimension compatibility"""
        mat1 = MatrixType(IntType(), 3, 3)
        mat2 = MatrixType(IntType(), 3, 3)
        mat3 = MatrixType(IntType(), 2, 2)
        
        assert mat1.is_compatible_with(mat2)
        assert not mat1.is_compatible_with(mat3)
    
    def test_set_to_list_conversion(self):
        """Test converting set to list"""
        set_type = SetType(IntType())
        list_type = ArrayType(IntType())
        
        assert set_type.can_convert_to(list_type)


class TestMatrixTypeRep:
    """Test MatrixType string representation"""
    
    def test_matrix_repr_with_dims(self):
        """Test MatrixType repr with dimensions"""
        mt = MatrixType(IntType(), 5, 5)
        assert "Matrix" in repr(mt)
    
    def test_matrix_repr_without_dims(self):
        """Test MatrixType repr without dimensions"""
        mt = MatrixType(FloatType())
        assert "Matrix" in repr(mt)


class TestSetTypeRep:
    """Test SetType string representation"""
    
    def test_set_repr(self):
        """Test SetType repr"""
        st = SetType(StringType())
        assert "Set" in repr(st)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
