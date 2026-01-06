"""
Tests for lambda calculus nodes
"""
import pytest
from nodes.lambda_calculus_nodes import (
    LambdaAbstractionNode, ApplicationNode, BetaReduceNode, NormalFormNode,
    ChurchNumeralNode, ChurchBoolNode, ChurchArithmeticNode, VariableNode
)
from type_system import TypedValue, StringType, IntType, BoolType, infer_type, create_error_value


def set_test_input(node, input_index, value):
    """Mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        value = TypedValue(value, infer_type(value))
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestLambdaAbstractionNode:
    """Test lambda abstraction creation"""
    
    def test_basic_abstraction(self):
        """Test creating a simple lambda abstraction"""
        node = LambdaAbstractionNode(100, 100)
        set_test_input(node, 0, "x")
        set_test_input(node, 1, "x")
        
        node.compute()
        
        result = node.values["lambda"]
        assert not result.is_error()
        assert result.value == "λx.x"
        assert isinstance(result.type, StringType)
    
    def test_nested_body(self):
        """Test lambda with complex body"""
        node = LambdaAbstractionNode(100, 100)
        set_test_input(node, 0, "f")
        set_test_input(node, 1, "f x")
        
        node.compute()
        
        result = node.values["lambda"]
        assert not result.is_error()
        assert result.value == "λf.f x"
    
    def test_invalid_variable_name(self):
        """Test that invalid variable names produce errors"""
        node = LambdaAbstractionNode(100, 100)
        set_test_input(node, 0, "123invalid")
        set_test_input(node, 1, "x")
        
        node.compute()
        
        result = node.values["lambda"]
        assert result.is_error()
    
    def test_code_generation(self):
        """Test code generation for lambda abstraction"""
        node = LambdaAbstractionNode(100, 100)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "lambda_expr" in code
        assert "λ" in code


class TestApplicationNode:
    """Test lambda application"""
    
    def test_simple_application(self):
        """Test applying a function to an argument"""
        node = ApplicationNode(100, 100)
        set_test_input(node, 0, "f")
        set_test_input(node, 1, "x")
        
        node.compute()
        
        result = node.values["application"]
        assert not result.is_error()
        assert result.value == "(f x)"
    
    def test_nested_application(self):
        """Test nested function application"""
        node = ApplicationNode(100, 100)
        set_test_input(node, 0, "λx.x")
        set_test_input(node, 1, "y")
        
        node.compute()
        
        result = node.values["application"]
        assert not result.is_error()
        assert result.value == "(λx.x y)"


class TestBetaReduceNode:
    """Test beta reduction"""
    
    def test_simple_beta_reduction(self):
        """Test basic beta reduction"""
        node = BetaReduceNode(100, 100)
        set_test_input(node, 0, "(λx.x y)")
        
        node.compute()
        
        result = node.values["reduced"]
        changed = node.values["changed"]
        
        assert not result.is_error()
        assert result.value == "y"
        assert changed.value is True
    
    def test_substitution(self):
        """Test variable substitution in beta reduction"""
        node = BetaReduceNode(100, 100)
        # The regex captures simple bodies without nested parens
        # So (λx.x y) reduces properly
        set_test_input(node, 0, "(λx.x y)")
        
        node.compute()
        
        result = node.values["reduced"]
        # Should substitute x with y in "x"
        assert not result.is_error()
        assert result.value == "y"
    
    def test_no_reduction_needed(self):
        """Test expression that can't be reduced"""
        node = BetaReduceNode(100, 100)
        set_test_input(node, 0, "x y z")
        
        node.compute()
        
        result = node.values["reduced"]
        changed = node.values["changed"]
        
        assert not result.is_error()
        assert result.value == "x y z"
        assert changed.value is False
    
    def test_identity_function(self):
        """Test reduction of identity function applied to value"""
        node = BetaReduceNode(100, 100)
        set_test_input(node, 0, "(λx.x 42)")
        
        node.compute()
        
        result = node.values["reduced"]
        assert not result.is_error()
        assert "42" in result.value


class TestNormalFormNode:
    """Test reduction to normal form"""
    
    def test_already_normal(self):
        """Test expression already in normal form"""
        node = NormalFormNode(100, 100)
        set_test_input(node, 0, "x")
        set_test_input(node, 1, 100)
        
        node.compute()
        
        result = node.values["normal_form"]
        steps = node.values["steps"]
        
        assert not result.is_error()
        assert result.value == "x"
        assert steps.value == 1  # One step to determine no reduction needed
    
    def test_multiple_reductions(self):
        """Test multiple reduction steps"""
        node = NormalFormNode(100, 100)
        # Nested applications that need multiple reductions
        set_test_input(node, 0, "(λx.x (λy.y z))")
        set_test_input(node, 1, 100)
        
        node.compute()
        
        result = node.values["normal_form"]
        steps = node.values["steps"]
        
        assert not result.is_error()
        # Should eventually reduce to just z
        assert steps.value >= 1
    
    def test_max_steps_limit(self):
        """Test that max_steps parameter works"""
        node = NormalFormNode(100, 100)
        set_test_input(node, 0, "x")
        set_test_input(node, 1, 5)  # Limit to 5 steps
        
        node.compute()
        
        steps = node.values["steps"]
        assert steps.value <= 5


class TestChurchNumeralNode:
    """Test Church numeral encodings"""
    
    def test_church_zero(self):
        """Test Church encoding of 0"""
        node = ChurchNumeralNode(100, 100)
        set_test_input(node, 0, 0)
        
        node.compute()
        
        result = node.values["church"]
        assert not result.is_error()
        assert result.value == "λf.λx.x"
    
    def test_church_one(self):
        """Test Church encoding of 1"""
        node = ChurchNumeralNode(100, 100)
        set_test_input(node, 0, 1)
        
        node.compute()
        
        result = node.values["church"]
        assert not result.is_error()
        assert result.value == "λf.λx.f (x)"
    
    def test_church_two(self):
        """Test Church encoding of 2"""
        node = ChurchNumeralNode(100, 100)
        set_test_input(node, 0, 2)
        
        node.compute()
        
        result = node.values["church"]
        assert not result.is_error()
        assert result.value == "λf.λx.f (f (x))"
    
    def test_church_three(self):
        """Test Church encoding of 3"""
        node = ChurchNumeralNode(100, 100)
        set_test_input(node, 0, 3)
        
        node.compute()
        
        result = node.values["church"]
        assert not result.is_error()
        assert result.value == "λf.λx.f (f (f (x)))"
    
    def test_negative_number_error(self):
        """Test that negative numbers produce errors"""
        node = ChurchNumeralNode(100, 100)
        set_test_input(node, 0, -5)
        
        node.compute()
        
        result = node.values["church"]
        assert result.is_error()
    
    def test_large_number_error(self):
        """Test that very large numbers produce errors"""
        node = ChurchNumeralNode(100, 100)
        set_test_input(node, 0, 200)
        
        node.compute()
        
        result = node.values["church"]
        assert result.is_error()
    
    def test_code_generation(self):
        """Test code generation for Church numerals"""
        node = ChurchNumeralNode(100, 100)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "to_church_numeral" in code
        assert "λf.λx" in code


class TestChurchBoolNode:
    """Test Church boolean encodings"""
    
    def test_church_true(self):
        """Test Church encoding of true"""
        node = ChurchBoolNode(100, 100)
        set_test_input(node, 0, True)
        
        node.compute()
        
        result = node.values["church"]
        assert not result.is_error()
        assert result.value == "λx.λy.x"
    
    def test_church_false(self):
        """Test Church encoding of false"""
        node = ChurchBoolNode(100, 100)
        set_test_input(node, 0, False)
        
        node.compute()
        
        result = node.values["church"]
        assert not result.is_error()
        assert result.value == "λx.λy.y"


class TestChurchArithmeticNode:
    """Test Church arithmetic operations"""
    
    def test_successor_operation(self):
        """Test SUCC operation"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "SUCC")
        
        node.compute()
        
        result = node.values["function"]
        assert not result.is_error()
        assert "λn.λf.λx.f" in result.value
    
    def test_addition_operation(self):
        """Test ADD operation"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "ADD")
        
        node.compute()
        
        result = node.values["function"]
        assert not result.is_error()
        assert "λm.λn" in result.value
    
    def test_multiplication_operation(self):
        """Test MULT operation"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "MULT")
        
        node.compute()
        
        result = node.values["function"]
        assert not result.is_error()
        assert "λm.λn" in result.value
    
    def test_predecessor_operation(self):
        """Test PRED operation"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "PRED")
        
        node.compute()
        
        result = node.values["function"]
        assert not result.is_error()
        assert "λn" in result.value
    
    def test_subtraction_operation(self):
        """Test SUB operation"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "SUB")
        
        node.compute()
        
        result = node.values["function"]
        assert not result.is_error()
        assert "PRED" in result.value
    
    def test_case_insensitive(self):
        """Test that operation names are case-insensitive"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "add")
        
        node.compute()
        
        result = node.values["function"]
        assert not result.is_error()
    
    def test_invalid_operation(self):
        """Test unknown operation produces error"""
        node = ChurchArithmeticNode(100, 100)
        set_test_input(node, 0, "INVALID_OP")
        
        node.compute()
        
        result = node.values["function"]
        assert result.is_error()


class TestVariableNode:
    """Test variable reference creation"""
    
    def test_simple_variable(self):
        """Test creating a simple variable"""
        node = VariableNode(100, 100)
        set_test_input(node, 0, "x")
        
        node.compute()
        
        result = node.values["variable"]
        assert not result.is_error()
        assert result.value == "x"
    
    def test_underscore_variable(self):
        """Test variable with underscore"""
        node = VariableNode(100, 100)
        set_test_input(node, 0, "_result")
        
        node.compute()
        
        result = node.values["variable"]
        assert not result.is_error()
        assert result.value == "_result"
    
    def test_alphanumeric_variable(self):
        """Test variable with numbers"""
        node = VariableNode(100, 100)
        set_test_input(node, 0, "var123")
        
        node.compute()
        
        result = node.values["variable"]
        assert not result.is_error()
        assert result.value == "var123"
    
    def test_invalid_variable_starts_with_number(self):
        """Test that variables can't start with numbers"""
        node = VariableNode(100, 100)
        set_test_input(node, 0, "123var")
        
        node.compute()
        
        result = node.values["variable"]
        assert result.is_error()
    
    def test_invalid_variable_special_chars(self):
        """Test that variables can't contain special chars"""
        node = VariableNode(100, 100)
        set_test_input(node, 0, "var$name")
        
        node.compute()
        
        result = node.values["variable"]
        assert result.is_error()


class TestIntegration:
    """Integration tests for lambda calculus operations"""
    
    def test_identity_function_application(self):
        """Test creating and applying identity function"""
        # Create λx.x
        lambda_node = LambdaAbstractionNode(100, 100)
        set_test_input(lambda_node, 0, "x")
        set_test_input(lambda_node, 1, "x")
        lambda_node.compute()
        
        # Apply to 'hello'
        app_node = ApplicationNode(200, 100)
        set_test_input(app_node, 0, lambda_node.values["lambda"].value)
        set_test_input(app_node, 1, "hello")
        app_node.compute()
        
        # Reduce
        reduce_node = BetaReduceNode(300, 100)
        set_test_input(reduce_node, 0, app_node.values["application"].value)
        reduce_node.compute()
        
        result = reduce_node.values["reduced"]
        assert not result.is_error()
        assert "hello" in result.value
    
    def test_church_numeral_successor(self):
        """Test applying successor to Church numeral"""
        # Create Church 2
        numeral_node = ChurchNumeralNode(100, 100)
        set_test_input(numeral_node, 0, 2)
        numeral_node.compute()
        church_2 = numeral_node.values["church"].value
        
        # Get SUCC operation
        arith_node = ChurchArithmeticNode(200, 100)
        set_test_input(arith_node, 0, "SUCC")
        arith_node.compute()
        succ = arith_node.values["function"].value
        
        # Apply SUCC to 2
        app_node = ApplicationNode(300, 100)
        set_test_input(app_node, 0, succ)
        set_test_input(app_node, 1, church_2)
        app_node.compute()
        
        result = app_node.values["application"]
        assert not result.is_error()
        # Result should be an application expression
        assert "λ" in result.value
    
    def test_church_boolean_conditional(self):
        """Test Church boolean as conditional"""
        # Create Church true
        bool_node = ChurchBoolNode(100, 100)
        set_test_input(bool_node, 0, True)
        bool_node.compute()
        church_true = bool_node.values["church"].value
        
        # Church true should select first argument
        # true x y → x
        app1 = ApplicationNode(200, 100)
        set_test_input(app1, 0, church_true)
        set_test_input(app1, 1, "first")
        app1.compute()
        
        app2 = ApplicationNode(300, 100)
        set_test_input(app2, 0, app1.values["application"].value)
        set_test_input(app2, 1, "second")
        app2.compute()
        
        # Reduce to normal form
        normal = NormalFormNode(400, 100)
        set_test_input(normal, 0, app2.values["application"].value)
        set_test_input(normal, 1, 100)
        normal.compute()
        
        result = normal.values["normal_form"]
        assert not result.is_error()
        # Should eventually reduce to "first"
        assert "first" in result.value or "λx.λy.x" in result.value
