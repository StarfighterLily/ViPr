"""
Tests for Configuration & Environment Nodes (Category 8)
"""

import pytest
import os
import json
import tempfile
from pathlib import Path
from nodes.config_nodes import (
    EnvVarReaderNode, LoadEnvFileNode, YamlParserNode, TomlParserNode,
    ConfigMergeNode, GetConfigValueNode, SetConfigValueNode,
    EnvToDictNode, ValidateConfigNode
)
from type_system import TypedValue, StringType, DictType, BoolType, ArrayType, ErrorType


class TestEnvVarReaderNode:
    """Test environment variable reader node"""
    
    def test_read_system_env_var(self):
        """Test reading system environment variable"""
        node = EnvVarReaderNode(0, 0)
        
        # Set a test environment variable
        os.environ["TEST_VAR"] = "test_value"
        
        # Mock input
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("TEST_VAR", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("default", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value"].value == "test_value"
        assert node.values["found"].value is True
    
    def test_read_missing_env_var_with_default(self):
        """Test reading missing env var returns default"""
        node = EnvVarReaderNode(0, 0)
        
        # Mock input with non-existent variable
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("NONEXISTENT_VAR_XYZ", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("default_value", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value"].value == "default_value"
        assert node.values["found"].value is False
    
    def test_env_var_with_invalid_var_name(self):
        """Test handling of empty variable name"""
        node = EnvVarReaderNode(0, 0)
        
        # Mock input with empty var name
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("fallback", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value"].value == "fallback"
        assert node.values["found"].value is False


class TestLoadEnvFileNode:
    """Test .env file loader node"""
    
    def test_load_env_file(self):
        """Test loading a .env file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("KEY1=value1\n")
            f.write("KEY2=value2\n")
            f.write("# Comment line\n")
            f.write("KEY3='quoted_value'\n")
            env_file = f.name
        
        try:
            node = LoadEnvFileNode(0, 0)
            node.input_sockets[0]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue(env_file, StringType())}})(),
                'source_socket': {'name': 'value'}
            }
            
            node.compute()
            
            env_dict = node.values["env_dict"].value
            assert env_dict["KEY1"] == "value1"
            assert env_dict["KEY2"] == "value2"
            assert env_dict["KEY3"] == "quoted_value"
            assert "Comment line" not in str(env_dict)
        finally:
            os.unlink(env_file)
    
    def test_load_nonexistent_env_file(self):
        """Test loading non-existent file returns error"""
        node = LoadEnvFileNode(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("/nonexistent/path/.env", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        error = node.values["error"]
        assert error.value_type.__class__.__name__ == "ErrorType"


class TestYamlParserNode:
    """Test YAML parser node"""
    
    @pytest.mark.skipif(
        not __import__('importlib.util').util.find_spec('yaml'),
        reason="PyYAML not installed"
    )
    def test_parse_yaml_file(self):
        """Test parsing a YAML file"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            f.write("database:\n")
            f.write("  host: localhost\n")
            f.write("  port: 5432\n")
            f.write("  name: mydb\n")
            yaml_file = f.name
        
        try:
            node = YamlParserNode(0, 0)
            node.input_sockets[0]['connection'] = {
                'source_node': type('', (), {'values': {"value": TypedValue(yaml_file, StringType())}})(),
                'source_socket': {'name': 'value'}
            }
            
            node.compute()
            
            config = node.values["config"].value
            assert isinstance(config, dict)
            assert config["database"]["host"] == "localhost"
            assert config["database"]["port"] == 5432
        finally:
            os.unlink(yaml_file)


class TestConfigMergeNode:
    """Test configuration merge node"""
    
    def test_shallow_merge(self):
        """Test shallow merge of configurations"""
        node = ConfigMergeNode(0, 0)
        
        base_config = {"key1": "value1", "key2": "value2"}
        override_config = {"key2": "new_value", "key3": "value3"}
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(base_config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(override_config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        result = node.values["merged"].value
        assert result["key1"] == "value1"
        assert result["key2"] == "new_value"
        assert result["key3"] == "value3"
    
    def test_deep_merge(self):
        """Test deep merge of nested configurations"""
        node = ConfigMergeNode(0, 0)
        
        base_config = {"db": {"host": "localhost", "port": 5432}}
        override_config = {"db": {"port": 3306}}
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(base_config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(override_config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        result = node.values["merged"].value
        assert result["db"]["host"] == "localhost"
        assert result["db"]["port"] == 3306


class TestGetConfigValueNode:
    """Test configuration value getter node"""
    
    def test_get_simple_value(self):
        """Test getting a simple config value"""
        node = GetConfigValueNode(0, 0)
        
        config = {"database": "postgres", "timeout": 30}
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("database", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(None, type('', (), {'__class__': type('AnyType', (), {})})())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value"].value == "postgres"
    
    def test_get_nested_value_with_dot_notation(self):
        """Test getting nested config with dot notation"""
        node = GetConfigValueNode(0, 0)
        
        config = {
            "database": {
                "primary": {
                    "host": "localhost",
                    "port": 5432
                }
            }
        }
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("database.primary.host", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(None, type('', (), {'__class__': type('AnyType', (), {})})())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value"].value == "localhost"
    
    def test_get_missing_path_returns_default(self):
        """Test getting missing path returns default value"""
        node = GetConfigValueNode(0, 0)
        
        config = {"key": "value"}
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("missing.path", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("default", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["value"].value == "default"


class TestSetConfigValueNode:
    """Test configuration value setter node"""
    
    def test_set_simple_value(self):
        """Test setting a simple config value"""
        node = SetConfigValueNode(0, 0)
        
        config = {"database": "postgres"}
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("timeout", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(30, type('', (), {'__class__': type('IntType', (), {})})())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        result = node.values["updated_config"].value
        assert result["database"] == "postgres"
        assert result["timeout"] == 30
    
    def test_set_nested_value_with_dot_notation(self):
        """Test setting nested config with dot notation"""
        node = SetConfigValueNode(0, 0)
        
        config = {"database": {}}
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("database.host", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("localhost", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        result = node.values["updated_config"].value
        assert result["database"]["host"] == "localhost"


class TestEnvToDictNode:
    """Test environment variables to dict node"""
    
    def test_env_to_dict_no_filter(self):
        """Test converting all env vars to dict"""
        node = EnvToDictNode(0, 0)
        
        # Set some test env vars
        os.environ["TEST_ENV_1"] = "value1"
        os.environ["TEST_ENV_2"] = "value2"
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        env_dict = node.values["env_dict"].value
        assert isinstance(env_dict, dict)
        assert "TEST_ENV_1" in env_dict
        assert env_dict["TEST_ENV_1"] == "value1"
    
    def test_env_to_dict_with_prefix_filter(self):
        """Test converting env vars with prefix filter"""
        node = EnvToDictNode(0, 0)
        
        os.environ["APP_DEBUG"] = "true"
        os.environ["APP_MODE"] = "production"
        os.environ["OTHER_VAR"] = "value"
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue("APP_", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        env_dict = node.values["env_dict"].value
        assert "APP_DEBUG" in env_dict
        assert "APP_MODE" in env_dict
        assert "OTHER_VAR" not in env_dict


class TestValidateConfigNode:
    """Test configuration validation node"""
    
    def test_valid_config(self):
        """Test validating a config with all required keys"""
        node = ValidateConfigNode(0, 0)
        
        config = {"database": "postgres", "timeout": 30, "retries": 3}
        required_keys = ["database", "timeout"]
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(required_keys, ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is True
        assert len(node.values["errors"].value) == 0
    
    def test_invalid_config_missing_keys(self):
        """Test validating config missing required keys"""
        node = ValidateConfigNode(0, 0)
        
        config = {"database": "postgres"}
        required_keys = ["database", "timeout", "retries"]
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(config, DictType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {"value": TypedValue(required_keys, ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["valid"].value is False
        errors = node.values["errors"].value
        assert len(errors) == 2
        assert any("timeout" in err for err in errors)
        assert any("retries" in err for err in errors)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
