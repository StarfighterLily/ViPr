"""
Unit tests for Parallel Processing & Async Nodes (Category 7)

Tests cover:
- Thread Pool Execute Node
- Thread Pool Map Node
- Process Pool Execute Node
- Task Queue Node
- Progress Tracker Node
- Timeout Wrapper Node
- Batch Processor Node
- Future Result Node
"""

import pytest
import time
from nodes.parallel_async_nodes import (
    ThreadPoolExecuteNode, ThreadPoolMapNode, ProcessPoolExecuteNode,
    TaskQueueNode, ProgressTrackerNode, TimeoutWrapperNode,
    BatchProcessorNode, FutureResultNode
)
from type_system import TypedValue, ArrayType, IntType, FloatType, StringType, BoolType, AnyType


def set_test_input(node, input_index, value):
    """Mock a connected input for testing"""
    from type_system import infer_type
    if not isinstance(value, TypedValue):
        value = TypedValue(value, infer_type(value))
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestThreadPoolExecuteNode:
    """Test ThreadPoolExecuteNode"""
    
    def test_thread_pool_execute_identity(self):
        """Test identity operation with thread pool"""
        node = ThreadPoolExecuteNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, "identity")
        node.compute()
        
        result = node.values["results"]
        assert result.value == [1, 2, 3]
    
    def test_thread_pool_execute_double(self):
        """Test double operation with thread pool"""
        node = ThreadPoolExecuteNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4])
        set_test_input(node, 1, "double")
        node.compute()
        
        result = node.values["results"]
        assert result.value == [2, 4, 6, 8]
    
    def test_thread_pool_execute_square(self):
        """Test square operation with thread pool"""
        node = ThreadPoolExecuteNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, "square")
        node.compute()
        
        result = node.values["results"]
        assert result.value == [1, 4, 9]
    
    def test_thread_pool_execute_success_flag(self):
        """Test success output flag"""
        node = ThreadPoolExecuteNode(0, 0)
        set_test_input(node, 0, [5, 10])
        set_test_input(node, 1, "identity")
        node.compute()
        
        assert node.values["success"].value is True


class TestThreadPoolMapNode:
    """Test ThreadPoolMapNode"""
    
    def test_thread_pool_map_double(self):
        """Test map double operation"""
        node = ThreadPoolMapNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4, 5])
        set_test_input(node, 1, "double")
        node.compute()
        
        result = node.values["result"]
        assert result.value == [2, 4, 6, 8, 10]
    
    def test_thread_pool_map_square(self):
        """Test map square operation"""
        node = ThreadPoolMapNode(0, 0)
        set_test_input(node, 0, [2, 3, 4])
        set_test_input(node, 1, "square")
        node.compute()
        
        result = node.values["result"]
        assert result.value == [4, 9, 16]
    
    def test_thread_pool_map_timing(self):
        """Test that timing output is reasonable"""
        node = ThreadPoolMapNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, "double")
        node.compute()
        
        time_ms = node.values["time_ms"].value
        assert time_ms >= 0  # Should record positive time


class TestProcessPoolExecuteNode:
    """Test ProcessPoolExecuteNode"""
    
    def test_process_pool_execute_identity(self):
        """Test identity operation with process pool"""
        node = ProcessPoolExecuteNode(0, 0)
        set_test_input(node, 0, [5, 10, 15])
        set_test_input(node, 1, "identity")
        node.compute()
        
        result = node.values["results"]
        assert result.value == [5, 10, 15]
    
    def test_process_pool_execute_pow2(self):
        """Test power of 2 operation with process pool"""
        node = ProcessPoolExecuteNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, "pow2")
        node.compute()
        
        result = node.values["results"]
        assert result.value == [1, 4, 9]
    
    def test_process_pool_execute_factorial(self):
        """Test factorial operation with process pool"""
        node = ProcessPoolExecuteNode(0, 0)
        set_test_input(node, 0, [3, 4, 5])
        set_test_input(node, 1, "factorial")
        node.compute()
        
        result = node.values["results"]
        assert result.value == [6, 24, 120]


class TestBatchProcessorNode:
    """Test BatchProcessorNode"""
    
    def test_batch_processor_basic(self):
        """Test basic batch processing"""
        node = BatchProcessorNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4, 5, 6])
        set_test_input(node, 1, 2)
        node.compute()
        
        batches = node.values["batches"].value
        assert batches == [[1, 2], [3, 4], [5, 6]]
        assert node.values["num_batches"].value == 3
    
    def test_batch_processor_uneven(self):
        """Test batch processing with uneven division"""
        node = BatchProcessorNode(0, 0)
        set_test_input(node, 0, [1, 2, 3, 4, 5])
        set_test_input(node, 1, 3)
        node.compute()
        
        batches = node.values["batches"].value
        assert batches == [[1, 2, 3], [4, 5]]
        assert node.values["num_batches"].value == 2
    
    def test_batch_processor_empty(self):
        """Test batch processing with empty array"""
        node = BatchProcessorNode(0, 0)
        set_test_input(node, 0, [])
        set_test_input(node, 1, 3)
        node.compute()
        
        batches = node.values["batches"].value
        assert batches == []
        assert node.values["num_batches"].value == 0
    
    def test_batch_processor_invalid_size(self):
        """Test batch processor with invalid batch size"""
        node = BatchProcessorNode(0, 0)
        set_test_input(node, 0, [1, 2, 3])
        set_test_input(node, 1, 0)  # Invalid size
        node.compute()
        
        # Should return error
        result = node.values["batches"]
        assert result.is_error()


class TestProgressTrackerNode:
    """Test ProgressTrackerNode"""
    
    def test_progress_tracker_zero_percent(self):
        """Test progress at 0%"""
        node = ProgressTrackerNode(0, 0)
        set_test_input(node, 0, 100)
        set_test_input(node, 1, 0)
        node.compute()
        
        percent = node.values["percent_complete"].value
        assert percent == 0.0
        assert node.values["items_remaining"].value == 100
    
    def test_progress_tracker_half_way(self):
        """Test progress at 50%"""
        node = ProgressTrackerNode(0, 0)
        set_test_input(node, 0, 100)
        set_test_input(node, 1, 50)
        node.compute()
        
        percent = node.values["percent_complete"].value
        assert percent == 50.0
        assert node.values["items_remaining"].value == 50
    
    def test_progress_tracker_complete(self):
        """Test progress at 100%"""
        node = ProgressTrackerNode(0, 0)
        set_test_input(node, 0, 100)
        set_test_input(node, 1, 100)
        node.compute()
        
        percent = node.values["percent_complete"].value
        assert percent == 100.0
        assert node.values["items_remaining"].value == 0
    
    def test_progress_tracker_eta(self):
        """Test ETA calculation"""
        node = ProgressTrackerNode(0, 0)
        set_test_input(node, 0, 100)
        set_test_input(node, 1, 25)
        time.sleep(0.1)
        node.compute()
        
        # Should have reasonable ETA
        eta = node.values["eta_sec"].value
        assert eta >= 0


class TestTimeoutWrapperNode:
    """Test TimeoutWrapperNode"""
    
    def test_timeout_within_limits(self):
        """Test timeout when operation is within limits"""
        node = TimeoutWrapperNode(0, 0)
        set_test_input(node, 0, "test_value")
        set_test_input(node, 1, 100.0)  # operation time ms
        set_test_input(node, 2, 500.0)  # timeout ms
        node.compute()
        
        assert node.values["result"].value == "test_value"
        assert node.values["success"].value is True
        assert node.values["time_remaining_ms"].value == 400.0
    
    def test_timeout_exceeds_limits(self):
        """Test timeout when operation exceeds limits"""
        node = TimeoutWrapperNode(0, 0)
        set_test_input(node, 0, "test_value")
        set_test_input(node, 1, 600.0)  # operation time ms
        set_test_input(node, 2, 500.0)  # timeout ms
        node.compute()
        
        assert node.values["success"].value is False
        assert node.values["time_remaining_ms"].value == 0.0
        assert node.values["result"].is_error()
    
    def test_timeout_exact_limit(self):
        """Test timeout when operation equals limit"""
        node = TimeoutWrapperNode(0, 0)
        set_test_input(node, 0, "test_value")
        set_test_input(node, 1, 500.0)
        set_test_input(node, 2, 500.0)
        node.compute()
        
        assert node.values["success"].value is True
        assert node.values["time_remaining_ms"].value == 0.0


class TestTaskQueueNode:
    """Test TaskQueueNode"""
    
    def test_task_queue_enqueue(self):
        """Test task enqueueing"""
        node = TaskQueueNode(0, 0)
        set_test_input(node, 0, "data")
        set_test_input(node, 1, "process")
        node.compute()
        
        task_id = node.values["task_id"].value
        assert task_id.startswith("task_")
        assert node.values["queued"].value is True
    
    def test_task_queue_priority(self):
        """Test task priority handling"""
        node = TaskQueueNode(0, 0)
        set_test_input(node, 0, "urgent_data")
        set_test_input(node, 1, "process")
        set_test_input(node, 2, 0)  # High priority
        node.compute()
        
        assert node.values["queued"].value is True


class TestFutureResultNode:
    """Test FutureResultNode"""
    
    def test_future_result_not_ready(self):
        """Test future result when task not completed"""
        node = FutureResultNode(0, 0)
        set_test_input(node, 0, "nonexistent_task")
        node.compute()
        
        assert node.values["ready"].value is False
        assert node.values["result"].is_error()


class TestNodeCodeGeneration:
    """Test code generation for parallel async nodes"""
    
    def test_batch_processor_codegen(self):
        """Test code generation for batch processor"""
        node = BatchProcessorNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "for i in range" in code
        assert "batch" in code.lower()
    
    def test_thread_pool_execute_codegen(self):
        """Test code generation for thread pool"""
        node = ThreadPoolExecuteNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "ThreadPoolExecutor" in code
        assert "executor.submit" in code or "executor.map" in code
    
    def test_process_pool_execute_codegen(self):
        """Test code generation for process pool"""
        node = ProcessPoolExecuteNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "ProcessPoolExecutor" in code
    
    def test_timeout_wrapper_codegen(self):
        """Test code generation for timeout wrapper"""
        node = TimeoutWrapperNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "signal" in code or "timeout" in code.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
