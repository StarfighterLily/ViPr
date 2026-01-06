import math
from typing import List, Tuple

from nodes.base import Node
from type_system import (
    ArrayType,
    IntType,
    FloatType,
    BoolType,
    TypedValue,
    create_error_value,
)
from type_system.value_types import ImageType

try:
    from PIL import Image, ImageDraw
except Exception:  # pragma: no cover - handled by runtime checks
    Image = None
    ImageDraw = None


def _require_pillow(node: Node):
    if Image is None or ImageDraw is None:
        return create_error_value(
            "Pillow is required for IntSeq image nodes. Install with 'pip install Pillow'.",
            node,
        )
    return None


def _clamp(val: float, min_val: float, max_val: float) -> float:
    return max(min_val, min(val, max_val))


def _remap(val: float, min_val: float, max_val: float, min_map: float, max_map: float) -> float:
    if max_val == min_val:
        return min_map
    return (val - min_val) / (max_val - min_val) * (max_map - min_map) + min_map


def _parse_sequence(node: Node, seq_input) -> Tuple[TypedValue, List[float]]:
    # Accept proper Python lists/tuples of numbers; retain best-effort fallback for strings
    try:
        if isinstance(seq_input, (list, tuple)):
            values = [float(x) for x in seq_input]
        elif isinstance(seq_input, str):
            values = [float(x.strip()) for x in seq_input.split(",") if x.strip()]
        else:
            return create_error_value("Sequence must be a list of numbers.", node), []
    except Exception:
        return create_error_value(
            "Could not convert sequence elements to numbers.", node
        ), []
    if not values:
        return create_error_value("Sequence is empty.", node), []
    return None, values


class IntSeqRGBNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 220, 160, title="IntSeq RGB")
        # Inputs
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("sequence", [ArrayType()])
        self.add_input("color_offset", [FloatType()])
        self.add_input("value_min", [IntType()])
        self.add_input("value_max", [IntType()])
        self.add_input("red_min", [IntType()])
        self.add_input("red_max", [IntType()])
        self.add_input("green_min", [IntType()])
        self.add_input("green_max", [IntType()])
        self.add_input("blue_min", [IntType()])
        self.add_input("blue_max", [IntType()])
        # Output
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            return

        error, width, height, seq, color_offset, vmin, vmax, rmin, rmax, gmin, gmax, bmin, bmax = self.get_inputs_safely(
            0,
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9,
            10,
            11,
            defaults=[512, 512, [], 0.33, -1, -1, -1, -1, -1, -1, -1, -1],
        )
        if error:
            self.values["image"] = error
            return

        parse_err, values = _parse_sequence(self, seq)
        if parse_err:
            self.values["image"] = parse_err
            return

        lv = 0 if vmin == -1 else vmin
        mv = 255 if vmax == -1 else vmax
        lr = lv if rmin == -1 else rmin
        mr = mv if rmax == -1 else rmax
        lg = lv if gmin == -1 else gmin
        mg = mv if gmax == -1 else gmax
        lb = lv if bmin == -1 else bmin
        mb = mv if bmax == -1 else bmax

        img = Image.new("RGB", (int(width), int(height)), (0, 0, 0))
        value_index = 0
        span = (mv - lv)
        span_plus = span + 1
        for y in range(int(height)):
            for x in range(int(width)):
                nv = values[value_index % len(values)]
                nv = _clamp(nv, lv, mv)
                nr = int(_remap(nv, lv, mv, lr, mr))
                ng = int(_remap((nv + color_offset * span) % span_plus + lv, lv, mv, lg, mg))
                nb = int(_remap((nv + 2 * color_offset * span) % span_plus + lv, lv, mv, lb, mb))
                img.putpixel((x, y), (nr, ng, nb))
                value_index += 1

        self.values["image"] = TypedValue(img, ImageType())

    def generate_code(self, indent_level, variable_map):
        """Generate code to create RGB image from integer sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Get input variables from upstream nodes
        width_var = variable_map.get(self.input_sockets[0].get('connected_to'), "512")
        height_var = variable_map.get(self.input_sockets[1].get('connected_to'), "512")
        seq_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        color_offset_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.33")
        vmin_var = variable_map.get(self.input_sockets[4].get('connected_to'), "-1")
        vmax_var = variable_map.get(self.input_sockets[5].get('connected_to'), "-1")
        rmin_var = variable_map.get(self.input_sockets[6].get('connected_to'), "-1")
        rmax_var = variable_map.get(self.input_sockets[7].get('connected_to'), "-1")
        gmin_var = variable_map.get(self.input_sockets[8].get('connected_to'), "-1")
        gmax_var = variable_map.get(self.input_sockets[9].get('connected_to'), "-1")
        bmin_var = variable_map.get(self.input_sockets[10].get('connected_to'), "-1")
        bmax_var = variable_map.get(self.input_sockets[11].get('connected_to'), "-1")
        
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import Image\n"
        code += f"{indent}def _clamp(val, min_val, max_val):\n"
        code += f"{indent}    return max(min_val, min(val, max_val))\n"
        code += f"{indent}def _remap(val, min_val, max_val, min_map, max_map):\n"
        code += f"{indent}    if max_val == min_val:\n"
        code += f"{indent}        return min_map\n"
        code += f"{indent}    return (val - min_val) / (max_val - min_val) * (max_map - min_map) + min_map\n"
        code += f"{indent}values = [float(x) for x in {seq_var}]\n"
        code += f"{indent}lv = 0 if {vmin_var} == -1 else {vmin_var}\n"
        code += f"{indent}mv = 255 if {vmax_var} == -1 else {vmax_var}\n"
        code += f"{indent}lr = lv if {rmin_var} == -1 else {rmin_var}\n"
        code += f"{indent}mr = mv if {rmax_var} == -1 else {rmax_var}\n"
        code += f"{indent}lg = lv if {gmin_var} == -1 else {gmin_var}\n"
        code += f"{indent}mg = mv if {gmax_var} == -1 else {gmax_var}\n"
        code += f"{indent}lb = lv if {bmin_var} == -1 else {bmin_var}\n"
        code += f"{indent}mb = mv if {bmax_var} == -1 else {bmax_var}\n"
        code += f"{indent}{output_var} = Image.new('RGB', (int({width_var}), int({height_var})), (0, 0, 0))\n"
        code += f"{indent}value_index = 0\n"
        code += f"{indent}span = (mv - lv)\n"
        code += f"{indent}span_plus = span + 1\n"
        code += f"{indent}for y in range(int({height_var})):\n"
        code += f"{indent}    for x in range(int({width_var})):\n"
        code += f"{indent}        nv = values[value_index % len(values)]\n"
        code += f"{indent}        nv = _clamp(nv, lv, mv)\n"
        code += f"{indent}        nr = int(_remap(nv, lv, mv, lr, mr))\n"
        code += f"{indent}        ng = int(_remap((nv + {color_offset_var} * span) % span_plus + lv, lv, mv, lg, mg))\n"
        code += f"{indent}        nb = int(_remap((nv + 2 * {color_offset_var} * span) % span_plus + lv, lv, mv, lb, mb))\n"
        code += f"{indent}        {output_var}.putpixel((x, y), (nr, ng, nb))\n"
        code += f"{indent}        value_index += 1\n"
        
        return code


class IntSeqCellularAutomatonNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 240, 140, title="IntSeq 1D CA")
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("sequence", [ArrayType()])
        self.add_input("rule", [IntType()])
        self.add_input("value_min", [IntType()])
        self.add_input("value_max", [IntType()])
        self.add_input("color0_r", [IntType()])
        self.add_input("color0_g", [IntType()])
        self.add_input("color0_b", [IntType()])
        self.add_input("color1_r", [IntType()])
        self.add_input("color1_g", [IntType()])
        self.add_input("color1_b", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            return

        error, width, height, seq, rule, vmin, vmax, c0r, c0g, c0b, c1r, c1g, c1b = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11,
            defaults=[512, 512, [], 30, -1, -1, 0, 0, 0, 255, 255, 255],
        )
        if error:
            self.values["image"] = error
            return

        parse_err, values = _parse_sequence(self, seq)
        if parse_err:
            self.values["image"] = parse_err
            return

        lv = 0 if vmin == -1 else vmin
        mv = 255 if vmax == -1 else vmax

        rule_bits = f"{int(rule):08b}"
        width = int(width)
        height = int(height)

        current_row = [0] * width
        vmin_seq = min(values)
        vmax_seq = max(values)
        for i in range(width):
            val = values[i % len(values)]
            current_row[i] = int(_remap(val, vmin_seq, vmax_seq, 0, 1.99)) % 2

        color0 = (int(_clamp(c0r, lv, mv)), int(_clamp(c0g, lv, mv)), int(_clamp(c0b, lv, mv)))
        color1 = (int(_clamp(c1r, lv, mv)), int(_clamp(c1g, lv, mv)), int(_clamp(c1b, lv, mv)))

        img = Image.new("RGB", (width, height), color0)
        for y in range(height):
            next_row = [0] * width
            for x in range(width):
                state = current_row[x]
                img.putpixel((x, y), color1 if state == 1 else color0)
                if y < height - 1:
                    left = current_row[(x - 1 + width) % width]
                    center = current_row[x]
                    right = current_row[(x + 1) % width]
                    pattern_index = 7 - (left * 4 + center * 2 + right)
                    new_state = int(rule_bits[pattern_index])
                    next_row[x] = new_state
            current_row = next_row

        self.values["image"] = TypedValue(img, ImageType())

    def generate_code(self, indent_level, variable_map):
        """Generate code to create 1D cellular automaton image from integer sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Get input variables
        width_var = variable_map.get(self.input_sockets[0].get('connected_to'), "512")
        height_var = variable_map.get(self.input_sockets[1].get('connected_to'), "512")
        seq_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        rule_var = variable_map.get(self.input_sockets[3].get('connected_to'), "30")
        vmin_var = variable_map.get(self.input_sockets[4].get('connected_to'), "-1")
        vmax_var = variable_map.get(self.input_sockets[5].get('connected_to'), "-1")
        c0r_var = variable_map.get(self.input_sockets[6].get('connected_to'), "0")
        c0g_var = variable_map.get(self.input_sockets[7].get('connected_to'), "0")
        c0b_var = variable_map.get(self.input_sockets[8].get('connected_to'), "0")
        c1r_var = variable_map.get(self.input_sockets[9].get('connected_to'), "255")
        c1g_var = variable_map.get(self.input_sockets[10].get('connected_to'), "255")
        c1b_var = variable_map.get(self.input_sockets[11].get('connected_to'), "255")
        
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import Image\n"
        code += f"{indent}def _clamp(val, min_val, max_val):\n"
        code += f"{indent}    return max(min_val, min(val, max_val))\n"
        code += f"{indent}def _remap(val, min_val, max_val, min_map, max_map):\n"
        code += f"{indent}    if max_val == min_val:\n"
        code += f"{indent}        return min_map\n"
        code += f"{indent}    return (val - min_val) / (max_val - min_val) * (max_map - min_map) + min_map\n"
        code += f"{indent}values = [float(x) for x in {seq_var}]\n"
        code += f"{indent}rule = int({rule_var})\n"
        code += f"{indent}rule_bits = f'{{rule:08b}}'\n"
        code += f"{indent}lv = 0 if {vmin_var} == -1 else {vmin_var}\n"
        code += f"{indent}mv = 255 if {vmax_var} == -1 else {vmax_var}\n"
        code += f"{indent}color0 = (int(_clamp({c0r_var}, lv, mv)), int(_clamp({c0g_var}, lv, mv)), int(_clamp({c0b_var}, lv, mv)))\n"
        code += f"{indent}color1 = (int(_clamp({c1r_var}, lv, mv)), int(_clamp({c1g_var}, lv, mv)), int(_clamp({c1b_var}, lv, mv)))\n"
        code += f"{indent}width = int({width_var})\n"
        code += f"{indent}height = int({height_var})\n"
        code += f"{indent}current_row = [0] * width\n"
        code += f"{indent}vmin_seq = min(values)\n"
        code += f"{indent}vmax_seq = max(values)\n"
        code += f"{indent}for i in range(width):\n"
        code += f"{indent}    val = values[i % len(values)]\n"
        code += f"{indent}    current_row[i] = int(_remap(val, vmin_seq, vmax_seq, 0, 1.99)) % 2\n"
        code += f"{indent}{output_var} = Image.new('RGB', (width, height), color0)\n"
        code += f"{indent}for y in range(height):\n"
        code += f"{indent}    next_row = [0] * width\n"
        code += f"{indent}    for x in range(width):\n"
        code += f"{indent}        state = current_row[x]\n"
        code += f"{indent}        {output_var}.putpixel((x, y), color1 if state == 1 else color0)\n"
        code += f"{indent}        if y < height - 1:\n"
        code += f"{indent}            left = current_row[(x - 1 + width) % width]\n"
        code += f"{indent}            center = current_row[x]\n"
        code += f"{indent}            right = current_row[(x + 1) % width]\n"
        code += f"{indent}            pattern_index = 7 - (left * 4 + center * 2 + right)\n"
        code += f"{indent}            new_state = int(rule_bits[pattern_index])\n"
        code += f"{indent}            next_row[x] = new_state\n"
        code += f"{indent}    current_row = next_row\n"
        
        return code


class IntSeqMeanderNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 260, 180, title="IntSeq Meander")
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("sequence", [ArrayType()])
        self.add_input("color_offset", [FloatType()])
        self.add_input("value_min", [IntType()])
        self.add_input("value_max", [IntType()])
        self.add_input("red_min", [IntType()])
        self.add_input("red_max", [IntType()])
        self.add_input("green_min", [IntType()])
        self.add_input("green_max", [IntType()])
        self.add_input("blue_min", [IntType()])
        self.add_input("blue_max", [IntType()])
        self.add_input("length_scale", [FloatType()])
        self.add_input("start_x", [IntType()])
        self.add_input("start_y", [IntType()])
        self.add_input("boundary_behavior", [StringType()])  # clamp|wrap|bounce|none
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            return

        error, width, height, seq, color_offset, vmin, vmax, rmin, rmax, gmin, gmax, bmin, bmax, length_scale, start_x, start_y, boundary_behavior = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
            defaults=[512, 512, [], 0.33, -1, -1, -1, -1, -1, -1, -1, -1, 10.0, 0, 0, "clamp"],
        )
        if error:
            self.values["image"] = error
            return

        parse_err, values = _parse_sequence(self, seq)
        if parse_err:
            self.values["image"] = parse_err
            return

        lv = 0 if vmin == -1 else vmin
        mv = 255 if vmax == -1 else vmax
        lr = lv if rmin == -1 else rmin
        mr = mv if rmax == -1 else rmax
        lg = lv if gmin == -1 else gmin
        mg = mv if gmax == -1 else gmax
        lb = lv if bmin == -1 else bmin
        mb = mv if bmax == -1 else bmax

        img = Image.new("RGB", (int(width), int(height)), (0, 0, 0))
        current_x = float(start_x)
        current_y = float(start_y)
        span = (mv - lv)
        span_plus = span + 1

        for i in values:
            color_val = _clamp(i, lv, mv)
            nr = int(_remap(color_val, lv, mv, lr, mr))
            ng = int(_remap((color_val + color_offset * span) % span_plus + lv, lv, mv, lg, mg))
            nb = int(_remap((color_val + 2 * color_offset * span) % span_plus + lv, lv, mv, lb, mb))
            pixel_color = (nr, ng, nb)

            direction = int(_remap(i, lv, mv, 0, 7))
            if direction == 0:
                current_y -= 1 * length_scale
            elif direction == 1:
                current_y -= 1 * length_scale
                current_x += 1 * length_scale
            elif direction == 2:
                current_x += 1 * length_scale
            elif direction == 3:
                current_y += 1 * length_scale
                current_x += 1 * length_scale
            elif direction == 4:
                current_y += 1 * length_scale
            elif direction == 5:
                current_y += 1 * length_scale
                current_x -= 1 * length_scale
            elif direction == 6:
                current_x -= 1 * length_scale
            elif direction == 7:
                current_y -= 1 * length_scale
                current_x -= 1 * length_scale

            draw_x, draw_y = current_x, current_y
            w = int(width)
            h = int(height)
            if boundary_behavior == "clamp":
                draw_x = _clamp(current_x, 0, w - 1)
                draw_y = _clamp(current_y, 0, h - 1)
            elif boundary_behavior == "wrap":
                draw_x = current_x % w
                draw_y = current_y % h
            elif boundary_behavior == "bounce":
                if not 0 <= current_x < w:
                    current_x = _clamp(current_x, 0, w - 1)
                if not 0 <= current_y < h:
                    current_y = _clamp(current_y, 0, h - 1)
                    draw_x, draw_y = current_x, current_y

            if 0 <= draw_x < w and 0 <= draw_y < h:
                img.putpixel((int(draw_x), int(draw_y)), pixel_color)

        self.values["image"] = TypedValue(img, ImageType())

    def generate_code(self, indent_level, variable_map):
        """Generate code to create meander pattern image from integer sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Get input variables
        width_var = variable_map.get(self.input_sockets[0].get('connected_to'), "512")
        height_var = variable_map.get(self.input_sockets[1].get('connected_to'), "512")
        seq_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        color_offset_var = variable_map.get(self.input_sockets[3].get('connected_to'), "0.33")
        vmin_var = variable_map.get(self.input_sockets[4].get('connected_to'), "-1")
        vmax_var = variable_map.get(self.input_sockets[5].get('connected_to'), "-1")
        rmin_var = variable_map.get(self.input_sockets[6].get('connected_to'), "-1")
        rmax_var = variable_map.get(self.input_sockets[7].get('connected_to'), "-1")
        gmin_var = variable_map.get(self.input_sockets[8].get('connected_to'), "-1")
        gmax_var = variable_map.get(self.input_sockets[9].get('connected_to'), "-1")
        bmin_var = variable_map.get(self.input_sockets[10].get('connected_to'), "-1")
        bmax_var = variable_map.get(self.input_sockets[11].get('connected_to'), "-1")
        length_scale_var = variable_map.get(self.input_sockets[12].get('connected_to'), "10.0")
        start_x_var = variable_map.get(self.input_sockets[13].get('connected_to'), "0")
        start_y_var = variable_map.get(self.input_sockets[14].get('connected_to'), "0")
        boundary_var = variable_map.get(self.input_sockets[15].get('connected_to'), '"clamp"')
        
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import Image\n"
        code += f"{indent}def _clamp(val, min_val, max_val):\n"
        code += f"{indent}    return max(min_val, min(val, max_val))\n"
        code += f"{indent}def _remap(val, min_val, max_val, min_map, max_map):\n"
        code += f"{indent}    if max_val == min_val:\n"
        code += f"{indent}        return min_map\n"
        code += f"{indent}    return (val - min_val) / (max_val - min_val) * (max_map - min_map) + min_map\n"
        code += f"{indent}values = [float(x) for x in {seq_var}]\n"
        code += f"{indent}lv = 0 if {vmin_var} == -1 else {vmin_var}\n"
        code += f"{indent}mv = 255 if {vmax_var} == -1 else {vmax_var}\n"
        code += f"{indent}lr = lv if {rmin_var} == -1 else {rmin_var}\n"
        code += f"{indent}mr = mv if {rmax_var} == -1 else {rmax_var}\n"
        code += f"{indent}lg = lv if {gmin_var} == -1 else {gmin_var}\n"
        code += f"{indent}mg = mv if {gmax_var} == -1 else {gmax_var}\n"
        code += f"{indent}lb = lv if {bmin_var} == -1 else {bmin_var}\n"
        code += f"{indent}mb = mv if {bmax_var} == -1 else {bmax_var}\n"
        code += f"{indent}width = int({width_var})\n"
        code += f"{indent}height = int({height_var})\n"
        code += f"{indent}{output_var} = Image.new('RGB', (width, height), (0, 0, 0))\n"
        code += f"{indent}current_x = float({start_x_var})\n"
        code += f"{indent}current_y = float({start_y_var})\n"
        code += f"{indent}span = (mv - lv)\n"
        code += f"{indent}span_plus = span + 1\n"
        code += f"{indent}length_scale = float({length_scale_var})\n"
        code += f"{indent}boundary_behavior = {boundary_var}\n"
        code += f"{indent}for i in values:\n"
        code += f"{indent}    color_val = _clamp(i, lv, mv)\n"
        code += f"{indent}    nr = int(_remap(color_val, lv, mv, lr, mr))\n"
        code += f"{indent}    ng = int(_remap((color_val + {color_offset_var} * span) % span_plus + lv, lv, mv, lg, mg))\n"
        code += f"{indent}    nb = int(_remap((color_val + 2 * {color_offset_var} * span) % span_plus + lv, lv, mv, lb, mb))\n"
        code += f"{indent}    pixel_color = (nr, ng, nb)\n"
        code += f"{indent}    direction = int(_remap(i, lv, mv, 0, 7))\n"
        code += f"{indent}    if direction == 0:\n"
        code += f"{indent}        current_y -= 1 * length_scale\n"
        code += f"{indent}    elif direction == 1:\n"
        code += f"{indent}        current_y -= 1 * length_scale\n"
        code += f"{indent}        current_x += 1 * length_scale\n"
        code += f"{indent}    elif direction == 2:\n"
        code += f"{indent}        current_x += 1 * length_scale\n"
        code += f"{indent}    elif direction == 3:\n"
        code += f"{indent}        current_y += 1 * length_scale\n"
        code += f"{indent}        current_x += 1 * length_scale\n"
        code += f"{indent}    elif direction == 4:\n"
        code += f"{indent}        current_y += 1 * length_scale\n"
        code += f"{indent}    elif direction == 5:\n"
        code += f"{indent}        current_y += 1 * length_scale\n"
        code += f"{indent}        current_x -= 1 * length_scale\n"
        code += f"{indent}    elif direction == 6:\n"
        code += f"{indent}        current_x -= 1 * length_scale\n"
        code += f"{indent}    elif direction == 7:\n"
        code += f"{indent}        current_y -= 1 * length_scale\n"
        code += f"{indent}        current_x -= 1 * length_scale\n"
        code += f"{indent}    draw_x, draw_y = current_x, current_y\n"
        code += f"{indent}    if boundary_behavior == 'clamp':\n"
        code += f"{indent}        draw_x = _clamp(current_x, 0, width - 1)\n"
        code += f"{indent}        draw_y = _clamp(current_y, 0, height - 1)\n"
        code += f"{indent}    elif boundary_behavior == 'wrap':\n"
        code += f"{indent}        draw_x = current_x % width\n"
        code += f"{indent}        draw_y = current_y % height\n"
        code += f"{indent}    elif boundary_behavior == 'bounce':\n"
        code += f"{indent}        if not 0 <= current_x < width:\n"
        code += f"{indent}            current_x = _clamp(current_x, 0, width - 1)\n"
        code += f"{indent}        if not 0 <= current_y < height:\n"
        code += f"{indent}            current_y = _clamp(current_y, 0, height - 1)\n"
        code += f"{indent}            draw_x, draw_y = current_x, current_y\n"
        code += f"{indent}    if 0 <= draw_x < width and 0 <= draw_y < height:\n"
        code += f"{indent}        {output_var}.putpixel((int(draw_x), int(draw_y)), pixel_color)\n"
        
        return code


class IntSeqAngleLengthNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 280, 180, title="IntSeq Angle/Length")
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("sequence", [ArrayType()])
        self.add_input("angle_scale", [FloatType()])
        self.add_input("length_scale", [FloatType()])
        self.add_input("line_width", [IntType()])
        self.add_input("color_offset", [FloatType()])
        self.add_input("value_min", [IntType()])
        self.add_input("value_max", [IntType()])
        self.add_input("red_min", [IntType()])
        self.add_input("red_max", [IntType()])
        self.add_input("green_min", [IntType()])
        self.add_input("green_max", [IntType()])
        self.add_input("blue_min", [IntType()])
        self.add_input("blue_max", [IntType()])
        self.add_input("start_x", [IntType()])
        self.add_input("start_y", [IntType()])
        self.add_input("boundary_behavior", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            return

        error, width, height, seq, angle_scale, length_scale, line_width, color_offset, vmin, vmax, rmin, rmax, gmin, gmax, bmin, bmax, start_x, start_y, boundary_behavior = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17,
            defaults=[512, 512, [], 1.0, 10.0, 1, 0.33, -1, -1, -1, -1, -1, -1, -1, -1, 0, 0, "clamp"],
        )
        if error:
            self.values["image"] = error
            return

        parse_err, values = _parse_sequence(self, seq)
        if parse_err:
            self.values["image"] = parse_err
            return

        lv = 0 if vmin == -1 else vmin
        mv = 255 if vmax == -1 else vmax
        lr = lv if rmin == -1 else rmin
        mr = mv if rmax == -1 else rmax
        lg = lv if gmin == -1 else gmin
        mg = mv if gmax == -1 else gmax
        lb = lv if bmin == -1 else bmin
        mb = mv if bmax == -1 else bmax

        img = Image.new("RGB", (int(width), int(height)), (0, 0, 0))
        draw = ImageDraw.Draw(img)

        current_angle = 0.0
        sx = float(start_x)
        sy = float(start_y)
        span = (mv - lv)
        span_plus = span + 1

        # values interpreted as pairs: [length, turn]
        for i in range(0, len(values) - 1, 2):
            segment_length = values[i] * length_scale
            turn_angle = values[i + 1] * angle_scale
            current_angle += turn_angle
            nv = _clamp(values[i + 1], lv, mv)
            nr = int(_remap(nv, lv, mv, lr, mr))
            ng = int(_remap((nv + color_offset * span) % span_plus + lv, lv, mv, lg, mg))
            nb = int(_remap((nv + 2 * color_offset * span) % span_plus + lv, lv, mv, lb, mb))
            line_color = (nr, ng, nb)
            rad = math.radians(current_angle)
            ex = sx + segment_length * math.cos(rad)
            ey = sy + segment_length * math.sin(rad)
            draw.line([(sx, sy), (ex, ey)], fill=line_color, width=int(line_width))

            w = int(width)
            h = int(height)
            if boundary_behavior == "clamp":
                sx = _clamp(ex, 0, w - 1)
                sy = _clamp(ey, 0, h - 1)
            elif boundary_behavior == "wrap":
                sx = ex % w
                sy = ey % h
            elif boundary_behavior == "bounce":
                bounced = False
                if ex < 0 or ex >= w:
                    current_angle = 180 - current_angle
                    bounced = True
                if ey < 0 or ey >= h:
                    current_angle = 360 - current_angle
                    bounced = True
                if bounced:
                    sx = _clamp(ex, 0, w - 1)
                    sy = _clamp(ey, 0, h - 1)
                else:
                    sx, sy = ex, ey
            else:
                sx, sy = ex, ey

        self.values["image"] = TypedValue(img, ImageType())

    def generate_code(self, indent_level, variable_map):
        """Generate code to create angle/length line drawing from integer sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Get input variables
        width_var = variable_map.get(self.input_sockets[0].get('connected_to'), "512")
        height_var = variable_map.get(self.input_sockets[1].get('connected_to'), "512")
        seq_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        angle_scale_var = variable_map.get(self.input_sockets[3].get('connected_to'), "1.0")
        length_scale_var = variable_map.get(self.input_sockets[4].get('connected_to'), "10.0")
        line_width_var = variable_map.get(self.input_sockets[5].get('connected_to'), "1")
        color_offset_var = variable_map.get(self.input_sockets[6].get('connected_to'), "0.33")
        vmin_var = variable_map.get(self.input_sockets[7].get('connected_to'), "-1")
        vmax_var = variable_map.get(self.input_sockets[8].get('connected_to'), "-1")
        rmin_var = variable_map.get(self.input_sockets[9].get('connected_to'), "-1")
        rmax_var = variable_map.get(self.input_sockets[10].get('connected_to'), "-1")
        gmin_var = variable_map.get(self.input_sockets[11].get('connected_to'), "-1")
        gmax_var = variable_map.get(self.input_sockets[12].get('connected_to'), "-1")
        bmin_var = variable_map.get(self.input_sockets[13].get('connected_to'), "-1")
        bmax_var = variable_map.get(self.input_sockets[14].get('connected_to'), "-1")
        start_x_var = variable_map.get(self.input_sockets[15].get('connected_to'), "0")
        start_y_var = variable_map.get(self.input_sockets[16].get('connected_to'), "0")
        boundary_var = variable_map.get(self.input_sockets[17].get('connected_to'), '"clamp"')
        
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}import math\n"
        code += f"{indent}from PIL import Image, ImageDraw\n"
        code += f"{indent}def _clamp(val, min_val, max_val):\n"
        code += f"{indent}    return max(min_val, min(val, max_val))\n"
        code += f"{indent}def _remap(val, min_val, max_val, min_map, max_map):\n"
        code += f"{indent}    if max_val == min_val:\n"
        code += f"{indent}        return min_map\n"
        code += f"{indent}    return (val - min_val) / (max_val - min_val) * (max_map - min_map) + min_map\n"
        code += f"{indent}values = [float(x) for x in {seq_var}]\n"
        code += f"{indent}lv = 0 if {vmin_var} == -1 else {vmin_var}\n"
        code += f"{indent}mv = 255 if {vmax_var} == -1 else {vmax_var}\n"
        code += f"{indent}lr = lv if {rmin_var} == -1 else {rmin_var}\n"
        code += f"{indent}mr = mv if {rmax_var} == -1 else {rmax_var}\n"
        code += f"{indent}lg = lv if {gmin_var} == -1 else {gmin_var}\n"
        code += f"{indent}mg = mv if {gmax_var} == -1 else {gmax_var}\n"
        code += f"{indent}lb = lv if {bmin_var} == -1 else {bmin_var}\n"
        code += f"{indent}mb = mv if {bmax_var} == -1 else {bmax_var}\n"
        code += f"{indent}width = int({width_var})\n"
        code += f"{indent}height = int({height_var})\n"
        code += f"{indent}{output_var} = Image.new('RGB', (width, height), (0, 0, 0))\n"
        code += f"{indent}draw = ImageDraw.Draw({output_var})\n"
        code += f"{indent}current_angle = 0.0\n"
        code += f"{indent}sx = float({start_x_var})\n"
        code += f"{indent}sy = float({start_y_var})\n"
        code += f"{indent}span = (mv - lv)\n"
        code += f"{indent}span_plus = span + 1\n"
        code += f"{indent}angle_scale = float({angle_scale_var})\n"
        code += f"{indent}length_scale = float({length_scale_var})\n"
        code += f"{indent}line_width = int({line_width_var})\n"
        code += f"{indent}boundary_behavior = {boundary_var}\n"
        code += f"{indent}for i in range(0, len(values) - 1, 2):\n"
        code += f"{indent}    segment_length = values[i] * length_scale\n"
        code += f"{indent}    turn_angle = values[i + 1] * angle_scale\n"
        code += f"{indent}    current_angle += turn_angle\n"
        code += f"{indent}    nv = _clamp(values[i + 1], lv, mv)\n"
        code += f"{indent}    nr = int(_remap(nv, lv, mv, lr, mr))\n"
        code += f"{indent}    ng = int(_remap((nv + {color_offset_var} * span) % span_plus + lv, lv, mv, lg, mg))\n"
        code += f"{indent}    nb = int(_remap((nv + 2 * {color_offset_var} * span) % span_plus + lv, lv, mv, lb, mb))\n"
        code += f"{indent}    line_color = (nr, ng, nb)\n"
        code += f"{indent}    rad = math.radians(current_angle)\n"
        code += f"{indent}    ex = sx + segment_length * math.cos(rad)\n"
        code += f"{indent}    ey = sy + segment_length * math.sin(rad)\n"
        code += f"{indent}    draw.line([(sx, sy), (ex, ey)], fill=line_color, width=line_width)\n"
        code += f"{indent}    if boundary_behavior == 'clamp':\n"
        code += f"{indent}        sx = _clamp(ex, 0, width - 1)\n"
        code += f"{indent}        sy = _clamp(ey, 0, height - 1)\n"
        code += f"{indent}    elif boundary_behavior == 'wrap':\n"
        code += f"{indent}        sx = ex % width\n"
        code += f"{indent}        sy = ey % height\n"
        code += f"{indent}    elif boundary_behavior == 'bounce':\n"
        code += f"{indent}        bounced = False\n"
        code += f"{indent}        if ex < 0 or ex >= width:\n"
        code += f"{indent}            current_angle = 180 - current_angle\n"
        code += f"{indent}            bounced = True\n"
        code += f"{indent}        if ey < 0 or ey >= height:\n"
        code += f"{indent}            current_angle = 360 - current_angle\n"
        code += f"{indent}            bounced = True\n"
        code += f"{indent}        if bounced:\n"
        code += f"{indent}            sx = _clamp(ex, 0, width - 1)\n"
        code += f"{indent}            sy = _clamp(ey, 0, height - 1)\n"
        code += f"{indent}        else:\n"
        code += f"{indent}            sx, sy = ex, ey\n"
        code += f"{indent}    else:\n"
        code += f"{indent}        sx, sy = ex, ey\n"
        
        return code


class IntSeqRunTurnNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 280, 180, title="IntSeq Run/Turn")
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_input("sequence", [ArrayType()])
        self.add_input("angle_scale", [FloatType()])
        self.add_input("length_scale", [FloatType()])
        self.add_input("line_width", [IntType()])
        self.add_input("color_offset", [FloatType()])
        self.add_input("value_min", [IntType()])
        self.add_input("value_max", [IntType()])
        self.add_input("red_min", [IntType()])
        self.add_input("red_max", [IntType()])
        self.add_input("green_min", [IntType()])
        self.add_input("green_max", [IntType()])
        self.add_input("blue_min", [IntType()])
        self.add_input("blue_max", [IntType()])
        self.add_input("start_x", [IntType()])
        self.add_input("start_y", [IntType()])
        self.add_input("boundary_behavior", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            return

        error, width, height, seq, angle_scale, length_scale, line_width, color_offset, vmin, vmax, rmin, rmax, gmin, gmax, bmin, bmax, start_x, start_y, boundary_behavior = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17,
            defaults=[512, 512, [], 1.0, 10.0, 1, 0.33, -1, -1, -1, -1, -1, -1, -1, -1, 0, 0, "clamp"],
        )
        if error:
            self.values["image"] = error
            return

        parse_err, values = _parse_sequence(self, seq)
        if parse_err:
            self.values["image"] = parse_err
            return

        lv = 0 if vmin == -1 else vmin
        mv = 255 if vmax == -1 else vmax
        lr = lv if rmin == -1 else rmin
        mr = mv if rmax == -1 else rmax
        lg = lv if gmin == -1 else gmin
        mg = mv if gmax == -1 else gmax
        lb = lv if bmin == -1 else bmin
        mb = mv if bmax == -1 else bmax

        img = Image.new("RGB", (int(width), int(height)), (0, 0, 0))
        draw = ImageDraw.Draw(img)
        sx = float(start_x)
        sy = float(start_y)
        span = (mv - lv)
        span_plus = span + 1

        for i in range(0, len(values) - 1, 2):
            segment_length = values[i] * length_scale
            turn_angle = values[i + 1] * angle_scale
            # remap to [0, 360]
            turn_angle = _remap(turn_angle, lv, mv, 0, 360)
            nv = _clamp(values[i], lv, mv)
            nr = int(_remap(nv, lv, mv, lr, mr))
            ng = int(_remap((nv + color_offset * span) % span_plus + lv, lv, mv, lg, mg))
            nb = int(_remap((nv + 2 * color_offset * span) % span_plus + lv, lv, mv, lb, mb))
            line_color = (nr, ng, nb)
            rad = math.radians(turn_angle)
            ex = sx + segment_length * math.cos(rad)
            ey = sy + segment_length * math.sin(rad)
            draw.line([(sx, sy), (ex, ey)], fill=line_color, width=int(line_width))

            w = int(width)
            h = int(height)
            if boundary_behavior == "clamp":
                sx = _clamp(ex, 0, w - 1)
                sy = _clamp(ey, 0, h - 1)
            elif boundary_behavior == "wrap":
                sx = ex % w
                sy = ey % h
            elif boundary_behavior == "bounce":
                bounced = False
                if ex < 0 or ex >= w:
                    turn_angle = 180 - turn_angle
                    bounced = True
                if ey < 0 or ey >= h:
                    turn_angle = 360 - turn_angle
                    bounced = True
                if bounced:
                    sx = _clamp(ex, 0, w - 1)
                    sy = _clamp(ey, 0, h - 1)
                else:
                    sx, sy = ex, ey
            else:
                sx, sy = ex, ey

        self.values["image"] = TypedValue(img, ImageType())

    def generate_code(self, indent_level, variable_map):
        """Generate code to create run/turn line drawing from integer sequence"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Get input variables
        width_var = variable_map.get(self.input_sockets[0].get('connected_to'), "512")
        height_var = variable_map.get(self.input_sockets[1].get('connected_to'), "512")
        seq_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        angle_scale_var = variable_map.get(self.input_sockets[3].get('connected_to'), "1.0")
        length_scale_var = variable_map.get(self.input_sockets[4].get('connected_to'), "10.0")
        line_width_var = variable_map.get(self.input_sockets[5].get('connected_to'), "1")
        color_offset_var = variable_map.get(self.input_sockets[6].get('connected_to'), "0.33")
        vmin_var = variable_map.get(self.input_sockets[7].get('connected_to'), "-1")
        vmax_var = variable_map.get(self.input_sockets[8].get('connected_to'), "-1")
        rmin_var = variable_map.get(self.input_sockets[9].get('connected_to'), "-1")
        rmax_var = variable_map.get(self.input_sockets[10].get('connected_to'), "-1")
        gmin_var = variable_map.get(self.input_sockets[11].get('connected_to'), "-1")
        gmax_var = variable_map.get(self.input_sockets[12].get('connected_to'), "-1")
        bmin_var = variable_map.get(self.input_sockets[13].get('connected_to'), "-1")
        bmax_var = variable_map.get(self.input_sockets[14].get('connected_to'), "-1")
        start_x_var = variable_map.get(self.input_sockets[15].get('connected_to'), "0")
        start_y_var = variable_map.get(self.input_sockets[16].get('connected_to'), "0")
        boundary_var = variable_map.get(self.input_sockets[17].get('connected_to'), '"clamp"')
        
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}import math\n"
        code += f"{indent}from PIL import Image, ImageDraw\n"
        code += f"{indent}def _clamp(val, min_val, max_val):\n"
        code += f"{indent}    return max(min_val, min(val, max_val))\n"
        code += f"{indent}def _remap(val, min_val, max_val, min_map, max_map):\n"
        code += f"{indent}    if max_val == min_val:\n"
        code += f"{indent}        return min_map\n"
        code += f"{indent}    return (val - min_val) / (max_val - min_val) * (max_map - min_map) + min_map\n"
        code += f"{indent}values = [float(x) for x in {seq_var}]\n"
        code += f"{indent}lv = 0 if {vmin_var} == -1 else {vmin_var}\n"
        code += f"{indent}mv = 255 if {vmax_var} == -1 else {vmax_var}\n"
        code += f"{indent}lr = lv if {rmin_var} == -1 else {rmin_var}\n"
        code += f"{indent}mr = mv if {rmax_var} == -1 else {rmax_var}\n"
        code += f"{indent}lg = lv if {gmin_var} == -1 else {gmin_var}\n"
        code += f"{indent}mg = mv if {gmax_var} == -1 else {gmax_var}\n"
        code += f"{indent}lb = lv if {bmin_var} == -1 else {bmin_var}\n"
        code += f"{indent}mb = mv if {bmax_var} == -1 else {bmax_var}\n"
        code += f"{indent}width = int({width_var})\n"
        code += f"{indent}height = int({height_var})\n"
        code += f"{indent}{output_var} = Image.new('RGB', (width, height), (0, 0, 0))\n"
        code += f"{indent}draw = ImageDraw.Draw({output_var})\n"
        code += f"{indent}sx = float({start_x_var})\n"
        code += f"{indent}sy = float({start_y_var})\n"
        code += f"{indent}span = (mv - lv)\n"
        code += f"{indent}span_plus = span + 1\n"
        code += f"{indent}angle_scale = float({angle_scale_var})\n"
        code += f"{indent}length_scale = float({length_scale_var})\n"
        code += f"{indent}line_width = int({line_width_var})\n"
        code += f"{indent}boundary_behavior = {boundary_var}\n"
        code += f"{indent}for i in range(0, len(values) - 1, 2):\n"
        code += f"{indent}    segment_length = values[i] * length_scale\n"
        code += f"{indent}    turn_angle = values[i + 1] * angle_scale\n"
        code += f"{indent}    turn_angle = _remap(turn_angle, lv, mv, 0, 360)\n"
        code += f"{indent}    nv = _clamp(values[i], lv, mv)\n"
        code += f"{indent}    nr = int(_remap(nv, lv, mv, lr, mr))\n"
        code += f"{indent}    ng = int(_remap((nv + {color_offset_var} * span) % span_plus + lv, lv, mv, lg, mg))\n"
        code += f"{indent}    nb = int(_remap((nv + 2 * {color_offset_var} * span) % span_plus + lv, lv, mv, lb, mb))\n"
        code += f"{indent}    line_color = (nr, ng, nb)\n"
        code += f"{indent}    rad = math.radians(turn_angle)\n"
        code += f"{indent}    ex = sx + segment_length * math.cos(rad)\n"
        code += f"{indent}    ey = sy + segment_length * math.sin(rad)\n"
        code += f"{indent}    draw.line([(sx, sy), (ex, ey)], fill=line_color, width=line_width)\n"
        code += f"{indent}    if boundary_behavior == 'clamp':\n"
        code += f"{indent}        sx = _clamp(ex, 0, width - 1)\n"
        code += f"{indent}        sy = _clamp(ey, 0, height - 1)\n"
        code += f"{indent}    elif boundary_behavior == 'wrap':\n"
        code += f"{indent}        sx = ex % width\n"
        code += f"{indent}        sy = ey % height\n"
        code += f"{indent}    elif boundary_behavior == 'bounce':\n"
        code += f"{indent}        bounced = False\n"
        code += f"{indent}        if ex < 0 or ex >= width:\n"
        code += f"{indent}            turn_angle = 180 - turn_angle\n"
        code += f"{indent}            bounced = True\n"
        code += f"{indent}        if ey < 0 or ey >= height:\n"
        code += f"{indent}            turn_angle = 360 - turn_angle\n"
        code += f"{indent}            bounced = True\n"
        code += f"{indent}        if bounced:\n"
        code += f"{indent}            sx = _clamp(ex, 0, width - 1)\n"
        code += f"{indent}            sy = _clamp(ey, 0, height - 1)\n"
        code += f"{indent}        else:\n"
        code += f"{indent}            sx, sy = ex, ey\n"
        code += f"{indent}    else:\n"
        code += f"{indent}        sx, sy = ex, ey\n"
        
        return code
