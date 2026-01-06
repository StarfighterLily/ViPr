"""
Advanced physics nodes for force-based simulations, energy calculations, 
momentum, springs, and rotational dynamics.

These nodes complement the basic game physics nodes and provide more 
realistic physics simulation capabilities.
"""

from nodes.base import Node
from type_system import (
    IntType, FloatType, BoolType, ArrayType, TupleType, 
    TypedValue, create_error_value
)
import math


# ============================================================================
# Force-Based Physics Nodes
# ============================================================================

class ApplyForceNode(Node):
    """Calculate acceleration from force and mass: acceleration = force / mass"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Apply Force")
        self.add_input("force", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("mass", [FloatType(), IntType()])
        self.add_output("acceleration", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, force, mass = self.get_inputs_safely(0, 1, defaults=[0.0, 1.0])
        if error:
            self.values["acceleration"] = error
            return
        
        if mass == 0:
            self.values["acceleration"] = create_error_value("Mass cannot be zero", self)
            return
        
        if isinstance(force, (list, tuple)):
            acc = [f / mass for f in force]
            output_type = ArrayType() if isinstance(force, list) else TupleType()
            self.set_output_safely("acceleration", acc, output_type)
        else:
            acc = force / mass
            self.set_output_safely("acceleration", acc, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        force_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        mass_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1.0")
        
        output_var = f"force_accel_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Force (F = ma)\n"
        code += f"{indent}if isinstance({force_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [f / {mass_var} for f in {force_var}]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = {force_var} / {mass_var}\n"
        
        return code


class NetForceNode(Node):
    """Sum multiple forces into net force"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, "Net Force")
        self.add_input("forces", [ArrayType()])
        self.add_output("net_force", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, forces = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["net_force"] = error
            return
        
        if not forces:
            self.set_output_safely("net_force", 0.0, FloatType())
            return
        
        # Check if forces are vectors or scalars
        if isinstance(forces[0], (list, tuple)):
            # Vector forces - sum component-wise
            dim = len(forces[0])
            net = [0.0] * dim
            for force in forces:
                if not isinstance(force, (list, tuple)) or len(force) != dim:
                    self.values["net_force"] = create_error_value(
                        "All forces must be vectors of same dimension", self
                    )
                    return
                for i in range(dim):
                    net[i] += force[i]
            self.set_output_safely("net_force", net, ArrayType())
        else:
            # Scalar forces - simple sum
            net = sum(forces)
            self.set_output_safely("net_force", net, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        forces_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        
        output_var = f"net_force_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Calculate Net Force\n"
        code += f"{indent}if {forces_var} and isinstance({forces_var}[0], (list, tuple)):\n"
        code += f"{indent}    dim = len({forces_var}[0])\n"
        code += f"{indent}    {output_var} = [0.0] * dim\n"
        code += f"{indent}    for force in {forces_var}:\n"
        code += f"{indent}        for i in range(dim):\n"
        code += f"{indent}            {output_var}[i] += force[i]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = sum({forces_var}) if {forces_var} else 0.0\n"
        
        return code


# ============================================================================
# Energy Nodes
# ============================================================================

class KineticEnergyNode(Node):
    """Calculate kinetic energy: KE = 0.5 * mass * velocity^2"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, "Kinetic Energy")
        self.add_input("mass", [FloatType(), IntType()])
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_output("energy", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, mass, velocity = self.get_inputs_safely(0, 1, defaults=[1.0, 0.0])
        if error:
            self.values["energy"] = error
            return
        
        if isinstance(velocity, (list, tuple)):
            # For vector velocity, use magnitude squared
            v_squared = sum(v * v for v in velocity)
        else:
            v_squared = velocity * velocity
        
        ke = 0.5 * mass * v_squared
        self.set_output_safely("energy", ke, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        mass_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1.0")
        vel_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        
        output_var = f"kinetic_energy_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Kinetic Energy: KE = 0.5 * m * v^2\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)):\n"
        code += f"{indent}    v_squared = sum(v * v for v in {vel_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    v_squared = {vel_var} * {vel_var}\n"
        code += f"{indent}{output_var} = 0.5 * {mass_var} * v_squared\n"
        
        return code


class PotentialEnergyNode(Node):
    """Calculate gravitational potential energy: PE = mass * gravity * height"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 120, "Potential Energy")
        self.add_input("mass", [FloatType(), IntType()])
        self.add_input("gravity", [FloatType(), IntType()])
        self.add_input("height", [FloatType(), IntType()])
        self.add_output("energy", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, mass, gravity, height = self.get_inputs_safely(0, 1, 2, defaults=[1.0, 9.8, 0.0])
        if error:
            self.values["energy"] = error
            return
        
        pe = mass * gravity * height
        self.set_output_safely("energy", pe, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        mass_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1.0")
        grav_var = variable_map.get(self.input_sockets[1].get('connected_to'), "9.8")
        height_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.0")
        
        output_var = f"potential_energy_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Potential Energy: PE = mgh\n"
        code += f"{indent}{output_var} = {mass_var} * {grav_var} * {height_var}\n"
        
        return code


# ============================================================================
# Momentum Nodes
# ============================================================================

class MomentumNode(Node):
    """Calculate linear momentum: p = mass * velocity"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, "Momentum")
        self.add_input("mass", [FloatType(), IntType()])
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_output("momentum", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, mass, velocity = self.get_inputs_safely(0, 1, defaults=[1.0, 0.0])
        if error:
            self.values["momentum"] = error
            return
        
        if isinstance(velocity, (list, tuple)):
            momentum = [mass * v for v in velocity]
            output_type = ArrayType() if isinstance(velocity, list) else TupleType()
            self.set_output_safely("momentum", momentum, output_type)
        else:
            momentum = mass * velocity
            self.set_output_safely("momentum", momentum, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        mass_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1.0")
        vel_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        
        output_var = f"momentum_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Momentum: p = mv\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [{mass_var} * v for v in {vel_var}]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = {mass_var} * {vel_var}\n"
        
        return code


class ImpulseNode(Node):
    """Apply impulse to change velocity: delta_v = impulse / mass"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, "Apply Impulse")
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("impulse", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("mass", [FloatType(), IntType()])
        self.add_output("new_velocity", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vel, impulse, mass = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 1.0])
        if error:
            self.values["new_velocity"] = error
            return
        
        if mass == 0:
            self.values["new_velocity"] = create_error_value("Mass cannot be zero", self)
            return
        
        if isinstance(vel, (list, tuple)) and isinstance(impulse, (list, tuple)):
            if len(vel) != len(impulse):
                self.values["new_velocity"] = create_error_value(
                    "Velocity and impulse dimensions must match", self
                )
                return
            new_vel = [v + (j / mass) for v, j in zip(vel, impulse)]
            output_type = ArrayType() if isinstance(vel, list) else TupleType()
            self.set_output_safely("new_velocity", new_vel, output_type)
        else:
            new_vel = vel + (impulse / mass)
            self.set_output_safely("new_velocity", new_vel, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vel_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        impulse_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        mass_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"impulse_vel_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Impulse: Δv = J/m\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)) and isinstance({impulse_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [v + (j / {mass_var}) for v, j in zip({vel_var}, {impulse_var})]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = {vel_var} + ({impulse_var} / {mass_var})\n"
        
        return code


# ============================================================================
# Spring and Damping Nodes
# ============================================================================

class SpringForceNode(Node):
    """Calculate spring force: F = -k * displacement (Hooke's Law)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 120, "Spring Force")
        self.add_input("displacement", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("spring_constant", [FloatType(), IntType()])
        self.add_input("rest_length", [FloatType(), IntType()])
        self.add_output("force", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, displacement, k, rest = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 1.0, 0.0])
        if error:
            self.values["force"] = error
            return
        
        if isinstance(displacement, (list, tuple)):
            # For vector displacement
            force = [-k * (d - rest) for d in displacement]
            output_type = ArrayType() if isinstance(displacement, list) else TupleType()
            self.set_output_safely("force", force, output_type)
        else:
            force = -k * (displacement - rest)
            self.set_output_safely("force", force, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        disp_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        k_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1.0")
        rest_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.0")
        
        output_var = f"spring_force_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Spring Force: F = -k(x - x0)\n"
        code += f"{indent}if isinstance({disp_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [-{k_var} * (d - {rest_var}) for d in {disp_var}]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = -{k_var} * ({disp_var} - {rest_var})\n"
        
        return code


class DampingForceNode(Node):
    """Calculate damping force: F = -damping_coefficient * velocity"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 100, "Damping Force")
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("damping", [FloatType(), IntType()])
        self.add_output("force", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, velocity, damping = self.get_inputs_safely(0, 1, defaults=[0.0, 0.1])
        if error:
            self.values["force"] = error
            return
        
        if isinstance(velocity, (list, tuple)):
            force = [-damping * v for v in velocity]
            output_type = ArrayType() if isinstance(velocity, list) else TupleType()
            self.set_output_safely("force", force, output_type)
        else:
            force = -damping * velocity
            self.set_output_safely("force", force, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vel_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        damp_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.1")
        
        output_var = f"damping_force_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Damping Force: F = -cv\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [-{damp_var} * v for v in {vel_var}]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = -{damp_var} * {vel_var}\n"
        
        return code


# ============================================================================
# Rotational Dynamics Nodes
# ============================================================================

class AngularVelocityNode(Node):
    """Apply angular acceleration: new_omega = omega + alpha * dt"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 190, 120, "Angular Velocity")
        self.add_input("omega", [FloatType(), IntType()])
        self.add_input("alpha", [FloatType(), IntType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("new_omega", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, omega, alpha, dt = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 1.0])
        if error:
            self.values["new_omega"] = error
            return
        
        new_omega = omega + alpha * dt
        self.set_output_safely("new_omega", new_omega, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        omega_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        alpha_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        dt_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"angular_vel_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Angular Velocity: ω = ω + α·Δt\n"
        code += f"{indent}{output_var} = {omega_var} + {alpha_var} * {dt_var}\n"
        
        return code


class ApplyRotationNode(Node):
    """Apply angular velocity to angle: new_angle = angle + omega * dt"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 100, "Apply Rotation")
        self.add_input("angle", [FloatType(), IntType()])
        self.add_input("omega", [FloatType(), IntType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("new_angle", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, angle, omega, dt = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 1.0])
        if error:
            self.values["new_angle"] = error
            return
        
        new_angle = angle + omega * dt
        self.set_output_safely("new_angle", new_angle, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        angle_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        omega_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        dt_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"rotation_angle_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Rotation: θ = θ + ω·Δt\n"
        code += f"{indent}{output_var} = {angle_var} + {omega_var} * {dt_var}\n"
        
        return code


class TorqueNode(Node):
    """Calculate angular acceleration from torque: alpha = torque / moment_of_inertia"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 170, 100, "Torque")
        self.add_input("torque", [FloatType(), IntType()])
        self.add_input("inertia", [FloatType(), IntType()])
        self.add_output("alpha", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, torque, inertia = self.get_inputs_safely(0, 1, defaults=[0.0, 1.0])
        if error:
            self.values["alpha"] = error
            return
        
        if inertia == 0:
            self.values["alpha"] = create_error_value("Moment of inertia cannot be zero", self)
            return
        
        alpha = torque / inertia
        self.set_output_safely("alpha", alpha, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        torque_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        inertia_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1.0")
        
        output_var = f"angular_accel_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Torque: α = τ/I\n"
        code += f"{indent}{output_var} = {torque_var} / {inertia_var}\n"
        
        return code


class AngularMomentumNode(Node):
    """Calculate angular momentum: L = I * omega"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Angular Momentum")
        self.add_input("inertia", [FloatType(), IntType()])
        self.add_input("omega", [FloatType(), IntType()])
        self.add_output("angular_momentum", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, inertia, omega = self.get_inputs_safely(0, 1, defaults=[1.0, 0.0])
        if error:
            self.values["angular_momentum"] = error
            return
        
        L = inertia * omega
        self.set_output_safely("angular_momentum", L, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        inertia_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1.0")
        omega_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        
        output_var = f"ang_momentum_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Angular Momentum: L = Iω\n"
        code += f"{indent}{output_var} = {inertia_var} * {omega_var}\n"
        
        return code


# ============================================================================
# Advanced Motion Nodes
# ============================================================================

class CentripetalForceNode(Node):
    """Calculate centripetal force: F = m * v^2 / r"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, "Centripetal Force")
        self.add_input("mass", [FloatType(), IntType()])
        self.add_input("velocity", [FloatType(), IntType()])
        self.add_input("radius", [FloatType(), IntType()])
        self.add_output("force", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, mass, velocity, radius = self.get_inputs_safely(0, 1, 2, defaults=[1.0, 0.0, 1.0])
        if error:
            self.values["force"] = error
            return
        
        if radius == 0:
            self.values["force"] = create_error_value("Radius cannot be zero", self)
            return
        
        force = mass * velocity * velocity / radius
        self.set_output_safely("force", force, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        mass_var = variable_map.get(self.input_sockets[0].get('connected_to'), "1.0")
        vel_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        radius_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"centripetal_force_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Centripetal Force: F = mv²/r\n"
        code += f"{indent}{output_var} = {mass_var} * {vel_var} * {vel_var} / {radius_var}\n"
        
        return code


class ProjectileVelocityNode(Node):
    """Calculate initial velocity components for projectile motion"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Projectile Velocity")
        self.add_input("speed", [FloatType(), IntType()])
        self.add_input("angle_deg", [FloatType(), IntType()])
        self.add_output("velocity", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, speed, angle_deg = self.get_inputs_safely(0, 1, defaults=[0.0, 45.0])
        if error:
            self.values["velocity"] = error
            return
        
        angle_rad = math.radians(angle_deg)
        vx = speed * math.cos(angle_rad)
        vy = speed * math.sin(angle_rad)
        
        self.set_output_safely("velocity", [vx, vy], ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        speed_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        angle_var = variable_map.get(self.input_sockets[1].get('connected_to'), "45.0")
        
        output_var = f"projectile_vel_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Projectile Velocity Components\n"
        code += f"{indent}import math\n"
        code += f"{indent}angle_rad = math.radians({angle_var})\n"
        code += f"{indent}{output_var} = [{speed_var} * math.cos(angle_rad), {speed_var} * math.sin(angle_rad)]\n"
        
        return code


class AirResistanceNode(Node):
    """Calculate air resistance force: F = -0.5 * drag_coefficient * velocity^2"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Air Resistance")
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("drag_coef", [FloatType(), IntType()])
        self.add_output("force", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, velocity, drag = self.get_inputs_safely(0, 1, defaults=[0.0, 0.1])
        if error:
            self.values["force"] = error
            return
        
        if isinstance(velocity, (list, tuple)):
            # For vector velocity, apply drag in opposite direction
            speed = math.sqrt(sum(v * v for v in velocity))
            if speed > 0:
                drag_mag = -0.5 * drag * speed * speed
                force = [drag_mag * v / speed for v in velocity]
            else:
                force = [0.0] * len(velocity)
            output_type = ArrayType() if isinstance(velocity, list) else TupleType()
            self.set_output_safely("force", force, output_type)
        else:
            # Scalar: opposite to velocity direction
            if velocity != 0:
                force = -0.5 * drag * velocity * abs(velocity)
            else:
                force = 0.0
            self.set_output_safely("force", force, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vel_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        drag_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.1")
        
        output_var = f"air_resistance_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Air Resistance: F = -0.5·c·v²\n"
        code += f"{indent}import math\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)):\n"
        code += f"{indent}    speed = math.sqrt(sum(v * v for v in {vel_var}))\n"
        code += f"{indent}    if speed > 0:\n"
        code += f"{indent}        drag_mag = -0.5 * {drag_var} * speed * speed\n"
        code += f"{indent}        {output_var} = [drag_mag * v / speed for v in {vel_var}]\n"
        code += f"{indent}    else:\n"
        code += f"{indent}        {output_var} = [0.0] * len({vel_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = -0.5 * {drag_var} * {vel_var} * abs({vel_var}) if {vel_var} != 0 else 0.0\n"
        
        return code
