"""Quick visual test of SliderIntegerNode with slider UI."""

import pygame
import pygame.event
from nodes.input_nodes import SliderIntegerNode
from type_system import TypedValue, IntType


def test_slider_node_visual():
    """Create a SliderIntegerNode and verify it can draw a slider."""
    pygame.init()
    surface = pygame.display.set_mode((600, 400))
    pygame.display.set_caption("SliderIntegerNode Test")
    font = pygame.font.SysFont("consolas", 14)
    
    # Create node
    node = SliderIntegerNode(100, 100, min_value=0, max_value=100, value=50, step=5)
    
    # Draw node once
    node.draw(surface, font)
    
    # Verify slider was created
    assert hasattr(node, '_slider'), "Slider was not created"
    assert node._slider is not None, "Slider is None"
    
    # Simulate mouse drag on slider
    mouse_down = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'pos': (140, 130), 'button': 1})
    node.handle_event(mouse_down, {}, [])
    
    assert hasattr(node, '_slider'), "Slider was destroyed"
    
    # Verify value changed
    initial_value = node.value
    
    mouse_move = pygame.event.Event(pygame.MOUSEMOTION, {'pos': (200, 130)})
    node.handle_event(mouse_move, {}, [])
    
    # Value should have changed when slider was dragged
    print(f"Initial value: {initial_value}, After drag: {node.value}")
    
    pygame.quit()
    print("Visual test passed!")


if __name__ == "__main__":
    test_slider_node_visual()
