"""
Tests for advanced physics nodes: forces, energy, momentum, springs, and rotational dynamics.
"""

import pytest
import math
from nodes.physics_nodes import (
    ApplyForceNode, NetForceNode, KineticEnergyNode, PotentialEnergyNode,
    MomentumNode, ImpulseNode, SpringForceNode, DampingForceNode,
    AngularVelocityNode, ApplyRotationNode, TorqueNode, AngularMomentumNode,
    CentripetalForceNode, ProjectileVelocityNode, AirResistanceNode
)
from type_system import TypedValue, FloatType, ArrayType, infer_type


def set_test_input(node, input_index, value, value_type=None):
    """Helper to mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        if value_type is None:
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
# Force-Based Physics Tests
# ============================================================================

def test_apply_force_scalar():
    """Test force to acceleration conversion with scalar"""
    node = ApplyForceNode(0, 0)
    
    # F = 10N, m = 2kg -> a = 5 m/s²
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 2.0)
    
    node.compute()
    
    result = node.values["acceleration"]
    assert not result.is_error()
    assert result.value == 5.0


def test_apply_force_vector():
    """Test force to acceleration conversion with vector"""
    node = ApplyForceNode(0, 0)
    
    # F = [10, 20]N, m = 5kg -> a = [2, 4] m/s²
    set_test_input(node, 0, [10.0, 20.0])
    set_test_input(node, 1, 5.0)
    
    node.compute()
    
    result = node.values["acceleration"]
    assert not result.is_error()
    assert result.value == [2.0, 4.0]


def test_apply_force_zero_mass():
    """Test that zero mass produces an error"""
    node = ApplyForceNode(0, 0)
    
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 0.0)
    
    node.compute()
    
    result = node.values["acceleration"]
    assert result.is_error()


def test_net_force_scalar():
    """Test net force calculation with scalars"""
    node = NetForceNode(0, 0)
    
    # Multiple scalar forces
    set_test_input(node, 0, [10.0, -5.0, 3.0])
    
    node.compute()
    
    result = node.values["net_force"]
    assert not result.is_error()
    assert result.value == 8.0


def test_net_force_vector():
    """Test net force calculation with vectors"""
    node = NetForceNode(0, 0)
    
    # Multiple 2D vector forces
    set_test_input(node, 0, [[10.0, 5.0], [-3.0, 2.0], [1.0, -1.0]])
    
    node.compute()
    
    result = node.values["net_force"]
    assert not result.is_error()
    assert result.value == [8.0, 6.0]


def test_net_force_empty():
    """Test net force with empty force list"""
    node = NetForceNode(0, 0)
    
    set_test_input(node, 0, [])
    
    node.compute()
    
    result = node.values["net_force"]
    assert not result.is_error()
    assert result.value == 0.0


# ============================================================================
# Energy Tests
# ============================================================================

def test_kinetic_energy_scalar():
    """Test kinetic energy calculation with scalar velocity"""
    node = KineticEnergyNode(0, 0)
    
    # m = 2kg, v = 10 m/s -> KE = 0.5 * 2 * 100 = 100 J
    set_test_input(node, 0, 2.0)
    set_test_input(node, 1, 10.0)
    
    node.compute()
    
    result = node.values["energy"]
    assert not result.is_error()
    assert result.value == 100.0


def test_kinetic_energy_vector():
    """Test kinetic energy calculation with vector velocity"""
    node = KineticEnergyNode(0, 0)
    
    # m = 1kg, v = [3, 4] m/s (magnitude = 5) -> KE = 0.5 * 1 * 25 = 12.5 J
    set_test_input(node, 0, 1.0)
    set_test_input(node, 1, [3.0, 4.0])
    
    node.compute()
    
    result = node.values["energy"]
    assert not result.is_error()
    assert result.value == 12.5


def test_potential_energy():
    """Test gravitational potential energy calculation"""
    node = PotentialEnergyNode(0, 0)
    
    # m = 5kg, g = 10 m/s², h = 20m -> PE = 1000 J
    set_test_input(node, 0, 5.0)
    set_test_input(node, 1, 10.0)
    set_test_input(node, 2, 20.0)
    
    node.compute()
    
    result = node.values["energy"]
    assert not result.is_error()
    assert result.value == 1000.0


# ============================================================================
# Momentum Tests
# ============================================================================

def test_momentum_scalar():
    """Test linear momentum calculation with scalar"""
    node = MomentumNode(0, 0)
    
    # m = 3kg, v = 5 m/s -> p = 15 kg·m/s
    set_test_input(node, 0, 3.0)
    set_test_input(node, 1, 5.0)
    
    node.compute()
    
    result = node.values["momentum"]
    assert not result.is_error()
    assert result.value == 15.0


def test_momentum_vector():
    """Test linear momentum calculation with vector"""
    node = MomentumNode(0, 0)
    
    # m = 2kg, v = [3, 4] m/s -> p = [6, 8] kg·m/s
    set_test_input(node, 0, 2.0)
    set_test_input(node, 1, [3.0, 4.0])
    
    node.compute()
    
    result = node.values["momentum"]
    assert not result.is_error()
    assert result.value == [6.0, 8.0]


def test_impulse_scalar():
    """Test impulse application with scalar"""
    node = ImpulseNode(0, 0)
    
    # v = 10 m/s, J = 20 N·s, m = 2kg -> v' = 10 + 20/2 = 20 m/s
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 20.0)
    set_test_input(node, 2, 2.0)
    
    node.compute()
    
    result = node.values["new_velocity"]
    assert not result.is_error()
    assert result.value == 20.0


def test_impulse_vector():
    """Test impulse application with vector"""
    node = ImpulseNode(0, 0)
    
    # v = [5, 10] m/s, J = [10, -20] N·s, m = 5kg -> v' = [7, 6] m/s
    set_test_input(node, 0, [5.0, 10.0])
    set_test_input(node, 1, [10.0, -20.0])
    set_test_input(node, 2, 5.0)
    
    node.compute()
    
    result = node.values["new_velocity"]
    assert not result.is_error()
    assert result.value == [7.0, 6.0]


def test_impulse_zero_mass():
    """Test that zero mass produces an error"""
    node = ImpulseNode(0, 0)
    
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 5.0)
    set_test_input(node, 2, 0.0)
    
    node.compute()
    
    result = node.values["new_velocity"]
    assert result.is_error()


# ============================================================================
# Spring and Damping Tests
# ============================================================================

def test_spring_force_scalar():
    """Test spring force calculation with scalar displacement"""
    node = SpringForceNode(0, 0)
    
    # x = 5m, k = 2 N/m, x0 = 0 -> F = -10 N
    set_test_input(node, 0, 5.0)
    set_test_input(node, 1, 2.0)
    set_test_input(node, 2, 0.0)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == -10.0


def test_spring_force_with_rest_length():
    """Test spring force with non-zero rest length"""
    node = SpringForceNode(0, 0)
    
    # x = 8m, k = 3 N/m, x0 = 5m -> F = -9 N
    set_test_input(node, 0, 8.0)
    set_test_input(node, 1, 3.0)
    set_test_input(node, 2, 5.0)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == -9.0


def test_spring_force_vector():
    """Test spring force with vector displacement"""
    node = SpringForceNode(0, 0)
    
    # x = [2, 4], k = 5 N/m, x0 = 0 -> F = [-10, -20] N
    set_test_input(node, 0, [2.0, 4.0])
    set_test_input(node, 1, 5.0)
    set_test_input(node, 2, 0.0)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == [-10.0, -20.0]


def test_damping_force_scalar():
    """Test damping force calculation with scalar velocity"""
    node = DampingForceNode(0, 0)
    
    # v = 10 m/s, c = 0.5 -> F = -5 N
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 0.5)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == -5.0


def test_damping_force_vector():
    """Test damping force calculation with vector velocity"""
    node = DampingForceNode(0, 0)
    
    # v = [4, 8] m/s, c = 2 -> F = [-8, -16] N
    set_test_input(node, 0, [4.0, 8.0])
    set_test_input(node, 1, 2.0)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == [-8.0, -16.0]


# ============================================================================
# Rotational Dynamics Tests
# ============================================================================

def test_angular_velocity():
    """Test angular velocity update with angular acceleration"""
    node = AngularVelocityNode(0, 0)
    
    # ω = 5 rad/s, α = 2 rad/s², Δt = 3s -> ω' = 11 rad/s
    set_test_input(node, 0, 5.0)
    set_test_input(node, 1, 2.0)
    set_test_input(node, 2, 3.0)
    
    node.compute()
    
    result = node.values["new_omega"]
    assert not result.is_error()
    assert result.value == 11.0


def test_apply_rotation():
    """Test rotation angle update"""
    node = ApplyRotationNode(0, 0)
    
    # θ = 1.0 rad, ω = 0.5 rad/s, Δt = 4s -> θ' = 3.0 rad
    set_test_input(node, 0, 1.0)
    set_test_input(node, 1, 0.5)
    set_test_input(node, 2, 4.0)
    
    node.compute()
    
    result = node.values["new_angle"]
    assert not result.is_error()
    assert result.value == 3.0


def test_torque():
    """Test torque to angular acceleration conversion"""
    node = TorqueNode(0, 0)
    
    # τ = 20 N·m, I = 4 kg·m² -> α = 5 rad/s²
    set_test_input(node, 0, 20.0)
    set_test_input(node, 1, 4.0)
    
    node.compute()
    
    result = node.values["alpha"]
    assert not result.is_error()
    assert result.value == 5.0


def test_torque_zero_inertia():
    """Test that zero inertia produces an error"""
    node = TorqueNode(0, 0)
    
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 0.0)
    
    node.compute()
    
    result = node.values["alpha"]
    assert result.is_error()


def test_angular_momentum():
    """Test angular momentum calculation"""
    node = AngularMomentumNode(0, 0)
    
    # I = 3 kg·m², ω = 7 rad/s -> L = 21 kg·m²/s
    set_test_input(node, 0, 3.0)
    set_test_input(node, 1, 7.0)
    
    node.compute()
    
    result = node.values["angular_momentum"]
    assert not result.is_error()
    assert result.value == 21.0


# ============================================================================
# Advanced Motion Tests
# ============================================================================

def test_centripetal_force():
    """Test centripetal force calculation"""
    node = CentripetalForceNode(0, 0)
    
    # m = 2kg, v = 10 m/s, r = 5m -> F = 2 * 100 / 5 = 40 N
    set_test_input(node, 0, 2.0)
    set_test_input(node, 1, 10.0)
    set_test_input(node, 2, 5.0)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == 40.0


def test_centripetal_force_zero_radius():
    """Test that zero radius produces an error"""
    node = CentripetalForceNode(0, 0)
    
    set_test_input(node, 0, 2.0)
    set_test_input(node, 1, 10.0)
    set_test_input(node, 2, 0.0)
    
    node.compute()
    
    result = node.values["force"]
    assert result.is_error()


def test_projectile_velocity():
    """Test projectile velocity component calculation"""
    node = ProjectileVelocityNode(0, 0)
    
    # speed = 10 m/s, angle = 45° -> vx ≈ 7.07, vy ≈ 7.07
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 45.0)
    
    node.compute()
    
    result = node.values["velocity"]
    assert not result.is_error()
    assert abs(result.value[0] - 7.071) < 0.001
    assert abs(result.value[1] - 7.071) < 0.001


def test_projectile_velocity_vertical():
    """Test projectile velocity at 90 degrees (vertical)"""
    node = ProjectileVelocityNode(0, 0)
    
    # speed = 20 m/s, angle = 90° -> vx ≈ 0, vy = 20
    set_test_input(node, 0, 20.0)
    set_test_input(node, 1, 90.0)
    
    node.compute()
    
    result = node.values["velocity"]
    assert not result.is_error()
    assert abs(result.value[0]) < 0.001  # Should be ~0
    assert abs(result.value[1] - 20.0) < 0.001


def test_air_resistance_scalar():
    """Test air resistance with scalar velocity"""
    node = AirResistanceNode(0, 0)
    
    # v = 10 m/s, c = 0.1 -> F = -0.5 * 0.1 * 100 = -5 N
    set_test_input(node, 0, 10.0)
    set_test_input(node, 1, 0.1)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == -5.0


def test_air_resistance_negative_velocity():
    """Test air resistance with negative velocity"""
    node = AirResistanceNode(0, 0)
    
    # v = -10 m/s, c = 0.1 -> F = 5 N (opposite direction)
    set_test_input(node, 0, -10.0)
    set_test_input(node, 1, 0.1)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == 5.0


def test_air_resistance_vector():
    """Test air resistance with vector velocity"""
    node = AirResistanceNode(0, 0)
    
    # v = [3, 4] m/s (speed = 5), c = 0.2
    # F = -0.5 * 0.2 * 25 = -2.5
    # Force direction: [-2.5 * 3/5, -2.5 * 4/5] = [-1.5, -2.0]
    set_test_input(node, 0, [3.0, 4.0])
    set_test_input(node, 1, 0.2)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert abs(result.value[0] - (-1.5)) < 0.001
    assert abs(result.value[1] - (-2.0)) < 0.001


def test_air_resistance_zero_velocity():
    """Test air resistance with zero velocity"""
    node = AirResistanceNode(0, 0)
    
    set_test_input(node, 0, 0.0)
    set_test_input(node, 1, 0.1)
    
    node.compute()
    
    result = node.values["force"]
    assert not result.is_error()
    assert result.value == 0.0


# ============================================================================
# Code Generation Tests
# ============================================================================

def test_apply_force_code_generation():
    """Test that ApplyForceNode generates valid code"""
    node = ApplyForceNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "Apply Force" in code
    assert "F = ma" in code
    assert isinstance(code, str)
    assert len(variable_map) == 1  # Output variable registered


def test_kinetic_energy_code_generation():
    """Test that KineticEnergyNode generates valid code"""
    node = KineticEnergyNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "Kinetic Energy" in code
    assert "0.5" in code
    assert isinstance(code, str)
    assert len(variable_map) == 1


def test_spring_force_code_generation():
    """Test that SpringForceNode generates valid code"""
    node = SpringForceNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "Spring Force" in code
    assert isinstance(code, str)
    assert len(variable_map) == 1


def test_projectile_velocity_code_generation():
    """Test that ProjectileVelocityNode generates valid code"""
    node = ProjectileVelocityNode(0, 0)
    variable_map = {}
    
    code = node.generate_code(0, variable_map)
    
    assert "Projectile" in code
    assert "math.radians" in code
    assert "math.cos" in code
    assert "math.sin" in code
    assert isinstance(code, str)
    assert len(variable_map) == 1
