"""
Random and Probability Nodes (Category 10)
"""

import random
from nodes.base import Node
from type_system import IntType, FloatType, ArrayType, TypedValue, create_error_value


class RandomNormalNode(Node):
    """Generate random number from normal/Gaussian distribution"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Random Normal")
        self.add_input("mean", [IntType(), FloatType()])
        self.add_input("std_dev", [IntType(), FloatType()])
        self.add_output("value", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, mean, std_dev = self.get_inputs_safely(0, 1, defaults=[0, 1])
        if error:
            self.values["value"] = error
            return
        
        result = random.gauss(mean, std_dev)
        self.set_output_safely("value", result, FloatType())
    
    def get_code_variable_name(self):
        return f"random_normal_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        mean_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        std_dev_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = random.gauss({mean_var}, {std_dev_var})"


class RandomUniformRangeNode(Node):
    """Generate random number from uniform distribution in range"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Random Uniform")
        self.add_input("min", [IntType(), FloatType()])
        self.add_input("max", [IntType(), FloatType()])
        self.add_output("value", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, min_val, max_val = self.get_inputs_safely(0, 1, defaults=[0, 1])
        if error:
            self.values["value"] = error
            return
        
        result = random.uniform(min_val, max_val)
        self.set_output_safely("value", result, FloatType())
    
    def get_code_variable_name(self):
        return f"random_uniform_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        min_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        max_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = random.uniform({min_var}, {max_var})"


class RandomWeightedChoiceNode(Node):
    """Pick random element from array with specified probabilities"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Weighted Choice")
        self.add_input("choices", [ArrayType()])
        self.add_input("weights", [ArrayType()])
        self.add_output("choice", [IntType(), FloatType(), ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, choices, weights = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["choice"] = error
            return
        
        if not isinstance(choices, list) or not isinstance(weights, list):
            self.values["choice"] = create_error_value("Inputs must be arrays")
            return
        if len(choices) != len(weights):
            self.values["choice"] = create_error_value("Arrays must have same length")
            return
        try:
            result = random.choices(choices, weights=weights, k=1)[0]
            from type_system import infer_type
            result_type = infer_type(result)
            self.set_output_safely("choice", result, result_type)
        except (ValueError, TypeError) as e:
            self.values["choice"] = create_error_value(f"Error: {str(e)}")
    
    def get_code_variable_name(self):
        return f"weighted_choice_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        choices_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        weights_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = random.choices({choices_var}, weights={weights_var}, k=1)[0]"


class RandomSeedNode(Node):
    """Set random seed for reproducibility"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Random Seed")
        self.add_input("seed", [IntType()])
        self.add_output("out", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, seed = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["out"] = error
            return
        
        random.seed(seed)
        self.set_output_safely("out", seed, IntType())
    
    def get_code_variable_name(self):
        return f"random_seed_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        seed_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}random.seed({seed_var})\n{indent}{output_var} = {seed_var}"


class PoissonNode(Node):
    """Generate random number from Poisson distribution"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Poisson")
        self.add_input("lambda", [IntType(), FloatType()])
        self.add_output("value", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lambda_val = self.get_inputs_safely(0, defaults=[1])
        if error:
            self.values["value"] = error
            return
        
        if lambda_val < 0:
            self.values["value"] = create_error_value("Lambda must be non-negative")
            return
        # Use numpy-free approximation for Poisson distribution
        # For small lambda, use Knuth's algorithm
        import math
        L = math.exp(-lambda_val)
        k = 0
        p = 1.0
        while p > L:
            k += 1
            p *= random.random()
        result = k - 1
        self.set_output_safely("value", result, IntType())
    
    def get_code_variable_name(self):
        return f"poisson_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        lambda_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        code = f"{indent}import math\n"
        code += f"{indent}L = math.exp(-{lambda_var})\n"
        code += f"{indent}k = 0\n"
        code += f"{indent}p = 1.0\n"
        code += f"{indent}while p > L:\n"
        code += f"{indent}    k += 1\n"
        code += f"{indent}    p *= random.random()\n"
        code += f"{indent}{output_var} = k - 1"
        return code


class ExponentialNode(Node):
    """Generate random number from exponential distribution"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Exponential")
        self.add_input("lambda", [IntType(), FloatType()])
        self.add_output("value", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, lambda_val = self.get_inputs_safely(0, defaults=[1])
        if error:
            self.values["value"] = error
            return
        
        if lambda_val <= 0:
            self.values["value"] = create_error_value("Lambda must be positive")
            return
        result = random.expovariate(lambda_val)
        self.set_output_safely("value", result, FloatType())
    
    def get_code_variable_name(self):
        return f"exponential_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        lambda_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = random.expovariate({lambda_var})"


class BetaDistributionNode(Node):
    """Generate random number from Beta distribution"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Beta Distribution")
        self.add_input("alpha", [IntType(), FloatType()])
        self.add_input("beta", [IntType(), FloatType()])
        self.add_output("value", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, alpha, beta = self.get_inputs_safely(0, 1, defaults=[1, 1])
        if error:
            self.values["value"] = error
            return
        
        if alpha <= 0 or beta <= 0:
            self.values["value"] = create_error_value("Alpha and beta must be positive")
            return
        result = random.betavariate(alpha, beta)
        self.set_output_safely("value", result, FloatType())
    
    def get_code_variable_name(self):
        return f"beta_dist_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        alpha_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1")
        beta_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = random.betavariate({alpha_var}, {beta_var})"


class ShuffleArrayNode(Node):
    """Randomize array order (shuffle in-place copy)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Shuffle Array")
        self.add_input("array", [ArrayType()])
        self.add_output("shuffled", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, array = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["shuffled"] = error
            return
        
        if not isinstance(array, list):
            self.values["shuffled"] = create_error_value("Input must be array")
            return
        # Create copy and shuffle
        result = array.copy()
        random.shuffle(result)
        self.set_output_safely("shuffled", result, ArrayType())
    
    def get_code_variable_name(self):
        return f"shuffled_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = {array_var}.copy()\n{indent}random.shuffle({output_var})"


class SampleArrayNode(Node):
    """Random sample from array without replacement"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Sample Array")
        self.add_input("array", [ArrayType()])
        self.add_input("k", [IntType()])
        self.add_output("sample", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, array, k = self.get_inputs_safely(0, 1, defaults=[[], 0])
        if error:
            self.values["sample"] = error
            return
        
        if not isinstance(array, list):
            self.values["sample"] = create_error_value("Input must be array")
            return
        if k < 0:
            self.values["sample"] = create_error_value("k must be non-negative")
            return
        if k > len(array):
            self.values["sample"] = create_error_value("k larger than array size")
            return
        result = random.sample(array, k)
        self.set_output_safely("sample", result, ArrayType())
    
    def get_code_variable_name(self):
        return f"sample_{id(self)}"
    
    def generate_code(self, indent_level, variable_map):
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        k_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        return f"{indent}{output_var} = random.sample({array_var}, {k_var})"
