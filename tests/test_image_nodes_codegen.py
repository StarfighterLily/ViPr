import pytest

pytest.importorskip("PIL")
from PIL import Image

from nodes.image_nodes import (
    ImageLoadNode,
    ImageSizeNode,
    ImageResizeNode,
    ImageCropNode,
    ImageConvertModeNode,
)
from execution.code_generator import CodeGenerator


def _make_image(path, size=(10, 10), color=(255, 0, 0, 255)):
    image = Image.new("RGBA", size, color)
    image.save(path)
    return path


def test_image_load_code_generation(tmp_path):
    """Test code generation for ImageLoadNode"""
    img_path = _make_image(tmp_path / "test.png")
    load = ImageLoadNode(0, 0, path=str(img_path))
    
    code = load.generate_code(0, {})
    assert "Image.open" in code
    assert str(img_path) in code
    assert "convert('RGBA')" in code


def test_image_size_code_generation():
    """Test code generation for ImageSizeNode"""
    size = ImageSizeNode(0, 0)
    code = size.generate_code(0, {})
    assert ".size" in code
    assert "image_size_" in code


def test_image_resize_code_generation():
    """Test code generation for ImageResizeNode"""
    resize = ImageResizeNode(0, 0, width=256, height=256)
    code = resize.generate_code(0, {})
    assert ".resize(" in code
    assert "256" in code
    assert "LANCZOS" in code


def test_image_crop_code_generation():
    """Test code generation for ImageCropNode"""
    crop = ImageCropNode(0, 0, x0=10, y0=20, width=50, height=60)
    code = crop.generate_code(0, {})
    assert ".crop(" in code
    assert "(10, 20, 60, 80)" in code


def test_image_convert_code_generation():
    """Test code generation for ImageConvertModeNode"""
    convert = ImageConvertModeNode(0, 0, mode="L")
    code = convert.generate_code(0, {})
    assert ".convert(" in code
    assert "'L'" in code


def test_image_nodes_in_code_generator(tmp_path):
    """Test full pipeline code generation with image nodes"""
    img_path = _make_image(tmp_path / "pipeline.png", size=(10, 10))
    
    # Create a simple pipeline: Load -> Resize -> Convert
    load = ImageLoadNode(0, 0, path=str(img_path))
    resize = ImageResizeNode(100, 0, width=5, height=5)
    convert = ImageConvertModeNode(200, 0, mode="L")
    
    # Set up connections
    load_conn = {
        "from_node": id(load),
        "to_node": id(resize),
        "from_socket": 0,
        "to_socket": 0,
    }
    resize_conn = {
        "from_node": id(resize),
        "to_node": id(convert),
        "from_socket": 0,
        "to_socket": 0,
    }
    
    gen = CodeGenerator([load, resize, convert], [load_conn, resize_conn])
    code = gen.generate()
    
    # Should contain code from all nodes
    assert "Image.open" in code or "from PIL import Image" in code
    assert ".resize(" in code
    assert ".convert(" in code
