import pytest

pytest.importorskip("PIL")
from PIL import Image

from execution.engine import ExecutionEngine
from nodes.image_nodes import (
    ImageLoadNode,
    ImageSizeNode,
    ImageResizeNode,
    ImageCropNode,
    ImageConvertModeNode,
    ImageToArrayNode,
    ArrayToImageNode,
)
from nodes.input_nodes import ArrayNode


def _make_image(path, size=(10, 10), color=(255, 0, 0, 255)):
    image = Image.new("RGBA", size, color)
    image.save(path)
    return path


def _connect(source_node, source_idx, target_node, target_idx):
    conn = {
        "source_node": source_node,
        "source_socket": source_node.output_sockets[source_idx],
        "target_node": target_node,
        "target_socket": target_node.input_sockets[target_idx],
    }
    target_node.input_sockets[target_idx]["connection"] = conn
    return conn


def test_image_load_and_size(tmp_path):
    img_path = _make_image(tmp_path / "sample.png", size=(12, 8))

    load = ImageLoadNode(0, 0, path=str(img_path))
    size = ImageSizeNode(0, 0)

    connections = [
        _connect(load, 0, size, 0),
    ]

    engine = ExecutionEngine()
    success, msg, err_node = engine.execute([load, size], connections)

    assert success, msg
    assert size.values["width"].value == 12
    assert size.values["height"].value == 8


def test_resize_and_crop_flow(tmp_path):
    img_path = _make_image(tmp_path / "pipeline.png", size=(10, 10))

    load = ImageLoadNode(0, 0, path=str(img_path))
    resize = ImageResizeNode(0, 0, width=6, height=4)
    crop = ImageCropNode(0, 0, x0=1, y0=1, width=3, height=2)
    size = ImageSizeNode(0, 0)

    connections = [
        _connect(load, 0, resize, 0),
        _connect(resize, 0, crop, 0),
        _connect(crop, 0, size, 0),
    ]

    engine = ExecutionEngine()
    success, msg, err_node = engine.execute([load, resize, crop, size], connections)

    assert success, msg
    assert size.values["width"].value == 3
    assert size.values["height"].value == 2


def test_image_convert_mode(tmp_path):
    img_path = _make_image(tmp_path / "convert.png", size=(5, 5))

    load = ImageLoadNode(0, 0, path=str(img_path))
    convert = ImageConvertModeNode(0, 0, mode="L")

    connections = [
        _connect(load, 0, convert, 0),
    ]

    engine = ExecutionEngine()
    success, msg, err_node = engine.execute([load, convert], connections)

    assert success, msg
    assert convert.values["image"].value.mode == "L"


def test_image_to_array(tmp_path):
    img_path = _make_image(tmp_path / "to_array.png", size=(2, 1), color=(1, 2, 3, 4))

    load = ImageLoadNode(0, 0, path=str(img_path))
    to_array = ImageToArrayNode(0, 0)

    connections = [
        _connect(load, 0, to_array, 0),
    ]

    engine = ExecutionEngine()
    success, msg, err_node = engine.execute([load, to_array], connections)

    assert success, msg
    array_value = to_array.values["array"].value
    assert isinstance(array_value, list)
    assert len(array_value) == 1
    assert array_value[0][0] == (1, 2, 3, 4)


def test_array_to_image():
    pixel_rows = [
        [(10, 20, 30, 40), (50, 60, 70, 80)],
        [(90, 100, 110, 120), (130, 140, 150, 160)],
    ]

    array_input = ArrayNode(0, 0, value=pixel_rows)
    to_image = ArrayToImageNode(0, 0)
    size = ImageSizeNode(0, 0)

    connections = [
        _connect(array_input, 0, to_image, 0),
        _connect(to_image, 0, size, 0),
    ]

    engine = ExecutionEngine()
    success, msg, err_node = engine.execute([array_input, to_image, size], connections)

    assert success, msg
    result_image = to_image.values["image"].value
    assert result_image.mode == "RGBA"
    assert result_image.size == (2, 2)
    assert list(result_image.getdata()) == [val for row in pixel_rows for val in row]
    assert size.values["width"].value == 2
    assert size.values["height"].value == 2
