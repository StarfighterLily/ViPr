"""Tests for delay node cyclic data flow functionality"""
import pytest
import pygame
from nodes.delay_node import DelayNode
from nodes.arithmetic_nodes import AddNode
from nodes.input_nodes import IntegerNode
from nodes.output_nodes import DisplayNode
from execution.engine import ExecutionEngine
from type_system.value_types import TypedValue, IntType


# Initialize pygame for node tests
pygame.init()


class TestDelayNodeBasics:
    """Test basic DelayNode functionality"""
    
    def test_delay_node_initialization(self):
        """Test that DelayNode initializes correctly"""
        delay = DelayNode(100, 100, default_value=0)
        
        assert len(delay.input_sockets) == 1
        assert len(delay.output_sockets) == 1
        assert delay.input_sockets[0]['name'] == 'in'
        assert delay.output_sockets[0]['name'] == 'out'
        assert delay.default_value == 0
        assert delay.iteration_count == 0
    
    def test_delay_node_default_value(self):
        """Test that DelayNode outputs default value on first compute"""
        delay = DelayNode(100, 100, default_value=42)
        delay.compute()
        output = delay.values['out']
        
        assert isinstance(output, TypedValue)
        assert output.value == 42
    
    def test_delay_node_stores_input(self):
        """Test that DelayNode stores input after compute"""
        delay = DelayNode(100, 100, default_value=0)
        
        # Create input node
        input_node = IntegerNode(0, 0, value=99)
        input_node._update_socket_positions()
        delay._update_socket_positions()
        
        # Connect input
        conn = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': delay,
            'target_socket': delay.input_sockets[0]
        }
        delay.input_sockets[0]['connection'] = conn
        
        # First compute - should output default
        input_node.compute()
        delay.compute()
        assert delay.values['out'].value == 0
        
        # Update for next iteration
        delay.update_for_next_iteration()
        assert delay.iteration_count == 1
        assert delay.get_stored_value().value == 99
    
    def test_delay_node_second_iteration(self):
        """Test that DelayNode outputs previous input on second iteration"""
        delay = DelayNode(100, 100, default_value=0)
        input_node = IntegerNode(0, 0, value=99)
        input_node._update_socket_positions()
        delay._update_socket_positions()
        
        conn = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': delay,
            'target_socket': delay.input_sockets[0]
        }
        delay.input_sockets[0]['connection'] = conn
        
        # First iteration
        input_node.compute()
        delay.compute()
        assert delay.values['out'].value == 0
        delay.update_for_next_iteration()
        
        # Second iteration
        input_node.compute()
        delay.compute()
        assert delay.values['out'].value == 99
        delay.update_for_next_iteration()
        assert delay.iteration_count == 2
    
    def test_delay_node_reset(self):
        """Test that DelayNode reset works correctly"""
        delay = DelayNode(100, 100, default_value=5)
        delay.iteration_count = 10
        delay.stored_value = TypedValue(999, IntType())
        
        delay.reset()
        
        assert delay.iteration_count == 0
        assert delay.stored_value.value == 5
        assert delay._pending_value is None
    
    def test_delay_node_set_default_value(self):
        """Test setting default value after initialization"""
        delay = DelayNode(100, 100, default_value=0)
        delay.set_default_value(77)
        
        assert delay.default_value == 77
        assert delay.stored_value.value == 77


class TestIterativeExecution:
    """Test ExecutionEngine with iterative execution"""
    
    def test_find_delay_nodes(self):
        """Test that engine correctly finds delay nodes"""
        engine = ExecutionEngine()
        
        delay1 = DelayNode(100, 100)
        delay2 = DelayNode(200, 100)
        add_node = AddNode(300, 100)
        
        nodes = [delay1, add_node, delay2]
        
        delay_nodes = engine._find_delay_nodes(nodes)
        
        assert len(delay_nodes) == 2
        assert delay1 in delay_nodes
        assert delay2 in delay_nodes
        assert add_node not in delay_nodes
    
    def test_simple_feedback_loop(self):
        """Test execution of a simple feedback loop: Accumulator pattern"""
        # Create: IntegerNode(5) -> AddNode -> Delay -> DisplayNode
        # Feedback: AddNode.out -> Delay.in, Delay.out -> AddNode.b
        
        input_node = IntegerNode(100, 100, value=5)
        add_node = AddNode(300, 100)
        delay_node = DelayNode(500, 100, default_value=0)
        output_node = DisplayNode(700, 100)
        
        nodes = [input_node, add_node, delay_node, output_node]
        
        # Update socket positions
        for node in nodes:
            node._update_socket_positions()
        
        # Connect: Input -> Add.a
        conn1 = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[0]
        }
        add_node.input_sockets[0]['connection'] = conn1
        
        # Connect: Delay -> Add.b
        conn2 = {
            'source_node': delay_node,
            'source_socket': delay_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[1]
        }
        add_node.input_sockets[1]['connection'] = conn2
        
        # Connect: Add -> Delay
        conn3 = {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': delay_node,
            'target_socket': delay_node.input_sockets[0]
        }
        delay_node.input_sockets[0]['connection'] = conn3
        
        # Connect: Add -> Output
        conn4 = {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': output_node,
            'target_socket': output_node.input_sockets[0]
        }
        output_node.input_sockets[0]['connection'] = conn4
        
        connections = [conn1, conn2, conn3, conn4]
        
        # Execute
        engine = ExecutionEngine()
        success, error_msg, error_node = engine.execute(
            nodes, connections, max_iterations=5
        )
        
        # Verify
        assert success, f"Execution failed: {error_msg}"
        
        # Sequence: 5+0=5, 5+5=10, 5+10=15, 5+15=20, 5+20=25
        assert add_node.values['sum'].value == 25
        assert delay_node.values['out'].value == 20  # Previous iteration
        # DisplayNode stores the received value in display_value attribute
        assert output_node.display_value == 25  # Should receive final Add output
    
    def test_convergence_detection(self):
        """Test that convergence detection stops iteration early"""
        # Create a simple system that converges quickly
        input_node = IntegerNode(100, 100, value=1)
        delay_node = DelayNode(300, 100, default_value=0)
        
        nodes = [input_node, delay_node]
        
        for node in nodes:
            node._update_socket_positions()
        
        # Connect: Input -> Delay
        conn = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': delay_node,
            'target_socket': delay_node.input_sockets[0]
        }
        delay_node.input_sockets[0]['connection'] = conn
        
        connections = [conn]
        
        # Execute with high max_iterations (should stop early due to convergence)
        engine = ExecutionEngine()
        success, error_msg, error_node = engine.execute(
            nodes, connections, max_iterations=1000
        )
        
        assert success
        # Should have stopped after 2-3 iterations (convergence reached)
        # (first iteration outputs default 0, second outputs 1, third also 1 = convergence)
        assert engine.iteration_count < 100  # Should be much less than 1000
    
    def test_max_iteration_limit(self):
        """Test that execution stops at max_iterations even without convergence"""
        input_node = IntegerNode(100, 100, value=1)
        add_node = AddNode(300, 100)
        delay_node = DelayNode(500, 100, default_value=0)
        
        nodes = [input_node, add_node, delay_node]
        
        for node in nodes:
            node._update_socket_positions()
        
        # Connect: Input -> Add.a
        conn1 = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[0]
        }
        add_node.input_sockets[0]['connection'] = conn1
        
        # Connect: Delay -> Add.b
        conn2 = {
            'source_node': delay_node,
            'source_socket': delay_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[1]
        }
        add_node.input_sockets[1]['connection'] = conn2
        
        # Connect: Add -> Delay
        conn3 = {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': delay_node,
            'target_socket': delay_node.input_sockets[0]
        }
        delay_node.input_sockets[0]['connection'] = conn3
        
        connections = [conn1, conn2, conn3]
        
        # Execute with low max_iterations
        engine = ExecutionEngine()
        success, error_msg, error_node = engine.execute(
            nodes, connections, max_iterations=5
        )
        
        assert success
        assert engine.iteration_count == 4  # 5 iterations (0-4), last iteration number is 4
    
    def test_execution_count_tracking(self):
        """Test that execution counts are properly tracked"""
        input_node = IntegerNode(100, 100, value=5)
        add_node = AddNode(300, 100)
        delay_node = DelayNode(500, 100, default_value=0)
        
        nodes = [input_node, add_node, delay_node]
        
        for node in nodes:
            node._update_socket_positions()
        
        # Connect all nodes
        conn1 = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[0]
        }
        add_node.input_sockets[0]['connection'] = conn1
        
        conn2 = {
            'source_node': delay_node,
            'source_socket': delay_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[1]
        }
        add_node.input_sockets[1]['connection'] = conn2
        
        conn3 = {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': delay_node,
            'target_socket': delay_node.input_sockets[0]
        }
        delay_node.input_sockets[0]['connection'] = conn3
        
        connections = [conn1, conn2, conn3]
        
        engine = ExecutionEngine()
        success, _, _ = engine.execute(nodes, connections, max_iterations=4)
        
        assert success
        # Each node should have been executed multiple times
        # (once per iteration, plus possible convergence stops)
        assert engine.execution_count[input_node.id] >= 2
        assert engine.execution_count[add_node.id] >= 2
        assert engine.execution_count[delay_node.id] >= 2


class TestBackwardsCompatibility:
    """Test that single-pass execution still works for acyclic graphs"""
    
    def test_acyclic_execution_unchanged(self):
        """Test that acyclic graphs execute without delay nodes"""
        input_node = IntegerNode(100, 100, value=5)
        add_node = AddNode(300, 100)
        output_node = DisplayNode(500, 100)
        
        nodes = [input_node, add_node, output_node]
        
        for node in nodes:
            node._update_socket_positions()
        
        # Connect normally (no cycles)
        conn1 = {
            'source_node': input_node,
            'source_socket': input_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[0]
        }
        add_node.input_sockets[0]['connection'] = conn1
        
        conn2 = {
            'source_node': add_node,
            'source_socket': add_node.output_sockets[0],
            'target_node': output_node,
            'target_socket': output_node.input_sockets[0]
        }
        output_node.input_sockets[0]['connection'] = conn2
        
        # Add a constant to the second input
        from nodes.input_nodes import IntegerNode as ConstNode
        const_node = ConstNode(200, 100, value=3)
        const_node._update_socket_positions()
        
        conn3 = {
            'source_node': const_node,
            'source_socket': const_node.output_sockets[0],
            'target_node': add_node,
            'target_socket': add_node.input_sockets[1]
        }
        add_node.input_sockets[1]['connection'] = conn3
        
        nodes = [input_node, const_node, add_node, output_node]
        connections = [conn1, conn2, conn3]
        
        # Execute
        engine = ExecutionEngine()
        success, error_msg, error_node = engine.execute(nodes, connections)
        
        assert success, f"Acyclic execution failed: {error_msg}"
        assert add_node.values['sum'].value == 8  # 5 + 3
        
        # Should have only done single pass (iteration_count should be 0)
        # (it's only set in iterative execution)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
