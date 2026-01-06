"""
Neural Network nodes for ViPr - Perceptron and Multi-Layer Perceptron.
Provides nodes for building and training simple neural networks.

Educational focus: Understand how neural networks work through visual node composition.
Not optimized for large-scale machine learning (use TensorFlow/PyTorch for production).
"""

import math
from nodes.base import Node
from type_system import (
    IntType, FloatType, StringType, BoolType, ArrayType, MatrixType,
    TypedValue, create_error_value
)


def sigmoid(x):
    """Sigmoid activation function"""
    if x < -500:
        return 0
    if x > 500:
        return 1
    try:
        return 1.0 / (1.0 + math.exp(-x))
    except:
        return 0.5


def sigmoid_derivative(x):
    """Derivative of sigmoid: s(1-s)"""
    s = sigmoid(x)
    return s * (1 - s)


def relu(x):
    """ReLU activation function"""
    return max(0, x)


def relu_derivative(x):
    """Derivative of ReLU"""
    return 1 if x > 0 else 0


def tanh_fn(x):
    """Tanh activation function"""
    try:
        return math.tanh(x)
    except:
        return 0


def tanh_derivative(x):
    """Derivative of tanh: 1 - tanh^2(x)"""
    t = tanh_fn(x)
    return 1 - t * t


class PerceptronNode(Node):
    """Perceptron: Single-layer binary classifier
    
    Implements y = activation(w·x + b) where:
    - x is input vector
    - w is weight vector
    - b is bias
    - activation is sigmoid by default
    
    Inputs:
    - inputs: Array of input values
    - weights: Array of weights (same length as inputs)
    - bias: Single bias value
    - activation: Activation function ("sigmoid", "relu", "tanh", "linear")
    
    Outputs:
    - output: Scalar prediction (0-1 for sigmoid, unbounded for others)
    - weighted_sum: z = w·x + b (before activation)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Perceptron")
        self.add_input("inputs", [ArrayType(FloatType())])
        self.add_input("weights", [ArrayType(FloatType())])
        self.add_input("bias", [FloatType(), IntType()])
        self.add_input("activation", [StringType()])
        
        self.add_output("output", [FloatType()])
        self.add_output("weighted_sum", [FloatType()])
        self._update_socket_positions()
        
        # Store last activation function used for visualization
        self.last_activation = "sigmoid"
    
    def compute(self):
        # Get inputs with defaults
        error, inputs, weights, bias_val, activation = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[[], [], 0.0, "sigmoid"]
        )
        
        if error:
            self.values["output"] = error
            self.values["weighted_sum"] = error
            return
        
        try:
            # Validate inputs
            if not isinstance(inputs, list):
                inputs = [inputs]
            if not isinstance(weights, list):
                weights = [weights]
            
            if len(inputs) == 0 or len(weights) == 0:
                raise ValueError("inputs and weights cannot be empty")
            
            if len(inputs) != len(weights):
                raise ValueError(f"inputs length ({len(inputs)}) != weights length ({len(weights)})")
            
            # Compute weighted sum: w·x
            weighted_sum = sum(w * inp for w, inp in zip(weights, inputs)) + float(bias_val)
            
            # Apply activation function
            activation_fn = str(activation).lower().strip()
            self.last_activation = activation_fn
            
            if activation_fn == "sigmoid":
                output = sigmoid(weighted_sum)
            elif activation_fn == "relu":
                output = relu(weighted_sum)
            elif activation_fn == "tanh":
                output = tanh_fn(weighted_sum)
            elif activation_fn == "linear":
                output = weighted_sum
            else:
                # Default to sigmoid
                output = sigmoid(weighted_sum)
            
            self.set_output_safely("output", output, FloatType())
            self.set_output_safely("weighted_sum", weighted_sum, FloatType())
            
        except Exception as e:
            self.values["output"] = create_error_value(f"Perceptron error: {str(e)}")
            self.values["weighted_sum"] = create_error_value(f"Perceptron error: {str(e)}")
    
    def get_code_variable_name(self):
        return "perceptron_output"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for perceptron forward pass"""
        # Get upstream node IDs
        id_inputs = self.input_sockets[0].get('connected_to')
        id_weights = self.input_sockets[1].get('connected_to')
        id_bias = self.input_sockets[2].get('connected_to')
        id_activation = self.input_sockets[3].get('connected_to')
        
        inputs_var = variable_map.get(id_inputs, "[]")
        weights_var = variable_map.get(id_weights, "[]")
        bias_var = variable_map.get(id_bias, "0.0")
        activation_var = variable_map.get(id_activation, "'sigmoid'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"""{indent}# Perceptron: y = activation(w·x + b)
{indent}def sigmoid(x):
{indent}    return 1.0 / (1.0 + __import__('math').exp(-max(-500, min(500, x))))
{indent}def relu(x):
{indent}    return max(0, x)
{indent}_z = sum(w * x for w, x in zip({weights_var}, {inputs_var})) + {bias_var}
{indent}_activation = {activation_var}.lower()
{indent}if _activation == 'sigmoid':
{indent}    {output_var} = sigmoid(_z)
{indent}elif _activation == 'relu':
{indent}    {output_var} = relu(_z)
{indent}elif _activation == 'tanh':
{indent}    {output_var} = __import__('math').tanh(_z)
{indent}else:
{indent}    {output_var} = _z"""
        
        return code


class MLPLayerNode(Node):
    """Single hidden/output layer of a Multi-Layer Perceptron
    
    Computes: outputs = activation(weights @ inputs + biases)
    
    Inputs:
    - inputs: Array of input values [batch_size or single value]
    - weights: Matrix of shape [num_neurons, num_inputs]
    - biases: Array of length num_neurons
    - activation: Activation function name ("sigmoid", "relu", "tanh", "linear")
    
    Outputs:
    - outputs: Array of neuron activations
    - z_values: Array of z = w·x + b before activation (pre-activations)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 140, title="MLP Layer")
        self.add_input("inputs", [ArrayType(FloatType())])
        self.add_input("weights", [MatrixType(FloatType())])  # [num_neurons, num_inputs]
        self.add_input("biases", [ArrayType(FloatType())])
        self.add_input("activation", [StringType()])
        
        self.add_output("outputs", [ArrayType(FloatType())])
        self.add_output("z_values", [ArrayType(FloatType())])
        self._update_socket_positions()
    
    def compute(self):
        error, inputs, weights, biases, activation = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[[], [], [], "sigmoid"]
        )
        
        if error:
            self.values["outputs"] = error
            self.values["z_values"] = error
            return
        
        try:
            # Normalize inputs to list
            if not isinstance(inputs, list):
                inputs = [inputs]
            if not isinstance(weights, list):
                raise ValueError("weights must be a matrix (list of lists)")
            if not isinstance(biases, list):
                biases = [biases]
            
            # Validate dimensions
            if len(weights) == 0:
                raise ValueError("weights matrix cannot be empty")
            
            num_neurons = len(weights)
            num_inputs = len(weights[0]) if isinstance(weights[0], list) else 1
            
            if len(inputs) != num_inputs:
                raise ValueError(f"inputs size ({len(inputs)}) != weights width ({num_inputs})")
            
            if len(biases) != num_neurons:
                raise ValueError(f"biases size ({len(biases)}) != num neurons ({num_neurons})")
            
            # Forward pass
            z_values = []
            outputs = []
            activation_fn = str(activation).lower().strip()
            
            for neuron_idx in range(num_neurons):
                # Get this neuron's weights
                w = weights[neuron_idx]
                if not isinstance(w, list):
                    w = [w]
                
                # Compute z = w·x + b
                z = sum(wi * xi for wi, xi in zip(w, inputs)) + float(biases[neuron_idx])
                z_values.append(z)
                
                # Apply activation
                if activation_fn == "sigmoid":
                    a = sigmoid(z)
                elif activation_fn == "relu":
                    a = relu(z)
                elif activation_fn == "tanh":
                    a = tanh_fn(z)
                elif activation_fn == "linear":
                    a = z
                else:
                    a = sigmoid(z)
                
                outputs.append(a)
            
            self.set_output_safely("outputs", outputs, ArrayType(FloatType()))
            self.set_output_safely("z_values", z_values, ArrayType(FloatType()))
            
        except Exception as e:
            self.values["outputs"] = create_error_value(f"MLP Layer error: {str(e)}")
            self.values["z_values"] = create_error_value(f"MLP Layer error: {str(e)}")
    
    def get_code_variable_name(self):
        return "mlp_layer_output"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for MLP layer forward pass"""
        id_inputs = self.input_sockets[0].get('connected_to')
        id_weights = self.input_sockets[1].get('connected_to')
        id_biases = self.input_sockets[2].get('connected_to')
        id_activation = self.input_sockets[3].get('connected_to')
        
        inputs_var = variable_map.get(id_inputs, "[]")
        weights_var = variable_map.get(id_weights, "[]")
        biases_var = variable_map.get(id_biases, "[]")
        activation_var = variable_map.get(id_activation, "'sigmoid'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        next_indent = "    " * (indent_level + 1)
        
        code = f"""{indent}# MLP Layer: outputs = activation(weights @ inputs + biases)
{indent}def sigmoid(x):
{indent}    return 1.0 / (1.0 + __import__('math').exp(-max(-500, min(500, x))))
{indent}def relu(x):
{indent}    return max(0, x)
{indent}_z_values = []
{indent}_outputs = []
{indent}_activation = {activation_var}.lower()
{indent}for _neuron_weights, _bias in zip({weights_var}, {biases_var}):
{next_indent}_z = sum(_w * _x for _w, _x in zip(_neuron_weights, {inputs_var})) + _bias
{next_indent}_z_values.append(_z)
{next_indent}if _activation == 'sigmoid':
{next_indent}    _outputs.append(sigmoid(_z))
{next_indent}elif _activation == 'relu':
{next_indent}    _outputs.append(relu(_z))
{next_indent}elif _activation == 'tanh':
{next_indent}    _outputs.append(__import__('math').tanh(_z))
{next_indent}else:
{next_indent}    _outputs.append(_z)
{indent}{output_var} = _outputs"""
        
        return code


class MLPForwardPassNode(Node):
    """Complete MLP forward pass through multiple layers
    
    Takes input and applies a sequence of layers to produce final output.
    
    Inputs:
    - inputs: Array of input features
    - layer_weights: Array of weight matrices for each layer
    - layer_biases: Array of bias arrays for each layer
    - activations: Array of activation function names (one per layer)
    
    Outputs:
    - output: Final output array
    - layer_outputs: Array of outputs from each layer (for visualization)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 140, title="MLP Forward")
        self.add_input("inputs", [ArrayType(FloatType())])
        self.add_input("layer_weights", [ArrayType(MatrixType(FloatType()))])
        self.add_input("layer_biases", [ArrayType(ArrayType(FloatType()))])
        self.add_input("activations", [ArrayType(StringType())])
        
        self.add_output("output", [ArrayType(FloatType())])
        self.add_output("layer_outputs", [ArrayType(ArrayType(FloatType()))])
        self._update_socket_positions()
    
    def compute(self):
        error, inputs, layer_weights, layer_biases, activations = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[[], [], [], []]
        )
        
        if error:
            self.values["output"] = error
            self.values["layer_outputs"] = error
            return
        
        try:
            # Normalize inputs
            if not isinstance(inputs, list):
                inputs = [inputs]
            if not isinstance(layer_weights, list):
                layer_weights = [layer_weights]
            if not isinstance(layer_biases, list):
                layer_biases = [layer_biases]
            if not isinstance(activations, list):
                activations = [activations]
            
            if len(layer_weights) == 0:
                raise ValueError("Must have at least one layer")
            
            if len(layer_weights) != len(layer_biases):
                raise ValueError("Number of weight matrices != number of bias arrays")
            
            if len(activations) < len(layer_weights):
                # Pad activations with sigmoid
                activations = activations + ["sigmoid"] * (len(layer_weights) - len(activations))
            
            # Forward pass through all layers
            current_input = inputs
            layer_outputs = []
            
            for layer_idx, (weights, biases, activation) in enumerate(
                zip(layer_weights, layer_biases, activations)
            ):
                if not isinstance(weights, list) or len(weights) == 0:
                    raise ValueError(f"Layer {layer_idx}: weights must be non-empty matrix")
                
                num_neurons = len(weights)
                
                if not isinstance(biases, list):
                    biases = [biases]
                
                if len(biases) != num_neurons:
                    raise ValueError(f"Layer {layer_idx}: biases size != num neurons")
                
                # Forward pass for this layer
                layer_out = []
                activation_fn = str(activation).lower().strip()
                
                for w, b in zip(weights, biases):
                    if not isinstance(w, list):
                        w = [w]
                    
                    z = sum(wi * xi for wi, xi in zip(w, current_input)) + float(b)
                    
                    if activation_fn == "sigmoid":
                        a = sigmoid(z)
                    elif activation_fn == "relu":
                        a = relu(z)
                    elif activation_fn == "tanh":
                        a = tanh_fn(z)
                    elif activation_fn == "linear":
                        a = z
                    else:
                        a = sigmoid(z)
                    
                    layer_out.append(a)
                
                current_input = layer_out
                layer_outputs.append(layer_out)
            
            self.set_output_safely("output", current_input, ArrayType(FloatType()))
            self.set_output_safely("layer_outputs", layer_outputs, ArrayType(ArrayType(FloatType())))
            
        except Exception as e:
            self.values["output"] = create_error_value(f"MLP Forward error: {str(e)}")
            self.values["layer_outputs"] = create_error_value(f"MLP Forward error: {str(e)}")
    
    def get_code_variable_name(self):
        return "mlp_output"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for complete MLP forward pass"""
        id_inputs = self.input_sockets[0].get('connected_to')
        id_weights = self.input_sockets[1].get('connected_to')
        id_biases = self.input_sockets[2].get('connected_to')
        id_activations = self.input_sockets[3].get('connected_to')
        
        inputs_var = variable_map.get(id_inputs, "[]")
        weights_var = variable_map.get(id_weights, "[]")
        biases_var = variable_map.get(id_biases, "[]")
        activations_var = variable_map.get(id_activations, "[]")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        next_indent = "    " * (indent_level + 1)
        next_next_indent = "    " * (indent_level + 2)
        
        code = f"""{indent}# MLP Forward Pass
{indent}def sigmoid(x):
{indent}    return 1.0 / (1.0 + __import__('math').exp(-max(-500, min(500, x))))
{indent}def relu(x):
{indent}    return max(0, x)
{indent}_current_input = {inputs_var}
{indent}for _weights, _biases, _activation in zip({weights_var}, {biases_var}, {activations_var}):
{next_indent}_layer_out = []
{next_indent}_activation = _activation.lower()
{next_indent}for _w, _b in zip(_weights, _biases):
{next_next_indent}_z = sum(_wi * _xi for _wi, _xi in zip(_w, _current_input)) + _b
{next_next_indent}if _activation == 'sigmoid':
{next_next_indent}    _layer_out.append(sigmoid(_z))
{next_next_indent}elif _activation == 'relu':
{next_next_indent}    _layer_out.append(relu(_z))
{next_next_indent}elif _activation == 'tanh':
{next_next_indent}    _layer_out.append(__import__('math').tanh(_z))
{next_next_indent}else:
{next_next_indent}    _layer_out.append(_z)
{next_indent}_current_input = _layer_out
{indent}{output_var} = _current_input"""
        
        return code


class WeightInitializerNode(Node):
    """Initialize random weights for neural network layers
    
    Creates weight matrices with He, Xavier, or random initialization.
    
    Inputs:
    - num_neurons: Number of output neurons
    - num_inputs: Number of input features
    - initialization: Initialization type ("random", "xavier", "he")
    - seed: Random seed for reproducibility (optional)
    
    Outputs:
    - weights: Matrix of shape [num_neurons, num_inputs]
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Weight Init")
        self.add_input("num_neurons", [IntType()])
        self.add_input("num_inputs", [IntType()])
        self.add_input("initialization", [StringType()])
        self.add_input("seed", [IntType()])
        
        self.add_output("weights", [MatrixType(FloatType())])
        self._update_socket_positions()
    
    def compute(self):
        error, num_neurons, num_inputs, init_type, seed_val = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[1, 1, "random", None]
        )
        
        if error:
            self.values["weights"] = error
            return
        
        try:
            import random
            
            num_neurons = int(num_neurons)
            num_inputs = int(num_inputs)
            init_type = str(init_type).lower().strip()
            
            if num_neurons <= 0 or num_inputs <= 0:
                raise ValueError("num_neurons and num_inputs must be positive")
            
            # Set seed if provided
            if seed_val is not None:
                random.seed(int(seed_val))
            
            # Initialize weights
            weights = []
            
            if init_type == "xavier":
                # Xavier: uniform in [-sqrt(6/(fan_in + fan_out)), sqrt(6/(fan_in + fan_out))]
                limit = math.sqrt(6.0 / (num_inputs + num_neurons))
                for _ in range(num_neurons):
                    row = [random.uniform(-limit, limit) for _ in range(num_inputs)]
                    weights.append(row)
            
            elif init_type == "he":
                # He: normal with std = sqrt(2/fan_in)
                std = math.sqrt(2.0 / num_inputs)
                for _ in range(num_neurons):
                    row = [random.gauss(0, std) for _ in range(num_inputs)]
                    weights.append(row)
            
            else:  # "random" or default
                # Random uniform in [-0.5, 0.5]
                for _ in range(num_neurons):
                    row = [random.uniform(-0.5, 0.5) for _ in range(num_inputs)]
                    weights.append(row)
            
            self.set_output_safely("weights", weights, MatrixType(FloatType()))
            
        except Exception as e:
            self.values["weights"] = create_error_value(f"Weight init error: {str(e)}")
    
    def get_code_variable_name(self):
        return "weights"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for weight initialization"""
        id_neurons = self.input_sockets[0].get('connected_to')
        id_inputs = self.input_sockets[1].get('connected_to')
        id_init = self.input_sockets[2].get('connected_to')
        id_seed = self.input_sockets[3].get('connected_to')
        
        neurons_var = variable_map.get(id_neurons, "1")
        inputs_var = variable_map.get(id_inputs, "1")
        init_var = variable_map.get(id_init, "'random'")
        seed_var = variable_map.get(id_seed, "None")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        next_indent = "    " * (indent_level + 1)
        next_next_indent = "    " * (indent_level + 2)
        
        code = f"""{indent}import random
{indent}import math
{indent}if {seed_var} is not None:
{next_indent}random.seed({seed_var})
{indent}_init_type = {init_var}.lower()
{indent}{output_var} = []
{indent}if _init_type == 'xavier':
{next_indent}_limit = math.sqrt(6.0 / ({inputs_var} + {neurons_var}))
{next_indent}for _ in range({neurons_var}):
{next_next_indent}{output_var}.append([random.uniform(-_limit, _limit) for _ in range({inputs_var})])
{indent}elif _init_type == 'he':
{next_indent}_std = math.sqrt(2.0 / {inputs_var})
{next_indent}for _ in range({neurons_var}):
{next_next_indent}{output_var}.append([random.gauss(0, _std) for _ in range({inputs_var})])
{indent}else:
{next_indent}for _ in range({neurons_var}):
{next_next_indent}{output_var}.append([random.uniform(-0.5, 0.5) for _ in range({inputs_var})])"""
        
        return code


class BiasInitializerNode(Node):
    """Initialize bias vectors for neural network layers
    
    Creates bias arrays with specified size and initialization value.
    
    Inputs:
    - size: Number of neurons (length of bias vector)
    - init_value: Initial bias value (typically 0.0 or 0.01)
    
    Outputs:
    - biases: Array of biases
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Bias Init")
        self.add_input("size", [IntType()])
        self.add_input("init_value", [FloatType(), IntType()])
        
        self.add_output("biases", [ArrayType(FloatType())])
        self._update_socket_positions()
    
    def compute(self):
        error, size, init_value = self.get_inputs_safely(
            0, 1,
            defaults=[1, 0.0]
        )
        
        if error:
            self.values["biases"] = error
            return
        
        try:
            size = int(size)
            init_value = float(init_value)
            
            if size <= 0:
                raise ValueError("size must be positive")
            
            biases = [init_value] * size
            self.set_output_safely("biases", biases, ArrayType(FloatType()))
            
        except Exception as e:
            self.values["biases"] = create_error_value(f"Bias init error: {str(e)}")
    
    def get_code_variable_name(self):
        return "biases"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for bias initialization"""
        id_size = self.input_sockets[0].get('connected_to')
        id_value = self.input_sockets[1].get('connected_to')
        
        size_var = variable_map.get(id_size, "1")
        value_var = variable_map.get(id_value, "0.0")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}{output_var} = [{value_var}] * {size_var}"
        
        return code


class ActivationFunctionNode(Node):
    """Apply activation function to array of values
    
    Useful for applying activations to layers or outputs separately.
    
    Inputs:
    - inputs: Array of input values
    - activation: Activation function name ("sigmoid", "relu", "tanh", "linear")
    
    Outputs:
    - outputs: Array of activated values
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Activation")
        self.add_input("inputs", [ArrayType(FloatType())])
        self.add_input("activation", [StringType()])
        
        self.add_output("outputs", [ArrayType(FloatType())])
        self._update_socket_positions()
    
    def compute(self):
        error, inputs, activation = self.get_inputs_safely(
            0, 1,
            defaults=[[], "sigmoid"]
        )
        
        if error:
            self.values["outputs"] = error
            return
        
        try:
            if not isinstance(inputs, list):
                inputs = [inputs]
            
            activation_fn = str(activation).lower().strip()
            outputs = []
            
            for val in inputs:
                val = float(val)
                
                if activation_fn == "sigmoid":
                    out = sigmoid(val)
                elif activation_fn == "relu":
                    out = relu(val)
                elif activation_fn == "tanh":
                    out = tanh_fn(val)
                elif activation_fn == "linear":
                    out = val
                else:
                    out = sigmoid(val)
                
                outputs.append(out)
            
            self.set_output_safely("outputs", outputs, ArrayType(FloatType()))
            
        except Exception as e:
            self.values["outputs"] = create_error_value(f"Activation error: {str(e)}")
    
    def get_code_variable_name(self):
        return "activated_values"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for activation function"""
        id_inputs = self.input_sockets[0].get('connected_to')
        id_activation = self.input_sockets[1].get('connected_to')
        
        inputs_var = variable_map.get(id_inputs, "[]")
        activation_var = variable_map.get(id_activation, "'sigmoid'")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        next_indent = "    " * (indent_level + 1)
        
        code = f"""{indent}import math
{indent}def sigmoid(x):
{indent}    return 1.0 / (1.0 + math.exp(-max(-500, min(500, x))))
{indent}def relu(x):
{indent}    return max(0, x)
{indent}_activation = {activation_var}.lower()
{indent}{output_var} = []
{indent}for _val in {inputs_var}:
{next_indent}if _activation == 'sigmoid':
{next_indent}    {output_var}.append(sigmoid(_val))
{next_indent}elif _activation == 'relu':
{next_indent}    {output_var}.append(relu(_val))
{next_indent}elif _activation == 'tanh':
{next_indent}    {output_var}.append(math.tanh(_val))
{next_indent}else:
{next_indent}    {output_var}.append(_val)"""
        
        return code
