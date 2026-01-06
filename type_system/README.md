# Type System

This module implements the type system foundation for ViPr visual programming environment.

## Components

### ValueType Base Class
- Base class for all types in the system
- Provides `is_compatible_with()` for type checking
- Provides `can_convert_to()` for conversion checking

### Built-in Types
- **IntType**: Integer values
- **FloatType**: Floating point values
- **StringType**: String values
- **BoolType**: Boolean values
- **ListType**: Lists with element type parameter
- **DictType**: Dictionaries with key and value type parameters
- **TupleType**: Tuples with element types
- **AnyType**: Accepts any value
- **ErrorType**: Represents error values

### TypedValue Wrapper
Wraps values with their runtime type for type checking during execution.

```python
from type_system import TypedValue, IntType

value = TypedValue(42, IntType())
print(value.value)  # 42
print(value.type)   # IntType('Int')
print(value.is_error())  # False
```

### Type Compatibility Rules
- AnyType accepts all types
- Same types are compatible
- Int is compatible with Float (implicit conversion)
- ErrorType is only compatible with ErrorType or AnyType

### Type Conversion Rules
- All types (except Error) can convert to String
- Numeric types (Int, Float) can convert between each other
- String can convert to numeric types (with validation)
- Bool can convert to Int, Float, and String

## Usage

```python
from type_system import IntType, FloatType, TypedValue, infer_type

# Create typed values
int_val = TypedValue(42, IntType())
float_val = TypedValue(3.14, FloatType())

# Check compatibility
int_type = IntType()
float_type = FloatType()
print(int_type.is_compatible_with(float_type))  # True

# Infer types from Python values
inferred = infer_type(42)  # Returns IntType()

# Create error values
from type_system import create_error_value
error = create_error_value("Something went wrong")
print(error.is_error())  # True
```

## Testing

Property-based tests verify:
- **Property 17**: Output type tagging - all values are tagged with types
- **Property 16**: Type mismatch prevention - incompatible types are rejected
- **Property 18**: Connection type validation - connections validate type compatibility

Run tests with:
```bash
python -m pytest tests/test_type_system.py -v
```
