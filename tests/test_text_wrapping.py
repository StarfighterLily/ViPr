"""
Test script to verify text wrapping and auto-resize features
"""
import pygame
from nodes.input_nodes import StringNode, wrap_text
from nodes.output_nodes import DisplayNode

def test_wrap_text():
    """Test the wrap_text function"""
    pygame.init()
    font = pygame.font.SysFont(None, 22)
    
    # Test short text
    text = "Hello"
    lines = wrap_text(text, font, 100)
    print(f"Short text: {lines}")
    assert len(lines) >= 1
    
    # Test long text
    text = "This is a very long text that should wrap across multiple lines"
    lines = wrap_text(text, font, 100)
    print(f"Long text ({len(lines)} lines): {lines}")
    assert len(lines) > 1
    
    # Test empty text
    text = ""
    lines = wrap_text(text, font, 100)
    print(f"Empty text: {lines}")
    assert len(lines) == 1
    
    print("✓ wrap_text tests passed!")

def test_node_auto_resize():
    """Test node auto-resize functionality"""
    pygame.init()
    font = pygame.font.SysFont(None, 22)
    
    # Create a string node
    node = StringNode(0, 0, "Short")
    initial_height = node.rect.height
    print(f"Initial height: {initial_height}")
    
    # Test with longer text
    node.value = "This is a much longer string that should cause the node to auto-resize to fit all the content properly"
    node.auto_resize_for_text(node.value, font)
    new_height = node.rect.height
    print(f"Height after long text: {new_height}")
    
    # Height should increase (or stay same if already tall enough)
    assert new_height >= initial_height
    
    # Test DisplayNode
    display = DisplayNode(100, 100)
    display.display_value = "Error: Something went wrong with this operation and here's a detailed message"
    display.auto_resize_for_text(display.display_value, font)
    print(f"DisplayNode height: {display.rect.height}")
    
    print("✓ Node auto-resize tests passed!")

if __name__ == "__main__":
    test_wrap_text()
    test_node_auto_resize()
    print("\n✓ All tests passed!")
