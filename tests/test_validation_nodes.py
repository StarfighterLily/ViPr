"""Tests for Error Handling & Validation nodes (Category 12)"""

import pytest
from nodes.validation_nodes import (
    TryCatchNode, ValidateTypeNode, ValidateRangeNode,
    ValidateEmailNode, ValidateURLNode, AssertNode, CoalesceNode
)
from type_system import (
    TypedValue, IntType, FloatType, StringType, BoolType,
    AnyType, create_error_value
)


class TestTryCatchNode:
    """Test Try/Catch error handling node"""
    
    def test_try_success(self):
        """Test successful try path"""
        node = TryCatchNode(0, 0)
        
        # Mock successful input
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(42, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock catch value
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(0, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].value == 42
        assert node.values["error"].value is False
    
    def test_try_error_uses_catch(self):
        """Test error path uses catch value"""
        node = TryCatchNode(0, 0)
        
        # Mock error input
        error_val = create_error_value("Test error", node)
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': error_val}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock catch value
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(99, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].value == 99
        assert node.values["error"].value is True
    
    def test_code_generation(self):
        """Test try/catch code generation"""
        node = TryCatchNode(0, 0)
        variable_map = {}
        
        # Mock connections
        node.input_sockets[0]['connected_to'] = id('try_node')
        node.input_sockets[1]['connected_to'] = id('catch_node')
        variable_map[id('try_node')] = "try_value"
        variable_map[id('catch_node')] = "catch_value"
        
        code = node.generate_code(0, variable_map)
        
        assert "try:" in code
        assert "except Exception:" in code
        assert "try_value" in code
        assert "catch_value" in code
        assert variable_map[id(node)] == "try_result"


class TestValidateTypeNode:
    """Test type validation node"""
    
    def test_validate_int_type(self):
        """Test validating integer type"""
        node = ValidateTypeNode(0, 0)
        
        # Mock integer value
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(42, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock type name
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("int", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is True
        assert node.values["value"].value == 42
    
    def test_validate_wrong_type(self):
        """Test validating wrong type"""
        node = ValidateTypeNode(0, 0)
        
        # Mock string value
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("hello", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock type name (expecting int)
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("int", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is False
    
    def test_code_generation(self):
        """Test type validation code generation"""
        node = ValidateTypeNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "isinstance" in code or "type_map" in code
        assert variable_map[id(node)] == "type_is_valid"


class TestValidateRangeNode:
    """Test range validation node"""
    
    def test_value_in_range(self):
        """Test value within range"""
        node = ValidateRangeNode(0, 0)
        
        # Mock value
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(50, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock min
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(0, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock max
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(100, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is True
        assert node.values["value"].value == 50
    
    def test_value_out_of_range(self):
        """Test value outside range"""
        node = ValidateRangeNode(0, 0)
        
        # Mock value outside range
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(150, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock min
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(0, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock max
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(100, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is False
    
    def test_code_generation(self):
        """Test range validation code generation"""
        node = ValidateRangeNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "<=" in code
        assert variable_map[id(node)] == "range_is_valid"


class TestValidateEmailNode:
    """Test email validation node"""
    
    def test_valid_email(self):
        """Test valid email format"""
        node = ValidateEmailNode(0, 0)
        
        # Mock valid email
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("user@example.com", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is True
    
    def test_invalid_email(self):
        """Test invalid email format"""
        node = ValidateEmailNode(0, 0)
        
        # Mock invalid email
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("not-an-email", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is False
    
    def test_code_generation(self):
        """Test email validation code generation"""
        node = ValidateEmailNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "re.match" in code
        assert "@" in code
        assert variable_map[id(node)] == "email_is_valid"


class TestValidateURLNode:
    """Test URL validation node"""
    
    def test_valid_url(self):
        """Test valid URL format"""
        node = ValidateURLNode(0, 0)
        
        # Mock valid URL
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("https://example.com", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is True
    
    def test_invalid_url(self):
        """Test invalid URL format"""
        node = ValidateURLNode(0, 0)
        
        # Mock invalid URL
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("not a url", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is False
    
    def test_code_generation(self):
        """Test URL validation code generation"""
        node = ValidateURLNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "re.match" in code
        assert "https?" in code or "http" in code
        assert variable_map[id(node)] == "url_is_valid"


class TestAssertNode:
    """Test assertion node"""
    
    def test_assertion_passes(self):
        """Test successful assertion"""
        node = AssertNode(0, 0)
        
        # Mock true condition
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(True, BoolType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock message
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("Should not fail", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock value to pass through
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(42, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].value == 42
        assert not node.values["result"].is_error()
    
    def test_assertion_fails(self):
        """Test failed assertion creates error"""
        node = AssertNode(0, 0)
        
        # Mock false condition
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(False, BoolType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock message
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("Custom error message", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Mock value
        node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(42, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].is_error()
    
    def test_code_generation(self):
        """Test assert code generation"""
        node = AssertNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert "assert" in code
        assert variable_map[id(node)] == "assert_result"


class TestCoalesceNode:
    """Test coalesce node"""
    
    def test_returns_first_non_null(self):
        """Test returns first non-null value"""
        node = CoalesceNode(0, 0)
        
        # First value is None
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(None, AnyType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Second value is valid
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(42, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].value == 42
    
    def test_skips_errors(self):
        """Test skips error values"""
        node = CoalesceNode(0, 0)
        
        # First value is error
        error_val = create_error_value("Error", node)
        node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': error_val}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        # Second value is valid
        node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(99, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].value == 99
    
    def test_uses_default_when_all_null(self):
        """Test uses default when all values are null"""
        node = CoalesceNode(0, 0)
        
        # All values null except default
        for i in range(3):
            node.input_sockets[i]['connection'] = {
                'source_node': type('obj', (object,), {
                    'values': {'output': TypedValue(None, AnyType())}
                })(),
                'source_socket': {'name': 'output'}
            }
        
        # Default value
        node.input_sockets[3]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("default", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        node.compute()
        
        assert node.values["result"].value == "default"
    
    def test_code_generation(self):
        """Test coalesce code generation"""
        node = CoalesceNode(0, 0)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        assert " or " in code
        assert variable_map[id(node)] == "coalesced_value"


class TestValidationNodesIntegration:
    """Integration tests for validation nodes"""
    
    def test_try_catch_with_assert(self):
        """Test try/catch handling assert failures"""
        try_catch = TryCatchNode(0, 0)
        assert_node = AssertNode(100, 0)
        
        # Assert fails
        assert_node.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(False, BoolType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        assert_node.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue("Assert failed", StringType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        assert_node.input_sockets[2]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(42, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        assert_node.compute()
        
        # Try/catch catches the error
        try_catch.input_sockets[0]['connection'] = {
            'source_node': assert_node,
            'source_socket': {'name': 'result'}
        }
        
        try_catch.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(0, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        try_catch.compute()
        
        assert try_catch.values["result"].value == 0
        assert try_catch.values["error"].value is True
    
    def test_validate_range_with_coalesce(self):
        """Test range validation with coalesce fallback"""
        validate = ValidateRangeNode(0, 0)
        coalesce = CoalesceNode(100, 0)
        
        # Value out of range
        validate.input_sockets[0]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(150, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        validate.input_sockets[1]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(0, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        validate.input_sockets[2]['connection'] = {
            'source_node': type('obj', (object,), {
                'values': {'output': TypedValue(100, IntType())}
            })(),
            'source_socket': {'name': 'output'}
        }
        
        validate.compute()
        
        assert validate.values["valid"].value is False
