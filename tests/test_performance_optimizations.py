"""Performance test to verify optimizations are working"""
import pygame
import time
from main import ViPrApplication
from nodes.image_nodes import ImageDisplayNode
from nodes.input_nodes import IntegerNode

def test_render_performance():
    """Test that render performance improvements are in place"""
    pygame.init()
    
    app = ViPrApplication()
    
    # Verify cache attributes exist
    assert hasattr(app, '_canvas_surface'), "Canvas surface cache missing"
    assert hasattr(app, '_canvas_dimensions'), "Canvas dimensions cache missing"
    # Note: _scaled_canvas_cache removed - doesn't work with dynamic content
    
    # Add some nodes to the graph
    node1 = IntegerNode(100, 100, value=5)
    node2 = IntegerNode(300, 100, value=10)
    app.nodes = [node1, node2]
    
    # Render once to initialize caches
    app.render()
    
    # Verify canvas surface was created and cached
    assert app._canvas_surface is not None, "Canvas surface not cached"
    assert app._canvas_dimensions is not None, "Canvas dimensions not cached"
    
    # Store references to cached objects
    original_canvas = app._canvas_surface
    
    # Render again - should reuse cached surfaces
    app.render()
    
    # Verify same surface objects are reused (not recreated)
    assert app._canvas_surface is original_canvas, "Canvas surface was unnecessarily recreated"
    
    # Change zoom level - canvas dimensions change so surface should be recreated
    old_dims = app._canvas_dimensions
    app.zoom_level = 1.5
    app.render()
    
    # Verify dimensions tracking works
    assert app._canvas_dimensions != old_dims, "Canvas dimensions should change with zoom"
    
    pygame.quit()
    print("✓ All performance optimizations verified")


def test_image_display_cache():
    """Test that image display node has caching"""
    pygame.init()
    
    node = ImageDisplayNode(100, 100)
    
    # Verify cache exists
    assert hasattr(node, '_display_cache'), "Image display cache missing"
    assert isinstance(node._display_cache, dict), "Display cache should be a dict"
    
    pygame.quit()
    print("✓ Image display caching verified")


def test_text_wrapping_cache():
    """Test that nodes have text wrapping cache"""
    pygame.init()
    
    node = IntegerNode(100, 100, value=42)
    
    # Verify cache exists
    assert hasattr(node, '_wrapped_text_cache'), "Text wrapping cache missing"
    assert isinstance(node._wrapped_text_cache, dict), "Wrapped text cache should be a dict"
    
    pygame.quit()
    print("✓ Text wrapping cache verified")


if __name__ == "__main__":
    test_render_performance()
    test_image_display_cache()
    test_text_wrapping_cache()
    print("\n✅ All performance optimization tests passed!")
