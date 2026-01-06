"""
Tests for Category 2: Advanced Math & Specialized Functions nodes
"""
import pytest
import math
from nodes.advanced_math_nodes import (
    GCDNode, LCMNode, FactorialNode, CombinationNode, PermutationNode,
    SinhNode, CoshNode, TanhNode, AsinhNode, AcoshNode, AtanhNode,
    Atan2Node, SignNode, StepNode, SigmoidNode, ErfNode, ErfcNode
)
from nodes.input_nodes import IntegerNode, FloatNode
from type_system import TypedValue, IntType, FloatType


class TestGCDNode:
    """Tests for Greatest Common Divisor node"""
    
    def test_gcd_basic(self):
        input_a = IntegerNode(0, 0, value=12)
        input_b = IntegerNode(50, 0, value=8)
        node = GCDNode(100, 0)
        
        conn_a = {'source_node': input_a, 'source_socket': input_a.output_sockets[0]}
        conn_b = {'source_node': input_b, 'source_socket': input_b.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn_a
        node.input_sockets[1]['connection'] = conn_b
        
        input_a.compute()
        input_b.compute()
        node.compute()
        
        assert node.values["gcd"].value == 4
        assert node.values["gcd"].type == IntType()
    
    def test_gcd_coprime(self):
        input_a = IntegerNode(0, 0, value=17)
        input_b = IntegerNode(50, 0, value=19)
        node = GCDNode(100, 0)
        
        conn_a = {'source_node': input_a, 'source_socket': input_a.output_sockets[0]}
        conn_b = {'source_node': input_b, 'source_socket': input_b.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn_a
        node.input_sockets[1]['connection'] = conn_b
        
        input_a.compute()
        input_b.compute()
        node.compute()
        
        assert node.values["gcd"].value == 1


class TestLCMNode:
    """Tests for Least Common Multiple node"""
    
    def test_lcm_basic(self):
        input_a = IntegerNode(0, 0, value=4)
        input_b = IntegerNode(50, 0, value=6)
        node = LCMNode(100, 0)
        
        conn_a = {'source_node': input_a, 'source_socket': input_a.output_sockets[0]}
        conn_b = {'source_node': input_b, 'source_socket': input_b.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn_a
        node.input_sockets[1]['connection'] = conn_b
        
        input_a.compute()
        input_b.compute()
        node.compute()
        
        assert node.values["lcm"].value == 12


class TestFactorialNode:
    """Tests for Factorial node"""
    
    def test_factorial_basic(self):
        input_node = IntegerNode(0, 0, value=5)
        node = FactorialNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["result"].value == 120
    
    def test_factorial_zero(self):
        input_node = IntegerNode(0, 0, value=0)
        node = FactorialNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["result"].value == 1


class TestCombinationNode:
    """Tests for Combination (nCr) node"""
    
    def test_combination_basic(self):
        input_n = IntegerNode(0, 0, value=5)
        input_r = IntegerNode(50, 0, value=2)
        node = CombinationNode(100, 0)
        
        conn_n = {'source_node': input_n, 'source_socket': input_n.output_sockets[0]}
        conn_r = {'source_node': input_r, 'source_socket': input_r.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn_n
        node.input_sockets[1]['connection'] = conn_r
        
        input_n.compute()
        input_r.compute()
        node.compute()
        
        assert node.values["nCr"].value == 10


class TestPermutationNode:
    """Tests for Permutation (nPr) node"""
    
    def test_permutation_basic(self):
        input_n = IntegerNode(0, 0, value=5)
        input_r = IntegerNode(50, 0, value=2)
        node = PermutationNode(100, 0)
        
        conn_n = {'source_node': input_n, 'source_socket': input_n.output_sockets[0]}
        conn_r = {'source_node': input_r, 'source_socket': input_r.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn_n
        node.input_sockets[1]['connection'] = conn_r
        
        input_n.compute()
        input_r.compute()
        node.compute()
        
        assert node.values["nPr"].value == 20


class TestHyperbolicFunctions:
    """Tests for hyperbolic functions"""
    
    def test_sinh(self):
        input_node = FloatNode(0, 0, value=0.5)
        node = SinhNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.sinh(0.5)
        assert abs(node.values["sinh"].value - expected) < 1e-10
    
    def test_cosh(self):
        input_node = FloatNode(0, 0, value=0.5)
        node = CoshNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.cosh(0.5)
        assert abs(node.values["cosh"].value - expected) < 1e-10
    
    def test_tanh(self):
        input_node = FloatNode(0, 0, value=0.5)
        node = TanhNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.tanh(0.5)
        assert abs(node.values["tanh"].value - expected) < 1e-10


class TestInverseHyperbolicFunctions:
    """Tests for inverse hyperbolic functions"""
    
    def test_asinh(self):
        input_node = FloatNode(0, 0, value=0.5)
        node = AsinhNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.asinh(0.5)
        assert abs(node.values["asinh"].value - expected) < 1e-10
    
    def test_acosh_valid(self):
        input_node = FloatNode(0, 0, value=2.0)
        node = AcoshNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.acosh(2.0)
        assert abs(node.values["acosh"].value - expected) < 1e-10
    
    def test_atanh_valid(self):
        input_node = FloatNode(0, 0, value=0.5)
        node = AtanhNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.atanh(0.5)
        assert abs(node.values["atanh"].value - expected) < 1e-10


class TestAtan2Node:
    """Tests for two-argument arctangent"""
    
    def test_atan2_basic(self):
        input_y = FloatNode(0, 0, value=1.0)
        input_x = FloatNode(50, 0, value=1.0)
        node = Atan2Node(100, 0)
        
        conn_y = {'source_node': input_y, 'source_socket': input_y.output_sockets[0]}
        conn_x = {'source_node': input_x, 'source_socket': input_x.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn_y
        node.input_sockets[1]['connection'] = conn_x
        
        input_y.compute()
        input_x.compute()
        node.compute()
        
        expected = math.atan2(1.0, 1.0)
        assert abs(node.values["angle"].value - expected) < 1e-10


class TestSignNode:
    """Tests for sign function"""
    
    def test_sign_positive(self):
        input_node = FloatNode(0, 0, value=5.0)
        node = SignNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["sign"].value == 1
    
    def test_sign_negative(self):
        input_node = FloatNode(0, 0, value=-3.0)
        node = SignNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["sign"].value == -1
    
    def test_sign_zero(self):
        input_node = FloatNode(0, 0, value=0.0)
        node = SignNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["sign"].value == 0


class TestStepNode:
    """Tests for Heaviside step function"""
    
    def test_step_positive(self):
        input_node = FloatNode(0, 0, value=5.0)
        node = StepNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["step"].value == 1
    
    def test_step_negative(self):
        input_node = FloatNode(0, 0, value=-3.0)
        node = StepNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["step"].value == 0
    
    def test_step_zero(self):
        input_node = FloatNode(0, 0, value=0.0)
        node = StepNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["step"].value == 1


class TestSigmoidNode:
    """Tests for sigmoid function"""
    
    def test_sigmoid_zero(self):
        input_node = FloatNode(0, 0, value=0.0)
        node = SigmoidNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert abs(node.values["sigmoid"].value - 0.5) < 1e-10
    
    def test_sigmoid_positive(self):
        input_node = FloatNode(0, 0, value=10.0)
        node = SigmoidNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["sigmoid"].value > 0.99
    
    def test_sigmoid_negative(self):
        input_node = FloatNode(0, 0, value=-10.0)
        node = SigmoidNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert node.values["sigmoid"].value < 0.01


class TestErrorFunctions:
    """Tests for error functions"""
    
    def test_erf_zero(self):
        input_node = FloatNode(0, 0, value=0.0)
        node = ErfNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert abs(node.values["erf"].value) < 1e-10
    
    def test_erf_one(self):
        input_node = FloatNode(0, 0, value=1.0)
        node = ErfNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        expected = math.erf(1.0)
        assert abs(node.values["erf"].value - expected) < 1e-10
    
    def test_erfc_zero(self):
        input_node = FloatNode(0, 0, value=0.0)
        node = ErfcNode(100, 0)
        
        conn = {'source_node': input_node, 'source_socket': input_node.output_sockets[0]}
        node.input_sockets[0]['connection'] = conn
        
        input_node.compute()
        node.compute()
        
        assert abs(node.values["erfc"].value - 1.0) < 1e-10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
