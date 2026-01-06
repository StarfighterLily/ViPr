"""
Comprehensive tests for enhanced LISP nodes
Tests cover the extended LISP node library with utility, predicate, string, and arithmetic operations
"""

import pytest
from nodes.lisp_nodes import (
    LispInterpreterNode, LispLengthNode, LispNullCheckNode, LispAppendNode, 
    LispReverseNode, LispAtomCheckNode, LispListCheckNode, LispNumberCheckNode,
    LispStringCheckNode, LispStringAppendNode, LispStringLengthNode,
    LispStringUpcaseNode, LispStringDowncaseNode, LispAbsNode, LispMaxNode,
    LispMinNode, LispExptNode, LispModNode, LispCarNode, LispCdrNode, LispConsNode,
    tokenize_lisp, parse_lisp, evaluate_lisp, LispAtom, LispList
)
from type_system import TypedValue, ErrorType


class MockNode:
    """Mock node for testing input connections"""
    def __init__(self, val):
        self.values = {"value": TypedValue(val, type(val).__name__)}


def set_test_input(node, input_index, value):
    """Helper to set test input on a node"""
    if not isinstance(value, TypedValue):
        from type_system import ArrayType, StringType, IntType, FloatType, BoolType, AnyType
        # Infer type from value
        if isinstance(value, bool):
            type_obj = BoolType()
        elif isinstance(value, int):
            type_obj = IntType()
        elif isinstance(value, float):
            type_obj = FloatType()
        elif isinstance(value, str):
            type_obj = StringType()
        elif isinstance(value, list):
            type_obj = ArrayType()
        else:
            type_obj = AnyType()
        value = TypedValue(value, type_obj)
    
    class MockSource:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockSource(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestLispInterpreterExtended:
    """Test LISP interpreter with extended operations"""
    
    def test_interpreter_with_let_binding(self):
        """Test let binding for local variables"""
        node = LispInterpreterNode(0, 0)
        code = "(let ((x 5) (y 3)) (+ x y))"
        set_test_input(node, 0, code)
        node.compute()
        
        result = node.values["result"].value
        assert result == "8"
    
    def test_interpreter_with_string_operations(self):
        """Test string-append and string-length"""
        node = LispInterpreterNode(0, 0)
        code = '(string-append "hello" " " "world")'
        set_test_input(node, 0, code)
        node.compute()
        
        result = node.values["result"].value
        # String result will have quotes - just check the content
        assert "hello" in result and "world" in result
    
    def test_interpreter_with_math_operations(self):
        """Test arithmetic operations (mod, abs, max, min, expt)"""
        node = LispInterpreterNode(0, 0)
        
        # Test mod
        code = "(mod 10 3)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "1"
        
        # Test abs
        code = "(abs -5)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "5"
        
        # Test max
        code = "(max 3 7 2)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "7"
        
        # Test min
        code = "(min 3 7 2)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "2"
        
        # Test expt
        code = "(expt 2 3)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "8"
    
    def test_interpreter_with_type_checks(self):
        """Test type checking predicates"""
        node = LispInterpreterNode(0, 0)
        
        # Test atom?
        code = "(atom? 42)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "#t"
        
        # Test number?
        code = "(number? 42)"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "#t"
        
        # Test list?
        code = '(list? (quote (1 2 3)))'
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "#t"
    
    def test_interpreter_with_list_operations(self):
        """Test length, null?, append, reverse"""
        node = LispInterpreterNode(0, 0)
        
        # Test length
        code = "(length '(1 2 3))"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "3"
        
        # Test null?
        code = "(null? '())"
        set_test_input(node, 0, code)
        node.compute()
        assert node.values["result"].value == "#t"
        
        # Test append
        code = "(append '(1 2) '(3 4))"
        set_test_input(node, 0, code)
        node.compute()
        assert "(1 2 3 4)" in node.values["result"].value
        
        # Test reverse
        code = "(reverse '(1 2 3))"
        set_test_input(node, 0, code)
        node.compute()
        assert "(3 2 1)" in node.values["result"].value


class TestLispLengthNode:
    """Test LISP Length node"""
    
    def test_length_of_array(self):
        """Test length of Python array"""
        node = LispLengthNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4, 5])
        node.compute()
        
        assert node.values["length"].value == 5
    
    def test_length_of_empty_array(self):
        """Test length of empty array"""
        node = LispLengthNode(0, 0)
        set_test_input(node, 0, [])
        node.compute()
        
        assert node.values["length"].value == 0
    
    def test_length_of_lisp_list_string(self):
        """Test length of LISP list string"""
        node = LispLengthNode(0, 0)
        set_test_input(node, 0, "(1 2 3)")
        node.compute()
        
        assert node.values["length"].value == 3


class TestLispNullCheckNode:
    """Test LISP Null? node"""
    
    def test_null_check_empty_array(self):
        """Test null check on empty array"""
        node = LispNullCheckNode(0, 0)
        set_test_input(node, 0, [])
        node.compute()
        
        assert node.values["is_null"].value is True
    
    def test_null_check_nonempty_array(self):
        """Test null check on non-empty array"""
        node = LispNullCheckNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        node.compute()
        
        assert node.values["is_null"].value is False
    
    def test_null_check_none_value(self):
        """Test null check on None"""
        node = LispNullCheckNode(0, 0)
        set_test_input(node, 0, None)
        node.compute()
        
        assert node.values["is_null"].value is True


class TestLispAppendNode:
    """Test LISP Append node"""
    
    def test_append_two_arrays(self):
        """Test appending two arrays"""
        node = LispAppendNode(0, 0)
        set_test_input(node, 0, [1, 2])
        set_test_input(node, 1, [3, 4])
        node.compute()
        
        assert node.values["result"].value == [1, 2, 3, 4]
    
    def test_append_empty_arrays(self):
        """Test appending empty arrays"""
        node = LispAppendNode(0, 0)
        set_test_input(node, 0, [])
        set_test_input(node, 1, [])
        node.compute()
        
        assert node.values["result"].value == []
    
    def test_append_one_empty(self):
        """Test appending with one empty array"""
        node = LispAppendNode(0, 0)
        set_test_input(node, 0, [1, 2])
        set_test_input(node, 1, [])
        node.compute()
        
        assert node.values["result"].value == [1, 2]


class TestLispReverseNode:
    """Test LISP Reverse node"""
    
    def test_reverse_array(self):
        """Test reversing array"""
        node = LispReverseNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4, 5])
        node.compute()
        
        assert node.values["result"].value == [5, 4, 3, 2, 1]
    
    def test_reverse_empty_array(self):
        """Test reversing empty array"""
        node = LispReverseNode(0, 0)
        set_test_input(node, 0, [])
        node.compute()
        
        assert node.values["result"].value == []
    
    def test_reverse_single_element(self):
        """Test reversing single element array"""
        node = LispReverseNode(0, 0)
        set_test_input(node, 0, [42])
        node.compute()
        
        assert node.values["result"].value == [42]


class TestLispTypeCheckNodes:
    """Test LISP type checking nodes"""
    
    def test_atom_check_number(self):
        """Test atom? on number"""
        node = LispAtomCheckNode(0, 0)
        set_test_input(node, 0, 42)
        node.compute()
        
        assert node.values["is_atom"].value is True
    
    def test_atom_check_list(self):
        """Test atom? on list"""
        node = LispAtomCheckNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        node.compute()
        
        assert node.values["is_atom"].value is False
    
    def test_list_check_array(self):
        """Test list? on array"""
        node = LispListCheckNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        node.compute()
        
        assert node.values["is_list"].value is True
    
    def test_list_check_scalar(self):
        """Test list? on scalar"""
        node = LispListCheckNode(0, 0)
        set_test_input(node, 0, 42)
        node.compute()
        
        assert node.values["is_list"].value is False
    
    def test_number_check_integer(self):
        """Test number? on integer"""
        node = LispNumberCheckNode(0, 0)
        set_test_input(node, 0, 42)
        node.compute()
        
        assert node.values["is_number"].value is True
    
    def test_number_check_float(self):
        """Test number? on float"""
        node = LispNumberCheckNode(0, 0)
        set_test_input(node, 0, 3.14)
        node.compute()
        
        assert node.values["is_number"].value is True
    
    def test_number_check_string(self):
        """Test number? on string"""
        node = LispNumberCheckNode(0, 0)
        set_test_input(node, 0, "hello")
        node.compute()
        
        assert node.values["is_number"].value is False
    
    def test_string_check_string(self):
        """Test string? on string"""
        node = LispStringCheckNode(0, 0)
        set_test_input(node, 0, "hello")
        node.compute()
        
        assert node.values["is_string"].value is True
    
    def test_string_check_number(self):
        """Test string? on number"""
        node = LispStringCheckNode(0, 0)
        set_test_input(node, 0, 42)
        node.compute()
        
        assert node.values["is_string"].value is False


class TestLispStringNodes:
    """Test LISP string operation nodes"""
    
    def test_string_append(self):
        """Test string-append"""
        node = LispStringAppendNode(0, 0)
        set_test_input(node, 0, "hello")
        set_test_input(node, 1, " world")
        node.compute()
        
        assert node.values["result"].value == "hello world"
    
    def test_string_append_empty(self):
        """Test string-append with empty strings"""
        node = LispStringAppendNode(0, 0)
        set_test_input(node, 0, "")
        set_test_input(node, 1, "hello")
        node.compute()
        
        assert node.values["result"].value == "hello"
    
    def test_string_length(self):
        """Test string-length"""
        node = LispStringLengthNode(0, 0)
        set_test_input(node, 0, "hello")
        node.compute()
        
        assert node.values["length"].value == 5
    
    def test_string_length_empty(self):
        """Test string-length of empty string"""
        node = LispStringLengthNode(0, 0)
        set_test_input(node, 0, "")
        node.compute()
        
        assert node.values["length"].value == 0
    
    def test_string_upcase(self):
        """Test upcase"""
        node = LispStringUpcaseNode(0, 0)
        set_test_input(node, 0, "Hello World")
        node.compute()
        
        assert node.values["result"].value == "HELLO WORLD"
    
    def test_string_downcase(self):
        """Test downcase"""
        node = LispStringDowncaseNode(0, 0)
        set_test_input(node, 0, "Hello World")
        node.compute()
        
        assert node.values["result"].value == "hello world"
    
    def test_string_case_special_chars(self):
        """Test case conversion with special characters"""
        node = LispStringUpcaseNode(0, 0)
        set_test_input(node, 0, "hello123!@#")
        node.compute()
        
        assert node.values["result"].value == "HELLO123!@#"


class TestLispMathNodes:
    """Test LISP arithmetic helper nodes"""
    
    def test_abs_positive(self):
        """Test abs on positive number"""
        node = LispAbsNode(0, 0)
        set_test_input(node, 0, 42)
        node.compute()
        
        assert node.values["result"].value == 42.0
    
    def test_abs_negative(self):
        """Test abs on negative number"""
        node = LispAbsNode(0, 0)
        set_test_input(node, 0, -42)
        node.compute()
        
        assert node.values["result"].value == 42.0
    
    def test_abs_zero(self):
        """Test abs on zero"""
        node = LispAbsNode(0, 0)
        set_test_input(node, 0, 0)
        node.compute()
        
        assert node.values["result"].value == 0.0
    
    def test_max_two_numbers(self):
        """Test max of two numbers"""
        node = LispMaxNode(0, 0)
        set_test_input(node, 0, 10)
        set_test_input(node, 1, 20)
        node.compute()
        
        assert node.values["result"].value == 20.0
    
    def test_max_negative_numbers(self):
        """Test max with negative numbers"""
        node = LispMaxNode(0, 0)
        set_test_input(node, 0, -10)
        set_test_input(node, 1, -5)
        node.compute()
        
        assert node.values["result"].value == -5.0
    
    def test_min_two_numbers(self):
        """Test min of two numbers"""
        node = LispMinNode(0, 0)
        set_test_input(node, 0, 10)
        set_test_input(node, 1, 20)
        node.compute()
        
        assert node.values["result"].value == 10.0
    
    def test_min_negative_numbers(self):
        """Test min with negative numbers"""
        node = LispMinNode(0, 0)
        set_test_input(node, 0, -10)
        set_test_input(node, 1, -5)
        node.compute()
        
        assert node.values["result"].value == -10.0
    
    def test_expt_integer(self):
        """Test exponentiation with integers"""
        node = LispExptNode(0, 0)
        set_test_input(node, 0, 2)
        set_test_input(node, 1, 3)
        node.compute()
        
        assert node.values["result"].value == 8.0
    
    def test_expt_zero(self):
        """Test exponentiation with zero exponent"""
        node = LispExptNode(0, 0)
        set_test_input(node, 0, 5)
        set_test_input(node, 1, 0)
        node.compute()
        
        assert node.values["result"].value == 1.0
    
    def test_expt_fractional(self):
        """Test exponentiation with fractional exponent (square root)"""
        node = LispExptNode(0, 0)
        set_test_input(node, 0, 4)
        set_test_input(node, 1, 0.5)
        node.compute()
        
        assert node.values["result"].value == pytest.approx(2.0, rel=1e-4)
    
    def test_mod_positive(self):
        """Test modulo with positive numbers"""
        node = LispModNode(0, 0)
        set_test_input(node, 0, 10)
        set_test_input(node, 1, 3)
        node.compute()
        
        assert node.values["result"].value == 1.0
    
    def test_mod_negative_dividend(self):
        """Test modulo with negative dividend"""
        node = LispModNode(0, 0)
        set_test_input(node, 0, -10)
        set_test_input(node, 1, 3)
        node.compute()
        
        assert node.values["result"].value == pytest.approx(2.0, rel=1e-4)
    
    def test_mod_zero_divisor(self):
        """Test modulo with zero divisor"""
        node = LispModNode(0, 0)
        set_test_input(node, 0, 10)
        set_test_input(node, 1, 0)
        node.compute()
        
        # Should return error
        result = node.values["result"]
        # Check if it's an error
        assert result.is_error() or "error" in str(result).lower()


class TestLispIntegration:
    """Integration tests combining multiple LISP operations"""
    
    def test_complex_list_pipeline(self):
        """Test complex pipeline with multiple list operations"""
        # Create [1, 2, 3], append [4, 5], reverse, get length
        append_node = LispAppendNode(0, 0)
        set_test_input(append_node, 0, [1, 2, 3])
        set_test_input(append_node, 1, [4, 5])
        append_node.compute()
        
        reverse_node = LispReverseNode(100, 0)
        set_test_input(reverse_node, 0, append_node.values["result"].value)
        reverse_node.compute()
        
        length_node = LispLengthNode(200, 0)
        set_test_input(length_node, 0, reverse_node.values["result"].value)
        length_node.compute()
        
        assert length_node.values["length"].value == 5
    
    def test_string_processing_pipeline(self):
        """Test string processing with multiple operations"""
        # "hello" -> upcase -> length
        upcase_node = LispStringUpcaseNode(0, 0)
        set_test_input(upcase_node, 0, "hello")
        upcase_node.compute()
        
        length_node = LispStringLengthNode(100, 0)
        set_test_input(length_node, 0, upcase_node.values["result"].value)
        length_node.compute()
        
        assert length_node.values["length"].value == 5
    
    def test_arithmetic_combination(self):
        """Test combining arithmetic operations"""
        # max(5, 10) -> mod 3 -> abs
        max_node = LispMaxNode(0, 0)
        set_test_input(max_node, 0, 5)
        set_test_input(max_node, 1, 10)
        max_node.compute()
        
        mod_node = LispModNode(100, 0)
        set_test_input(mod_node, 0, max_node.values["result"].value)
        set_test_input(mod_node, 1, 3)
        mod_node.compute()
        
        abs_node = LispAbsNode(200, 0)
        set_test_input(abs_node, 0, mod_node.values["result"].value)
        abs_node.compute()
        
        assert abs_node.values["result"].value == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
