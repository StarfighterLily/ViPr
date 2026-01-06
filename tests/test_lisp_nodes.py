"""
Unit tests for LISP nodes

Tests cover:
- LISP interpreter for arithmetic, logic, list operations
- LISP parser for tokenization and AST building
- List operations: CAR, CDR, CONS
- Lambda functions and evaluation
- Error handling and edge cases
"""

import pytest
from nodes.lisp_nodes import (
    LispInterpreterNode, LispParserNode, LispCarNode, LispCdrNode,
    LispConsNode, LispQuoteNode, LispListBuilderNode, LispLambdaBuilderNode,
    tokenize_lisp, parse_lisp, evaluate_lisp,
    LispAtom, LispList, LispQuote, LispLambda
)
from type_system import TypedValue, StringType, ArrayType, IntType


class MockNode:
    """Mock node for testing input connections"""
    def __init__(self, value):
        self.values = {"value": TypedValue(value, StringType())}


def set_test_input(node, input_index, value):
    """Helper to set test input by creating mock connection"""
    if not isinstance(value, TypedValue):
        value = TypedValue(value, StringType())
    mock_source = MockNode(value.value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestTokenizer:
    """Test LISP tokenizer"""
    
    def test_tokenize_simple_list(self):
        tokens = tokenize_lisp("(+ 1 2)")
        assert tokens == ['(', '+', '1', '2', ')']
    
    def test_tokenize_nested(self):
        tokens = tokenize_lisp("(+ (* 2 3) 4)")
        assert tokens == ['(', '+', '(', '*', '2', '3', ')', '4', ')']
    
    def test_tokenize_quoted(self):
        tokens = tokenize_lisp("'(1 2 3)")
        assert tokens == ["'", '(', '1', '2', '3', ')']
    
    def test_tokenize_symbols_and_strings(self):
        tokens = tokenize_lisp("(lambda (x) x)")
        assert tokens == ['(', 'lambda', '(', 'x', ')', 'x', ')']
    
    def test_tokenize_whitespace_handling(self):
        tokens = tokenize_lisp("(   +    1    2   )")
        assert tokens == ['(', '+', '1', '2', ')']


class TestParser:
    """Test LISP parser"""
    
    def test_parse_atom(self):
        expr, consumed = parse_lisp(['42'])
        assert isinstance(expr, LispAtom)
        assert expr.value == 42
        assert consumed == 1
    
    def test_parse_float(self):
        expr, consumed = parse_lisp(['3.14'])
        assert isinstance(expr, LispAtom)
        assert expr.value == 3.14
    
    def test_parse_symbol(self):
        expr, consumed = parse_lisp(['x'])
        assert isinstance(expr, LispAtom)
        assert expr.value == 'x'
    
    def test_parse_list(self):
        expr, consumed = parse_lisp(['(', '+', '1', '2', ')'])
        assert isinstance(expr, LispList)
        assert len(expr.elements) == 3
    
    def test_parse_nested_list(self):
        expr, consumed = parse_lisp(['(', '+', '(', '*', '2', '3', ')', '4', ')'])
        assert isinstance(expr, LispList)
        assert len(expr.elements) == 3
        assert isinstance(expr.elements[1], LispList)
    
    def test_parse_quoted(self):
        expr, consumed = parse_lisp(["'", '(', '1', '2', '3', ')'])
        assert isinstance(expr, LispQuote)
    
    def test_parse_unmatched_paren(self):
        # Parser accepts atoms without parens, so test with actual unmatched tokens
        with pytest.raises(ValueError):
            parse_lisp(['(', '1', '2'])  # Missing closing paren


class TestEvaluator:
    """Test LISP evaluator"""
    
    def test_eval_atom_number(self):
        expr = LispAtom(42)
        result = evaluate_lisp(expr)
        assert result == 42
    
    def test_eval_quoted_list(self):
        expr = LispQuote(LispList([LispAtom(1), LispAtom(2), LispAtom(3)]))
        result = evaluate_lisp(expr)
        assert isinstance(result, LispList)
    
    def test_eval_add(self):
        expr = LispList([LispAtom('+'), LispAtom(1), LispAtom(2)])
        result = evaluate_lisp(expr)
        assert result == 3
    
    def test_eval_subtract(self):
        expr = LispList([LispAtom('-'), LispAtom(10), LispAtom(3)])
        result = evaluate_lisp(expr)
        assert result == 7
    
    def test_eval_multiply(self):
        expr = LispList([LispAtom('*'), LispAtom(3), LispAtom(4)])
        result = evaluate_lisp(expr)
        assert result == 12
    
    def test_eval_divide(self):
        expr = LispList([LispAtom('/'), LispAtom(12), LispAtom(4)])
        result = evaluate_lisp(expr)
        assert result == 3.0
    
    def test_eval_less_than(self):
        expr = LispList([LispAtom('<'), LispAtom(1), LispAtom(2), LispAtom(3)])
        result = evaluate_lisp(expr)
        assert result is True
    
    def test_eval_greater_than(self):
        expr = LispList([LispAtom('>'), LispAtom(3), LispAtom(2)])
        result = evaluate_lisp(expr)
        assert result is True
    
    def test_eval_equals(self):
        expr = LispList([LispAtom('='), LispAtom(5), LispAtom(5)])
        result = evaluate_lisp(expr)
        assert result is True
    
    def test_eval_car(self):
        # (car (quote (1 2 3))) -> 1
        inner_list = LispList([LispAtom(1), LispAtom(2), LispAtom(3)])
        quoted_list = LispQuote(inner_list)
        expr = LispList([LispAtom('car'), quoted_list])
        result = evaluate_lisp(expr)
        assert isinstance(result, LispAtom)
        assert result.value == 1
    
    def test_eval_cdr(self):
        # (cdr (quote (1 2 3))) -> (2 3)
        inner_list = LispList([LispAtom(1), LispAtom(2), LispAtom(3)])
        quoted_list = LispQuote(inner_list)
        expr = LispList([LispAtom('cdr'), quoted_list])
        result = evaluate_lisp(expr)
        assert isinstance(result, LispList)
        assert len(result.elements) == 2
    
    def test_eval_cons(self):
        # (cons 1 (quote (2 3))) -> (1 2 3)
        inner_list = LispList([LispAtom(2), LispAtom(3)])
        quoted_list = LispQuote(inner_list)
        expr = LispList([LispAtom('cons'), LispAtom(1), quoted_list])
        result = evaluate_lisp(expr)
        assert isinstance(result, LispList)
        assert len(result.elements) == 3
        # First element should be wrapped in LispAtom
        assert result.elements[0] == 1 or (isinstance(result.elements[0], LispAtom) and result.elements[0].value == 1)
    
    def test_eval_list_construction(self):
        expr = LispList([LispAtom('list'), LispAtom(1), LispAtom(2), LispAtom(3)])
        result = evaluate_lisp(expr)
        assert isinstance(result, LispList)
        assert len(result.elements) == 3
    
    def test_eval_if_true(self):
        expr = LispList([
            LispAtom('if'),
            LispAtom(True),
            LispAtom('"yes"'),
            LispAtom('"no"')
        ])
        result = evaluate_lisp(expr)
        assert result == '"yes"'
    
    def test_eval_if_false(self):
        expr = LispList([
            LispAtom('if'),
            LispAtom(False),
            LispAtom('"yes"'),
            LispAtom('"no"')
        ])
        result = evaluate_lisp(expr)
        assert result == '"no"'
    
    def test_eval_lambda_creation(self):
        expr = LispList([
            LispAtom('lambda'),
            LispList([LispAtom('x')]),
            LispList([LispAtom('+'), LispAtom('x'), LispAtom(1)])
        ])
        result = evaluate_lisp(expr)
        assert isinstance(result, LispLambda)
        assert result.params == ['x']
    
    def test_eval_nested_arithmetic(self):
        # (+ 1 (* 2 3)) = 1 + (2*3) = 7
        expr = LispList([
            LispAtom('+'),
            LispAtom(1),
            LispList([LispAtom('*'), LispAtom(2), LispAtom(3)])
        ])
        result = evaluate_lisp(expr)
        assert result == 7


class TestLispInterpreterNode:
    """Test LISP Interpreter Node"""
    
    def test_simple_arithmetic(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(+ 1 2)")
        node.compute()
        result_val = node.values["result"].value
        assert "3" in result_val
    
    def test_nested_arithmetic(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(+ 1 (* 2 3))")
        node.compute()
        result_val = node.values["result"].value
        assert "7" in result_val
    
    def test_comparison(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(< 1 2)")
        node.compute()
        result_val = node.values["result"].value
        assert "#t" in result_val
    
    def test_car_operation(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(car '(1 2 3))")
        node.compute()
        result_val = node.values["result"].value
        assert "1" in result_val
    
    def test_list_construction(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(list 1 2 3)")
        node.compute()
        result_val = node.values["result"].value
        assert "1" in result_val and "2" in result_val
    
    def test_empty_code(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "")
        node.compute()
        result_val = node.values["result"].value
        assert result_val == ""
    
    def test_error_handling(self):
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(undefined-function 1 2)")
        node.compute()
        # Should have error output
        assert node.values["error"].is_error() or node.values["result"].is_error()


class TestLispParserNode:
    """Test LISP Parser Node"""
    
    def test_parse_simple(self):
        node = LispParserNode(100, 100)
        set_test_input(node, 0, "(+ 1 2)")
        node.compute()
        result_val = node.values["ast"].value
        assert "+" in result_val
    
    def test_parse_empty(self):
        node = LispParserNode(100, 100)
        set_test_input(node, 0, "")
        node.compute()
        result_val = node.values["ast"].value
        assert result_val == ""


class TestLispListNodes:
    """Test individual list operation nodes"""
    
    def test_car_node(self):
        node = LispCarNode(100, 100)
        class MockNode:
            def __init__(self):
                self.values = {"value": TypedValue([1, 2, 3], ArrayType())}
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        result = node.values["element"].value
        assert result == 1
    
    def test_cdr_node(self):
        node = LispCdrNode(100, 100)
        class MockNode:
            def __init__(self):
                self.values = {"value": TypedValue([1, 2, 3], ArrayType())}
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        result = node.values["rest"].value
        assert result == [2, 3]
    
    def test_cons_node(self):
        node = LispConsNode(100, 100)
        class MockNodeInt:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, IntType())}
        class MockNodeArray:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, ArrayType())}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNodeInt(1),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNodeArray([2, 3]),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        result = node.values["result"].value
        assert result == [1, 2, 3]


class TestLispBuilderNodes:
    """Test builder nodes"""
    
    def test_list_builder(self):
        node = LispListBuilderNode(100, 100)
        class MockNode:
            def __init__(self):
                self.values = {"value": TypedValue([1, 2, 3], ArrayType())}
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        result = node.values["list"].value
        assert "1" in result and "2" in result and "3" in result
    
    def test_lambda_builder(self):
        node = LispLambdaBuilderNode(100, 100)
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, StringType())}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode("x"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode("(+ x 1)"),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        result = node.values["lambda"].value
        assert "lambda" in result
        assert "x" in result


class TestLispQuoteNode:
    """Test quote node"""
    
    def test_quote(self):
        node = LispQuoteNode(100, 100)
        set_test_input(node, 0, "x")
        node.compute()
        result = node.values["quoted"].value
        assert result == "'x"


class TestIntegrationPipelines:
    """Test realistic LISP node pipelines"""
    
    def test_arithmetic_pipeline(self):
        """Test: String → Interpreter → Display"""
        node = LispInterpreterNode(100, 100)
        set_test_input(node, 0, "(+ 2 3)")
        node.compute()
        result = node.values["result"].value
        assert "5" in result
    
    def test_list_processing_pipeline(self):
        """Test: Array → ListBuilder → Show result"""
        builder = LispListBuilderNode(100, 100)
        class ArrayMock:
            def __init__(self):
                self.values = {"value": TypedValue([10, 20, 30], ArrayType())}
        
        builder.input_sockets[0]['connection'] = {
            'source_node': ArrayMock(),
            'source_socket': {'name': 'value'}
        }
        builder.compute()
        
        # Result should be a LISP list string like "(10 20 30)"
        result = builder.values["list"].value
        assert "10" in result and "20" in result and "30" in result
        assert result.startswith("(")
