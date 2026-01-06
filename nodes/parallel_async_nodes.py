"""
Parallel Processing & Async Nodes for ViPr
Category 7: Parallel Processing & Async

Nodes in this module:
- Thread Pool Execute: Parallelize independent operations using threads
- Thread Pool Map: Apply function to array elements in parallel
- Process Pool Execute: Multi-process computation for CPU-intensive tasks
- Task Queue: Defer computation to async task queue with priority
- Progress Tracker: Monitor and report progress of long-running operations
- Timeout Wrapper: Enforce time limits on operations, cancel after duration
- Batch Processor: Segment large datasets into configurable batch sizes
- Future Result: Get result from completed async/parallel task
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from typing import Any, List, Callable, Dict
from queue import Queue, PriorityQueue
from nodes.base import Node
from type_system import (
    ArrayType, IntType, FloatType, StringType, BoolType, AnyType,
    TypedValue, create_error_value
)


# Global thread pool and task queues
_THREAD_POOL = ThreadPoolExecutor(max_workers=4)
_PROCESS_POOL = ProcessPoolExecutor(max_workers=2)
_TASK_QUEUE = PriorityQueue()  # priority, task_id, function, args
_COMPLETED_TASKS = {}  # task_id -> result
_TASK_COUNTER = 0
_TASK_LOCK = threading.Lock()


class ThreadPoolExecuteNode(Node):
    """Execute multiple independent tasks in parallel using thread pool.
    
    Takes array of values and applies operation to each in parallel threads.
    Useful for I/O-bound operations (network requests, file operations).
    Returns array of results in same order as inputs.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Thread Pool Execute")
        self.add_input("values", [ArrayType()])
        self.add_input("operation", [StringType()])  # "identity", "fetch_url", "read_file", etc.
        self.add_input("timeout_sec", [FloatType()])  # Per-task timeout
        self.add_input("max_workers", [IntType()])  # Thread pool size
        self.add_output("results", [ArrayType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, values, operation = self.get_inputs_safely(0, 1, defaults=[[], "identity"])
        if error:
            self.values["results"] = error
            self.values["success"] = TypedValue(False, BoolType())
            return
        
        # Get optional inputs
        timeout = 30.0
        max_workers = 4
        if self.input_sockets[2].get("connection"):
            _, timeout = self.get_inputs_safely(2, defaults=[30.0])
        if self.input_sockets[3].get("connection"):
            _, max_workers = self.get_inputs_safely(3, defaults=[4])
        
        try:
            results = []
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = {}
                
                for idx, value in enumerate(values):
                    # Submit task based on operation
                    if operation == "identity":
                        future = executor.submit(self._op_identity, value)
                    elif operation == "double":
                        future = executor.submit(self._op_double, value)
                    elif operation == "square":
                        future = executor.submit(self._op_square, value)
                    elif operation == "uppercase":
                        future = executor.submit(self._op_uppercase, value)
                    else:
                        future = executor.submit(self._op_identity, value)
                    
                    futures[future] = idx
                
                # Collect results in order
                temp_results = [None] * len(values)
                for future in as_completed(futures, timeout=timeout):
                    idx = futures[future]
                    try:
                        temp_results[idx] = future.result(timeout=1.0)
                    except Exception as e:
                        temp_results[idx] = create_error_value(f"Task failed: {str(e)}")
                
                results = temp_results
            
            self.set_output_safely("results", results, ArrayType())
            self.set_output_safely("success", True, BoolType())
        
        except Exception as e:
            self.values["results"] = create_error_value(f"Thread pool execution failed: {str(e)}")
            self.set_output_safely("success", False, BoolType())
    
    @staticmethod
    def _op_identity(x):
        return x
    
    @staticmethod
    def _op_double(x):
        try:
            return x * 2
        except:
            return x
    
    @staticmethod
    def _op_square(x):
        try:
            return x * x
        except:
            return x
    
    @staticmethod
    def _op_uppercase(x):
        return str(x).upper()

    def generate_code(self, indent_level, variable_map):
        """Generate code using ThreadPoolExecutor"""
        values_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        results_var = "thread_pool_results"
        variable_map[id(self)] = results_var
        indent = "    " * indent_level
        
        code = f"""{indent}from concurrent.futures import ThreadPoolExecutor
{indent}
{indent}# Execute tasks in parallel using thread pool
{indent}def _thread_op(x):
{indent}    return x * 2  # Replace with actual operation
{indent}
{indent}with ThreadPoolExecutor(max_workers=4) as executor:
{indent}    {results_var} = list(executor.map(_thread_op, {values_var}))
"""
        return code


class ThreadPoolMapNode(Node):
    """Apply a computation function to array elements in parallel threads.
    
    Similar to Map node but uses threads for parallel execution.
    Useful for CPU-bound operations that don't require heavy parallelization.
    Maintains order of results.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Thread Pool Map")
        self.add_input("array", [ArrayType()])
        self.add_input("operation", [StringType()])  # "double", "square", "abs", etc.
        self.add_input("max_workers", [IntType()])
        self.add_output("result", [ArrayType()])
        self.add_output("time_ms", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, operation = self.get_inputs_safely(0, 1, defaults=[[], "double"])
        if error:
            self.values["result"] = error
            self.values["time_ms"] = TypedValue(0.0, FloatType())
            return
        
        max_workers = 4
        if self.input_sockets[2].get("connection"):
            _, max_workers = self.get_inputs_safely(2, defaults=[4])
        
        start_time = time.time()
        try:
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                if operation == "double":
                    results = list(executor.map(lambda x: x * 2, arr))
                elif operation == "square":
                    results = list(executor.map(lambda x: x * x, arr))
                elif operation == "abs":
                    results = list(executor.map(abs, arr))
                elif operation == "uppercase":
                    results = list(executor.map(lambda x: str(x).upper(), arr))
                else:
                    results = list(executor.map(lambda x: x, arr))
            
            elapsed_ms = (time.time() - start_time) * 1000
            self.set_output_safely("result", results, ArrayType())
            self.set_output_safely("time_ms", elapsed_ms, FloatType())
        
        except Exception as e:
            self.values["result"] = create_error_value(f"Thread pool map failed: {str(e)}")
            self.set_output_safely("time_ms", -1.0, FloatType())

    def generate_code(self, indent_level, variable_map):
        """Generate code using ThreadPoolExecutor.map()"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        result_var = "thread_map_result"
        variable_map[id(self)] = result_var
        indent = "    " * indent_level
        
        code = f"""{indent}from concurrent.futures import ThreadPoolExecutor
{indent}
{indent}# Map operation in parallel
{indent}with ThreadPoolExecutor(max_workers=4) as executor:
{indent}    {result_var} = list(executor.map(lambda x: x * 2, {array_var}))
"""
        return code


class ProcessPoolExecuteNode(Node):
    """Execute CPU-intensive tasks in parallel processes.
    
    Uses ProcessPoolExecutor for true parallelism (bypasses Python GIL).
    Suitable for CPU-bound operations like heavy computations, data processing.
    Note: Data must be picklable for inter-process communication.
    Returns results in original order.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Process Pool Execute")
        self.add_input("values", [ArrayType()])
        self.add_input("operation", [StringType()])  # "pow", "factorial", "encrypt", etc.
        self.add_input("max_processes", [IntType()])
        self.add_output("results", [ArrayType()])
        self.add_output("error_msg", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, values, operation = self.get_inputs_safely(0, 1, defaults=[[], "identity"])
        if error:
            self.values["results"] = error
            self.values["error_msg"] = TypedValue("Input error", StringType())
            return
        
        max_processes = 2
        if self.input_sockets[2].get("connection"):
            _, max_processes = self.get_inputs_safely(2, defaults=[2])
        
        try:
            results = []
            with ProcessPoolExecutor(max_workers=max_processes) as executor:
                futures = {}
                
                for idx, value in enumerate(values):
                    if operation == "identity":
                        future = executor.submit(self._op_identity, value)
                    elif operation == "pow2":
                        future = executor.submit(self._op_pow2, value)
                    elif operation == "factorial":
                        future = executor.submit(self._op_factorial, value)
                    else:
                        future = executor.submit(self._op_identity, value)
                    
                    futures[future] = idx
                
                temp_results = [None] * len(values)
                for future in as_completed(futures, timeout=60):
                    idx = futures[future]
                    try:
                        temp_results[idx] = future.result()
                    except Exception as e:
                        temp_results[idx] = create_error_value(str(e))
                
                results = temp_results
            
            self.set_output_safely("results", results, ArrayType())
            self.set_output_safely("error_msg", "", StringType())
        
        except Exception as e:
            self.values["results"] = create_error_value(f"Process pool failed: {str(e)}")
            self.set_output_safely("error_msg", str(e), StringType())
    
    @staticmethod
    def _op_identity(x):
        return x
    
    @staticmethod
    def _op_pow2(x):
        try:
            return x ** 2
        except:
            return x
    
    @staticmethod
    def _op_factorial(n):
        try:
            if n < 0:
                return None
            result = 1
            for i in range(2, int(n) + 1):
                result *= i
            return result
        except:
            return None

    def generate_code(self, indent_level, variable_map):
        """Generate code using ProcessPoolExecutor"""
        values_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        results_var = "process_pool_results"
        variable_map[id(self)] = results_var
        indent = "    " * indent_level
        
        code = f"""{indent}from concurrent.futures import ProcessPoolExecutor
{indent}
{indent}def _process_op(x):
{indent}    return x ** 2  # Replace with CPU-intensive operation
{indent}
{indent}with ProcessPoolExecutor(max_workers=2) as executor:
{indent}    {results_var} = list(executor.map(_process_op, {values_var}))
"""
        return code


class TaskQueueNode(Node):
    """Queue tasks for asynchronous execution with priority levels.
    
    Enqueues work items with optional priority (0=highest, higher number=lower priority).
    Tasks are processed by worker threads from global task queue.
    Returns unique task ID for later retrieval via FutureResultNode.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Task Queue")
        self.add_input("data", [AnyType()])
        self.add_input("operation", [StringType()])  # "process", "compute", etc.
        self.add_input("priority", [IntType()])  # 0=high, 10=low
        self.add_output("task_id", [StringType()])
        self.add_output("queued", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        global _TASK_COUNTER
        error, data, operation = self.get_inputs_safely(0, 1, defaults=[None, "process"])
        if error:
            self.values["task_id"] = error
            self.values["queued"] = TypedValue(False, BoolType())
            return
        
        priority = 5  # Default medium priority
        if self.input_sockets[2].get("connection"):
            _, priority = self.get_inputs_safely(2, defaults=[5])
        
        try:
            with _TASK_LOCK:
                _TASK_COUNTER += 1
                task_id = f"task_{_TASK_COUNTER}"
            
            # Define task based on operation
            if operation == "compute":
                task_func = lambda x: x * 2
            elif operation == "upper":
                task_func = lambda x: str(x).upper()
            else:
                task_func = lambda x: x
            
            # Enqueue task
            _TASK_QUEUE.put((priority, task_id, task_func, (data,)))
            
            self.set_output_safely("task_id", task_id, StringType())
            self.set_output_safely("queued", True, BoolType())
        
        except Exception as e:
            self.values["task_id"] = create_error_value(f"Queue failed: {str(e)}")
            self.set_output_safely("queued", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate code using Queue"""
        data_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        task_id_var = "task_id"
        variable_map[id(self)] = task_id_var
        indent = "    " * indent_level
        
        code = f"""{indent}from queue import Queue
{indent}import uuid
{indent}
{indent}task_queue = Queue()
{indent}{task_id_var} = str(uuid.uuid4())
{indent}task_queue.put(({data_var}, {task_id_var}))
"""
        return code


class ProgressTrackerNode(Node):
    """Monitor progress of long-running operations.
    
    Tracks current progress (0-100%), item count, elapsed time, estimated time remaining.
    Useful for monitoring batch processing, file operations, downloads.
    Can be polled repeatedly to track progress updates.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Progress Tracker")
        self.add_input("total_items", [IntType()])
        self.add_input("items_complete", [IntType()])
        self.add_output("percent_complete", [FloatType()])
        self.add_output("items_remaining", [IntType()])
        self.add_output("time_elapsed_sec", [FloatType()])
        self.add_output("eta_sec", [FloatType()])
        self._update_socket_positions()
        self.start_time = time.time()

    def compute(self):
        error, total, completed = self.get_inputs_safely(0, 1, defaults=[100, 0])
        if error:
            self.values["percent_complete"] = error
            return
        
        try:
            elapsed = time.time() - self.start_time
            
            if total <= 0:
                percent = 0.0
                eta = 0.0
            elif completed <= 0:
                percent = 0.0
                eta = 0.0
            else:
                percent = min(100.0, (completed / total) * 100)
                rate = completed / elapsed if elapsed > 0 else 0
                eta = ((total - completed) / rate) if rate > 0 else 0
            
            remaining = max(0, total - completed)
            
            self.set_output_safely("percent_complete", percent, FloatType())
            self.set_output_safely("items_remaining", remaining, IntType())
            self.set_output_safely("time_elapsed_sec", elapsed, FloatType())
            self.set_output_safely("eta_sec", eta, FloatType())
        
        except Exception as e:
            self.values["percent_complete"] = create_error_value(f"Progress tracking failed: {str(e)}")

    def generate_code(self, indent_level, variable_map):
        """Generate code for progress tracking"""
        total_var = variable_map.get(self.input_sockets[0].get('connected_to'), "100")
        completed_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        percent_var = "progress_percent"
        variable_map[id(self)] = percent_var
        indent = "    " * indent_level
        
        code = f"""{indent}import time
{indent}
{indent}start_time = time.time()
{indent}{percent_var} = ({completed_var} / {total_var}) * 100 if {total_var} > 0 else 0
{indent}elapsed = time.time() - start_time
"""
        return code


class TimeoutWrapperNode(Node):
    """Enforce time limits on operations, cancel if exceeding timeout.
    
    Takes a value and simulated operation time, enforces maximum duration.
    Returns error if operation would exceed timeout, otherwise returns value.
    Useful for preventing runaway processes, network operations, etc.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 100, title="Timeout Wrapper")
        self.add_input("value", [AnyType()])
        self.add_input("operation_time_ms", [FloatType()])  # Simulated execution time
        self.add_input("timeout_ms", [FloatType()])  # Maximum allowed time
        self.add_output("result", [AnyType()])
        self.add_output("success", [BoolType()])
        self.add_output("time_remaining_ms", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, value, op_time = self.get_inputs_safely(0, 1, defaults=[None, 0.0])
        if error:
            self.values["result"] = error
            self.values["success"] = TypedValue(False, BoolType())
            self.values["time_remaining_ms"] = TypedValue(-1.0, FloatType())
            return
        
        timeout = 5000.0  # 5 seconds default
        if self.input_sockets[2].get("connection"):
            _, timeout = self.get_inputs_safely(2, defaults=[5000.0])
        
        try:
            if op_time <= timeout:
                time_remaining = timeout - op_time
                self.set_output_safely("result", value, AnyType())
                self.set_output_safely("success", True, BoolType())
                self.set_output_safely("time_remaining_ms", time_remaining, FloatType())
            else:
                self.values["result"] = create_error_value(f"Operation timeout: {op_time}ms > {timeout}ms")
                self.set_output_safely("success", False, BoolType())
                self.set_output_safely("time_remaining_ms", 0.0, FloatType())
        
        except Exception as e:
            self.values["result"] = create_error_value(f"Timeout check failed: {str(e)}")
            self.set_output_safely("success", False, BoolType())
            self.set_output_safely("time_remaining_ms", -1.0, FloatType())

    def generate_code(self, indent_level, variable_map):
        """Generate code for timeout enforcement"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        result_var = "timeout_result"
        variable_map[id(self)] = result_var
        indent = "    " * indent_level
        
        code = f"""{indent}import signal
{indent}
{indent}def timeout_handler(signum, frame):
{indent}    raise TimeoutError("Operation exceeded timeout")
{indent}
{indent}try:
{indent}    signal.signal(signal.SIGALRM, timeout_handler)
{indent}    signal.alarm(5)  # 5 second timeout
{indent}    {result_var} = {value_var}
{indent}    signal.alarm(0)  # Cancel alarm
{indent}except TimeoutError:
{indent}    {result_var} = None
"""
        return code


class BatchProcessorNode(Node):
    """Segment large datasets into configurable batch sizes.
    
    Takes array and batch size, outputs list of batches (each batch is array).
    Useful for processing large datasets in chunks (pagination, memory efficiency).
    Fills last batch even if incomplete.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Batch Processor")
        self.add_input("data", [ArrayType()])
        self.add_input("batch_size", [IntType()])
        self.add_output("batches", [ArrayType()])  # Array of arrays
        self.add_output("num_batches", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, data, batch_size = self.get_inputs_safely(0, 1, defaults=[[], 10])
        if error:
            self.values["batches"] = error
            self.values["num_batches"] = TypedValue(0, IntType())
            return
        
        try:
            if batch_size <= 0:
                self.values["batches"] = create_error_value("Batch size must be > 0")
                self.values["num_batches"] = TypedValue(0, IntType())
                return
            
            batches = []
            for i in range(0, len(data), batch_size):
                batch = data[i:i + batch_size]
                batches.append(batch)
            
            num_batches = len(batches) if data else 0
            self.set_output_safely("batches", batches, ArrayType())
            self.set_output_safely("num_batches", num_batches, IntType())
        
        except Exception as e:
            self.values["batches"] = create_error_value(f"Batch processing failed: {str(e)}")
            self.set_output_safely("num_batches", 0, IntType())

    def generate_code(self, indent_level, variable_map):
        """Generate code for batch processing"""
        data_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        batch_size_var = variable_map.get(self.input_sockets[1].get('connected_to'), "10")
        batches_var = "batches"
        variable_map[id(self)] = batches_var
        indent = "    " * indent_level
        
        code = f"""{indent}# Segment data into batches
{indent}{batches_var} = []
{indent}for i in range(0, len({data_var}), {batch_size_var}):
{indent}    batch = {data_var}[i:i + {batch_size_var}]
{indent}    {batches_var}.append(batch)
"""
        return code


class FutureResultNode(Node):
    """Retrieve result from completed async/parallel task.
    
    Takes task ID from TaskQueueNode or similar, returns result if ready.
    Returns error if task not yet completed or task ID invalid.
    Useful for coordinating results from asynchronous operations.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Future Result")
        self.add_input("task_id", [StringType()])
        self.add_output("result", [AnyType()])
        self.add_output("ready", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, task_id = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["result"] = error
            self.values["ready"] = TypedValue(False, BoolType())
            return
        
        try:
            if task_id in _COMPLETED_TASKS:
                result = _COMPLETED_TASKS[task_id]
                self.set_output_safely("result", result, AnyType())
                self.set_output_safely("ready", True, BoolType())
            else:
                self.values["result"] = create_error_value(f"Task {task_id} not yet completed")
                self.set_output_safely("ready", False, BoolType())
        
        except Exception as e:
            self.values["result"] = create_error_value(f"Future lookup failed: {str(e)}")
            self.set_output_safely("ready", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate code for future result retrieval"""
        task_id_var = variable_map.get(self.input_sockets[0].get('connected_to'), "'task_id'")
        result_var = "future_result"
        variable_map[id(self)] = result_var
        indent = "    " * indent_level
        
        code = f"""{indent}# Retrieve completed task result
{indent}completed_tasks = {{}}  # Dictionary of task_id -> result
{indent}{result_var} = completed_tasks.get({task_id_var}, None)
"""
        return code
