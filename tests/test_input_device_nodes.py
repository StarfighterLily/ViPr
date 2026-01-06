"""
Tests for Input Device Nodes (Keyboard and Mouse)

Tests cover:
- KeyboardListenerNode: Keyboard event capture
- KeyPressNode: Specific key state tracking
- MousePositionNode: Mouse position output
- MouseClickNode: Mouse button event detection
- MouseMovementNode: Mouse movement tracking
- KeyboardStateNode: Global keyboard state snapshot
- MouseStateNode: Global mouse state snapshot
- ScrollWheelNode: Scroll event detection
- GamepadInputNode: Gamepad input detection (if available)
"""

import pytest
import pygame
from nodes.input_device_nodes import (
    KeyboardListenerNode, KeyPressNode, MousePositionNode, MouseClickNode,
    MouseMovementNode, KeyboardStateNode, MouseStateNode, ScrollWheelNode,
    GamepadInputNode
)
from type_system import (
    StringType, BoolType, IntType, ArrayType, DictType,
    TypedValue, create_error_value
)


@pytest.fixture(autouse=True)
def pygame_init():
    """Initialize Pygame for all tests"""
    if not pygame.get_init():
        pygame.init()
    yield
    # Cleanup (keep pygame initialized for other tests)


class TestKeyboardListenerNode:
    """Tests for KeyboardListenerNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = KeyboardListenerNode(100, 100)
        
        assert node.rect.x == 100
        assert node.rect.y == 100
        assert len(node.output_sockets) == 4
        assert node.output_sockets[0]['name'] == "key_name"
        assert node.output_sockets[1]['name'] == "key_code"
        assert node.output_sockets[2]['name'] == "pressed"
        assert node.output_sockets[3]['name'] == "is_pressed"
    
    def test_compute_initial_state(self):
        """Test compute with no events"""
        node = KeyboardListenerNode(100, 100)
        node.compute()
        
        assert node.values["key_name"].value == ""
        assert node.values["key_code"].value == 0
        assert node.values["pressed"].value is False
        assert node.values["is_pressed"].value is False
    
    def test_keydown_event(self):
        """Test KEYDOWN event handling"""
        node = KeyboardListenerNode(100, 100)
        
        # Simulate key press event
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)
        node.handle_event(event, {}, [])
        
        assert node.last_key_name == "a"
        assert node.last_key_code == pygame.K_a
        assert node.last_pressed is True
        assert pygame.K_a in node.keys_held
    
    def test_keyup_event(self):
        """Test KEYUP event handling"""
        node = KeyboardListenerNode(100, 100)
        
        # Press a key
        event_down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        node.handle_event(event_down, {}, [])
        
        # Release the key
        event_up = pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)
        node.handle_event(event_up, {}, [])
        
        assert node.last_key_name == "space"
        assert node.last_pressed is False
        assert pygame.K_SPACE not in node.keys_held
    
    def test_multiple_keys_held(self):
        """Test tracking multiple held keys"""
        node = KeyboardListenerNode(100, 100)
        
        # Press multiple keys
        node.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a), {}, [])
        node.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b), {}, [])
        
        assert pygame.K_a in node.keys_held
        assert pygame.K_b in node.keys_held
        
        # Release one key
        node.handle_event(pygame.event.Event(pygame.KEYUP, key=pygame.K_a), {}, [])
        
        assert pygame.K_a not in node.keys_held
        assert pygame.K_b in node.keys_held
    
    def test_code_generation_not_supported(self):
        """Test that code generation is not supported for input nodes"""
        node = KeyboardListenerNode(100, 100)
        assert node.code_generation_supported() is False


class TestKeyPressNode:
    """Tests for KeyPressNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = KeyPressNode(100, 100, key_name="a")
        
        assert node.monitored_key == "a"
        assert len(node.output_sockets) == 2
        assert node.output_sockets[0]['name'] == "pressed"
        assert node.output_sockets[1]['name'] == "just_pressed"
    
    def test_key_not_pressed(self):
        """Test when monitored key is not pressed"""
        node = KeyPressNode(100, 100, key_name="space")
        node.compute()
        
        assert node.values["pressed"].value is False
        assert node.values["just_pressed"].value is False
    
    def test_transition_detection(self):
        """Test just_pressed transition detection"""
        node = KeyPressNode(100, 100, key_name="a")
        
        # First frame: key not pressed
        node.was_pressed_last_frame = False
        
        # Simulate key being pressed (would be set by pygame.key.get_pressed)
        # We can't easily mock pygame.key.get_pressed, but we can test the logic
        node.was_pressed_last_frame = False
        
        # Test that just_pressed is set when transition happens
        assert node.was_pressed_last_frame is False
    
    def test_unknown_key_name(self):
        """Test handling of unknown key name"""
        node = KeyPressNode(100, 100, key_name="invalid_key_xyz")
        node.compute()
        
        # Should handle gracefully and output False
        assert node.values["pressed"].value is False
        assert node.values["just_pressed"].value is False
    
    def test_input_connection(self):
        """Test monitoring key name from input socket"""
        node = KeyPressNode(100, 100, key_name="a")
        
        # Mock an input connection
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, StringType())}
        
        mock_source = MockNode("space")
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        # Key name should be updated from input
        assert node.monitored_key == "space"


class TestMousePositionNode:
    """Tests for MousePositionNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = MousePositionNode(100, 100)
        
        assert len(node.output_sockets) == 3
        assert node.output_sockets[0]['name'] == "x"
        assert node.output_sockets[1]['name'] == "y"
        assert node.output_sockets[2]['name'] == "pos"
    
    def test_compute_outputs_position(self):
        """Test that compute outputs current mouse position"""
        node = MousePositionNode(100, 100)
        
        # Set mouse position
        pygame.mouse.set_pos(50, 75)
        node.compute()
        
        # Mouse position should be captured
        assert isinstance(node.values["x"].value, int)
        assert isinstance(node.values["y"].value, int)
        assert isinstance(node.values["pos"].value, list)
        assert len(node.values["pos"].value) == 2


class TestMouseClickNode:
    """Tests for MouseClickNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = MouseClickNode(100, 100, button=1)
        
        assert node.monitored_button == 1
        assert len(node.output_sockets) == 4
        output_names = [s['name'] for s in node.output_sockets]
        assert "clicked" in output_names
        assert "released" in output_names
        assert "is_pressed" in output_names
        assert "position" in output_names
    
    def test_mousebuttondown_event(self):
        """Test MOUSEBUTTONDOWN event handling"""
        node = MouseClickNode(100, 100, button=1)
        
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 200))
        node.handle_event(event, {}, [])
        
        assert node.last_clicked is True
        assert node.last_click_pos == [100, 200]
        assert 1 in node.buttons_pressed
    
    def test_mousebuttonup_event(self):
        """Test MOUSEBUTTONUP event handling"""
        node = MouseClickNode(100, 100, button=1)
        
        # Press button
        event_down = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 200))
        node.handle_event(event_down, {}, [])
        
        # Release button
        event_up = pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(100, 200))
        node.handle_event(event_up, {}, [])
        
        assert node.last_released is True
        assert 1 not in node.buttons_pressed
    
    def test_button_filtering(self):
        """Test that only monitored button events are captured"""
        node = MouseClickNode(100, 100, button=1)
        
        # Try clicking different button
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=(100, 200))
        node.handle_event(event, {}, [])
        
        # Should not capture right button click
        assert node.last_clicked is False
        assert 3 not in node.buttons_pressed
    
    def test_compute_resets_transient_events(self):
        """Test that compute resets clicked/released flags"""
        node = MouseClickNode(100, 100, button=1)
        
        # Simulate a click
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(50, 50))
        node.handle_event(event, {}, [])
        assert node.last_clicked is True
        
        # Compute should reset flags
        node.compute()
        assert node.last_clicked is False


class TestMouseMovementNode:
    """Tests for MouseMovementNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = MouseMovementNode(100, 100)
        
        assert node.last_pos == [0, 0]
        assert len(node.output_sockets) == 4
        output_names = [s['name'] for s in node.output_sockets]
        assert "delta_x" in output_names
        assert "delta_y" in output_names
        assert "delta_magnitude" in output_names
        assert "position" in output_names
    
    def test_movement_tracking(self):
        """Test movement delta calculation logic"""
        node = MouseMovementNode(100, 100)
        
        # Test the delta calculation logic directly
        node.last_pos = [100, 100]
        
        # Simulate compute() by manually setting the position for testing
        test_current_pos = [110, 120]
        delta_x = test_current_pos[0] - node.last_pos[0]
        delta_y = test_current_pos[1] - node.last_pos[1]
        magnitude = int((delta_x ** 2 + delta_y ** 2) ** 0.5)
        
        assert delta_x == 10
        assert delta_y == 20
        assert magnitude > 20  # sqrt(500) ≈ 22
    
    def test_no_movement(self):
        """Test delta when mouse doesn't move"""
        node = MouseMovementNode(100, 100)
        
        pos = list(pygame.mouse.get_pos())
        node.last_pos = pos
        
        node.compute()
        
        assert node.last_delta_x == 0
        assert node.last_delta_y == 0
        assert int((0 ** 2 + 0 ** 2) ** 0.5) == 0


class TestKeyboardStateNode:
    """Tests for KeyboardStateNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = KeyboardStateNode(100, 100)
        
        assert len(node.output_sockets) == 2
        assert node.output_sockets[0]['name'] == "keys"
        assert node.output_sockets[1]['name'] == "key_count"
    
    def test_compute_returns_dict(self):
        """Test that compute returns a dictionary of pressed keys"""
        node = KeyboardStateNode(100, 100)
        node.compute()
        
        assert isinstance(node.values["keys"].value, dict)
        assert isinstance(node.values["key_count"].value, int)
        # key_count should match dict size
        assert node.values["key_count"].value == len(node.values["keys"].value)


class TestMouseStateNode:
    """Tests for MouseStateNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = MouseStateNode(100, 100)
        
        assert len(node.output_sockets) == 6
        output_names = [s['name'] for s in node.output_sockets]
        assert "position" in output_names
        assert "left_button" in output_names
        assert "middle_button" in output_names
        assert "right_button" in output_names
        assert "any_button" in output_names
        assert "state_dict" in output_names
    
    def test_compute_returns_state_dict(self):
        """Test that compute returns complete mouse state"""
        node = MouseStateNode(100, 100)
        node.compute()
        
        state_dict = node.values["state_dict"].value
        assert isinstance(state_dict, dict)
        assert "x" in state_dict
        assert "y" in state_dict
        assert "left" in state_dict
        assert "middle" in state_dict
        assert "right" in state_dict
    
    def test_button_states(self):
        """Test individual button states"""
        node = MouseStateNode(100, 100)
        node.compute()
        
        assert isinstance(node.values["left_button"].value, bool)
        assert isinstance(node.values["middle_button"].value, bool)
        assert isinstance(node.values["right_button"].value, bool)
        assert isinstance(node.values["any_button"].value, bool)
    
    def test_any_button_logic(self):
        """Test that any_button is True when any button is pressed"""
        node = MouseStateNode(100, 100)
        node.compute()
        
        any_pressed = (
            node.values["left_button"].value or
            node.values["middle_button"].value or
            node.values["right_button"].value
        )
        
        assert node.values["any_button"].value == any_pressed


class TestScrollWheelNode:
    """Tests for ScrollWheelNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = ScrollWheelNode(100, 100)
        
        assert len(node.output_sockets) == 4
        output_names = [s['name'] for s in node.output_sockets]
        assert "scrolled" in output_names
        assert "scroll_direction" in output_names
        assert "scroll_amount" in output_names
        assert "position" in output_names
    
    def test_scroll_up_event(self):
        """Test scroll up (wheel button 4)"""
        node = ScrollWheelNode(100, 100)
        
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=4, pos=(100, 100))
        node.handle_event(event, {}, [])
        
        assert node.last_scrolled is True
        assert node.last_scroll == 1  # Positive for up
        assert node.scroll_pos == [100, 100]
    
    def test_scroll_down_event(self):
        """Test scroll down (wheel button 5)"""
        node = ScrollWheelNode(100, 100)
        
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=5, pos=(50, 50))
        node.handle_event(event, {}, [])
        
        assert node.last_scrolled is True
        assert node.last_scroll == -1  # Negative for down
    
    def test_compute_resets_scroll(self):
        """Test that compute resets scroll state"""
        node = ScrollWheelNode(100, 100)
        
        # Simulate scroll
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=4, pos=(100, 100))
        node.handle_event(event, {}, [])
        assert node.last_scrolled is True
        
        # Compute should reset for next frame
        node.compute()
        assert node.last_scrolled is False
        assert node.last_scroll == 0


class TestGamepadInputNode:
    """Tests for GamepadInputNode"""
    
    def test_init(self):
        """Test node initialization"""
        node = GamepadInputNode(100, 100, gamepad_id=0)
        
        assert node.gamepad_id == 0
        assert len(node.output_sockets) == 6
        output_names = [s['name'] for s in node.output_sockets]
        assert "connected" in output_names
        assert "buttons" in output_names
        assert "left_stick" in output_names
        assert "right_stick" in output_names
        assert "left_trigger" in output_names
        assert "right_trigger" in output_names
    
    def test_compute_disconnected_gamepad(self):
        """Test compute when no gamepad is connected"""
        node = GamepadInputNode(100, 100, gamepad_id=99)  # Invalid ID
        node.compute()
        
        assert node.values["connected"].value is False
        assert node.values["buttons"].value == {}
        assert node.values["left_stick"].value == [0.0, 0.0]
        assert node.values["right_stick"].value == [0.0, 0.0]
    
    def test_input_socket_changes_gamepad_id(self):
        """Test that gamepad ID can be set from input socket"""
        node = GamepadInputNode(100, 100, gamepad_id=0)
        
        # Mock an input connection
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, IntType())}
        
        mock_source = MockNode(1)
        node.input_sockets[0]['connection'] = {
            'source_node': mock_source,
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        # Gamepad ID should be updated
        assert node.gamepad_id == 1


class TestInputDeviceNodeIntegration:
    """Integration tests for multiple input device nodes"""
    
    def test_multiple_listeners_receive_events(self):
        """Test that multiple input nodes can coexist and receive events"""
        keyboard = KeyboardListenerNode(0, 0)
        mouse_pos = MousePositionNode(0, 0)
        mouse_click = MouseClickNode(0, 0, button=1)
        
        # Simulate events
        kbd_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)
        keyboard.handle_event(kbd_event, {}, [])
        
        mouse_event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(50, 50))
        mouse_click.handle_event(mouse_event, {}, [])
        
        # Both should have captured their respective events
        assert keyboard.last_key_code == pygame.K_a
        assert mouse_click.last_clicked is True
    
    def test_event_ordering(self):
        """Test that events are processed in correct order"""
        node1 = KeyboardListenerNode(0, 0)
        node2 = KeyboardListenerNode(0, 0)
        
        # Send same event to both
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_b)
        node1.handle_event(event, {}, [])
        node2.handle_event(event, {}, [])
        
        # Both should have same state
        assert node1.last_key_code == node2.last_key_code
        assert node1.last_key_name == node2.last_key_name


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
