"""
Comprehensive test suite for neural network nodes.
Tests perceptron and MLP functionality, weight/bias initialization, and code generation.
"""

import pytest
import math
from nodes.neural_network_nodes import (
    PerceptronNode, MLPLayerNode, MLPForwardPassNode,
    WeightInitializerNode, BiasInitializerNode, ActivationFunctionNode,
    sigmoid, sigmoid_derivative, relu, relu_derivative, tanh_fn, tanh_derivative
)
from type_system import IntType, FloatType, StringType, ArrayType, MatrixType


def unwrap_typed_value(val):
    """Helper to unwrap TypedValue if needed"""
    if hasattr(val, 'value'):
        return val.value
    return val


class TestActivationFunctions:
    """Test activation functions"""
    
    def test_sigmoid(self):
        """Test sigmoid function"""
        assert sigmoid(0) == pytest.approx(0.5)
        assert sigmoid(10) == pytest.approx(1.0, abs=1e-4)
        assert sigmoid(-10) == pytest.approx(0.0, abs=1e-4)
        assert sigmoid(2) == pytest.approx(0.8808, rel=1e-3)
    
    def test_sigmoid_derivative(self):
        """Test sigmoid derivative"""
        assert sigmoid_derivative(0) == pytest.approx(0.25)  # 0.5 * (1 - 0.5)
        assert sigmoid_derivative(10) < 0.001
        assert sigmoid_derivative(-10) < 0.001
    
    def test_relu(self):
        """Test ReLU function"""
        assert relu(5) == 5
        assert relu(-5) == 0
        assert relu(0) == 0
    
    def test_relu_derivative(self):
        """Test ReLU derivative"""
        assert relu_derivative(5) == 1
        assert relu_derivative(-5) == 0
        assert relu_derivative(0) == 0
    
    def test_tanh(self):
        """Test tanh function"""
        assert tanh_fn(0) == pytest.approx(0)
        assert tanh_fn(1) == pytest.approx(math.tanh(1))
        assert tanh_fn(-1) == pytest.approx(-math.tanh(1))
    
    def test_tanh_derivative(self):
        """Test tanh derivative"""
        x = 1.0
        tanh_x = tanh_fn(x)
        expected = 1 - tanh_x ** 2
        assert tanh_derivative(x) == pytest.approx(expected)


class TestPerceptronNode:
    """Test Perceptron node"""
    
    def test_single_input_sigmoid(self):
        """Test perceptron with single input and sigmoid activation"""
        node = PerceptronNode(100, 100)
        
        # Mock input
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        # Connect inputs
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode([1.0]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode([2.0]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode(0.5),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': MockNode("sigmoid"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Check output exists
        assert "output" in node.values
        assert "weighted_sum" in node.values
        
        # Unwrap TypedValue
        output_typed = node.values["output"]
        if hasattr(output_typed, 'value'):
            output = output_typed.value
        else:
            output = output_typed
        
        # Check output is between 0 and 1 (sigmoid)
        assert isinstance(output, (int, float))
        assert 0 <= output <= 1
    
    def test_multiple_inputs_relu(self):
        """Test perceptron with multiple inputs and ReLU activation"""
        node = PerceptronNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        # Inputs: [2.0, 3.0], weights: [0.5, 0.5], bias: 0.5
        # z = 2.0*0.5 + 3.0*0.5 + 0.5 = 1 + 1.5 + 0.5 = 3.0
        # ReLU(3.0) = 3.0
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode([2.0, 3.0]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode([0.5, 0.5]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode(0.5),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': MockNode("relu"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        output = unwrap_typed_value(node.values["output"])
        weighted_sum = unwrap_typed_value(node.values["weighted_sum"])
        
        assert weighted_sum == pytest.approx(3.0)
        assert output == pytest.approx(3.0)  # ReLU doesn't change positive values
    
    def test_negative_values_relu(self):
        """Test ReLU clips negative values to 0"""
        node = PerceptronNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        # z = -0.5, ReLU(-0.5) = 0
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode([1.0]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode([0.5]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode(-1.0),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': MockNode("relu"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        output = unwrap_typed_value(node.values["output"])
        assert output == 0  # ReLU clips to 0
    
    def test_code_generation(self):
        """Test code generation for perceptron"""
        node = PerceptronNode(100, 100)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        # Check that code contains key elements
        assert "Perceptron" in code
        assert "sigmoid" in code.lower() or "relu" in code.lower()


class TestMLPLayerNode:
    """Test MLP Layer node"""
    
    def test_activation_types(self):
        """Test different activation functions"""
        for activation in ["sigmoid", "relu", "tanh", "linear"]:
            node = MLPLayerNode(100, 100)
            
            class MockNode:
                def __init__(self, val):
                    self.values = {"value": val}
            
            node.input_sockets[0]['connection'] = {
                'source_node': MockNode([1.0]),
                'source_socket': {'name': 'value'}
            }
            node.input_sockets[1]['connection'] = {
                'source_node': MockNode([[2.0]]),
                'source_socket': {'name': 'value'}
            }
            node.input_sockets[2]['connection'] = {
                'source_node': MockNode([0.0]),
                'source_socket': {'name': 'value'}
            }
            node.input_sockets[3]['connection'] = {
                'source_node': MockNode(activation),
                'source_socket': {'name': 'value'}
            }
            
            node.compute()
            outputs = unwrap_typed_value(node.values["outputs"])
            assert len(outputs) > 0


class TestMLPForwardPassNode:
    """Test complete MLP forward pass"""
    
    def test_code_generation(self):
        """Test MLP forward pass code generation"""
        node = MLPForwardPassNode(100, 100)
        variable_map = {}
        
        code = node.generate_code(0, variable_map)
        
        # Should contain basic structure
        assert "mlp_output" in code


class TestWeightInitializerNode:
    """Test weight initialization node"""
    
    def test_random_initialization(self):
        """Test random weight initialization"""
        node = WeightInitializerNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(3),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(2),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode("random"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': MockNode(None),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        weights = unwrap_typed_value(node.values["weights"])
        assert len(weights) == 3
        assert all(len(row) == 2 for row in weights)
        assert all(all(-0.5 <= w <= 0.5 for w in row) for row in weights)
    
    def test_xavier_initialization(self):
        """Test Xavier weight initialization"""
        node = WeightInitializerNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(10),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(10),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode("xavier"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': MockNode(42),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        weights = unwrap_typed_value(node.values["weights"])
        assert len(weights) == 10
        assert all(len(row) == 10 for row in weights)
    
    def test_he_initialization(self):
        """Test He weight initialization"""
        node = WeightInitializerNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(100),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(50),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode("he"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': MockNode(None),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        weights = unwrap_typed_value(node.values["weights"])
        assert len(weights) == 100
        assert all(len(row) == 50 for row in weights)


class TestBiasInitializerNode:
    """Test bias initialization node"""
    
    def test_zero_bias_init(self):
        """Test bias initialization to zero"""
        node = BiasInitializerNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(5),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(0.0),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        biases = unwrap_typed_value(node.values["biases"])
        assert len(biases) == 5
        assert all(b == 0.0 for b in biases)
    
    def test_constant_bias_init(self):
        """Test bias initialization to constant value"""
        node = BiasInitializerNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(3),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(0.01),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        biases = unwrap_typed_value(node.values["biases"])
        assert len(biases) == 3
        assert all(b == pytest.approx(0.01) for b in biases)


class TestActivationFunctionNode:
    """Test standalone activation function node"""
    
    def test_sigmoid_activation(self):
        """Test applying sigmoid to array"""
        node = ActivationFunctionNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode([0, 1, -1, 10]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode("sigmoid"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        outputs = unwrap_typed_value(node.values["outputs"])
        assert len(outputs) == 4
        assert outputs[0] == pytest.approx(0.5)
        assert 0 < outputs[1] < 1
        assert 0 < outputs[2] < 0.5
    
    def test_relu_activation(self):
        """Test applying ReLU to array"""
        node = ActivationFunctionNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode([1, -1, 0, 5]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode("relu"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        outputs = unwrap_typed_value(node.values["outputs"])
        assert outputs[0] == 1
        assert outputs[1] == 0
        assert outputs[2] == 0
        assert outputs[3] == 5
    
    def test_tanh_activation(self):
        """Test applying tanh to array"""
        node = ActivationFunctionNode(100, 100)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": val}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode([0, 1]),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode("tanh"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        outputs = unwrap_typed_value(node.values["outputs"])
        assert outputs[0] == pytest.approx(0)
        assert outputs[1] == pytest.approx(math.tanh(1))


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
