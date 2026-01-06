"""
Demonstration of Category 8 (Configuration & Environment) Nodes

This example shows how to use the configuration nodes to:
1. Read environment variables
2. Load configuration from .env files
3. Merge configurations
4. Access nested configuration values
5. Validate configurations
"""

import os
import sys
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nodes.config_nodes import (
    EnvVarReaderNode, LoadEnvFileNode, ConfigMergeNode,
    GetConfigValueNode, ValidateConfigNode
)
from type_system import TypedValue, StringType, DictType, BoolType, ArrayType


def demonstrate_env_var_reader():
    """Demonstrate reading environment variables"""
    print("=" * 60)
    print("1. ENVIRONMENT VARIABLE READER")
    print("=" * 60)
    
    # Set a test environment variable
    os.environ["DATABASE_URL"] = "postgresql://localhost:5432/mydb"
    
    node = EnvVarReaderNode(0, 0)
    
    # Simulate input connections
    class MockSource:
        def __init__(self, value):
            self.values = {"value": TypedValue(value, StringType())}
    
    node.input_sockets[0]['connection'] = {
        'source_node': MockSource("DATABASE_URL"),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[1]['connection'] = {
        'source_node': MockSource("sqlite:///default.db"),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[2]['connection'] = {
        'source_node': MockSource(""),
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    
    print(f"Variable: DATABASE_URL")
    print(f"Value: {node.values['value'].value}")
    print(f"Found: {node.values['found'].value}")
    print()


def demonstrate_env_file_loading():
    """Demonstrate loading .env files"""
    print("=" * 60)
    print("2. LOADING .ENV FILES")
    print("=" * 60)
    
    # Create a temporary .env file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
        f.write("DATABASE_HOST=localhost\n")
        f.write("DATABASE_PORT=5432\n")
        f.write("DATABASE_NAME=production_db\n")
        f.write("# Debug mode\n")
        f.write("DEBUG=false\n")
        env_file = f.name
    
    try:
        node = LoadEnvFileNode(0, 0)
        
        class MockSource:
            def __init__(self, value):
                self.values = {"value": TypedValue(value, StringType())}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockSource(env_file),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        env_dict = node.values["env_dict"].value
        print(f"Loaded environment variables from {env_file}:")
        for key, value in env_dict.items():
            print(f"  {key} = {value}")
        print()
    finally:
        os.unlink(env_file)


def demonstrate_config_merge():
    """Demonstrate merging configurations"""
    print("=" * 60)
    print("3. CONFIGURATION MERGING")
    print("=" * 60)
    
    base_config = {
        "database": {
            "host": "localhost",
            "port": 5432,
            "name": "mydb"
        },
        "cache": {
            "enabled": True,
            "ttl": 3600
        }
    }
    
    override_config = {
        "database": {
            "host": "production.example.com",
            "port": 3306
        },
        "cache": {
            "ttl": 7200
        }
    }
    
    node = ConfigMergeNode(0, 0)
    
    class MockSource:
        def __init__(self, value, type_):
            self.values = {"value": TypedValue(value, type_)}
    
    node.input_sockets[0]['connection'] = {
        'source_node': MockSource(base_config, DictType()),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[1]['connection'] = {
        'source_node': MockSource(override_config, DictType()),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[2]['connection'] = {
        'source_node': MockSource(True, BoolType()),  # Deep merge
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    
    merged = node.values["merged"].value
    print("Base config:")
    print(f"  {base_config}")
    print("\nOverride config:")
    print(f"  {override_config}")
    print("\nMerged config (deep merge):")
    print(f"  {merged}")
    print()


def demonstrate_nested_access():
    """Demonstrate accessing nested configuration values"""
    print("=" * 60)
    print("4. ACCESSING NESTED CONFIGURATION VALUES")
    print("=" * 60)
    
    config = {
        "app": {
            "name": "MyApp",
            "version": "1.0.0",
            "database": {
                "primary": {
                    "host": "db.example.com",
                    "port": 5432,
                    "name": "primary_db"
                },
                "replica": {
                    "host": "replica.example.com",
                    "port": 5432
                }
            }
        }
    }
    
    node = GetConfigValueNode(0, 0)
    
    class MockSource:
        def __init__(self, value, type_):
            self.values = {"value": TypedValue(value, type_)}
    
    # Access nested value with dot notation
    node.input_sockets[0]['connection'] = {
        'source_node': MockSource(config, DictType()),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[1]['connection'] = {
        'source_node': MockSource("app.database.primary.host", StringType()),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[2]['connection'] = {
        'source_node': MockSource("unknown.host", StringType()),
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    
    print(f"Configuration path: app.database.primary.host")
    print(f"Value: {node.values['value'].value}")
    print()


def demonstrate_validation():
    """Demonstrate configuration validation"""
    print("=" * 60)
    print("5. CONFIGURATION VALIDATION")
    print("=" * 60)
    
    config = {
        "database_url": "postgresql://localhost/mydb",
        "api_key": "secret_key_123",
        "debug": False
    }
    
    required_keys = ["database_url", "api_key", "timeout"]  # 'timeout' is missing
    
    node = ValidateConfigNode(0, 0)
    
    class MockSource:
        def __init__(self, value, type_):
            self.values = {"value": TypedValue(value, type_)}
    
    node.input_sockets[0]['connection'] = {
        'source_node': MockSource(config, DictType()),
        'source_socket': {'name': 'value'}
    }
    node.input_sockets[1]['connection'] = {
        'source_node': MockSource(required_keys, ArrayType()),
        'source_socket': {'name': 'value'}
    }
    
    node.compute()
    
    print(f"Configuration: {config}")
    print(f"Required keys: {required_keys}")
    print(f"Valid: {node.values['valid'].value}")
    if not node.values['valid'].value:
        print("Validation errors:")
        for error in node.values['errors'].value:
            print(f"  - {error}")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("CATEGORY 8: CONFIGURATION & ENVIRONMENT NODES DEMO")
    print("=" * 60 + "\n")
    
    demonstrate_env_var_reader()
    demonstrate_env_file_loading()
    demonstrate_config_merge()
    demonstrate_nested_access()
    demonstrate_validation()
    
    print("=" * 60)
    print("DEMONSTRATION COMPLETE")
    print("=" * 60)
