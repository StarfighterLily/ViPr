"""
Type system for ViPr visual programming environment

This module provides the type system foundation including:
- ValueType base class and built-in types
- TypedValue wrapper for runtime type tagging
- Type compatibility checking
- Error type handling
"""

try:
    from PIL import Image as _PILImage  # Optional dependency for image nodes
except Exception:  # pragma: no cover - handled gracefully when Pillow absent
    _PILImage = None


class ValueType:
    """Base class for all value types in the ViPr type system"""
    
    def __init__(self, name):
        self.name = name
    
    def is_compatible_with(self, other_type):
        """Check if this type can be assigned to other_type
        
        Args:
            other_type: The target type to check compatibility with
            
        Returns:
            bool: True if this type is compatible with other_type
        """
        # AnyType accepts everything
        if isinstance(other_type, AnyType):
            return True
        
        # ErrorType is only compatible with ErrorType or AnyType
        if isinstance(self, ErrorType):
            return isinstance(other_type, (ErrorType, AnyType))
        
        # Same type is always compatible
        if type(self) == type(other_type):
            # For container types, check element types
            if isinstance(self, ArrayType):
                return self.element_type.is_compatible_with(other_type.element_type)
            elif isinstance(self, DictType):
                return (self.key_type.is_compatible_with(other_type.key_type) and
                        self.value_type.is_compatible_with(other_type.value_type))
            elif isinstance(self, TupleType):
                if len(self.element_types) != len(other_type.element_types):
                    return False
                return all(t1.is_compatible_with(t2) 
                          for t1, t2 in zip(self.element_types, other_type.element_types))
            elif isinstance(self, MatrixType):
                if not self.element_type.is_compatible_with(other_type.element_type):
                    return False
                # Check dimension compatibility (None dimensions are compatible with any)
                if self.rows is not None and other_type.rows is not None:
                    if self.rows != other_type.rows:
                        return False
                if self.cols is not None and other_type.cols is not None:
                    if self.cols != other_type.cols:
                        return False
                return True
            elif isinstance(self, SetType):
                return self.element_type.is_compatible_with(other_type.element_type)
            return True
        
        # Numeric type compatibility: Int can be assigned to Float
        if isinstance(self, IntType) and isinstance(other_type, FloatType):
            return True
        
        return False
    
    def can_convert_to(self, other_type):
        """Check if explicit conversion is possible
        
        Args:
            other_type: The target type to convert to
            
        Returns:
            bool: True if conversion is possible
        """
        # AnyType can convert to anything
        if isinstance(self, AnyType) or isinstance(other_type, AnyType):
            return True
        
        # ErrorType cannot be converted
        if isinstance(self, ErrorType) or isinstance(other_type, ErrorType):
            return False
        
        # Same type is always convertible
        if type(self) == type(other_type):
            return True
        
        # Numeric conversions
        if isinstance(self, (IntType, FloatType)) and isinstance(other_type, (IntType, FloatType)):
            return True
        
        # To string conversions (everything can convert to string)
        if isinstance(other_type, StringType):
            return True
        
        # Bytes <-> String conversions
        if isinstance(self, BytesType) and isinstance(other_type, StringType):
            return True
        if isinstance(self, StringType) and isinstance(other_type, BytesType):
            return True
        
        # From string conversions (string can convert to numeric types)
        if isinstance(self, StringType) and isinstance(other_type, (IntType, FloatType, BoolType)):
            return True
        
        # Bool conversions
        if isinstance(self, BoolType) and isinstance(other_type, (IntType, FloatType, StringType)):
            return True
        
        # Collection type conversions
        # Array <-> Tuple conversion (if element types are compatible)
        if isinstance(self, ArrayType) and isinstance(other_type, TupleType):
            # Single-element tuple or consistent element type
            if len(other_type.element_types) == 0:
                return True
            return all(self.element_type.can_convert_to(t) for t in other_type.element_types)
        
        if isinstance(self, TupleType) and isinstance(other_type, ArrayType):
            # Check if all tuple elements can convert to array element type
            if len(self.element_types) == 0:
                return True
            return all(t.can_convert_to(other_type.element_type) for t in self.element_types)
        
        # Array <-> Set conversion
        if isinstance(self, (ArrayType, SetType)) and isinstance(other_type, SetType):
            element_type = self.element_type if isinstance(self, ArrayType) else self.element_type
            return element_type.can_convert_to(other_type.element_type)
        
        if isinstance(self, SetType) and isinstance(other_type, (ArrayType, SetType)):
            target_type = other_type.element_type if isinstance(other_type, (ArrayType, SetType)) else AnyType()
            return self.element_type.can_convert_to(target_type)
        
        return False
    
    def __eq__(self, other):
        """Check if two types are equal"""
        if not isinstance(other, ValueType):
            return False
        return type(self) == type(other) and self.name == other.name
    
    def __hash__(self):
        """Make types hashable for use in sets and dicts"""
        return hash((type(self).__name__, self.name))
    
    def __repr__(self):
        return f"{self.__class__.__name__}('{self.name}')"


class IntType(ValueType):
    """Integer type"""
    
    def __init__(self):
        super().__init__("Int")


class FloatType(ValueType):
    """Floating point type"""
    
    def __init__(self):
        super().__init__("Float")


class StringType(ValueType):
    """String type"""
    
    def __init__(self):
        super().__init__("String")


class BoolType(ValueType):
    """Boolean type"""
    
    def __init__(self):
        super().__init__("Bool")


class BytesType(ValueType):
    """Bytes type for binary data"""
    
    def __init__(self):
        super().__init__("Bytes")


class ArrayType(ValueType):
    """Array type with element type parameter"""
    
    def __init__(self, element_type=None):
        self.element_type = element_type if element_type is not None else AnyType()
        super().__init__(f"Array[{self.element_type.name}]")
    
    def __eq__(self, other):
        if not isinstance(other, ArrayType):
            return False
        return self.element_type == other.element_type
    
    def __hash__(self):
        return hash(("ArrayType", hash(self.element_type)))


class DictType(ValueType):
    """Dictionary type with key and value type parameters"""
    
    def __init__(self, key_type=None, value_type=None):
        self.key_type = key_type if key_type is not None else AnyType()
        self.value_type = value_type if value_type is not None else AnyType()
        super().__init__(f"Dict[{self.key_type.name}, {self.value_type.name}]")
    
    def __eq__(self, other):
        if not isinstance(other, DictType):
            return False
        return self.key_type == other.key_type and self.value_type == other.value_type
    
    def __hash__(self):
        return hash(("DictType", hash(self.key_type), hash(self.value_type)))


class TupleType(ValueType):
    """Tuple type with element types"""
    
    def __init__(self, element_types=None):
        self.element_types = element_types if element_types is not None else []
        type_names = ", ".join(t.name for t in self.element_types)
        super().__init__(f"Tuple[{type_names}]")
    
    def __eq__(self, other):
        if not isinstance(other, TupleType):
            return False
        return self.element_types == other.element_types
    
    def __hash__(self):
        return hash(("TupleType", tuple(hash(t) for t in self.element_types)))


class MatrixType(ValueType):
    """Matrix type with element type and optional dimension parameters
    
    Represents a 2D array with rows and columns. Can optionally store
    dimension information for type checking.
    """
    
    def __init__(self, element_type=None, rows=None, cols=None):
        self.element_type = element_type if element_type is not None else AnyType()
        self.rows = rows
        self.cols = cols
        
        if rows is not None and cols is not None:
            super().__init__(f"Matrix[{self.element_type.name}][{rows}x{cols}]")
        else:
            super().__init__(f"Matrix[{self.element_type.name}]")
    
    def __eq__(self, other):
        if not isinstance(other, MatrixType):
            return False
        return (self.element_type == other.element_type and
                self.rows == other.rows and
                self.cols == other.cols)
    
    def __hash__(self):
        return hash(("MatrixType", hash(self.element_type), self.rows, self.cols))


class SetType(ValueType):
    """Set type with element type parameter
    
    Represents an unordered collection of unique elements.
    """
    
    def __init__(self, element_type=None):
        self.element_type = element_type if element_type is not None else AnyType()
        super().__init__(f"Set[{self.element_type.name}]")
    
    def __eq__(self, other):
        if not isinstance(other, SetType):
            return False
        return self.element_type == other.element_type
    
    def __hash__(self):
        return hash(("SetType", hash(self.element_type)))


class ImageType(ValueType):
    """Image type used for Pillow/pygame image objects"""

    def __init__(self):
        super().__init__("Image")


class AnyType(ValueType):
    """Type that accepts any value"""
    
    def __init__(self):
        super().__init__("Any")
    
    def is_compatible_with(self, other_type):
        """AnyType is compatible with everything"""
        return True


class ErrorType(ValueType):
    """Type representing an error value"""
    
    def __init__(self):
        super().__init__("Error")


class TypedValue:
    """Wrapper that associates a value with its runtime type
    
    This class is used to tag values with their types at runtime,
    enabling type checking and validation during graph execution.
    """
    
    def __init__(self, value, value_type):
        """Create a typed value
        
        Args:
            value: The actual value
            value_type: A ValueType instance representing the type
        """
        self.value = value
        self.type = value_type
    
    def is_error(self):
        """Check if this value represents an error
        
        Returns:
            bool: True if this is an error value
        """
        return isinstance(self.type, ErrorType)
    
    def __repr__(self):
        return f"TypedValue({self.value!r}, {self.type!r})"
    
    def __eq__(self, other):
        """Check equality with another TypedValue"""
        if not isinstance(other, TypedValue):
            return False
        return self.value == other.value and self.type == other.type


def infer_type(value):
    """Infer the ValueType from a Python value
    
    Args:
        value: A Python value
        
    Returns:
        ValueType: The inferred type
    """
    if isinstance(value, bool):
        # Check bool before int since bool is a subclass of int
        return BoolType()
    elif isinstance(value, int):
        return IntType()
    elif isinstance(value, float):
        return FloatType()
    elif isinstance(value, bytes):
        return BytesType()
    elif isinstance(value, str):
        return StringType()
    elif isinstance(value, list):
        # Infer element type from first element if available
        if value:
            element_type = infer_type(value[0])
        else:
            element_type = AnyType()
        return ArrayType(element_type)
    elif isinstance(value, set):
        # Infer element type from first element if available
        if value:
            element_type = infer_type(next(iter(value)))
        else:
            element_type = AnyType()
        return SetType(element_type)
    elif isinstance(value, dict):
        # Infer key and value types from first entry if available
        if value:
            first_key, first_value = next(iter(value.items()))
            key_type = infer_type(first_key)
            value_type = infer_type(first_value)
        else:
            key_type = AnyType()
            value_type = AnyType()
        return DictType(key_type, value_type)
    elif isinstance(value, tuple):
        element_types = [infer_type(v) for v in value]
        return TupleType(element_types)
    elif _PILImage is not None and isinstance(value, _PILImage):
        return ImageType()
    elif isinstance(value, TypedValue):
        return value.type
    else:
        return AnyType()


def create_error_value(message, source_node=None):
    """Create an error value with a message
    
    Args:
        message: Error message string
        source_node: Optional node where the error occurred
        
    Returns:
        TypedValue: An error value
    """
    error_data = {
        'message': message,
        'source_node': source_node
    }
    return TypedValue(error_data, ErrorType())
