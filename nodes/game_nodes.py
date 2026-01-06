"""
Game-related nodes for physics, collision detection, and sprite rendering.
Provides building blocks for creating 2D games in ViPr.
"""

from nodes.base import Node
from type_system import (
    IntType, FloatType, BoolType, ArrayType, DictType, TupleType, 
    ImageType, StringType, AnyType, TypedValue, create_error_value
)
import math


# ============================================================================
# Physics Nodes
# ============================================================================

class VelocityNode(Node):
    """Apply velocity to position: new_position = position + velocity * delta_time"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, "Apply Velocity")
        self.add_input("position", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("new_position", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, pos, vel, dt = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 1.0])
        if error:
            self.values["new_position"] = error
            return
        
        # Handle scalar and vector positions
        if isinstance(pos, (list, tuple)) and isinstance(vel, (list, tuple)):
            if len(pos) != len(vel):
                self.values["new_position"] = create_error_value(
                    "Position and velocity dimensions must match", self
                )
                return
            new_pos = [p + v * dt for p, v in zip(pos, vel)]
            output_type = ArrayType() if isinstance(pos, list) else TupleType()
            self.set_output_safely("new_position", new_pos, output_type)
        else:
            # Scalar case
            new_pos = pos + vel * dt
            self.set_output_safely("new_position", new_pos, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        pos_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        vel_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        dt_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"velocity_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Velocity\n"
        code += f"{indent}if isinstance({pos_var}, (list, tuple)) and isinstance({vel_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [p + v * {dt_var} for p, v in zip({pos_var}, {vel_var})]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = {pos_var} + {vel_var} * {dt_var}\n"
        
        return code


class AccelerationNode(Node):
    """Apply acceleration to velocity: new_velocity = velocity + acceleration * delta_time"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, "Apply Acceleration")
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("acceleration", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("new_velocity", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vel, acc, dt = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 1.0])
        if error:
            self.values["new_velocity"] = error
            return
        
        # Handle scalar and vector velocities
        if isinstance(vel, (list, tuple)) and isinstance(acc, (list, tuple)):
            if len(vel) != len(acc):
                self.values["new_velocity"] = create_error_value(
                    "Velocity and acceleration dimensions must match", self
                )
                return
            new_vel = [v + a * dt for v, a in zip(vel, acc)]
            output_type = ArrayType() if isinstance(vel, list) else TupleType()
            self.set_output_safely("new_velocity", new_vel, output_type)
        else:
            # Scalar case
            new_vel = vel + acc * dt
            self.set_output_safely("new_velocity", new_vel, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vel_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        acc_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        dt_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"accel_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Acceleration\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)) and isinstance({acc_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [v + a * {dt_var} for v, a in zip({vel_var}, {acc_var})]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = {vel_var} + {acc_var} * {dt_var}\n"
        
        return code


class GravityNode(Node):
    """Apply gravitational acceleration (downward force)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Gravity")
        self.add_input("velocity_y", [FloatType(), IntType()])
        self.add_input("gravity", [FloatType(), IntType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("new_velocity_y", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vel_y, gravity, dt = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 9.8, 1.0])
        if error:
            self.values["new_velocity_y"] = error
            return
        
        new_vel_y = vel_y + gravity * dt
        self.set_output_safely("new_velocity_y", new_vel_y, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vel_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        grav_var = variable_map.get(self.input_sockets[1].get('connected_to'), "9.8")
        dt_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"gravity_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Gravity\n"
        code += f"{indent}{output_var} = {vel_var} + {grav_var} * {dt_var}\n"
        
        return code


class FrictionNode(Node):
    """Apply friction to velocity: new_velocity = velocity * (1 - friction * delta_time)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, "Apply Friction")
        self.add_input("velocity", [FloatType(), IntType(), ArrayType(), TupleType()])
        self.add_input("friction", [FloatType(), IntType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("new_velocity", [FloatType(), ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vel, friction, dt = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.1, 1.0])
        if error:
            self.values["new_velocity"] = error
            return
        
        # Clamp friction to prevent negative velocities
        damping = max(0.0, min(1.0, 1.0 - friction * dt))
        
        if isinstance(vel, (list, tuple)):
            new_vel = [v * damping for v in vel]
            output_type = ArrayType() if isinstance(vel, list) else TupleType()
            self.set_output_safely("new_velocity", new_vel, output_type)
        else:
            new_vel = vel * damping
            self.set_output_safely("new_velocity", new_vel, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vel_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        friction_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.1")
        dt_var = variable_map.get(self.input_sockets[2].get('connected_to'), "1.0")
        
        output_var = f"friction_result_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Apply Friction\n"
        code += f"{indent}damping = max(0.0, min(1.0, 1.0 - {friction_var} * {dt_var}))\n"
        code += f"{indent}if isinstance({vel_var}, (list, tuple)):\n"
        code += f"{indent}    {output_var} = [v * damping for v in {vel_var}]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = {vel_var} * damping\n"
        
        return code


class Vector2DNode(Node):
    """Create a 2D vector from x and y components"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, "Vector2D")
        self.add_input("x", [FloatType(), IntType()])
        self.add_input("y", [FloatType(), IntType()])
        self.add_output("vector", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x, y = self.get_inputs_safely(0, 1, defaults=[0.0, 0.0])
        if error:
            self.values["vector"] = error
            return
        
        self.set_output_safely("vector", [x, y], ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        
        output_var = f"vector2d_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = [{x_var}, {y_var}]\n"
        
        return code


class VectorMagnitudeNode(Node):
    """Calculate the magnitude (length) of a vector"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, "Vector Magnitude")
        self.add_input("vector", [ArrayType(), TupleType()])
        self.add_output("magnitude", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vec = self.get_inputs_safely(0, defaults=[[0.0, 0.0]])
        if error:
            self.values["magnitude"] = error
            return
        
        if not isinstance(vec, (list, tuple)) or len(vec) == 0:
            self.values["magnitude"] = create_error_value("Invalid vector", self)
            return
        
        mag = math.sqrt(sum(v ** 2 for v in vec))
        self.set_output_safely("magnitude", mag, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vec_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[0.0, 0.0]")
        
        output_var = f"magnitude_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}import math\n"
        code += f"{indent}{output_var} = math.sqrt(sum(v ** 2 for v in {vec_var}))\n"
        
        return code


class VectorNormalizeNode(Node):
    """Normalize a vector to unit length"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, "Normalize Vector")
        self.add_input("vector", [ArrayType(), TupleType()])
        self.add_output("normalized", [ArrayType(), TupleType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vec = self.get_inputs_safely(0, defaults=[[1.0, 0.0]])
        if error:
            self.values["normalized"] = error
            return
        
        if not isinstance(vec, (list, tuple)) or len(vec) == 0:
            self.values["normalized"] = create_error_value("Invalid vector", self)
            return
        
        mag = math.sqrt(sum(v ** 2 for v in vec))
        
        if mag < 1e-10:  # Avoid division by zero
            normalized = [0.0] * len(vec)
        else:
            normalized = [v / mag for v in vec]
        
        output_type = ArrayType() if isinstance(vec, list) else TupleType()
        self.set_output_safely("normalized", normalized, output_type)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vec_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[1.0, 0.0]")
        
        output_var = f"normalized_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}import math\n"
        code += f"{indent}mag = math.sqrt(sum(v ** 2 for v in {vec_var}))\n"
        code += f"{indent}if mag < 1e-10:\n"
        code += f"{indent}    {output_var} = [0.0] * len({vec_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = [v / mag for v in {vec_var}]\n"
        
        return code


class VectorDotProductNode(Node):
    """Calculate dot product of two vectors"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, "Dot Product")
        self.add_input("vector_a", [ArrayType(), TupleType()])
        self.add_input("vector_b", [ArrayType(), TupleType()])
        self.add_output("dot_product", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, vec_a, vec_b = self.get_inputs_safely(0, 1, defaults=[[1.0, 0.0], [0.0, 1.0]])
        if error:
            self.values["dot_product"] = error
            return
        
        if not isinstance(vec_a, (list, tuple)) or not isinstance(vec_b, (list, tuple)):
            self.values["dot_product"] = create_error_value("Both inputs must be vectors", self)
            return
        
        if len(vec_a) != len(vec_b):
            self.values["dot_product"] = create_error_value("Vectors must have same dimensions", self)
            return
        
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        self.set_output_safely("dot_product", dot, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        vec_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[1.0, 0.0]")
        vec_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[0.0, 1.0]")
        
        output_var = f"dot_product_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = sum(a * b for a, b in zip({vec_a_var}, {vec_b_var}))\n"
        
        return code


# ============================================================================
# Collision Detection Nodes
# ============================================================================

class AABBCollisionNode(Node):
    """Axis-Aligned Bounding Box collision detection"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, "AABB Collision")
        self.add_input("x1", [FloatType(), IntType()])
        self.add_input("y1", [FloatType(), IntType()])
        self.add_input("w1", [FloatType(), IntType()])
        self.add_input("h1", [FloatType(), IntType()])
        self.add_input("x2", [FloatType(), IntType()])
        self.add_input("y2", [FloatType(), IntType()])
        self.add_input("w2", [FloatType(), IntType()])
        self.add_input("h2", [FloatType(), IntType()])
        self.add_output("colliding", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x1, y1, w1, h1, x2, y2, w2, h2 = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, 6, 7,
            defaults=[0.0, 0.0, 10.0, 10.0, 0.0, 0.0, 10.0, 10.0]
        )
        if error:
            self.values["colliding"] = error
            return
        
        # AABB collision: rectangles overlap if:
        # x1 < x2 + w2 AND x1 + w1 > x2 AND y1 < y2 + h2 AND y1 + h1 > y2
        colliding = (x1 < x2 + w2 and x1 + w1 > x2 and
                    y1 < y2 + h2 and y1 + h1 > y2)
        
        self.set_output_safely("colliding", colliding, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y1_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        w1_var = variable_map.get(self.input_sockets[2].get('connected_to'), "10.0")
        h1_var = variable_map.get(self.input_sockets[3].get('connected_to'), "10.0")
        x2_var = variable_map.get(self.input_sockets[4].get('connected_to'), "0.0")
        y2_var = variable_map.get(self.input_sockets[5].get('connected_to'), "0.0")
        w2_var = variable_map.get(self.input_sockets[6].get('connected_to'), "10.0")
        h2_var = variable_map.get(self.input_sockets[7].get('connected_to'), "10.0")
        
        output_var = f"aabb_collision_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# AABB Collision Detection\n"
        code += f"{indent}{output_var} = ({x1_var} < {x2_var} + {w2_var} and "
        code += f"{x1_var} + {w1_var} > {x2_var} and "
        code += f"{y1_var} < {y2_var} + {h2_var} and "
        code += f"{y1_var} + {h1_var} > {y2_var})\n"
        
        return code


class CircleCollisionNode(Node):
    """Circle-circle collision detection"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, "Circle Collision")
        self.add_input("x1", [FloatType(), IntType()])
        self.add_input("y1", [FloatType(), IntType()])
        self.add_input("r1", [FloatType(), IntType()])
        self.add_input("x2", [FloatType(), IntType()])
        self.add_input("y2", [FloatType(), IntType()])
        self.add_input("r2", [FloatType(), IntType()])
        self.add_output("colliding", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x1, y1, r1, x2, y2, r2 = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5,
            defaults=[0.0, 0.0, 5.0, 0.0, 0.0, 5.0]
        )
        if error:
            self.values["colliding"] = error
            return
        
        # Distance between centers
        dx = x2 - x1
        dy = y2 - y1
        dist_sq = dx * dx + dy * dy
        
        # Collision if distance < sum of radii
        radius_sum = r1 + r2
        colliding = dist_sq < radius_sum * radius_sum
        
        self.set_output_safely("colliding", colliding, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y1_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        r1_var = variable_map.get(self.input_sockets[2].get('connected_to'), "5.0")
        x2_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.0")
        y2_var = variable_map.get(self.input_sockets[4].get('connected_to'), "0.0")
        r2_var = variable_map.get(self.input_sockets[5].get('connected_to'), "5.0")
        
        output_var = f"circle_collision_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}# Circle Collision Detection\n"
        code += f"{indent}dx = {x2_var} - {x1_var}\n"
        code += f"{indent}dy = {y2_var} - {y1_var}\n"
        code += f"{indent}dist_sq = dx * dx + dy * dy\n"
        code += f"{indent}radius_sum = {r1_var} + {r2_var}\n"
        code += f"{indent}{output_var} = dist_sq < radius_sum * radius_sum\n"
        
        return code


class PointInRectNode(Node):
    """Check if a point is inside a rectangle"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, "Point In Rect")
        self.add_input("point_x", [FloatType(), IntType()])
        self.add_input("point_y", [FloatType(), IntType()])
        self.add_input("rect_x", [FloatType(), IntType()])
        self.add_input("rect_y", [FloatType(), IntType()])
        self.add_input("rect_w", [FloatType(), IntType()])
        self.add_input("rect_h", [FloatType(), IntType()])
        self.add_output("inside", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, px, py, rx, ry, rw, rh = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5,
            defaults=[0.0, 0.0, 0.0, 0.0, 10.0, 10.0]
        )
        if error:
            self.values["inside"] = error
            return
        
        inside = (rx <= px <= rx + rw) and (ry <= py <= ry + rh)
        self.set_output_safely("inside", inside, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        px_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        py_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        rx_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.0")
        ry_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.0")
        rw_var = variable_map.get(self.input_sockets[4].get('connected_to'), "10.0")
        rh_var = variable_map.get(self.input_sockets[5].get('connected_to'), "10.0")
        
        output_var = f"point_in_rect_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = ({rx_var} <= {px_var} <= {rx_var} + {rw_var}) and "
        code += f"({ry_var} <= {py_var} <= {ry_var} + {rh_var})\n"
        
        return code


class PointInCircleNode(Node):
    """Check if a point is inside a circle"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, "Point In Circle")
        self.add_input("point_x", [FloatType(), IntType()])
        self.add_input("point_y", [FloatType(), IntType()])
        self.add_input("circle_x", [FloatType(), IntType()])
        self.add_input("circle_y", [FloatType(), IntType()])
        self.add_input("radius", [FloatType(), IntType()])
        self.add_output("inside", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, px, py, cx, cy, r = self.get_inputs_safely(
            0, 1, 2, 3, 4,
            defaults=[0.0, 0.0, 0.0, 0.0, 5.0]
        )
        if error:
            self.values["inside"] = error
            return
        
        dx = px - cx
        dy = py - cy
        dist_sq = dx * dx + dy * dy
        inside = dist_sq <= r * r
        
        self.set_output_safely("inside", inside, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        px_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        py_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        cx_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.0")
        cy_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.0")
        r_var = variable_map.get(self.input_sockets[4].get('connected_to'), "5.0")
        
        output_var = f"point_in_circle_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}dx = {px_var} - {cx_var}\n"
        code += f"{indent}dy = {py_var} - {cy_var}\n"
        code += f"{indent}dist_sq = dx * dx + dy * dy\n"
        code += f"{indent}{output_var} = dist_sq <= {r_var} * {r_var}\n"
        
        return code


class DistanceNode(Node):
    """Calculate distance between two points"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 120, "Distance")
        self.add_input("x1", [FloatType(), IntType()])
        self.add_input("y1", [FloatType(), IntType()])
        self.add_input("x2", [FloatType(), IntType()])
        self.add_input("y2", [FloatType(), IntType()])
        self.add_output("distance", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x1, y1, x2, y2 = self.get_inputs_safely(
            0, 1, 2, 3,
            defaults=[0.0, 0.0, 0.0, 0.0]
        )
        if error:
            self.values["distance"] = error
            return
        
        dx = x2 - x1
        dy = y2 - y1
        distance = math.sqrt(dx * dx + dy * dy)
        
        self.set_output_safely("distance", distance, FloatType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y1_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        x2_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.0")
        y2_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.0")
        
        output_var = f"distance_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}import math\n"
        code += f"{indent}dx = {x2_var} - {x1_var}\n"
        code += f"{indent}dy = {y2_var} - {y1_var}\n"
        code += f"{indent}{output_var} = math.sqrt(dx * dx + dy * dy)\n"
        
        return code


# ============================================================================
# Sprite/Entity Structure Nodes
# ============================================================================

class RectNode(Node):
    """Create a rectangle structure (dict with x, y, width, height)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 120, "Rectangle")
        self.add_input("x", [FloatType(), IntType()])
        self.add_input("y", [FloatType(), IntType()])
        self.add_input("width", [FloatType(), IntType()])
        self.add_input("height", [FloatType(), IntType()])
        self.add_output("rect", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x, y, w, h = self.get_inputs_safely(0, 1, 2, 3, defaults=[0.0, 0.0, 10.0, 10.0])
        if error:
            self.values["rect"] = error
            return
        
        rect = {"x": x, "y": y, "width": w, "height": h}
        self.set_output_safely("rect", rect, DictType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        w_var = variable_map.get(self.input_sockets[2].get('connected_to'), "10.0")
        h_var = variable_map.get(self.input_sockets[3].get('connected_to'), "10.0")
        
        output_var = f"rect_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = {{'x': {x_var}, 'y': {y_var}, 'width': {w_var}, 'height': {h_var}}}\n"
        
        return code


class CircleNode(Node):
    """Create a circle structure (dict with x, y, radius)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, "Circle")
        self.add_input("x", [FloatType(), IntType()])
        self.add_input("y", [FloatType(), IntType()])
        self.add_input("radius", [FloatType(), IntType()])
        self.add_output("circle", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x, y, r = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 5.0])
        if error:
            self.values["circle"] = error
            return
        
        circle = {"x": x, "y": y, "radius": r}
        self.set_output_safely("circle", circle, DictType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        r_var = variable_map.get(self.input_sockets[2].get('connected_to'), "5.0")
        
        output_var = f"circle_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = {{'x': {x_var}, 'y': {y_var}, 'radius': {r_var}}}\n"
        
        return code


class SpriteNode(Node):
    """Create a sprite entity with position, velocity, and optional image"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 160, "Sprite")
        self.add_input("x", [FloatType(), IntType()])
        self.add_input("y", [FloatType(), IntType()])
        self.add_input("velocity_x", [FloatType(), IntType()])
        self.add_input("velocity_y", [FloatType(), IntType()])
        self.add_input("width", [FloatType(), IntType()])
        self.add_input("height", [FloatType(), IntType()])
        self.add_input("image", [ImageType(), StringType(), AnyType()])
        self.add_output("sprite", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        error, x, y, vx, vy, w, h = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5,
            defaults=[0.0, 0.0, 0.0, 0.0, 32.0, 32.0]
        )
        if error:
            self.values["sprite"] = error
            return
        
        # Get optional image
        image_val = self._get_input_value(6)
        image = image_val.value if image_val and not image_val.is_error() else None
        
        sprite = {
            "x": x,
            "y": y,
            "velocity_x": vx,
            "velocity_y": vy,
            "width": w,
            "height": h,
            "image": image
        }
        self.set_output_safely("sprite", sprite, DictType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        x_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0.0")
        y_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        vx_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.0")
        vy_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.0")
        w_var = variable_map.get(self.input_sockets[4].get('connected_to'), "32.0")
        h_var = variable_map.get(self.input_sockets[5].get('connected_to'), "32.0")
        img_var = variable_map.get(self.input_sockets[6].get('connected_to'), "None")
        
        output_var = f"sprite_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = {{\n"
        code += f"{indent}    'x': {x_var}, 'y': {y_var},\n"
        code += f"{indent}    'velocity_x': {vx_var}, 'velocity_y': {vy_var},\n"
        code += f"{indent}    'width': {w_var}, 'height': {h_var},\n"
        code += f"{indent}    'image': {img_var}\n"
        code += f"{indent}}}\n"
        
        return code


class UpdateSpritePositionNode(Node):
    """Update sprite position based on velocity and delta time"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, "Update Sprite Pos")
        self.add_input("sprite", [DictType()])
        self.add_input("delta_time", [FloatType(), IntType()])
        self.add_output("updated_sprite", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        error, sprite, dt = self.get_inputs_safely(0, 1, defaults=[{}, 1.0])
        if error:
            self.values["updated_sprite"] = error
            return
        
        if not isinstance(sprite, dict):
            self.values["updated_sprite"] = create_error_value("Sprite must be a dict", self)
            return
        
        # Create updated sprite
        updated = sprite.copy()
        x = sprite.get("x", 0.0)
        y = sprite.get("y", 0.0)
        vx = sprite.get("velocity_x", 0.0)
        vy = sprite.get("velocity_y", 0.0)
        
        updated["x"] = x + vx * dt
        updated["y"] = y + vy * dt
        
        self.set_output_safely("updated_sprite", updated, DictType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        sprite_var = variable_map.get(self.input_sockets[0].get('connected_to'), "{}")
        dt_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1.0")
        
        output_var = f"updated_sprite_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = {sprite_var}.copy()\n"
        code += f"{indent}{output_var}['x'] = {sprite_var}.get('x', 0.0) + {sprite_var}.get('velocity_x', 0.0) * {dt_var}\n"
        code += f"{indent}{output_var}['y'] = {sprite_var}.get('y', 0.0) + {sprite_var}.get('velocity_y', 0.0) * {dt_var}\n"
        
        return code


class BounceNode(Node):
    """Bounce sprite off boundaries (inverts velocity when out of bounds)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 140, "Bounce")
        self.add_input("sprite", [DictType()])
        self.add_input("min_x", [FloatType(), IntType()])
        self.add_input("max_x", [FloatType(), IntType()])
        self.add_input("min_y", [FloatType(), IntType()])
        self.add_input("max_y", [FloatType(), IntType()])
        self.add_output("bounced_sprite", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        error, sprite, min_x, max_x, min_y, max_y = self.get_inputs_safely(
            0, 1, 2, 3, 4,
            defaults=[{}, 0.0, 800.0, 0.0, 600.0]
        )
        if error:
            self.values["bounced_sprite"] = error
            return
        
        if not isinstance(sprite, dict):
            self.values["bounced_sprite"] = create_error_value("Sprite must be a dict", self)
            return
        
        updated = sprite.copy()
        x = sprite.get("x", 0.0)
        y = sprite.get("y", 0.0)
        vx = sprite.get("velocity_x", 0.0)
        vy = sprite.get("velocity_y", 0.0)
        w = sprite.get("width", 0.0)
        h = sprite.get("height", 0.0)
        
        # Bounce off horizontal boundaries
        if x <= min_x or x + w >= max_x:
            updated["velocity_x"] = -vx
            updated["x"] = max(min_x, min(x, max_x - w))
        
        # Bounce off vertical boundaries
        if y <= min_y or y + h >= max_y:
            updated["velocity_y"] = -vy
            updated["y"] = max(min_y, min(y, max_y - h))
        
        self.set_output_safely("bounced_sprite", updated, DictType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        
        sprite_var = variable_map.get(self.input_sockets[0].get('connected_to'), "{}")
        min_x_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0.0")
        max_x_var = variable_map.get(self.input_sockets[2].get('connected_to'), "800.0")
        min_y_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.0")
        max_y_var = variable_map.get(self.input_sockets[4].get('connected_to'), "600.0")
        
        output_var = f"bounced_sprite_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = {sprite_var}.copy()\n"
        code += f"{indent}x, y = {sprite_var}.get('x', 0.0), {sprite_var}.get('y', 0.0)\n"
        code += f"{indent}vx, vy = {sprite_var}.get('velocity_x', 0.0), {sprite_var}.get('velocity_y', 0.0)\n"
        code += f"{indent}w, h = {sprite_var}.get('width', 0.0), {sprite_var}.get('height', 0.0)\n"
        code += f"{indent}if x <= {min_x_var} or x + w >= {max_x_var}:\n"
        code += f"{indent}    {output_var}['velocity_x'] = -vx\n"
        code += f"{indent}    {output_var}['x'] = max({min_x_var}, min(x, {max_x_var} - w))\n"
        code += f"{indent}if y <= {min_y_var} or y + h >= {max_y_var}:\n"
        code += f"{indent}    {output_var}['velocity_y'] = -vy\n"
        code += f"{indent}    {output_var}['y'] = max({min_y_var}, min(y, {max_y_var} - h))\n"
        
        return code
