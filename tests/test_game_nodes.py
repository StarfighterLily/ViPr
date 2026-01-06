"""
Tests for game-related nodes: physics, collision detection, and sprite rendering.
"""

import pytest
import math
from nodes.game_nodes import (
    VelocityNode, AccelerationNode, GravityNode, FrictionNode,
    Vector2DNode, VectorMagnitudeNode, VectorNormalizeNode, VectorDotProductNode,
    AABBCollisionNode, CircleCollisionNode, PointInRectNode, PointInCircleNode,
    DistanceNode, RectNode, CircleNode, SpriteNode,
    UpdateSpritePositionNode, BounceNode
)
from type_system import TypedValue, FloatType, ArrayType, BoolType, DictType


def set_test_input(node, input_index, value, value_type=None):
    """Helper to mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        if value_type is None:
            from type_system import infer_type
            value_type = infer_type(value)
        value = TypedValue(value, value_type)
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


# ============================================================================
# Physics Node Tests
# ============================================================================

def test_velocity_node_scalar():
    """Test velocity application with scalar values"""
    node = VelocityNode(0, 0)
    
    # Set inputs: position=10, velocity=5, delta_time=2
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 5.0)
    set_test_input(node, 2, 2.0)
    
    node.compute()
    
    result = node.values["new_position"]
    assert not result.is_error()
    # new_position = 10 + 5 * 2 = 20
    assert result.value == 20.0


def test_velocity_node_vector():
    """Test velocity application with vector values"""
    node = VelocityNode(0, 0)
    
    # Set inputs: position=[0, 0], velocity=[3, 4], delta_time=1
    set_test_input(node, 0, [0.0, 0.0], ArrayType())
    set_test_input(node, 1, [3.0, 4.0], ArrayType())
    set_test_input(node, 2, 1.0)
    
    node.compute()
    
    result = node.values["new_position"]
    assert not result.is_error()
    assert result.value == [3.0, 4.0]


def test_acceleration_node():
    """Test acceleration application"""
    node = AccelerationNode(0, 0)
    
    # Set inputs: velocity=[10, 0], acceleration=[0, -9.8], delta_time=1
    set_test_input(node, 0, [10.0, 0.0], ArrayType())
    set_test_input(node, 1, [0.0, -9.8], ArrayType())
    set_test_input(node, 2, 1.0)
    
    node.compute()
    
    result = node.values["new_velocity"]
    assert not result.is_error()
    assert result.value == [10.0, -9.8]


def test_gravity_node():
    """Test gravity application"""
    node = GravityNode(0, 0)
    
    # Set inputs: velocity_y=0, gravity=9.8, delta_time=1
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 9.8)
    set_test_input(node, 2, 1.0)
    
    node.compute()
    
    result = node.values["new_velocity_y"]
    assert not result.is_error()
    assert result.value == 9.8


def test_friction_node_scalar():
    """Test friction application with scalar velocity"""
    node = FrictionNode(0, 0)
    
    # Set inputs: velocity=10, friction=0.5, delta_time=1
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 0.5)
    set_test_input(node, 2, 1.0)
    
    node.compute()
    
    result = node.values["new_velocity"]
    assert not result.is_error()
    # new_velocity = 10 * (1 - 0.5 * 1) = 10 * 0.5 = 5
    assert result.value == 5.0


def test_friction_node_vector():
    """Test friction application with vector velocity"""
    node = FrictionNode(0, 0)
    
    # Set inputs: velocity=[10, 20], friction=0.2, delta_time=1
    set_test_input(node, 0, [10.0, 20.0], ArrayType())
    set_test_input(node, 1, 0.2)
    set_test_input(node, 2, 1.0)
    
    node.compute()
    
    result = node.values["new_velocity"]
    assert not result.is_error()
    # damping = 1 - 0.2 * 1 = 0.8
    assert result.value == [8.0, 16.0]


# ============================================================================
# Vector Math Tests
# ============================================================================

def test_vector2d_node():
    """Test 2D vector creation"""
    node = Vector2DNode(0, 0)
    
    set_test_input(node, 0, 3.0)
    set_test_input(node, 1, 4.0)
    
    node.compute()
    
    result = node.values["vector"]
    assert not result.is_error()
    assert result.value == [3.0, 4.0]


def test_vector_magnitude_node():
    """Test vector magnitude calculation"""
    node = VectorMagnitudeNode(0, 0)
    
    # 3-4-5 triangle
    set_test_input(node, 0, [3.0, 4.0], ArrayType())
    
    node.compute()
    
    result = node.values["magnitude"]
    assert not result.is_error()
    assert result.value == 5.0


def test_vector_normalize_node():
    """Test vector normalization"""
    node = VectorNormalizeNode(0, 0)
    
    set_test_input(node, 0, [3.0, 4.0], ArrayType())
    
    node.compute()
    
    result = node.values["normalized"]
    assert not result.is_error()
    # Magnitude is 5, so normalized = [3/5, 4/5] = [0.6, 0.8]
    assert abs(result.value[0] - 0.6) < 1e-10
    assert abs(result.value[1] - 0.8) < 1e-10


def test_vector_normalize_zero():
    """Test vector normalization with zero vector"""
    node = VectorNormalizeNode(0, 0)
    
    set_test_input(node, 0, [0.0, 0.0], ArrayType())
    
    node.compute()
    
    result = node.values["normalized"]
    assert not result.is_error()
    # Should return zero vector
    assert result.value == [0.0, 0.0]


def test_dot_product_node():
    """Test dot product calculation"""
    node = VectorDotProductNode(0, 0)
    
    # [1, 2, 3] · [4, 5, 6] = 1*4 + 2*5 + 3*6 = 4 + 10 + 18 = 32
    set_test_input(node, 0, [1.0, 2.0, 3.0], ArrayType())
    set_test_input(node, 1, [4.0, 5.0, 6.0], ArrayType())
    
    node.compute()
    
    result = node.values["dot_product"]
    assert not result.is_error()
    assert result.value == 32.0


def test_dot_product_perpendicular():
    """Test dot product of perpendicular vectors"""
    node = VectorDotProductNode(0, 0)
    
    # Perpendicular vectors have dot product of 0
    set_test_input(node, 0, [1.0, 0.0], ArrayType())
    set_test_input(node, 1, [0.0, 1.0], ArrayType())
    
    node.compute()
    
    result = node.values["dot_product"]
    assert not result.is_error()
    assert result.value == 0.0


# ============================================================================
# Collision Detection Tests
# ============================================================================

def test_aabb_collision_overlapping():
    """Test AABB collision with overlapping rectangles"""
    node = AABBCollisionNode(0, 0)
    
    # Rectangle 1: x=0, y=0, w=10, h=10
    # Rectangle 2: x=5, y=5, w=10, h=10 (overlapping)
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 0.0)
    set_test_input(node, 2, 10.0)
    set_test_input(node, 3, 10.0)
    set_test_input(node, 4, 5.0)
    set_test_input(node, 5, 5.0)
    set_test_input(node, 6, 10.0)
    set_test_input(node, 7, 10.0)
    
    node.compute()
    
    result = node.values["colliding"]
    assert not result.is_error()
    assert result.value is True


def test_aabb_collision_not_overlapping():
    """Test AABB collision with non-overlapping rectangles"""
    node = AABBCollisionNode(0, 0)
    
    # Rectangle 1: x=0, y=0, w=10, h=10
    # Rectangle 2: x=20, y=20, w=10, h=10 (not overlapping)
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 0.0)
    set_test_input(node, 2, 10.0)
    set_test_input(node, 3, 10.0)
    set_test_input(node, 4, 20.0)
    set_test_input(node, 5, 20.0)
    set_test_input(node, 6, 10.0)
    set_test_input(node, 7, 10.0)
    
    node.compute()
    
    result = node.values["colliding"]
    assert not result.is_error()
    assert result.value is False


def test_circle_collision_overlapping():
    """Test circle collision with overlapping circles"""
    node = CircleCollisionNode(0, 0)
    
    # Circle 1: x=0, y=0, r=5
    # Circle 2: x=3, y=4, r=5 (distance=5, sum of radii=10, overlapping)
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 0.0)
    set_test_input(node, 2, 5.0)
    set_test_input(node, 3, 3.0)
    set_test_input(node, 4, 4.0)
    set_test_input(node, 5, 5.0)
    
    node.compute()
    
    result = node.values["colliding"]
    assert not result.is_error()
    assert result.value is True


def test_circle_collision_not_overlapping():
    """Test circle collision with non-overlapping circles"""
    node = CircleCollisionNode(0, 0)
    
    # Circle 1: x=0, y=0, r=5
    # Circle 2: x=20, y=0, r=5 (distance=20, sum of radii=10, not overlapping)
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 0.0)
    set_test_input(node, 2, 5.0)
    set_test_input(node, 3, 20.0)
    set_test_input(node, 4, 0.0)
    set_test_input(node, 5, 5.0)
    
    node.compute()
    
    result = node.values["colliding"]
    assert not result.is_error()
    assert result.value is False


def test_point_in_rect_inside():
    """Test point in rectangle - point inside"""
    node = PointInRectNode(0, 0)
    
    # Point: (5, 5), Rect: x=0, y=0, w=10, h=10
    set_test_input(node, 0, 5.0)
    set_test_input(node, 1, 5.0)
    set_test_input(node, 2, 0.0)
    set_test_input(node, 3, 0.0)
    set_test_input(node, 4, 10.0)
    set_test_input(node, 5, 10.0)
    
    node.compute()
    
    result = node.values["inside"]
    assert not result.is_error()
    assert result.value is True


def test_point_in_rect_outside():
    """Test point in rectangle - point outside"""
    node = PointInRectNode(0, 0)
    
    # Point: (15, 15), Rect: x=0, y=0, w=10, h=10
    set_test_input(node, 0, 15.0)
    set_test_input(node, 1, 15.0)
    set_test_input(node, 2, 0.0)
    set_test_input(node, 3, 0.0)
    set_test_input(node, 4, 10.0)
    set_test_input(node, 5, 10.0)
    
    node.compute()
    
    result = node.values["inside"]
    assert not result.is_error()
    assert result.value is False


def test_point_in_circle_inside():
    """Test point in circle - point inside"""
    node = PointInCircleNode(0, 0)
    
    # Point: (1, 1), Circle: x=0, y=0, r=5
    set_test_input(node, 0, 1.0)
    set_test_input(node, 1, 1.0)
    set_test_input(node, 2, 0.0)
    set_test_input(node, 3, 0.0)
    set_test_input(node, 4, 5.0)
    
    node.compute()
    
    result = node.values["inside"]
    assert not result.is_error()
    assert result.value is True


def test_point_in_circle_outside():
    """Test point in circle - point outside"""
    node = PointInCircleNode(0, 0)
    
    # Point: (10, 0), Circle: x=0, y=0, r=5
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 0.0)
    set_test_input(node, 2, 0.0)
    set_test_input(node, 3, 0.0)
    set_test_input(node, 4, 5.0)
    
    node.compute()
    
    result = node.values["inside"]
    assert not result.is_error()
    assert result.value is False


def test_distance_node():
    """Test distance calculation between two points"""
    node = DistanceNode(0, 0)
    
    # 3-4-5 triangle: (0,0) to (3,4) = distance 5
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 0.0)
    set_test_input(node, 2, 3.0)
    set_test_input(node, 3, 4.0)
    
    node.compute()
    
    result = node.values["distance"]
    assert not result.is_error()
    assert result.value == 5.0


# ============================================================================
# Sprite/Entity Structure Tests
# ============================================================================

def test_rect_node():
    """Test rectangle structure creation"""
    node = RectNode(0, 0)
    
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 20.0)
    set_test_input(node, 2, 100.0)
    set_test_input(node, 3, 50.0)
    
    node.compute()
    
    result = node.values["rect"]
    assert not result.is_error()
    assert result.value == {"x": 10.0, "y": 20.0, "width": 100.0, "height": 50.0}


def test_circle_node():
    """Test circle structure creation"""
    node = CircleNode(0, 0)
    
    set_test_input(node, 0, 100.0)
    set_test_input(node, 1, 200.0)
    set_test_input(node, 2, 50.0)
    
    node.compute()
    
    result = node.values["circle"]
    assert not result.is_error()
    assert result.value == {"x": 100.0, "y": 200.0, "radius": 50.0}


def test_sprite_node():
    """Test sprite entity creation"""
    node = SpriteNode(0, 0)
    
    set_test_input(node, 0, 100.0)  # x
    set_test_input(node, 1, 200.0)  # y
    set_test_input(node, 2, 5.0)    # velocity_x
    set_test_input(node, 3, -3.0)   # velocity_y
    set_test_input(node, 4, 32.0)   # width
    set_test_input(node, 5, 32.0)   # height
    
    node.compute()
    
    result = node.values["sprite"]
    assert not result.is_error()
    sprite = result.value
    assert sprite["x"] == 100.0
    assert sprite["y"] == 200.0
    assert sprite["velocity_x"] == 5.0
    assert sprite["velocity_y"] == -3.0
    assert sprite["width"] == 32.0
    assert sprite["height"] == 32.0
    assert sprite["image"] is None


def test_update_sprite_position():
    """Test sprite position update"""
    node = UpdateSpritePositionNode(0, 0)
    
    sprite = {
        "x": 0.0,
        "y": 0.0,
        "velocity_x": 10.0,
        "velocity_y": 20.0,
        "width": 32.0,
        "height": 32.0
    }
    
    set_test_input(node, 0, sprite, DictType())
    set_test_input(node, 1, 1.0)  # delta_time
    
    node.compute()
    
    result = node.values["updated_sprite"]
    assert not result.is_error()
    updated = result.value
    assert updated["x"] == 10.0
    assert updated["y"] == 20.0
    assert updated["velocity_x"] == 10.0  # Velocity unchanged
    assert updated["velocity_y"] == 20.0


def test_bounce_node_horizontal():
    """Test sprite bounce off horizontal boundaries"""
    node = BounceNode(0, 0)
    
    sprite = {
        "x": 810.0,  # Beyond max_x boundary
        "y": 300.0,
        "velocity_x": 10.0,
        "velocity_y": 5.0,
        "width": 32.0,
        "height": 32.0
    }
    
    set_test_input(node, 0, sprite, DictType())
    set_test_input(node, 1, 0.0)    # min_x
    set_test_input(node, 2, 800.0)  # max_x
    set_test_input(node, 3, 0.0)    # min_y
    set_test_input(node, 4, 600.0)  # max_y
    
    node.compute()
    
    result = node.values["bounced_sprite"]
    assert not result.is_error()
    bounced = result.value
    # Velocity should be inverted
    assert bounced["velocity_x"] == -10.0
    # Y velocity unchanged
    assert bounced["velocity_y"] == 5.0


def test_bounce_node_vertical():
    """Test sprite bounce off vertical boundaries"""
    node = BounceNode(0, 0)
    
    sprite = {
        "x": 400.0,
        "y": -10.0,  # Beyond min_y boundary
        "velocity_x": 10.0,
        "velocity_y": -5.0,
        "width": 32.0,
        "height": 32.0
    }
    
    set_test_input(node, 0, sprite, DictType())
    set_test_input(node, 1, 0.0)    # min_x
    set_test_input(node, 2, 800.0)  # max_x
    set_test_input(node, 3, 0.0)    # min_y
    set_test_input(node, 4, 600.0)  # max_y
    
    node.compute()
    
    result = node.values["bounced_sprite"]
    assert not result.is_error()
    bounced = result.value
    # X velocity unchanged
    assert bounced["velocity_x"] == 10.0
    # Y velocity should be inverted
    assert bounced["velocity_y"] == 5.0


# ============================================================================
# Code Generation Tests
# ============================================================================

def test_velocity_node_code_generation():
    """Test code generation for velocity node"""
    node = VelocityNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "velocity_result_" in code
    assert "Apply Velocity" in code
    assert id(node) in variable_map


def test_aabb_collision_code_generation():
    """Test code generation for AABB collision"""
    node = AABBCollisionNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "aabb_collision_" in code
    assert "AABB Collision Detection" in code
    assert id(node) in variable_map


def test_sprite_code_generation():
    """Test code generation for sprite node"""
    node = SpriteNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "sprite_" in code
    assert "'velocity_x'" in code
    assert "'velocity_y'" in code
    assert id(node) in variable_map
