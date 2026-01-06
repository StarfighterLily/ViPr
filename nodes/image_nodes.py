import os
import itertools
from nodes.base import Node
from nodes.input_nodes import EditableNodeMixin
from type_system import (
    StringType,
    IntType,
    TupleType,
    ArrayType,
    AnyType,
    TypedValue,
    create_error_value,
)
from type_system.value_types import ImageType
from type_system.value_types import MatrixType

try:
    from PIL import Image
except Exception:  # pragma: no cover - handled by runtime checks
    Image = None


def _require_pillow(node: Node):
    """Return an error TypedValue if Pillow is missing."""
    if Image is None:
        return create_error_value(
            "Pillow is required for image nodes. Install with 'pip install Pillow'.",
            node,
        )
    return None


def _ensure_image_value(node: Node, typed_image):
    """Unwrap a TypedValue and validate it is an image."""
    if isinstance(typed_image, TypedValue) and typed_image.is_error():
        return typed_image

    image_obj = node._unwrap_value(typed_image)
    if image_obj is None:
        return create_error_value("Image input is missing.", node)

    if Image is not None and isinstance(image_obj, Image.Image):
        return image_obj

    return create_error_value("Input is not a valid image.", node)


def _error_to_all(node: Node, message: str, socket_names):
    """Set the same error TypedValue on multiple outputs."""
    error_value = create_error_value(message, node)
    for name in socket_names:
        node.values[name] = error_value
    node.display_value = node.format_display_value(error_value)
    return error_value


def _rgba_array_type():
    """Return a nested Array type describing rows of RGBA tuples."""
    return ArrayType(ArrayType(TupleType([IntType(), IntType(), IntType(), IntType()])))


def _image_to_rgba_rows(image_obj):
    """Chunk pixel iterator into rows without materializing a flat list."""
    rgba_image = image_obj if image_obj.mode == "RGBA" else image_obj.convert("RGBA")
    width, height = rgba_image.size
    data_iter = iter(rgba_image.getdata())
    rows = [list(itertools.islice(data_iter, width)) for _ in range(height)]
    return rows, width, height


class ImageLoadNode(Node, EditableNodeMixin):
    """Load an image from disk and output it as an ImageType."""

    def __init__(self, x, y, path=""):
        super().__init__(x, y, 150, 90, title="Image Load")
        self.value = path
        self.display_value = "No image"
        self.add_input("path", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, path)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, "")
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_path = self._get_input_value(0, self.value)
        path_error = self._propagate_errors(typed_path)
        if path_error:
            self.values["image"] = path_error
            self.display_value = self.format_display_value(path_error)
            return

        path = self._unwrap_value(typed_path, self.value)
        if not path:
            error_value = _error_to_all(self, "Image path is empty.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        if not os.path.exists(path):
            error_value = _error_to_all(self, f"File not found: {path}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        try:
            with Image.open(path) as img:
                loaded = img.convert("RGBA") if img.mode != "RGBA" else img.copy()
                loaded.load()
        except Exception as exc:  # pragma: no cover - depends on filesystem
            error_value = _error_to_all(self, f"Failed to load image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        self.values["image"] = TypedValue(loaded, ImageType())
        self.display_value = f"{loaded.mode} {loaded.width}x{loaded.height}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_loaded_{id(self)}"

    def get_code_comment(self):
        return f"Load image from file: {self.value}"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        path = repr(self.value)
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import Image\n"
        code += f"{indent}{output_var} = Image.open({path}).convert('RGBA')"
        return code


class ImageSizeNode(Node):
    """Report width and height of an image."""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 90, title="Image Size")
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_output("width", [IntType()])
        self.add_output("height", [IntType()])
        self.add_output("size", [TupleType([IntType(), IntType()])])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            _error_to_all(self, pillow_error.value.get("message", "Pillow missing"), ["width", "height", "size"])
            return

        typed_image = self._get_input_value(0)
        error = self._propagate_errors(typed_image)
        if error:
            _error_to_all(self, error.value.get("message", "Image error"), ["width", "height", "size"])
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            _error_to_all(self, image_obj.value.get("message", "Invalid image"), ["width", "height", "size"])
            return

        width, height = getattr(image_obj, "size", (None, None))
        if width is None or height is None:
            _error_to_all(self, "Image does not expose width/height.", ["width", "height", "size"])
            return

        self.values["width"] = TypedValue(int(width), IntType())
        self.values["height"] = TypedValue(int(height), IntType())
        self.values["size"] = TypedValue((int(width), int(height)), TupleType([IntType(), IntType()]))
        self.display_value = f"{width} x {height}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_size_{id(self)}"

    def get_code_comment(self):
        return "Get image dimensions (width, height)"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}.size"
        return code


class ImageResizeNode(Node):
    """Resize an image to the given width and height."""

    def __init__(self, x, y, width=128, height=128):
        super().__init__(x, y, 170, 100, title="Image Resize")
        self.value = {"width": width, "height": height}
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        typed_width = self._get_input_value(1, TypedValue(self.value["width"], IntType()))
        typed_height = self._get_input_value(2, TypedValue(self.value["height"], IntType()))

        error = self._propagate_errors(typed_image, typed_width, typed_height)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        width = self._unwrap_value(typed_width, self.value["width"])
        height = self._unwrap_value(typed_height, self.value["height"])

        if not isinstance(width, (int, float)) or not isinstance(height, (int, float)):
            error_value = _error_to_all(self, "Width and height must be numbers.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        width = int(width)
        height = int(height)
        if width <= 0 or height <= 0:
            error_value = _error_to_all(self, "Width and height must be positive.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
        resized = image_obj.resize((width, height), resample=resample)
        self.values["image"] = TypedValue(resized, ImageType())
        self.display_value = f"{width} x {height}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_resized_{id(self)}"

    def get_code_comment(self):
        return f"Resize image to {self.value['width']}x{self.value['height']}"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        width = self.value.get("width", 128)
        height = self.value.get("height", 128)
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}.resize(({width}, {height}), resample=3)  # LANCZOS=3"
        return code


class ImageCropNode(Node):
    """Crop an image to a rectangular region."""

    def __init__(self, x, y, x0=0, y0=0, width=64, height=64):
        super().__init__(x, y, 180, 110, title="Image Crop")
        self.value = {"x": x0, "y": y0, "width": width, "height": height}
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_input("x", [IntType()])
        self.add_input("y", [IntType()])
        self.add_input("width", [IntType()])
        self.add_input("height", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        typed_x = self._get_input_value(1, TypedValue(self.value["x"], IntType()))
        typed_y = self._get_input_value(2, TypedValue(self.value["y"], IntType()))
        typed_width = self._get_input_value(3, TypedValue(self.value["width"], IntType()))
        typed_height = self._get_input_value(4, TypedValue(self.value["height"], IntType()))

        error = self._propagate_errors(typed_image, typed_x, typed_y, typed_width, typed_height)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        x = int(self._unwrap_value(typed_x, self.value["x"]))
        y = int(self._unwrap_value(typed_y, self.value["y"]))
        width = int(self._unwrap_value(typed_width, self.value["width"]))
        height = int(self._unwrap_value(typed_height, self.value["height"]))

        if width <= 0 or height <= 0:
            error_value = _error_to_all(self, "Width and height must be positive.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        crop_box = (x, y, x + width, y + height)
        try:
            cropped = image_obj.crop(crop_box)
        except Exception as exc:  # pragma: no cover - depends on Pillow behavior
            error_value = _error_to_all(self, f"Failed to crop image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        self.values["image"] = TypedValue(cropped, ImageType())
        self.display_value = f"{width} x {height}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_cropped_{id(self)}"

    def get_code_comment(self):
        x = self.value.get("x", 0)
        y = self.value.get("y", 0)
        w = self.value.get("width", 64)
        h = self.value.get("height", 64)
        return f"Crop image to ({x}, {y}, {x+w}, {y+h})"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        x = self.value.get("x", 0)
        y = self.value.get("y", 0)
        w = self.value.get("width", 64)
        h = self.value.get("height", 64)
        crop_box = (x, y, x + w, y + h)
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}.crop({crop_box})"
        return code


class ImageConvertModeNode(Node, EditableNodeMixin):
    """Convert an image to a different mode (e.g., RGB -> L)."""

    def __init__(self, x, y, mode="RGB"):
        super().__init__(x, y, 180, 100, title="Image Convert")
        self.value = mode
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_input("mode", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, mode)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, self.value)
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        typed_mode = self._get_input_value(1, self.value)

        error = self._propagate_errors(typed_image, typed_mode)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        mode = self._unwrap_value(typed_mode, self.value)
        if not mode:
            error_value = _error_to_all(self, "Mode is required for conversion.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        try:
            converted = image_obj.convert(str(mode))
        except Exception as exc:  # pragma: no cover - depends on Pillow behavior
            error_value = _error_to_all(self, f"Failed to convert image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        self.values["image"] = TypedValue(converted, ImageType())
        self.display_value = f"Mode: {converted.mode}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_converted_{id(self)}"

    def get_code_comment(self):
        return f"Convert image to mode: {self.value}"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        mode = repr(self.value)
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}.convert({mode})"
        return code


class ImageToArrayNode(Node):
    """Convert a Pillow image into a nested RGBA array."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="Image To Array")
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_output("array", [_rgba_array_type()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["array"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        error = self._propagate_errors(typed_image)
        if error:
            self.values["array"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["array"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        rows, width, height = _image_to_rgba_rows(image_obj)

        self.values["array"] = TypedValue(rows, _rgba_array_type())
        self.display_value = f"RGBA {width}x{height} -> array"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_to_array_{id(self)}"

    def get_code_comment(self):
        return "Convert image to nested RGBA array"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}_img_rgba = {input_var}.convert('RGBA') if {input_var}.mode != 'RGBA' else {input_var}\n"
        code += f"{indent}_w, _h = _img_rgba.size\n"
        code += f"{indent}_pixels = list(_img_rgba.getdata())\n"
        code += f"{indent}{output_var} = [_pixels[i:i+_w] for i in range(0, len(_pixels), _w)]"
        return code


class ImageToMatrixNode(Node):
    """Convert a Pillow image into a Matrix[Int] of RGBA tuples per row.

    The matrix is represented as rows of pixel tuples, identical to ImageToArray,
    but typed as Matrix[Int] with implied tuple elements. This integrates with
    matrix operations in the type system.
    """

    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="Image To Matrix")
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        # Matrix of Ints; rows contain tuples of ints (RGBA)
        self.add_output("matrix", [MatrixType(IntType())])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["matrix"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        error = self._propagate_errors(typed_image)
        if error:
            self.values["matrix"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["matrix"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        rows, width, height = _image_to_rgba_rows(image_obj)

        # Provide MatrixType with dimensions when possible
        self.values["matrix"] = TypedValue(rows, MatrixType(IntType(), rows=height, cols=width))
        self.display_value = f"RGBA {width}x{height} -> matrix"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_to_matrix_{id(self)}"

    def get_code_comment(self):
        return "Convert image to Matrix of pixel tuples"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}_img_rgba = {input_var}.convert('RGBA') if {input_var}.mode != 'RGBA' else {input_var}\n"
        code += f"{indent}_w, _h = _img_rgba.size\n"
        code += f"{indent}_pixels = list(_img_rgba.getdata())\n"
        code += f"{indent}{output_var} = [_pixels[i:i+_w] for i in range(0, len(_pixels), _w)]  # Matrix rows\n"
        return code


class ArrayToImageNode(Node, EditableNodeMixin):
    """Convert a nested RGBA array back into a Pillow image."""

    def __init__(self, x, y, mode="RGBA"):
        super().__init__(x, y, 190, 110, title="Array To Image")
        self.value = mode
        self.display_value = "No array"
        self.add_input("array", [_rgba_array_type(), ArrayType(AnyType())])
        self.add_input("mode", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, mode)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, self.value)
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def _normalize_pixel(self, pixel, expected_channels):
        if isinstance(pixel, (list, tuple)):
            comps = list(pixel)
        else:
            comps = [pixel]

        if len(comps) != expected_channels:
            raise ValueError(f"Expected {expected_channels} channels, got {len(comps)}")

        normalized = []
        for comp in comps:
            try:
                normalized.append(max(0, min(255, int(comp))))
            except Exception as exc:
                raise ValueError(f"Invalid channel value: {comp}") from exc
        return tuple(normalized)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_array = self._get_input_value(0)
        typed_mode = self._get_input_value(1, TypedValue(self.value, StringType()))

        error = self._propagate_errors(typed_array, typed_mode)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        array_value = self._unwrap_value(typed_array)
        mode_value = self._unwrap_value(typed_mode, self.value)

        if array_value is None:
            error_value = _error_to_all(self, "Array input is missing.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        if not isinstance(mode_value, str) or not mode_value:
            error_value = _error_to_all(self, "Mode must be a non-empty string.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        mode = mode_value.upper()
        channels_by_mode = {"RGBA": 4, "RGB": 3, "L": 1}
        if mode not in channels_by_mode:
            error_value = _error_to_all(self, f"Unsupported mode: {mode}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        if not isinstance(array_value, (list, tuple)) or not array_value:
            error_value = _error_to_all(self, "Array input must be a non-empty 2D list or tuple.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        first_row = array_value[0]
        if not isinstance(first_row, (list, tuple)) or not first_row:
            error_value = _error_to_all(self, "Array rows must be non-empty lists or tuples.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        width = len(first_row)
        normalized_rows = []
        try:
            for row in array_value:
                if not isinstance(row, (list, tuple)) or len(row) != width:
                    raise ValueError("All rows must be the same length and iterable.")
                normalized_row = [self._normalize_pixel(px, channels_by_mode[mode]) for px in row]
                normalized_rows.append(normalized_row)
        except ValueError as exc:
            error_value = _error_to_all(self, f"Invalid pixel data: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        height = len(normalized_rows)
        flat_pixels = [px for row in normalized_rows for px in row]

        try:
            new_image = Image.new(mode, (width, height))
            new_image.putdata(flat_pixels)
        except Exception as exc:  # pragma: no cover - depends on Pillow internals
            error_value = _error_to_all(self, f"Failed to create image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        self.values["image"] = TypedValue(new_image, ImageType())
        self.display_value = f"{mode} {width}x{height}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"array_to_image_{id(self)}"

    def get_code_comment(self):
        return "Convert nested array to Pillow image"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn_array = self.input_sockets[0].get('connection')
        array_var = variable_map.get(id(conn_array['source_node']), "pixels") if conn_array else "pixels"
        mode_literal = repr(self.value)
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import Image\n"
        code += f"{indent}_mode = {mode_literal}.upper()\n"
        code += f"{indent}_channels = 4 if _mode == 'RGBA' else (3 if _mode == 'RGB' else 1)\n"
        code += f"{indent}_rows = {array_var}\n"
        code += f"{indent}_width = len(_rows[0]) if _rows else 0\n"
        code += f"{indent}_flat = [tuple(max(0, min(255, int(c))) for c in px) for row in _rows for px in row]\n"
        code += f"{indent}{output_var} = Image.new(_mode, (_width, len(_rows)))\n"
        code += f"{indent}{output_var}.putdata(_flat)"
        return code


class MatrixToImageNode(Node, EditableNodeMixin):
    """Convert a Matrix[Int] (rows of RGBA tuples) back into a Pillow image."""

    def __init__(self, x, y, mode="RGBA"):
        super().__init__(x, y, 190, 110, title="Matrix To Image")
        self.value = mode
        self.display_value = "No matrix"
        self.add_input("matrix", [MatrixType(IntType())])
        self.add_input("mode", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, mode)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, self.value)
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def _normalize_pixel(self, pixel, expected_channels):
        if isinstance(pixel, (list, tuple)):
            comps = list(pixel)
        else:
            comps = [pixel]

        if len(comps) != expected_channels:
            raise ValueError(f"Expected {expected_channels} channels, got {len(comps)}")

        normalized = []
        for comp in comps:
            try:
                normalized.append(max(0, min(255, int(comp))))
            except Exception as exc:
                raise ValueError(f"Invalid channel value: {comp}") from exc
        return tuple(normalized)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_matrix = self._get_input_value(0)
        typed_mode = self._get_input_value(1, TypedValue(self.value, StringType()))

        error = self._propagate_errors(typed_matrix, typed_mode)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        matrix_value = self._unwrap_value(typed_matrix)
        mode_value = self._unwrap_value(typed_mode, self.value)

        if matrix_value is None:
            error_value = _error_to_all(self, "Matrix input is missing.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        if not isinstance(mode_value, str) or not mode_value:
            error_value = _error_to_all(self, "Mode must be a non-empty string.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        mode = mode_value.upper()
        channels_by_mode = {"RGBA": 4, "RGB": 3, "L": 1}
        if mode not in channels_by_mode:
            error_value = _error_to_all(self, f"Unsupported mode: {mode}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        if not isinstance(matrix_value, (list, tuple)) or not matrix_value:
            error_value = _error_to_all(self, "Matrix input must be a non-empty 2D list or tuple.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        first_row = matrix_value[0]
        if not isinstance(first_row, (list, tuple)) or not first_row:
            error_value = _error_to_all(self, "Matrix rows must be non-empty lists or tuples.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        width = len(first_row)
        normalized_rows = []
        try:
            for row in matrix_value:
                if not isinstance(row, (list, tuple)) or len(row) != width:
                    raise ValueError("All rows must be the same length and iterable.")
                normalized_row = [self._normalize_pixel(px, channels_by_mode[mode]) for px in row]
                normalized_rows.append(normalized_row)
        except ValueError as exc:
            error_value = _error_to_all(self, f"Invalid pixel data: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        height = len(normalized_rows)
        flat_pixels = [px for row in normalized_rows for px in row]

        try:
            new_image = Image.new(mode, (width, height))
            new_image.putdata(flat_pixels)
        except Exception as exc:  # pragma: no cover - depends on Pillow internals
            error_value = _error_to_all(self, f"Failed to create image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        self.values["image"] = TypedValue(new_image, ImageType())
        self.display_value = f"{mode} {width}x{height}"

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"matrix_to_image_{id(self)}"

    def get_code_comment(self):
        return "Convert matrix rows to Pillow image"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn_matrix = self.input_sockets[0].get('connection')
        matrix_var = variable_map.get(id(conn_matrix['source_node']), "matrix") if conn_matrix else "matrix"
        mode_literal = repr(self.value)
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import Image\n"
        code += f"{indent}_mode = {mode_literal}.upper()\n"
        code += f"{indent}_channels = 4 if _mode == 'RGBA' else (3 if _mode == 'RGB' else 1)\n"
        code += f"{indent}_rows = {matrix_var}\n"
        code += f"{indent}_width = len(_rows[0]) if _rows else 0\n"
        code += f"{indent}_flat = [tuple(max(0, min(255, int(c))) for c in px) for row in _rows for px in row]\n"
        code += f"{indent}{output_var} = Image.new(_mode, (_width, len(_rows)))\n"
        code += f"{indent}{output_var}.putdata(_flat)"
        return code


class ImageRotateNode(Node, EditableNodeMixin):
    """Rotate an image by a specified angle (in degrees)."""

    def __init__(self, x, y, angle=0):
        super().__init__(x, y, 170, 100, title="Image Rotate")
        self.value = angle
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_input("angle", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, angle)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, int, self.value)
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        typed_angle = self._get_input_value(1, TypedValue(self.value, IntType()))

        error = self._propagate_errors(typed_image, typed_angle)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        angle = self._unwrap_value(typed_angle, self.value)
        try:
            rotated = image_obj.rotate(float(angle), expand=True)
            self.values["image"] = TypedValue(rotated, ImageType())
            self.display_value = f"Rotated {angle}°"
        except Exception as exc:  # pragma: no cover
            error_value = _error_to_all(self, f"Failed to rotate image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_rotated_{id(self)}"

    def get_code_comment(self):
        return f"Rotate image by {self.value} degrees"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        angle = self.value
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}.rotate({angle}, expand=True)"
        return code


class ImageFlipNode(Node, EditableNodeMixin):
    """Flip an image horizontally or vertically."""

    def __init__(self, x, y, direction="horizontal"):
        super().__init__(x, y, 170, 100, title="Image Flip")
        self.value = direction
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_input("direction", [StringType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, direction)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, str, self.value)
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        typed_direction = self._get_input_value(1, TypedValue(self.value, StringType()))

        error = self._propagate_errors(typed_image, typed_direction)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        direction = str(self._unwrap_value(typed_direction, self.value)).lower()
        
        try:
            if direction in ("h", "horizontal", "left_right"):
                flipped = image_obj.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                display_dir = "horizontal"
            elif direction in ("v", "vertical", "top_bottom"):
                flipped = image_obj.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                display_dir = "vertical"
            else:
                error_value = _error_to_all(self, f"Invalid direction: {direction}. Use 'horizontal' or 'vertical'.", ["image"])
                self.display_value = self.format_display_value(error_value)
                return
            
            self.values["image"] = TypedValue(flipped, ImageType())
            self.display_value = f"Flipped {display_dir}"
        except Exception as exc:  # pragma: no cover
            error_value = _error_to_all(self, f"Failed to flip image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_flipped_{id(self)}"

    def get_code_comment(self):
        return f"Flip image {self.value}"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        
        direction = str(self.value).lower()
        if direction in ("h", "horizontal", "left_right"):
            method = "FLIP_LEFT_RIGHT"
        else:
            method = "FLIP_TOP_BOTTOM"
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}.transpose(Image.Transpose.{method})"
        return code


class ImageBlurNode(Node, EditableNodeMixin):
    """Apply a Gaussian blur filter to an image."""

    def __init__(self, x, y, radius=5):
        super().__init__(x, y, 170, 100, title="Image Blur")
        self.value = radius
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_input("radius", [IntType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()
        EditableNodeMixin.__init_editable__(self, radius)

    def handle_event(self, event, global_state, connections):
        edit_result = EditableNodeMixin.handle_editable_event(self, event, int, self.value)
        if edit_result:
            return True
        return super().handle_event(event, global_state, connections)

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        typed_radius = self._get_input_value(1, TypedValue(self.value, IntType()))

        error = self._propagate_errors(typed_image, typed_radius)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        radius = int(self._unwrap_value(typed_radius, self.value))
        if radius < 0:
            error_value = _error_to_all(self, "Blur radius must be non-negative.", ["image"])
            self.display_value = self.format_display_value(error_value)
            return

        try:
            from PIL import ImageFilter
            blurred = image_obj.filter(ImageFilter.GaussianBlur(radius=radius))
            self.values["image"] = TypedValue(blurred, ImageType())
            self.display_value = f"Blur r={radius}"
        except Exception as exc:  # pragma: no cover
            error_value = _error_to_all(self, f"Failed to blur image: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_blurred_{id(self)}"

    def get_code_comment(self):
        return f"Apply Gaussian blur with radius {self.value}"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        radius = self.value
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import ImageFilter\n"
        code += f"{indent}{output_var} = {input_var}.filter(ImageFilter.GaussianBlur(radius={radius}))"
        return code


class ImageEdgeDetectNode(Node):
    """Apply edge detection to an image using the FIND_EDGES filter."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 100, title="Image Edges")
        self.display_value = "No image"
        self.add_input("image", [ImageType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            return

        typed_image = self._get_input_value(0)
        error = self._propagate_errors(typed_image)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            return

        try:
            from PIL import ImageFilter
            edges = image_obj.filter(ImageFilter.FIND_EDGES)
            self.values["image"] = TypedValue(edges, ImageType())
            self.display_value = "Edges detected"
        except Exception as exc:  # pragma: no cover
            error_value = _error_to_all(self, f"Failed to detect edges: {exc}", ["image"])
            self.display_value = self.format_display_value(error_value)

    def draw(self, surface, font):
        super().draw(surface, font)
        self.auto_resize_for_text(self.display_value, font)
        self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_edges_{id(self)}"

    def get_code_comment(self):
        return "Detect edges in image"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}from PIL import ImageFilter\n"
        code += f"{indent}{output_var} = {input_var}.filter(ImageFilter.FIND_EDGES)"
        return code


class ImageDisplayNode(Node):
    """Display an image visually on the node for inspection."""

    def __init__(self, x, y):
        super().__init__(x, y, 256, 256, title="Image Display")
        self.display_value = "No image"
        self.cached_image = None
        self._display_cache = {}  # Performance: cache resized images {(width, height, mode): PIL.Image}
        self.add_input("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            self.cached_image = None
            return

        typed_image = self._get_input_value(0)
        error = self._propagate_errors(typed_image)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            self.cached_image = None
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.display_value = self.format_display_value(image_obj)
            self.cached_image = None
            return

        self.cached_image = image_obj
        self.display_value = f"{image_obj.mode} {image_obj.width}x{image_obj.height}"

    def draw(self, surface, font):
        import pygame
        
        super().draw(surface, font)
        
        # Draw title (already done by super)
        # Draw the image if available
        if self.cached_image is not None:
            try:
                # Get the content area (below title)
                content_y = self.rect.y + 25
                content_height = self.rect.height - 30
                content_width = self.rect.width - 10
                
                # Calculate scaled size to fit in node while maintaining aspect ratio
                img_width = self.cached_image.width
                img_height = self.cached_image.height
                aspect_ratio = img_width / img_height if img_height > 0 else 1
                
                # Scale to fit
                if content_width / aspect_ratio <= content_height:
                    # Width is limiting factor
                    scaled_width = int(content_width)
                    scaled_height = int(content_width / aspect_ratio)
                else:
                    # Height is limiting factor
                    scaled_height = int(content_height)
                    scaled_width = int(content_height * aspect_ratio)
                
                # Resize PIL image for display
                resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
                display_image = self.cached_image.resize((scaled_width, scaled_height), resample=resample)
                
                # Convert PIL image to pygame surface
                # First convert to RGB mode if needed (pygame works best with RGB)
                if display_image.mode != 'RGB':
                    display_image = display_image.convert('RGB')
                
                # Create pygame surface from PIL image data
                pil_string = display_image.tobytes()
                pygame_image = pygame.image.fromstring(pil_string, (scaled_width, scaled_height), 'RGB')
                
                # Center the image in the content area
                img_x = self.rect.x + (self.rect.width - scaled_width) // 2
                img_y = content_y + (content_height - scaled_height) // 2
                
                surface.blit(pygame_image, (img_x, img_y))
            except Exception as e:  # pragma: no cover - display errors
                # If conversion fails, show the metadata
                display_text = f"{self.cached_image.mode}\n{self.cached_image.width}x{self.cached_image.height}"
                self.draw_content_area(surface, font, display_text)
        else:
            # Show status message
            self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_display_{id(self)}"

    def get_code_comment(self):
        return "Display image (visual node)"

    def generate_code(self, indent_level, variable_map):
        # This is a display node, typically doesn't generate useful code
        return ""


class ImagePreviewNode(Node):
    """Preview an image visually while passing it through."""

    def __init__(self, x, y):
        super().__init__(x, y, 256, 256, title="Image Preview")
        self.display_value = "No image"
        self.cached_image = None
        self.add_input("image", [ImageType()])
        self.add_output("image", [ImageType()])
        self._update_socket_positions()

    def compute(self):
        pillow_error = _require_pillow(self)
        if pillow_error:
            self.values["image"] = pillow_error
            self.display_value = self.format_display_value(pillow_error)
            self.cached_image = None
            return

        typed_image = self._get_input_value(0)
        error = self._propagate_errors(typed_image)
        if error:
            self.values["image"] = error
            self.display_value = self.format_display_value(error)
            self.cached_image = None
            return

        image_obj = _ensure_image_value(self, typed_image)
        if isinstance(image_obj, TypedValue):
            self.values["image"] = image_obj
            self.display_value = self.format_display_value(image_obj)
            self.cached_image = None
            return

        self.cached_image = image_obj
        self.values["image"] = typed_image
        self.display_value = f"{image_obj.mode} {image_obj.width}x{image_obj.height}"

    def draw(self, surface, font):
        import pygame
        
        super().draw(surface, font)
        
        # Draw the image if available
        if self.cached_image is not None:
            try:
                # Get the content area (below title)
                content_y = self.rect.y + 25
                content_height = self.rect.height - 30
                content_width = self.rect.width - 10
                
                # Calculate scaled size to fit in node while maintaining aspect ratio
                img_width = self.cached_image.width
                img_height = self.cached_image.height
                aspect_ratio = img_width / img_height if img_height > 0 else 1
                
                # Scale to fit
                if content_width / aspect_ratio <= content_height:
                    # Width is limiting factor
                    scaled_width = int(content_width)
                    scaled_height = int(content_width / aspect_ratio)
                else:
                    # Height is limiting factor
                    scaled_height = int(content_height)
                    scaled_width = int(content_height * aspect_ratio)
                
                # Resize PIL image for display
                resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
                display_image = self.cached_image.resize((scaled_width, scaled_height), resample=resample)
                
                # Convert PIL image to pygame surface
                # First convert to RGB mode if needed (pygame works best with RGB)
                if display_image.mode != 'RGB':
                    display_image = display_image.convert('RGB')
                
                # Create pygame surface from PIL image data
                pil_string = display_image.tobytes()
                pygame_image = pygame.image.fromstring(pil_string, (scaled_width, scaled_height), 'RGB')
                
                # Center the image in the content area
                img_x = self.rect.x + (self.rect.width - scaled_width) // 2
                img_y = content_y + (content_height - scaled_height) // 2
                
                surface.blit(pygame_image, (img_x, img_y))
            except Exception as e:  # pragma: no cover - display errors
                # If conversion fails, show the metadata
                display_text = f"{self.cached_image.mode}\n{self.cached_image.width}x{self.cached_image.height}"
                self.draw_content_area(surface, font, display_text)
        else:
            # Show status message
            self.draw_content_area(surface, font, self.display_value)

    def get_code_variable_name(self):
        return f"image_preview_{id(self)}"

    def get_code_comment(self):
        return "Preview image (pass-through)"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        conn = self.input_sockets[0].get('connection')
        input_var = variable_map.get(id(conn['source_node']), "image") if conn else "image"
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{output_var} = {input_var}"
        return code
