"""Test coordinate transformation for zoom and pan"""
import pygame
from main import ViPrApplication
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode


def test_screen_to_world_transformation():
    """Test that screen_to_world and world_to_screen are inverse operations"""
    pygame.init()
    app = ViPrApplication()
    
    # Test at default zoom and pan
    screen_pos = (100, 200)
    world_pos = app.screen_to_world(screen_pos)
    back_to_screen = app.world_to_screen(world_pos)
    
    assert abs(back_to_screen[0] - screen_pos[0]) < 0.1
    assert abs(back_to_screen[1] - screen_pos[1]) < 0.1
    
    # Test with zoom
    app.zoom_level = 2.0
    world_pos = app.screen_to_world(screen_pos)
    back_to_screen = app.world_to_screen(world_pos)
    
    assert abs(back_to_screen[0] - screen_pos[0]) < 0.1
    assert abs(back_to_screen[1] - screen_pos[1]) < 0.1
    
    # Test with pan
    app.zoom_level = 1.0
    app.pan_offset = [100, 50]
    world_pos = app.screen_to_world(screen_pos)
    back_to_screen = app.world_to_screen(world_pos)
    
    assert abs(back_to_screen[0] - screen_pos[0]) < 0.1
    assert abs(back_to_screen[1] - screen_pos[1]) < 0.1
    
    # Test with both zoom and pan
    app.zoom_level = 1.5
    app.pan_offset = [200, 100]
    world_pos = app.screen_to_world(screen_pos)
    back_to_screen = app.world_to_screen(world_pos)
    
    assert abs(back_to_screen[0] - screen_pos[0]) < 0.1
    assert abs(back_to_screen[1] - screen_pos[1]) < 0.1
    
    pygame.quit()


def test_node_coordinates_after_zoom():
    """Test that nodes maintain their world position after zoom"""
    pygame.init()
    app = ViPrApplication()
    
    # Create a node at world position (200, 300)
    node = IntegerNode(200, 300, value=5)
    app.nodes = [node]
    
    # Store original world position
    orig_world_x = node.rect.x
    orig_world_y = node.rect.y
    
    # Zoom in
    app.zoom_level = 2.0
    
    # Node's world position should not change
    assert node.rect.x == orig_world_x
    assert node.rect.y == orig_world_y
    
    # But its screen position should change
    screen_pos = app.world_to_screen((node.rect.x, node.rect.y))
    expected_screen_x = node.rect.x * app.zoom_level - app.pan_offset[0]
    expected_screen_y = node.rect.y * app.zoom_level - app.pan_offset[1]
    
    assert abs(screen_pos[0] - expected_screen_x) < 0.1
    assert abs(screen_pos[1] - expected_screen_y) < 0.1
    
    pygame.quit()


def test_node_coordinates_after_pan():
    """Test that nodes maintain their world position after pan"""
    pygame.init()
    app = ViPrApplication()
    
    # Create a node at world position (200, 300)
    node = IntegerNode(200, 300, value=5)
    app.nodes = [node]
    
    # Store original world position
    orig_world_x = node.rect.x
    orig_world_y = node.rect.y
    
    # Pan the canvas
    app.pan_offset = [100, 50]
    
    # Node's world position should not change
    assert node.rect.x == orig_world_x
    assert node.rect.y == orig_world_y
    
    # But its screen position should change
    screen_pos = app.world_to_screen((node.rect.x, node.rect.y))
    expected_screen_x = node.rect.x * app.zoom_level - app.pan_offset[0]
    expected_screen_y = node.rect.y * app.zoom_level - app.pan_offset[1]
    
    assert abs(screen_pos[0] - expected_screen_x) < 0.1
    assert abs(screen_pos[1] - expected_screen_y) < 0.1
    
    pygame.quit()


def test_socket_coordinates_consistency():
    """Test that socket positions are in world coordinates"""
    pygame.init()
    app = ViPrApplication()
    
    # Create two nodes
    node1 = IntegerNode(100, 100, value=5)
    node2 = AddNode(300, 100)
    app.nodes = [node1, node2]
    
    # Get socket positions (should be in world coordinates)
    output_socket = node1.output_sockets[0]
    input_socket = node2.input_sockets[0]
    
    # Socket positions should be relative to node world positions
    assert output_socket['pos'][0] == output_socket['rect'].centerx
    assert output_socket['pos'][1] == output_socket['rect'].centery
    
    # After zoom, socket world positions should remain the same
    app.zoom_level = 2.0
    
    # Socket rects should still be in world coordinates (nodes store world coords)
    assert output_socket['pos'][0] == output_socket['rect'].centerx
    assert output_socket['pos'][1] == output_socket['rect'].centery
    
    pygame.quit()


def test_context_menu_positioning():
    """Test that context menu uses screen coordinates for positioning"""
    pygame.init()
    app = ViPrApplication()
    
    # Create context menu at screen position
    screen_pos = (150, 200)
    world_pos = (400, 500)  # Different from screen pos due to zoom/pan
    
    from ui.context_menu import ContextMenu
    menu = ContextMenu(screen_pos, {}, app.nodes, world_pos=world_pos)
    
    # Menu position should be at screen coordinates
    assert menu.pos == screen_pos
    assert menu.menu_rect.x == screen_pos[0]
    assert menu.menu_rect.y == screen_pos[1]
    
    # But world_pos should be used for node creation
    assert menu.world_pos == world_pos
    
    pygame.quit()


if __name__ == "__main__":
    test_screen_to_world_transformation()
    test_node_coordinates_after_zoom()
    test_node_coordinates_after_pan()
    test_socket_coordinates_consistency()
    test_context_menu_positioning()
    print("All coordinate transformation tests passed!")
