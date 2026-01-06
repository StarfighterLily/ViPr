"""
Flow Control and Iteration Nodes for ViPr
Category 6: Flow Control & Iteration

Nodes in this module:
- Map: Apply operation to each array element
- Filter: Select array elements matching condition
- Reduce: Fold/accumulate array to single value
- ForEach: Iterate with index and value outputs
- Repeat: Execute operation N times with accumulator
- Throttle: Limit execution frequency by time
- Debounce: Suppress execution if called again within time window
- Merge: Combine multiple input streams/arrays into single output
- Zip: Pair elements from multiple arrays into tuples
"""

from typing import Any, Callable, List
import time
from nodes.base import Node
from type_system import (
    ArrayType, IntType, FloatType, StringType, BoolType, AnyType,
    TypedValue, create_error_value
)


class MapNode(Node):
    """Node to apply a function to each element in an array.
    
    Produces new array with transformed elements. Works with numeric operations
    (multiply by scalar, add constant, etc.) or string operations.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Map")
        self.add_input("array", [ArrayType()])
        self.add_input("operation", [StringType()])  # "double", "square", "abs", etc.
        self.add_input("parameter", [AnyType()])  # Optional parameter for operation
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, op = self.get_inputs_safely(0, 1, defaults=[[], "double"])
        if error:
            self.values["result"] = error
            return
        
        # Get optional parameter
        param = None
        if self.input_sockets[2].get("connection"):
            _, param = self.get_inputs_safely(2, defaults=[None])
        
        try:
            result = []
            for item in arr:
                if op == "double":
                    result.append(item * 2)
                elif op == "square":
                    result.append(item * item)
                elif op == "abs":
                    result.append(abs(item))
                elif op == "negate":
                    result.append(-item)
                elif op == "sqrt":
                    result.append(item ** 0.5)
                elif op == "upper":
                    result.append(str(item).upper())
                elif op == "lower":
                    result.append(str(item).lower())
                elif op == "multiply" and param is not None:
                    result.append(item * param)
                elif op == "add" and param is not None:
                    result.append(item + param)
                else:
                    result.append(item)
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Map operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "mapped_array"
    
    def get_code_comment(self):
        return "Map operation on array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: mapped = [func(x) for x in array]"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        op_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'double'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        # Simple list comprehension
        return f"{indent}# {comment}\n{indent}{output_var} = [{op_var}(x) for x in {array_var}]"


class FilterNode(Node):
    """Node to select array elements matching a condition.
    
    Filters elements based on conditions like: > threshold, == value, 
    starts_with, contains, etc.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Filter")
        self.add_input("array", [ArrayType()])
        self.add_input("condition", [StringType()])  # ">", "<", "==", "!=", etc.
        self.add_input("threshold", [AnyType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, condition = self.get_inputs_safely(0, 1, defaults=[[], "greater"])
        if error:
            self.values["result"] = error
            return
        
        # Get threshold value
        threshold = None
        if self.input_sockets[2].get("connection"):
            _, threshold = self.get_inputs_safely(2, defaults=[0])
        
        try:
            result = []
            for item in arr:
                include = False
                if condition == ">" and threshold is not None:
                    include = item > threshold
                elif condition == "<" and threshold is not None:
                    include = item < threshold
                elif condition == "==" and threshold is not None:
                    include = item == threshold
                elif condition == "!=" and threshold is not None:
                    include = item != threshold
                elif condition == ">=" and threshold is not None:
                    include = item >= threshold
                elif condition == "<=" and threshold is not None:
                    include = item <= threshold
                elif condition == "contains" and isinstance(threshold, str):
                    include = str(threshold) in str(item)
                elif condition == "startswith" and isinstance(threshold, str):
                    include = str(item).startswith(str(threshold))
                elif condition == "endswith" and isinstance(threshold, str):
                    include = str(item).endswith(str(threshold))
                elif condition == "truthy":
                    include = bool(item)
                elif condition == "falsy":
                    include = not bool(item)
                
                if include:
                    result.append(item)
            
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Filter operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "filtered_array"
    
    def get_code_comment(self):
        return "Filter array elements"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: filtered = [x for x in array if condition(x)]"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        condition_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'>'")
        threshold_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        return f"{indent}# {comment}\n{indent}{output_var} = [x for x in {array_var} if x {condition_var} {threshold_var}]"


class ReduceNode(Node):
    """Node to fold/accumulate an array to a single value.
    
    Supports operations like: sum, product, min, max, concat, etc.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Reduce")
        self.add_input("array", [ArrayType()])
        self.add_input("operation", [StringType()])  # "sum", "product", "min", "max", etc.
        self.add_input("initial", [AnyType()])  # Initial value for accumulator
        self.add_output("result", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, op = self.get_inputs_safely(0, 1, defaults=[[], "sum"])
        if error:
            self.values["result"] = error
            return
        
        # Get initial value
        initial = None
        if self.input_sockets[2].get("connection"):
            _, initial = self.get_inputs_safely(2, defaults=[0])
        
        try:
            if not arr:
                # Empty array - return initial value or appropriate default
                result = initial if initial is not None else 0
            elif op == "sum":
                result = sum(arr) if initial is None else initial + sum(arr)
            elif op == "product":
                result = 1
                for item in arr:
                    result *= item
            elif op == "min":
                result = min(arr)
            elif op == "max":
                result = max(arr)
            elif op == "concat":
                result = "".join(str(x) for x in arr)
            elif op == "count":
                result = len(arr)
            else:
                result = initial if initial is not None else arr[0]
            
            self.set_output_safely("result", result, AnyType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Reduce operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "reduced_value"
    
    def get_code_comment(self):
        return "Reduce array to single value"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = sum(array) or equivalent"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        op_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'sum'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        return f"{indent}# {comment}\n{indent}{output_var} = {op_var}({array_var})"


class ForEachNode(Node):
    """Node to iterate over array elements, outputting index and value.
    
    Can be used to iterate with both the current element and its index.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="ForEach")
        self.add_input("array", [ArrayType()])
        self.add_output("index", [IntType()])
        self.add_output("value", [AnyType()])
        self.add_output("count", [IntType()])  # Total number of elements
        self._update_socket_positions()

    def compute(self):
        """For streaming iteration, we output current element info.
        
        In a real visual programming scenario, this would be triggered once per element.
        Here we just validate the array and set outputs for the first element.
        """
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["index"] = error
            self.values["value"] = error
            self.values["count"] = error
            return
        
        try:
            # Store array metadata
            self.set_output_safely("index", 0, IntType())
            self.set_output_safely("value", arr[0] if arr else None, AnyType())
            self.set_output_safely("count", len(arr), IntType())
        except Exception as e:
            self.values["index"] = create_error_value(f"ForEach failed: {str(e)}")
            self.values["value"] = create_error_value(f"ForEach failed: {str(e)}")
            self.values["count"] = create_error_value(f"ForEach failed: {str(e)}")

    def get_code_variable_name(self):
        return "foreach_iteration"
    
    def get_code_comment(self):
        return "ForEach iteration"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: for index, value in enumerate(array)"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        return f"{indent}# {comment}\n{indent}for index, value in enumerate({array_var}):\n{indent}    # Process index and value"


class RepeatNode(Node):
    """Node to execute an operation N times, accumulating results.
    
    Useful for iterative computations like compound interest, feedback loops, etc.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Repeat")
        self.add_input("initial_value", [AnyType()])
        self.add_input("count", [IntType()])
        self.add_input("operation", [StringType()])  # "double", "increment", etc.
        self.add_input("step", [AnyType()])  # Optional step value
        self.add_output("result", [AnyType()])
        self.add_output("iterations", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, initial, count = self.get_inputs_safely(0, 1, defaults=[0, 1])
        if error:
            self.values["result"] = error
            self.values["iterations"] = error
            return
        
        op = None
        if self.input_sockets[2].get("connection"):
            _, op = self.get_inputs_safely(2, defaults=["double"])
        
        step = None
        if self.input_sockets[3].get("connection"):
            _, step = self.get_inputs_safely(3, defaults=[1])
        
        try:
            result = initial
            iterations = 0
            
            for _ in range(int(count)):
                if op == "double":
                    result *= 2
                elif op == "increment":
                    result += 1
                elif op == "add" and step is not None:
                    result += step
                elif op == "multiply" and step is not None:
                    result *= step
                elif op == "square":
                    result *= result
                iterations += 1
            
            self.set_output_safely("result", result, AnyType())
            self.set_output_safely("iterations", iterations, IntType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Repeat operation failed: {str(e)}")
            self.values["iterations"] = create_error_value(f"Repeat operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "repeated_result"
    
    def get_code_comment(self):
        return "Repeat operation N times"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: for _ in range(count): result = operation(result)"""
        initial_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        count_var = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        op_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'double'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        return (f"{indent}# {comment}\n{indent}{output_var} = {initial_var}\n"
                f"{indent}for _ in range({count_var}):\n"
                f"{indent}    {output_var} = {op_var}({output_var})")


class ThrottleNode(Node):
    """Node to limit execution frequency by time threshold.
    
    Only allows output to update if minimum time has passed since last update.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Throttle")
        self.add_input("value", [AnyType()])
        self.add_input("interval", [FloatType()])  # milliseconds
        self.add_output("output", [AnyType()])
        self._update_socket_positions()
        self._last_output_time = 0

    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["output"] = error
            return
        
        interval = 0.0
        if self.input_sockets[1].get("connection"):
            _, interval = self.get_inputs_safely(1, defaults=[100])
        
        try:
            current_time = time.time() * 1000  # Convert to milliseconds
            
            if current_time - self._last_output_time >= interval:
                self._last_output_time = current_time
                self.set_output_safely("output", value, AnyType())
            # If throttled, keep previous output
        except Exception as e:
            self.values["output"] = create_error_value(f"Throttle operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "throttled_value"
    
    def get_code_comment(self):
        return "Throttle output by time interval"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: similar to throttle logic"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        interval_var = variable_map.get(self.input_sockets[1].get('connected_to'), "100")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        return (f"{indent}# {comment}\n{indent}# Throttle logic (requires time tracking)\n"
                f"{indent}{output_var} = {value_var}")


class DebounceNode(Node):
    """Node to suppress output if value changes again within time window.
    
    Waits for stability - only outputs when value hasn't changed for interval.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Debounce")
        self.add_input("value", [AnyType()])
        self.add_input("interval", [FloatType()])  # milliseconds
        self.add_output("output", [AnyType()])
        self._update_socket_positions()
        self._last_value = None
        self._last_change_time = 0
        self._debounced_output = None

    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["output"] = error
            return
        
        interval = 0.0
        if self.input_sockets[1].get("connection"):
            _, interval = self.get_inputs_safely(1, defaults=[100])
        
        try:
            current_time = time.time() * 1000  # milliseconds
            
            if value != self._last_value:
                # Value changed, reset timer
                self._last_value = value
                self._last_change_time = current_time
            elif current_time - self._last_change_time >= interval:
                # Value stable for long enough, output it
                self._debounced_output = value
            
            if self._debounced_output is not None:
                self.set_output_safely("output", self._debounced_output, AnyType())
            else:
                self.set_output_safely("output", None, AnyType())
        except Exception as e:
            self.values["output"] = create_error_value(f"Debounce operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "debounced_value"
    
    def get_code_comment(self):
        return "Debounce output by time interval"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: similar to debounce logic"""
        value_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        interval_var = variable_map.get(self.input_sockets[1].get('connected_to'), "100")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        return (f"{indent}# {comment}\n{indent}# Debounce logic (requires time tracking)\n"
                f"{indent}{output_var} = {value_var}")


class MergeNode(Node):
    """Node to combine multiple input streams/arrays into single output.
    
    Concatenates arrays or combines values into a single collection.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Merge")
        # Support up to 4 inputs
        for i in range(4):
            self.add_input(f"input_{i+1}", [AnyType()])
        self.add_output("merged", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        try:
            result = []
            
            # Collect all connected inputs
            for i in range(4):
                socket = self.input_sockets[i]
                if socket.get("connection"):
                    error, value = self.get_inputs_safely(i, defaults=[None])
                    if not error and value is not None:
                        # If input is array, extend; otherwise append
                        if isinstance(value, list):
                            result.extend(value)
                        else:
                            result.append(value)
            
            self.set_output_safely("merged", result, ArrayType())
        except Exception as e:
            self.values["merged"] = create_error_value(f"Merge operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "merged_array"
    
    def get_code_comment(self):
        return "Merge multiple inputs"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: merged = input1 + input2 + input3 + ..."""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        inputs = []
        for i in range(4):
            socket = self.input_sockets[i]
            if socket.get("connection"):
                var = variable_map.get(socket.get('connected_to'), f"[]")
                inputs.append(var)
        
        if not inputs:
            return f"{indent}# {comment}\n{indent}{output_var} = []"
        
        merge_expr = " + ".join(f"({inp})" for inp in inputs)
        return f"{indent}# {comment}\n{indent}{output_var} = {merge_expr}"


class ZipNode(Node):
    """Node to pair elements from multiple arrays into tuples.
    
    Combines corresponding elements from input arrays.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Zip")
        self.add_input("array_1", [ArrayType()])
        self.add_input("array_2", [ArrayType()])
        self.add_input("array_3", [ArrayType()])
        self.add_input("array_4", [ArrayType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        try:
            # Collect connected arrays
            arrays = []
            for i in range(4):
                socket = self.input_sockets[i]
                if socket.get("connection"):
                    error, value = self.get_inputs_safely(i, defaults=[[]])
                    if not error and isinstance(value, list):
                        arrays.append(value)
            
            if not arrays:
                self.set_output_safely("result", [], ArrayType())
                return
            
            # Use Python's zip function
            result = [list(t) for t in zip(*arrays)]
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Zip operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "zipped_array"
    
    def get_code_comment(self):
        return "Zip multiple arrays together"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: zipped = list(zip(array1, array2, ...))"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        
        arrays = []
        for i in range(4):
            socket = self.input_sockets[i]
            if socket.get("connection"):
                var = variable_map.get(socket.get('connected_to'), f"[]")
                arrays.append(var)
        
        if not arrays:
            return f"{indent}# {comment}\n{indent}{output_var} = []"
        
        array_str = ", ".join(arrays)
        return f"{indent}# {comment}\n{indent}{output_var} = [list(t) for t in zip({array_str})]"
