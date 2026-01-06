import pytest
import math
from nodes.neural_network_nodes import PerceptronTrainerNode
from type_system import ArrayType, FloatType, IntType

def unwrap_typed_value(val):
    if hasattr(val, 'value'):
        return val.value
    return val

class MockNode:
    def __init__(self, val):
        self.values = {"value": val}

def set_test_input(node, input_index, value):
    node.input_sockets[input_index]['connection'] = {
        'source_node': MockNode(value),
        'source_socket': {'name': 'value'}
    }

class TestPerceptronTrainerNode:
    def test_trains_simple_linearly_separable(self):
        node = PerceptronTrainerNode(100, 100)
        # AND logic gate: inputs, labels
        X = [[0,0],[0,1],[1,0],[1,1]]
        y = [0,0,0,1]
        set_test_input(node, 0, X)
        set_test_input(node, 1, y)
        set_test_input(node, 2, 20)  # epochs
        set_test_input(node, 3, 0.2) # learning rate
        set_test_input(node, 4, [0.0, 0.0]) # initial weights
        set_test_input(node, 5, 0.0) # initial bias
        set_test_input(node, 6, "sigmoid")
        node.compute()
        weights = unwrap_typed_value(node.values["weights"])
        bias = unwrap_typed_value(node.values["bias"])
        loss_history = unwrap_typed_value(node.values["loss_history"])
        assert isinstance(weights, list)
        assert isinstance(bias, float)
        assert isinstance(loss_history, list)
        # Final loss should be low for linearly separable data
        assert loss_history[-1] < 0.1
    def test_handles_bad_input(self):
        node = PerceptronTrainerNode(100, 100)
        set_test_input(node, 0, [])
        set_test_input(node, 1, [])
        set_test_input(node, 2, 5)
        set_test_input(node, 3, 0.1)
        set_test_input(node, 4, None)
        set_test_input(node, 5, 0.0)
        set_test_input(node, 6, "sigmoid")
        node.compute()
        error = node.values["error"]
        assert error is not None
        if hasattr(error, 'is_error'):
            assert error.is_error()

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
