"""
Simple physics demo showcasing the new physics node suite.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import after path is set
from nodes.physics_nodes import (
    ApplyForceNode, NetForceNode, KineticEnergyNode, PotentialEnergyNode,
    MomentumNode, SpringForceNode, DampingForceNode,
    AngularVelocityNode, TorqueNode, ProjectileVelocityNode
)
from type_system import TypedValue, FloatType
from type_system import ArrayType



def set_input(node, index, value):
    """Helper to set input values"""
    class MockNode:
        def __init__(self, val):
            value_type = ArrayType() if isinstance(val, list) else FloatType()
            self.values = {"value": TypedValue(val, value_type)}
    
    mock_source = MockNode(value)
    node.input_sockets[index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


def demo_force_acceleration():
    """Demonstrate force to acceleration conversion"""
    print("=" * 60)
    print("Demo 1: Apply Force (F = ma)")
    print("=" * 60)
    
    node = ApplyForceNode(0, 0)
    
    # Apply 100N force to 5kg mass
    set_input(node, 0, 100.0)  # force
    set_input(node, 1, 5.0)    # mass
    
    node.compute()
    
    result = node.values["acceleration"]
    print(f"Force: 100 N")
    print(f"Mass: 5 kg")
    print(f"Acceleration: {result.value} m/s²")
    print(f"Expected: 20 m/s²")
    print()


def demo_kinetic_energy():
    """Demonstrate kinetic energy calculation"""
    print("=" * 60)
    print("Demo 2: Kinetic Energy (KE = 0.5 * m * v²)")
    print("=" * 60)
    
    node = KineticEnergyNode(0, 0)
    
    # 2kg object moving at 10 m/s
    set_input(node, 0, 2.0)   # mass
    set_input(node, 1, 10.0)  # velocity
    
    node.compute()
    
    result = node.values["energy"]
    print(f"Mass: 2 kg")
    print(f"Velocity: 10 m/s")
    print(f"Kinetic Energy: {result.value} J")
    print(f"Expected: 100 J")
    print()


def demo_spring_force():
    """Demonstrate spring force"""
    print("=" * 60)
    print("Demo 3: Spring Force (Hooke's Law: F = -k*x)")
    print("=" * 60)
    
    node = SpringForceNode(0, 0)
    
    # Spring with k=10 N/m, displaced 3m from rest
    set_input(node, 0, 3.0)   # displacement
    set_input(node, 1, 10.0)  # spring constant
    set_input(node, 2, 0.0)   # rest length
    
    node.compute()
    
    result = node.values["force"]
    print(f"Displacement: 3 m")
    print(f"Spring constant: 10 N/m")
    print(f"Spring Force: {result.value} N")
    print(f"Expected: -30 N (restoring force)")
    print()


def demo_projectile():
    """Demonstrate projectile velocity decomposition"""
    print("=" * 60)
    print("Demo 4: Projectile Velocity Components")
    print("=" * 60)
    
    node = ProjectileVelocityNode(0, 0)
    
    # Launch at 20 m/s at 45 degrees
    set_input(node, 0, 20.0)  # speed
    set_input(node, 1, 45.0)  # angle in degrees
    
    node.compute()
    
    result = node.values["velocity"]
    print(f"Launch speed: 20 m/s")
    print(f"Launch angle: 45°")
    print(f"Velocity components: [{result.value[0]:.2f}, {result.value[1]:.2f}] m/s")
    print(f"Expected: [14.14, 14.14] m/s (both equal at 45°)")
    print()


def demo_momentum():
    """Demonstrate momentum calculation"""
    print("=" * 60)
    print("Demo 5: Linear Momentum (p = m * v)")
    print("=" * 60)
    
    node = MomentumNode(0, 0)
    
    # 5kg object moving at 12 m/s
    set_input(node, 0, 5.0)   # mass
    set_input(node, 1, 12.0)  # velocity
    
    node.compute()
    
    result = node.values["momentum"]
    print(f"Mass: 5 kg")
    print(f"Velocity: 12 m/s")
    print(f"Momentum: {result.value} kg·m/s")
    print(f"Expected: 60 kg·m/s")
    print()


def demo_torque():
    """Demonstrate torque to angular acceleration"""
    print("=" * 60)
    print("Demo 6: Torque (α = τ / I)")
    print("=" * 60)
    
    node = TorqueNode(0, 0)
    
    # 50 N·m torque applied to object with I = 10 kg·m²
    set_input(node, 0, 50.0)  # torque
    set_input(node, 1, 10.0)  # moment of inertia
    
    node.compute()
    
    result = node.values["alpha"]
    print(f"Torque: 50 N·m")
    print(f"Moment of inertia: 10 kg·m²")
    print(f"Angular acceleration: {result.value} rad/s²")
    print(f"Expected: 5 rad/s²")
    print()


def demo_net_force():
    """Demonstrate net force calculation"""
    print("=" * 60)
    print("Demo 7: Net Force (sum of multiple forces)")
    print("=" * 60)
    
    node = NetForceNode(0, 0)
    
    # Multiple forces acting on an object
    forces = [10.0, -5.0, 8.0, -3.0]
    set_input(node, 0, forces)
    
    node.compute()
    
    result = node.values["net_force"]
    print(f"Individual forces: {forces} N")
    print(f"Net force: {result.value} N")
    print(f"Expected: 10 N")
    print()


if __name__ == "__main__":
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 12 + "ViPr Physics Nodes Demo" + " " * 23 + "║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    demo_force_acceleration()
    demo_kinetic_energy()
    demo_spring_force()
    demo_projectile()
    demo_momentum()
    demo_torque()
    demo_net_force()
    
    print("=" * 60)
    print("All physics nodes demonstrated successfully!")
    print("=" * 60)
    print("\nPhysics nodes available in ViPr:")
    print("  • Force-based: Apply Force, Net Force")
    print("  • Energy: Kinetic Energy, Potential Energy")
    print("  • Momentum: Momentum, Apply Impulse")
    print("  • Springs: Spring Force, Damping Force")
    print("  • Rotation: Angular Velocity, Apply Rotation, Torque, Angular Momentum")
    print("  • Advanced: Centripetal Force, Projectile Velocity, Air Resistance")
    print()
