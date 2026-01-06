"""Tests for SliderIntegerNode."""

import pytest
from nodes.input_nodes import SliderIntegerNode
from type_system import TypedValue, IntType


def test_slider_integer_node_creation():
    """Test SliderIntegerNode initialization."""
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=50, step=5)
    assert node.rect.x == 100
    assert node.rect.y == 100
    assert node.min == 0
    assert node.max == 100
    assert node.value == 50
    assert node.step == 5


def test_slider_integer_node_clamping():
    """Test value clamping within bounds."""
    node = SliderIntegerNode(100, 100, min_value=10, max_value=100, value=50)
    
    # Value too low
    node.set_value(5)
    assert node.value == 10
    
    # Value too high
    node.set_value(150)
    assert node.value == 100
    
    # Value within bounds
    node.set_value(50)
    assert node.value == 50


def test_slider_integer_node_step_rounding():
    """Test step-based rounding."""
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=0, step=10)
    
    # 7 should round to 10 (1 step)
    node.set_value(7)
    assert node.value == 10
    
    # 24 should round to 20 (2 steps)
    node.set_value(24)
    assert node.value == 20
    
    # 25 should round to 30 (3 steps) - actually 25/10 = 2.5 rounds to 2, so 20
    node.set_value(25)
    assert node.value == 20


def test_slider_integer_node_compute():
    """Test compute outputs correct TypedValue."""
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=42)
    node.compute()
    
    assert "out" in node.values
    out_val = node.values["out"]
    assert isinstance(out_val, TypedValue)
    assert out_val.value == 42
    assert isinstance(out_val.type, IntType)


def test_slider_integer_node_set_bounds():
    """Test bounds update."""
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=50)
    node.set_bounds(10, 90)
    
    assert node.min == 10
    assert node.max == 90
    # Value 50 is still within new bounds
    assert node.value == 50


def test_slider_integer_node_set_bounds_clamps():
    """Test that new bounds clamp existing value."""
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=80)
    node.set_bounds(10, 70)
    
    assert node.value == 70  # Clamped to new max


def test_slider_integer_node_set_step():
    """Test step update and re-rounding."""
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=27, step=5)
    # 27 with step=5: (27-0)/5 = 5.4 rounds to 5, so 0 + 5*5 = 25
    assert node.value == 25
    
    node.set_step(10)
    # 25 with step=10: (25-0)/10 = 2.5 rounds to 2, so 0 + 2*10 = 20
    assert node.value == 20


def test_slider_integer_node_code_generation():
    """Test generate_code outputs integer literal."""
    node = SliderIntegerNode(100, 100, value=42)
    code = node.generate_code(0, {})
    
    assert "42" in code
    assert "node_" in code


def test_slider_integer_node_in_registry():
    """Test node is registered."""
    from nodes.registry import NODE_REGISTRY
    assert "Slider Integer" in NODE_REGISTRY
    
    node = NODE_REGISTRY["Slider Integer"]((100, 100))
    assert isinstance(node, SliderIntegerNode)
    assert node.rect.x == 100
    assert node.rect.y == 100

