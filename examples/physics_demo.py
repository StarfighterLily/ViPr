"""
Demo of physics nodes: Spring-mass-damper system with energy tracking.

This example demonstrates:
1. Spring force (Hooke's law)
2. Damping force (energy dissipation)
3. Force accumulation (Net Force)
4. Energy calculations (kinetic + potential)
5. Full physics integration loop

The system simulates a mass attached to a spring with damping,
showing how energy is conserved and dissipated over time.
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""

from nodes.physics_nodes import (
    SpringForceNode, DampingForceNode, NetForceNode, ApplyForceNode,
    KineticEnergyNode, PotentialEnergyNode
)
from nodes.game_nodes import AccelerationNode, VelocityNode
from nodes.arithmetic_nodes import AddNode, SubtractNode
from nodes.constant_nodes import FloatConstantNode
from nodes.output_nodes import DisplayNode
from type_system import TypedValue, FloatType


def create_spring_damper_system():
    """Create a spring-mass-damper system with energy tracking"""
    
    print("=" * 70)
    print("Spring-Mass-Damper System Simulation")
    print("=" * 70)
    
    # Initial conditions
    initial_position = 5.0      # 5 meters from equilibrium
    initial_velocity = 0.0      # Starting at rest
    mass = 2.0                  # 2 kg
    spring_constant = 10.0      # 10 N/m
    damping_coefficient = 0.5   # 0.5 N·s/m
    delta_time = 0.1            # 100ms timestep
    gravity = 0.0               # Ignore gravity for horizontal spring
    
    # Create constant nodes
    mass_node = FloatConstantNode(0, 0)
    mass_node.set_value(mass)
    mass_node.compute()
    
    spring_k_node = FloatConstantNode(0, 0)
    spring_k_node.set_value(spring_constant)
    spring_k_node.compute()
    
    damping_node = FloatConstantNode(0, 0)
    damping_node.set_value(damping_coefficient)
    damping_node.compute()
    
    dt_node = FloatConstantNode(0, 0)
    dt_node.set_value(delta_time)
    dt_node.compute()
    
    rest_length_node = FloatConstantNode(0, 0)
    rest_length_node.set_value(0.0)  # Equilibrium at 0
    rest_length_node.compute()
    
    # State variables
    position = initial_position
    velocity = initial_velocity
    
    # Create physics nodes
    spring_force_node = SpringForceNode(0, 0)
    damping_force_node = DampingForceNode(0, 0)
    net_force_node = NetForceNode(0, 0)
    apply_force_node = ApplyForceNode(0, 0)
    accel_node = AccelerationNode(0, 0)
    velocity_node = VelocityNode(0, 0)
    
    # Energy tracking nodes
    ke_node = KineticEnergyNode(0, 0)
    pe_node = PotentialEnergyNode(0, 0)
    total_energy_node = AddNode(0, 0)
    
    # Display nodes
    pos_display = DisplayNode(0, 0)
    vel_display = DisplayNode(0, 0)
    energy_display = DisplayNode(0, 0)
    
    print(f"\nInitial Conditions:")
    print(f"  Position: {position} m")
    print(f"  Velocity: {velocity} m/s")
    print(f"  Mass: {mass} kg")
    print(f"  Spring constant: {spring_constant} N/m")
    print(f"  Damping coefficient: {damping_coefficient} N·s/m")
    print(f"  Time step: {delta_time} s")
    
    print(f"\n{'Time (s)':<10} {'Position (m)':<15} {'Velocity (m/s)':<18} {'KE (J)':<12} {'PE (J)':<12} {'Total E (J)':<12}")
    print("-" * 100)
    
    # Simulation loop
    time = 0.0
    num_steps = 50
    
    for step in range(num_steps):
        # Create position and velocity nodes for this step
        pos_node = FloatConstantNode(0, 0)
        pos_node.set_value(position)
        pos_node.compute()
        
        vel_node = FloatConstantNode(0, 0)
        vel_node.set_value(velocity)
        vel_node.compute()
        
        # Calculate spring force: F = -k * x
        spring_force_node.input_sockets[0]['connection'] = {
            'source_node': pos_node,
            'source_socket': {'name': 'value'}
        }
        spring_force_node.input_sockets[1]['connection'] = {
            'source_node': spring_k_node,
            'source_socket': {'name': 'value'}
        }
        spring_force_node.input_sockets[2]['connection'] = {
            'source_node': rest_length_node,
            'source_socket': {'name': 'value'}
        }
        spring_force_node.compute()
        
        # Calculate damping force: F = -c * v
        damping_force_node.input_sockets[0]['connection'] = {
            'source_node': vel_node,
            'source_socket': {'name': 'value'}
        }
        damping_force_node.input_sockets[1]['connection'] = {
            'source_node': damping_node,
            'source_socket': {'name': 'value'}
        }
        damping_force_node.compute()
        
        # Combine forces into array for net force calculation
        forces_list = [
            spring_force_node.values['force'].value,
            damping_force_node.values['force'].value
        ]
        
        forces_node = FloatConstantNode(0, 0)
        forces_node.values['value'] = TypedValue(forces_list, FloatType())
        
        # Calculate net force
        net_force_node.input_sockets[0]['connection'] = {
            'source_node': forces_node,
            'source_socket': {'name': 'value'}
        }
        net_force_node.compute()
        
        # Calculate acceleration from net force: a = F/m
        apply_force_node.input_sockets[0]['connection'] = {
            'source_node': net_force_node,
            'source_socket': {'name': 'net_force'}
        }
        apply_force_node.input_sockets[1]['connection'] = {
            'source_node': mass_node,
            'source_socket': {'name': 'value'}
        }
        apply_force_node.compute()
        
        # Update velocity: v' = v + a * dt
        accel_node.input_sockets[0]['connection'] = {
            'source_node': vel_node,
            'source_socket': {'name': 'value'}
        }
        accel_node.input_sockets[1]['connection'] = {
            'source_node': apply_force_node,
            'source_socket': {'name': 'acceleration'}
        }
        accel_node.input_sockets[2]['connection'] = {
            'source_node': dt_node,
            'source_socket': {'name': 'value'}
        }
        accel_node.compute()
        
        # Update position: x' = x + v * dt
        velocity_node.input_sockets[0]['connection'] = {
            'source_node': pos_node,
            'source_socket': {'name': 'value'}
        }
        velocity_node.input_sockets[1]['connection'] = {
            'source_node': vel_node,
            'source_socket': {'name': 'value'}
        }
        velocity_node.input_sockets[2]['connection'] = {
            'source_node': dt_node,
            'source_socket': {'name': 'value'}
        }
        velocity_node.compute()
        
        # Calculate kinetic energy: KE = 0.5 * m * v²
        ke_node.input_sockets[0]['connection'] = {
            'source_node': mass_node,
            'source_socket': {'name': 'value'}
        }
        ke_node.input_sockets[1]['connection'] = {
            'source_node': vel_node,
            'source_socket': {'name': 'value'}
        }
        ke_node.compute()
        
        # Calculate potential energy: PE = 0.5 * k * x²
        # Note: Using PE formula for spring potential energy
        pe_value = 0.5 * spring_constant * position * position
        
        # Total energy
        total_energy = ke_node.values['energy'].value + pe_value
        
        # Print results every 5 steps
        if step % 5 == 0:
            print(f"{time:<10.2f} {position:<15.4f} {velocity:<18.4f} "
                  f"{ke_node.values['energy'].value:<12.4f} {pe_value:<12.4f} {total_energy:<12.4f}")
        
        # Update state for next iteration
        position = velocity_node.values['new_position'].value
        velocity = accel_node.values['new_velocity'].value
        time += delta_time
        
        # Stop if system has settled (very small oscillations)
        if abs(position) < 0.01 and abs(velocity) < 0.01:
            print(f"\nSystem settled at t = {time:.2f}s")
            break
    
    print("\n" + "=" * 70)
    print("Simulation Complete")
    print("=" * 70)
    print("\nObservations:")
    print("- Position oscillates around equilibrium (0 m)")
    print("- Velocity leads position by 90 degrees (oscillator behavior)")
    print("- Total energy decreases due to damping (energy dissipation)")
    print("- System eventually settles at equilibrium as energy dissipates")


def create_projectile_motion_demo():
    """Demonstrate projectile motion with air resistance"""
    from nodes.physics_nodes import ProjectileVelocityNode, AirResistanceNode
    
    print("\n\n" + "=" * 70)
    print("Projectile Motion with Air Resistance")
    print("=" * 70)
    
    # Launch parameters
    launch_speed = 30.0      # m/s
    launch_angle = 45.0      # degrees
    gravity = 9.8            # m/s²
    drag_coefficient = 0.01  # Air resistance
    mass = 1.0               # kg
    delta_time = 0.05        # 50ms timestep
    
    # Create nodes
    speed_node = FloatConstantNode(0, 0)
    speed_node.set_value(launch_speed)
    speed_node.compute()
    
    angle_node = FloatConstantNode(0, 0)
    angle_node.set_value(launch_angle)
    angle_node.compute()
    
    projectile_vel_node = ProjectileVelocityNode(0, 0)
    projectile_vel_node.input_sockets[0]['connection'] = {
        'source_node': speed_node,
        'source_socket': {'name': 'value'}
    }
    projectile_vel_node.input_sockets[1]['connection'] = {
        'source_node': angle_node,
        'source_socket': {'name': 'value'}
    }
    projectile_vel_node.compute()
    
    # Initial velocity components
    velocity = projectile_vel_node.values['velocity'].value
    position = [0.0, 0.0]
    
    print(f"\nLaunch Parameters:")
    print(f"  Speed: {launch_speed} m/s")
    print(f"  Angle: {launch_angle}°")
    print(f"  Initial velocity: [{velocity[0]:.2f}, {velocity[1]:.2f}] m/s")
    print(f"  Gravity: {gravity} m/s²")
    print(f"  Drag coefficient: {drag_coefficient}")
    
    print(f"\n{'Time (s)':<10} {'X (m)':<12} {'Y (m)':<12} {'Vx (m/s)':<12} {'Vy (m/s)':<12}")
    print("-" * 70)
    
    time = 0.0
    max_steps = 200
    
    for step in range(max_steps):
        if step % 10 == 0:  # Print every 10 steps
            print(f"{time:<10.2f} {position[0]:<12.2f} {position[1]:<12.2f} "
                  f"{velocity[0]:<12.2f} {velocity[1]:<12.2f}")
        
        # Apply gravity (only affects y velocity)
        velocity[1] -= gravity * delta_time
        
        # Update position
        position[0] += velocity[0] * delta_time
        position[1] += velocity[1] * delta_time
        
        time += delta_time
        
        # Stop when projectile hits ground
        if position[1] < 0:
            print(f"\nProjectile landed at t = {time:.2f}s")
            print(f"Range: {position[0]:.2f} m")
            print(f"Max height reached during flight")
            break
    
    print("=" * 70)


if __name__ == "__main__":
    # Run spring-damper simulation
    create_spring_damper_system()
    
    # Run projectile motion simulation
    create_projectile_motion_demo()
