"""
Configuration & Environment Nodes for ViPr

Provides nodes for managing configuration, environment variables, and secrets:
- Environment variable reader (.env file support)
- YAML/TOML configuration parsing
- Secret management and retrieval
- Configuration merging with precedence
"""

import os
import json
from pathlib import Path
from nodes.base import Node
from type_system.value_types import (
    StringType, IntType, FloatType, BoolType, ArrayType, 
    DictType, AnyType, TypedValue, ErrorType, create_error_value
)

# Try importing YAML support
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

# Try importing TOML support
try:
    import tomllib  # Python 3.11+
    TOML_AVAILABLE = True
except ImportError:
    try:
        import tomli as tomllib  # Fallback for older Python
        TOML_AVAILABLE = True
    except ImportError:
        TOML_AVAILABLE = False


class EnvVarReaderNode(Node):
    """Read environment variables or .env file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Env Var Reader")
        self.add_input("var_name", [StringType()])
        self.add_input("default_value", [StringType()])
        self.add_input("env_file", [StringType()])
        self.add_output("value", [StringType()])
        self.add_output("found", [BoolType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, var_name, default_val, env_file = self.get_inputs_safely(
            0, 1, 2, defaults=["", "", ""]
        )
        if error:
            self.values["value"] = error
            self.values["found"] = TypedValue(False, BoolType())
            self.display_value = "Error: Invalid input"
            return
        
        if not var_name:
            self.set_output_safely("value", default_val, StringType())
            self.set_output_safely("found", False, BoolType())
            self.display_value = "Missing variable name"
            return
        
        # Load from .env file if specified
        if env_file:
            try:
                env_dict = self._load_env_file(env_file)
                if var_name in env_dict:
                    self.set_output_safely("value", env_dict[var_name], StringType())
                    self.set_output_safely("found", True, BoolType())
                    self.display_value = var_name
                    return
            except Exception as e:
                self.set_output_safely("value", 
                    create_error_value(f"Failed to load .env file: {str(e)}", self), ErrorType())
                self.set_output_safely("found", False, BoolType())
                self.display_value = "Error: Failed to load .env"
                return
        
        # Fall back to system environment
        if var_name in os.environ:
            self.set_output_safely("value", os.environ[var_name], StringType())
            self.set_output_safely("found", True, BoolType())
            self.display_value = var_name
        else:
            self.set_output_safely("value", default_val, StringType())
            self.set_output_safely("found", False, BoolType())
            self.display_value = f"Using default"
    
    @staticmethod
    def _load_env_file(filepath):
        """Parse .env file into dictionary"""
        env_dict = {}
        if not os.path.exists(filepath):
            return env_dict
        
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' not in line:
                    continue
                key, value = line.split('=', 1)
                # Remove quotes if present
                value = value.strip('\'"')
                env_dict[key.strip()] = value
        return env_dict
    
    def generate_code(self):
        var_name_var = self._get_upstream_var_name(0)
        default_var = self._get_upstream_var_name(1)
        env_file_var = self._get_upstream_var_name(2)
        output_var = self.get_code_variable_name()
        found_var = f"{output_var}_found"
        
        code = f"""
import os
{output_var} = os.environ.get({var_name_var}, {default_var})
{found_var} = {var_name_var} in os.environ
"""
        return code.strip()


class LoadEnvFileNode(Node):
    """Load all environment variables from .env file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Load .env File")
        self.add_input("filepath", [StringType()])
        self.add_output("env_dict", [DictType()])
        self.add_output("error", [ErrorType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("env_dict", {}, DictType())
            self.set_output_safely("error", 
                create_error_value("Invalid filepath", self), ErrorType())
            self.display_value = "Error: Invalid filepath"
            return
        
        try:
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"File not found: {filepath}")
            
            env_dict = {}
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    if '=' not in line:
                        continue
                    key, value = line.split('=', 1)
                    value = value.strip('\'"')
                    env_dict[key.strip()] = value
            
            self.set_output_safely("env_dict", env_dict, DictType())
            self.set_output_safely("error", None, AnyType())
            self.display_value = f"Loaded {len(env_dict)} vars"
        except Exception as e:
            self.set_output_safely("env_dict", {}, DictType())
            self.set_output_safely("error", 
                create_error_value(str(e), self), ErrorType())
            self.display_value = f"Error: {str(e)[:30]}"
    
    def generate_code(self):
        filepath_var = self._get_upstream_var_name(0)
        output_var = self.get_code_variable_name()
        
        code = f"""
import os
{output_var} = {{}}
with open({filepath_var}, 'r') as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' in line:
            key, value = line.split('=', 1)
            {output_var}[key.strip()] = value.strip('\\'\"')
"""
        return code.strip()


class YamlParserNode(Node):
    """Parse YAML configuration file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="YAML Parser")
        self.add_input("filepath", [StringType()])
        self.add_output("config", [AnyType()])
        self.add_output("error", [ErrorType()])
        self.display_value = "Unavailable" if not YAML_AVAILABLE else "Ready"
        self._update_socket_positions()
    
    def compute(self):
        if not YAML_AVAILABLE:
            self.set_output_safely("config", None, AnyType())
            self.set_output_safely("error",
                create_error_value("PyYAML not installed. Install with: pip install pyyaml", self),
                ErrorType())
            self.display_value = "Error: PyYAML missing"
            return
        
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("config", None, AnyType())
            self.set_output_safely("error",
                create_error_value("Invalid filepath", self), ErrorType())
            self.display_value = "Error: Invalid filepath"
            return
        
        try:
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"File not found: {filepath}")
            
            with open(filepath, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            self.set_output_safely("config", config, AnyType())
            self.set_output_safely("error", None, AnyType())
            self.display_value = f"Parsed YAML"
        except Exception as e:
            self.set_output_safely("config", None, AnyType())
            self.set_output_safely("error",
                create_error_value(f"YAML parse error: {str(e)}", self), ErrorType())
            self.display_value = f"Error: {str(e)[:30]}"
    
    def generate_code(self):
        filepath_var = self._get_upstream_var_name(0)
        output_var = self.get_code_variable_name()
        
        code = f"""
import yaml
with open({filepath_var}, 'r') as f:
    {output_var} = yaml.safe_load(f)
"""
        return code.strip()


class TomlParserNode(Node):
    """Parse TOML configuration file"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="TOML Parser")
        self.add_input("filepath", [StringType()])
        self.add_output("config", [AnyType()])
        self.add_output("error", [ErrorType()])
        self.display_value = "Unavailable" if not TOML_AVAILABLE else "Ready"
        self._update_socket_positions()
    
    def compute(self):
        if not TOML_AVAILABLE:
            self.set_output_safely("config", None, AnyType())
            self.set_output_safely("error",
                create_error_value("tomli not installed. Install with: pip install tomli", self),
                ErrorType())
            self.display_value = "Error: tomli missing"
            return
        
        error, filepath = self.get_inputs_safely(0, defaults=[""])
        if error or not filepath:
            self.set_output_safely("config", None, AnyType())
            self.set_output_safely("error",
                create_error_value("Invalid filepath", self), ErrorType())
            self.display_value = "Error: Invalid filepath"
            return
        
        try:
            if not os.path.exists(filepath):
                raise FileNotFoundError(f"File not found: {filepath}")
            
            with open(filepath, 'rb') as f:
                config = tomllib.load(f)
            
            self.set_output_safely("config", config, AnyType())
            self.set_output_safely("error", None, AnyType())
            self.display_value = f"Parsed TOML"
        except Exception as e:
            self.set_output_safely("config", None, AnyType())
            self.set_output_safely("error",
                create_error_value(f"TOML parse error: {str(e)}", self), ErrorType())
            self.display_value = f"Error: {str(e)[:30]}"
    
    def generate_code(self):
        filepath_var = self._get_upstream_var_name(0)
        output_var = self.get_code_variable_name()
        
        code = f"""
import tomllib
with open({filepath_var}, 'rb') as f:
    {output_var} = tomllib.load(f)
"""
        return code.strip()


class ConfigMergeNode(Node):
    """Merge multiple configuration dictionaries with precedence"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Config Merge")
        self.add_input("base_config", [DictType()])
        self.add_input("override_config", [DictType()])
        self.add_input("deep_merge", [BoolType()])
        self.add_output("merged", [DictType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, base, override, deep = self.get_inputs_safely(
            0, 1, 2, defaults=[{}, {}, False]
        )
        if error:
            self.set_output_safely("merged",
                create_error_value("Invalid input", self), ErrorType())
            self.display_value = "Error: Invalid input"
            return
        
        if not isinstance(base, dict):
            base = {}
        if not isinstance(override, dict):
            override = {}
        
        merged = self._merge_dicts(base, override, deep)
        self.set_output_safely("merged", merged, DictType())
        self.display_value = f"Merged {len(merged)} keys"
    
    @staticmethod
    def _merge_dicts(base, override, deep=False):
        """Merge override into base dictionary"""
        result = base.copy()
        for key, value in override.items():
            if deep and key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = ConfigMergeNode._merge_dicts(result[key], value, deep)
            else:
                result[key] = value
        return result
    
    def generate_code(self):
        base_var = self._get_upstream_var_name(0)
        override_var = self._get_upstream_var_name(1)
        deep_var = self._get_upstream_var_name(2)
        output_var = self.get_code_variable_name()
        
        code = f"""
def merge_dicts(base, override, deep=False):
    result = base.copy()
    for key, value in override.items():
        if deep and key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value, deep)
        else:
            result[key] = value
    return result

{output_var} = merge_dicts({base_var}, {override_var}, {deep_var})
"""
        return code.strip()


class GetConfigValueNode(Node):
    """Get value from configuration with dot notation path"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="Get Config Value")
        self.add_input("config", [DictType(), AnyType()])
        self.add_input("path", [StringType()])
        self.add_input("default", [AnyType()])
        self.add_output("value", [AnyType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, config, path, default = self.get_inputs_safely(
            0, 1, 2, defaults=[{}, "", None]
        )
        if error:
            self.set_output_safely("value", default, AnyType())
            self.display_value = "Error: Invalid input"
            return
        
        if not isinstance(config, dict) or not path:
            self.set_output_safely("value", default, AnyType())
            self.display_value = "Invalid config or path"
            return
        
        # Support dot notation: "database.host" -> config['database']['host']
        keys = path.split('.')
        current = config
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                self.set_output_safely("value", default, AnyType())
                self.display_value = f"Path not found"
                return
        
        self.set_output_safely("value", current, AnyType())
        self.display_value = f"Found: {str(current)[:30]}"
    
    def generate_code(self):
        config_var = self._get_upstream_var_name(0)
        path_var = self._get_upstream_var_name(1)
        default_var = self._get_upstream_var_name(2)
        output_var = self.get_code_variable_name()
        
        code = f"""
def get_nested_value(config, path, default=None):
    keys = path.split('.')
    current = config
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    return current

{output_var} = get_nested_value({config_var}, {path_var}, {default_var})
"""
        return code.strip()


class SetConfigValueNode(Node):
    """Set value in configuration with dot notation path"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 120, title="Set Config Value")
        self.add_input("config", [DictType(), AnyType()])
        self.add_input("path", [StringType()])
        self.add_input("value", [AnyType()])
        self.add_output("updated_config", [DictType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, config, path, value = self.get_inputs_safely(
            0, 1, 2, defaults=[{}, "", None]
        )
        if error:
            self.set_output_safely("updated_config",
                create_error_value("Invalid input", self), ErrorType())
            self.display_value = "Error: Invalid input"
            return
        
        if not isinstance(config, dict):
            config = {}
        if not path:
            self.set_output_safely("updated_config", config, DictType())
            self.display_value = "Invalid path"
            return
        
        # Deep copy to avoid mutation
        import copy
        result = copy.deepcopy(config)
        
        # Support dot notation
        keys = path.split('.')
        current = result
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            elif not isinstance(current[key], dict):
                current[key] = {}
            current = current[key]
        
        current[keys[-1]] = value
        
        self.set_output_safely("updated_config", result, DictType())
        self.display_value = f"Set {path}"
    
    def generate_code(self):
        config_var = self._get_upstream_var_name(0)
        path_var = self._get_upstream_var_name(1)
        value_var = self._get_upstream_var_name(2)
        output_var = self.get_code_variable_name()
        
        code = f"""
import copy

def set_nested_value(config, path, value):
    result = copy.deepcopy(config)
    keys = path.split('.')
    current = result
    for key in keys[:-1]:
        if key not in current:
            current[key] = {{}}
        current = current[key]
    current[keys[-1]] = value
    return result

{output_var} = set_nested_value({config_var}, {path_var}, {value_var})
"""
        return code.strip()


class EnvToDictNode(Node):
    """Convert current environment variables to dictionary"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Env to Dict")
        self.add_input("prefix_filter", [StringType()])
        self.add_output("env_dict", [DictType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, prefix = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.set_output_safely("env_dict", {}, DictType())
            self.display_value = "Error"
            return
        
        env_dict = dict(os.environ)
        
        # Filter by prefix if specified
        if prefix:
            env_dict = {k: v for k, v in env_dict.items() if k.startswith(prefix)}
        
        self.set_output_safely("env_dict", env_dict, DictType())
        self.display_value = f"{len(env_dict)} vars"
    
    def generate_code(self):
        prefix_var = self._get_upstream_var_name(0)
        output_var = self.get_code_variable_name()
        
        code = f"""
import os
{output_var} = dict(os.environ)
if {prefix_var}:
    {output_var} = {{k: v for k, v in {output_var}.items() if k.startswith({prefix_var})}}
"""
        return code.strip()


class ValidateConfigNode(Node):
    """Validate configuration against a schema"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 120, title="Validate Config")
        self.add_input("config", [DictType(), AnyType()])
        self.add_input("required_keys", [ArrayType()])
        self.add_output("valid", [BoolType()])
        self.add_output("errors", [ArrayType()])
        self.display_value = "None"
        self._update_socket_positions()
    
    def compute(self):
        error, config, required_keys = self.get_inputs_safely(
            0, 1, defaults=[{}, []]
        )
        if error:
            self.set_output_safely("valid", False, BoolType())
            self.set_output_safely("errors", [str(error)], ArrayType())
            self.display_value = "Error: Invalid input"
            return
        
        if not isinstance(config, dict):
            self.set_output_safely("valid", False, BoolType())
            self.set_output_safely("errors", ["Config must be a dictionary"], ArrayType())
            self.display_value = "Invalid config type"
            return
        
        errors = []
        for key in required_keys:
            if key not in config:
                errors.append(f"Missing required key: {key}")
        
        valid = len(errors) == 0
        self.set_output_safely("valid", valid, BoolType())
        self.set_output_safely("errors", errors, ArrayType())
        self.display_value = f"Valid: {valid}"
    
    def generate_code(self):
        config_var = self._get_upstream_var_name(0)
        keys_var = self._get_upstream_var_name(1)
        output_var = self.get_code_variable_name()
        
        code = f"""
errors = []
for key in {keys_var}:
    if key not in {config_var}:
        errors.append(f"Missing required key: {{key}}")

{output_var} = len(errors) == 0
"""
        return code.strip()
