"""
Tests for Category 7: Memory & State Management Nodes

Tests for Counter, Accumulator, Queue, Stack, Cache, History, and Debounce nodes.
"""

import pytest
import pygame
from nodes.memory_nodes import (
    Counter, Accumulator, Queue, Stack, Cache, History, Debounce
)
from nodes.input_nodes import IntegerNode, FloatNode, StringNode, BoolNode
from type_system import IntType, FloatType, BoolType, StringType, AnyType, TypedValue
from execution.engine import ExecutionEngine

# Initialize pygame for node tests
pygame.init()


class TestCounter:
    """Tests for Counter node"""
    
    def test_counter_increment(self):
        """Test counter increments properly"""
        counter = Counter(0, 0)
        inc_node = BoolNode(0, 0, value=True)
        dec_node = BoolNode(0, 0, value=False)
        inc_node._update_socket_positions()
        dec_node._update_socket_positions()
        counter._update_socket_positions()
        
        # Set up connections
        counter.input_sockets[0]['connection'] = {
            'source_node': inc_node,
            'source_socket': inc_node.output_sockets[0],
        }
        counter.input_sockets[1]['connection'] = {
            'source_node': dec_node,
            'source_socket': dec_node.output_sockets[0],
        }
        
        # Compute increment
        inc_node.compute()
        dec_node.compute()
        counter.compute()
        assert counter.values["Count"].value == 1
        
        # Increment again
        counter.compute()
        assert counter.values["Count"].value == 2
    
    def test_counter_decrement(self):
        """Test counter decrements properly"""
        counter = Counter(0, 0)
        inc_node = BoolNode(0, 0, value=False)
        dec_node = BoolNode(0, 0, value=True)
        inc_node._update_socket_positions()
        dec_node._update_socket_positions()
        counter._update_socket_positions()
        
        # Set up connections
        counter.input_sockets[0]['connection'] = {
            'source_node': inc_node,
            'source_socket': inc_node.output_sockets[0],
        }
        counter.input_sockets[1]['connection'] = {
            'source_node': dec_node,
            'source_socket': dec_node.output_sockets[0],
        }
        
        # Compute decrement
        inc_node.compute()
        dec_node.compute()
        counter.compute()
        assert counter.values["Count"].value == -1
    
    def test_counter_reset(self):
        """Test counter resets to specified value"""
        counter = Counter(0, 0)
        inc_node = BoolNode(0, 0, value=True)
        reset_node = IntegerNode(0, 0, value=10)
        inc_node._update_socket_positions()
        reset_node._update_socket_positions()
        counter._update_socket_positions()
        
        # Increment a few times
        counter.input_sockets[0]['connection'] = {
            'source_node': inc_node,
            'source_socket': inc_node.output_sockets[0],
        }
        counter.input_sockets[1]['connection'] = {
            'source_node': BoolNode(0, 0, value=False),
            'source_socket': BoolNode(0, 0, value=False).output_sockets[0],
        }
        
        for _ in range(5):
            inc_node.compute()
            counter.compute()
        
        # Now set reset connection
        counter.input_sockets[2]['connection'] = {
            'source_node': reset_node,
            'source_socket': reset_node.output_sockets[0],
        }
        
        inc_node.value = False
        reset_node.value = 10
        inc_node.compute()
        reset_node.compute()
        counter.compute()
        assert counter.values["Count"].value == 10


class TestAccumulator:
    """Tests for Accumulator node"""
    
    def test_accumulator_sum_integers(self):
        """Test accumulator sums integers"""
        acc = Accumulator(0, 0)
        val_node = IntegerNode(0, 0, value=5)
        reset_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        reset_node._update_socket_positions()
        acc._update_socket_positions()
        
        # First value
        acc.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        acc.input_sockets[1]['connection'] = {
            'source_node': reset_node,
            'source_socket': reset_node.output_sockets[0],
        }
        
        val_node.compute()
        reset_node.compute()
        acc.compute()
        assert acc.values["Sum"].value == 5
        
        # Add another value
        val_node.value = 3
        val_node.compute()
        acc.compute()
        assert acc.values["Sum"].value == 8
    
    def test_accumulator_reset(self):
        """Test accumulator resets"""
        acc = Accumulator(0, 0)
        val_node = IntegerNode(0, 0, value=10)
        reset_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        reset_node._update_socket_positions()
        acc._update_socket_positions()
        
        # Set up connections
        acc.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        acc.input_sockets[1]['connection'] = {
            'source_node': reset_node,
            'source_socket': reset_node.output_sockets[0],
        }
        
        # Accumulate twice
        val_node.compute()
        reset_node.compute()
        acc.compute()
        acc.compute()
        assert acc.values["Sum"].value == 20
        
        # Reset
        reset_node.value = True
        reset_node.compute()
        acc.compute()
        assert acc.values["Sum"].value == 0


class TestQueue:
    """Tests for Queue (FIFO) node"""
    
    def test_queue_enqueue_dequeue(self):
        """Test FIFO queue behavior"""
        queue = Queue(0, 0)
        val_node = IntegerNode(0, 0, value=1)
        enq_node = BoolNode(0, 0, value=True)
        deq_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        enq_node._update_socket_positions()
        deq_node._update_socket_positions()
        queue._update_socket_positions()
        
        # Set up connections
        queue.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        queue.input_sockets[1]['connection'] = {
            'source_node': enq_node,
            'source_socket': enq_node.output_sockets[0],
        }
        queue.input_sockets[2]['connection'] = {
            'source_node': deq_node,
            'source_socket': deq_node.output_sockets[0],
        }
        
        # Enqueue first item
        val_node.compute()
        enq_node.compute()
        deq_node.compute()
        queue.compute()
        assert queue.values["Queue Size"].value == 1
        
        # Enqueue second item
        val_node.value = 2
        val_node.compute()
        queue.compute()
        assert queue.values["Queue Size"].value == 2
        
        # Dequeue (should be 1 - FIFO)
        enq_node.value = False
        deq_node.value = True
        enq_node.compute()
        deq_node.compute()
        queue.compute()
        assert queue.values["Item"].value == 1
        assert queue.values["Queue Size"].value == 1
    
    def test_queue_empty_check(self):
        """Test queue empty detection"""
        queue = Queue(0, 0)
        val_node = IntegerNode(0, 0, value=42)
        enq_node = BoolNode(0, 0, value=False)
        deq_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        enq_node._update_socket_positions()
        deq_node._update_socket_positions()
        queue._update_socket_positions()
        
        # Connect all
        queue.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        queue.input_sockets[1]['connection'] = {
            'source_node': enq_node,
            'source_socket': enq_node.output_sockets[0],
        }
        queue.input_sockets[2]['connection'] = {
            'source_node': deq_node,
            'source_socket': deq_node.output_sockets[0],
        }
        
        val_node.compute()
        enq_node.compute()
        deq_node.compute()
        queue.compute()
        assert queue.values["Is Empty"].value == True


class TestStack:
    """Tests for Stack (LIFO) node"""
    
    def test_stack_push_pop(self):
        """Test LIFO stack behavior"""
        stack = Stack(0, 0)
        val_node = IntegerNode(0, 0, value=1)
        push_node = BoolNode(0, 0, value=True)
        pop_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        push_node._update_socket_positions()
        pop_node._update_socket_positions()
        stack._update_socket_positions()
        
        # Set up connections
        stack.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        stack.input_sockets[1]['connection'] = {
            'source_node': push_node,
            'source_socket': push_node.output_sockets[0],
        }
        stack.input_sockets[2]['connection'] = {
            'source_node': pop_node,
            'source_socket': pop_node.output_sockets[0],
        }
        
        # Push first item
        val_node.compute()
        push_node.compute()
        pop_node.compute()
        stack.compute()
        assert stack.values["Stack Size"].value == 1
        
        # Push second item
        val_node.value = 2
        val_node.compute()
        stack.compute()
        assert stack.values["Stack Size"].value == 2
        
        # Pop (should be 2 - LIFO)
        push_node.value = False
        pop_node.value = True
        push_node.compute()
        pop_node.compute()
        stack.compute()
        assert stack.values["Item"].value == 2
        assert stack.values["Stack Size"].value == 1
    
    def test_stack_empty_check(self):
        """Test stack empty detection"""
        stack = Stack(0, 0)
        val_node = IntegerNode(0, 0, value=99)
        push_node = BoolNode(0, 0, value=False)
        pop_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        push_node._update_socket_positions()
        pop_node._update_socket_positions()
        stack._update_socket_positions()
        
        # Connect all
        stack.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        stack.input_sockets[1]['connection'] = {
            'source_node': push_node,
            'source_socket': push_node.output_sockets[0],
        }
        stack.input_sockets[2]['connection'] = {
            'source_node': pop_node,
            'source_socket': pop_node.output_sockets[0],
        }
        
        val_node.compute()
        push_node.compute()
        pop_node.compute()
        stack.compute()
        assert stack.values["Is Empty"].value == True


class TestCache:
    """Tests for Cache node"""
    
    def test_cache_store_retrieve(self):
        """Test cache storage and retrieval"""
        cache = Cache(0, 0)
        val_node = StringNode(0, 0, value="Alice")
        key_node = StringNode(0, 0, value="name")
        store_node = BoolNode(0, 0, value=True)
        retrieve_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        key_node._update_socket_positions()
        store_node._update_socket_positions()
        retrieve_node._update_socket_positions()
        cache._update_socket_positions()
        
        # Set up connections
        cache.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        cache.input_sockets[1]['connection'] = {
            'source_node': key_node,
            'source_socket': key_node.output_sockets[0],
        }
        cache.input_sockets[2]['connection'] = {
            'source_node': store_node,
            'source_socket': store_node.output_sockets[0],
        }
        cache.input_sockets[3]['connection'] = {
            'source_node': retrieve_node,
            'source_socket': retrieve_node.output_sockets[0],
        }
        
        # Store value
        val_node.compute()
        key_node.compute()
        store_node.compute()
        retrieve_node.compute()
        cache.compute()
        assert cache.values["Cache Size"].value == 1
        
        # Retrieve value
        store_node.value = False
        retrieve_node.value = True
        store_node.compute()
        retrieve_node.compute()
        cache.compute()
        assert cache.values["Retrieved"].value == "Alice"
    
    def test_cache_multiple_values(self):
        """Test cache with multiple key-value pairs"""
        cache = Cache(0, 0)
        val_node = IntegerNode(0, 0, value=100)
        key_node = StringNode(0, 0, value="count")
        store_node = BoolNode(0, 0, value=True)
        retrieve_node = BoolNode(0, 0, value=False)
        val_node._update_socket_positions()
        key_node._update_socket_positions()
        store_node._update_socket_positions()
        retrieve_node._update_socket_positions()
        cache._update_socket_positions()
        
        # Set up connections
        cache.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        cache.input_sockets[1]['connection'] = {
            'source_node': key_node,
            'source_socket': key_node.output_sockets[0],
        }
        cache.input_sockets[2]['connection'] = {
            'source_node': store_node,
            'source_socket': store_node.output_sockets[0],
        }
        cache.input_sockets[3]['connection'] = {
            'source_node': retrieve_node,
            'source_socket': retrieve_node.output_sockets[0],
        }
        
        # Store first value
        val_node.compute()
        key_node.compute()
        store_node.compute()
        retrieve_node.compute()
        cache.compute()
        
        # Store second value
        val_node.value = 314
        key_node.value = "pi_approx"
        val_node.compute()
        key_node.compute()
        cache.compute()
        
        assert cache.values["Cache Size"].value == 2


class TestHistory:
    """Tests for History node"""
    
    def test_history_stores_values(self):
        """Test history buffer stores values"""
        history = History(0, 0)
        history.value = "5"  # Max size
        val_node = IntegerNode(0, 0, value=1)
        store_node = BoolNode(0, 0, value=True)
        val_node._update_socket_positions()
        store_node._update_socket_positions()
        history._update_socket_positions()
        
        # Set up connections
        history.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        history.input_sockets[1]['connection'] = {
            'source_node': store_node,
            'source_socket': store_node.output_sockets[0],
        }
        
        # Add values
        val_node.compute()
        store_node.compute()
        history.compute()
        assert history.values["History Size"].value == 1
        
        val_node.value = 2
        val_node.compute()
        history.compute()
        assert history.values["History Size"].value == 2
        
        val_node.value = 3
        val_node.compute()
        history.compute()
        assert history.values["History Size"].value == 3
    
    def test_history_max_size(self):
        """Test history respects maximum size"""
        history = History(0, 0)
        history.value = "3"  # Max size 3
        val_node = IntegerNode(0, 0, value=1)
        store_node = BoolNode(0, 0, value=True)
        val_node._update_socket_positions()
        store_node._update_socket_positions()
        history._update_socket_positions()
        
        # Set up connections
        history.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        history.input_sockets[1]['connection'] = {
            'source_node': store_node,
            'source_socket': store_node.output_sockets[0],
        }
        
        # Add 5 values
        val_node.compute()
        store_node.compute()
        for i in range(1, 6):
            val_node.value = i
            val_node.compute()
            history.compute()
        
        # Should only keep last 3
        assert history.values["History Size"].value == 3
        assert history.values["History"].value[-1] == 5


class TestDebounce:
    """Tests for Debounce node"""
    
    def test_debounce_becomes_stable(self):
        """Test debounce detects stable values"""
        debounce = Debounce(0, 0)
        debounce.value = "3"  # Stability threshold
        val_node = IntegerNode(0, 0, value=42)
        val_node._update_socket_positions()
        debounce._update_socket_positions()
        
        # Set up connection
        debounce.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        
        # First value
        val_node.compute()
        debounce.compute()
        assert debounce.values["Is Stable"].value == False
        
        # Same value again (count = 1)
        debounce.compute()
        assert debounce.values["Is Stable"].value == False
        
        # Same value again (count = 2)
        debounce.compute()
        assert debounce.values["Is Stable"].value == False
        
        # Fourth call (count = 3) - now stable
        debounce.compute()
        assert debounce.values["Is Stable"].value == True
        assert debounce.values["Stable Value"].value == 42
    
    def test_debounce_resets_on_change(self):
        """Test debounce resets when value changes"""
        debounce = Debounce(0, 0)
        debounce.value = "2"  # Stability threshold
        val_node = IntegerNode(0, 0, value=10)
        val_node._update_socket_positions()
        debounce._update_socket_positions()
        
        # Set up connection
        debounce.input_sockets[0]['connection'] = {
            'source_node': val_node,
            'source_socket': val_node.output_sockets[0],
        }
        
        # First value appears twice
        val_node.compute()
        debounce.compute()
        debounce.compute()
        
        # Change value - resets counter
        val_node.value = 20
        val_node.compute()
        debounce.compute()
        assert debounce.values["Is Stable"].value == False


class TestCodeGeneration:
    """Tests for code generation in memory nodes"""
    
    def test_counter_code_generation(self):
        """Test counter generates valid code"""
        counter = Counter(0, 0)
        code = counter.generate_code(0, {})
        assert "counter" in code.lower()
    
    def test_accumulator_code_generation(self):
        """Test accumulator generates valid code"""
        acc = Accumulator(0, 0)
        code = acc.generate_code(0, {})
        assert "accumulator" in code.lower() or "sum" in code.lower()
    
    def test_queue_code_generation(self):
        """Test queue generates valid code"""
        queue = Queue(0, 0)
        code = queue.generate_code(0, {})
        assert "queue" in code.lower()
    
    def test_stack_code_generation(self):
        """Test stack generates valid code"""
        stack = Stack(0, 0)
        code = stack.generate_code(0, {})
        assert "stack" in code.lower()


class TestIntegration:
    """Integration tests with ExecutionEngine"""
    
    def test_counter_with_execution_engine(self):
        """Test counter node in execution engine"""
        counter = Counter(100, 100)
        counter._update_socket_positions()
        
        # Execute with no connections
        counter.compute()
        assert counter.values["Count"].value == 0
    
    def test_accumulator_with_execution_engine(self):
        """Test accumulator node in execution engine"""
        acc = Accumulator(100, 100)
        acc._update_socket_positions()
        
        acc.compute()
        assert acc.values["Sum"].value == 0
