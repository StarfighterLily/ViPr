"""
Integration tests for ViPr application with ExecutionEngine
"""
import pytest
import pygame
from main import ViPrApplication
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode
from nodes.output_nodes import DisplayNode


def test_execution_engine_integration():
    """Test that the execution engine is properly integrated into the application"""
    # Initialize pygame (required for ViPrApplication)
    pygame.init()
    
    # Create application
    app = ViPrApplication()
    
    # Verify execution engine is initialized
    assert app.execution_engine is not None
    assert app.execution_error is None
    assert app.error_node is None
    
    # Verify initial state
    assert len(app.nodes) == 0  # No default nodes anymore
    assert len(app.connections) == 0
    
    # Clean up
    pygame.quit()


def test_execution_with_simple_graph():
    """Test execution of a simple graph"""
    pygame.init()
    
    app = ViPrApplication()
    
    # Clear default nodes
    app.nodes = []
    app.connections = []
    
    # Create simple graph: Integer(5) -> Display
    int_node = IntegerNode(100, 100, value=5)
    display_node = DisplayNode(300, 100)
    
    app.nodes = [int_node, display_node]
    
    # Create connection
    connection = {
        'source_node': int_node,
        'source_socket': int_node.output_sockets[0],
        'target_node': display_node,
        'target_socket': display_node.input_sockets[0]
    }
    app.connections = [connection]
    display_node.input_sockets[0]['connection'] = connection
    
    # Update socket positions
    int_node._update_socket_positions()
    display_node._update_socket_positions()
    
    # Execute
    app.update()
    
    # Verify no errors
    assert app.execution_error is None
    assert app.error_node is None
    
    # Verify execution happened
    from type_system import TypedValue, IntType
    assert isinstance(int_node.values['out'], TypedValue)
    assert int_node.values['out'].value == 5
    assert int_node.values['out'].type == IntType()
    assert display_node.display_value == 5
    
    pygame.quit()


def test_execution_with_cycle_detection():
    """Test that cycle detection works in the application"""
    pygame.init()
    
    app = ViPrApplication()
    
    # Clear default nodes
    app.nodes = []
    app.connections = []
    
    # Create cyclic graph: Add -> Add (cycle)
    add1 = AddNode(100, 100)
    add2 = AddNode(300, 100)
    
    app.nodes = [add1, add2]
    
    # Create cycle: add1.out -> add2.a, add2.out -> add1.a
    conn1 = {
        'source_node': add1,
        'source_socket': add1.output_sockets[0],
        'target_node': add2,
        'target_socket': add2.input_sockets[0]
    }
    conn2 = {
        'source_node': add2,
        'source_socket': add2.output_sockets[0],
        'target_node': add1,
        'target_socket': add1.input_sockets[0]
    }
    
    app.connections = [conn1, conn2]
    add2.input_sockets[0]['connection'] = conn1
    add1.input_sockets[0]['connection'] = conn2
    
    # Update socket positions
    add1._update_socket_positions()
    add2._update_socket_positions()
    
    # Execute
    app.update()
    
    # Verify cycle was detected
    assert app.execution_error is not None
    assert "Cycle detected" in app.execution_error
    assert app.error_node is not None
    
    pygame.quit()


def test_dirty_state_tracking():
    """Test that dirty state is properly tracked"""
    pygame.init()
    
    app = ViPrApplication()
    
    # Clear default nodes
    app.nodes = []
    app.connections = []
    
    # Create simple graph
    int_node = IntegerNode(100, 100, value=5)
    add_node = AddNode(300, 100)
    
    app.nodes = [int_node, add_node]
    
    # Create connection
    connection = {
        'source_node': int_node,
        'source_socket': int_node.output_sockets[0],
        'target_node': add_node,
        'target_socket': add_node.input_sockets[0]
    }
    app.connections = [connection]
    add_node.input_sockets[0]['connection'] = connection
    
    # Update socket positions
    int_node._update_socket_positions()
    add_node._update_socket_positions()
    
    # First execution
    app.update()
    
    # Verify execution happened
    from type_system import TypedValue, IntType
    assert isinstance(int_node.values['out'], TypedValue)
    assert int_node.values['out'].value == 5
    
    # Mark node as dirty
    app.execution_engine.mark_dirty(int_node, app.nodes, app.connections)
    
    # Verify dirty nodes are tracked
    assert int_node.id in app.execution_engine.dirty_nodes
    
    pygame.quit()


def test_connection_type_validation():
    """Test that type validation prevents incompatible connections"""
    pygame.init()
    
    app = ViPrApplication()
    
    # Clear default nodes
    app.nodes = []
    app.connections = []
    
    # Create nodes with different types
    int_node = IntegerNode(100, 100, value=5)
    add_node = AddNode(300, 100)
    
    app.nodes = [int_node, add_node]
    
    # Update socket positions
    int_node._update_socket_positions()
    add_node._update_socket_positions()
    
    # Test valid connection (Int -> Int/Float)
    source_socket = int_node.output_sockets[0]
    target_socket = add_node.input_sockets[0]
    
    is_valid, error_msg = app.validate_connection_types(source_socket, target_socket)
    
    # Int should be compatible with numeric inputs
    assert is_valid, f"Int should be compatible with Add node input: {error_msg}"
    assert error_msg is None
    
    # Test that validation method exists and works
    from type_system import IntType, StringType
    
    # Create mock sockets with incompatible types
    mock_source = {
        'output_types': [IntType()]
    }
    mock_target = {
        'accepted_types': [StringType()]
    }
    
    is_valid, error_msg = app.validate_connection_types(mock_source, mock_target)
    
    # Int should not be compatible with String
    assert not is_valid, "Int should not be compatible with String"
    assert error_msg is not None
    assert "Type mismatch" in error_msg
    
    pygame.quit()


def test_connection_visual_feedback():
    """Test that type error messages are displayed"""
    pygame.init()
    
    app = ViPrApplication()
    
    # Verify initial state
    assert app.type_error_message is None
    assert app.type_error_timer == 0
    
    # Simulate a type error
    app.type_error_message = "Type mismatch: Cannot connect ['Int'] to ['String']"
    app.type_error_timer = 180
    
    # Verify error is set
    assert app.type_error_message is not None
    assert app.type_error_timer > 0
    
    # Simulate updates to countdown timer
    for _ in range(180):
        app.update()
    
    # Verify error message is cleared after timer expires
    assert app.type_error_message is None
    assert app.type_error_timer == 0
    
    pygame.quit()
