"""
Memory & State Management Nodes (Category 7)

Nodes for maintaining state, buffering data, and implementing stateful computations:
- Counter: Increment/decrement counter with memory
- Accumulator: Sum values over time with memory
- Queue: FIFO data structure (First In, First Out)
- Stack: LIFO data structure (Last In, First Out)
- Cache: Store and retrieve cached values
- History: Keep last N values
- Debounce: Store value only if stable for duration
"""

from nodes.base import Node
from type_system import (
    IntType, FloatType, BoolType, StringType, ArrayType, 
    AnyType, TypedValue
)
from nodes.input_nodes import EditableNodeMixin


class Counter(Node):
    """Node that maintains a counter with increment/decrement operations.
    
    Tracks a counter value that persists across executions.
    Increments when 'Increment' is True, decrements when 'Decrement' is True.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Counter")
        self.add_input("Increment", [BoolType()])
        self.add_input("Decrement", [BoolType()])
        self.add_input("Reset Value", [IntType()])
        self.add_output("Count", [IntType()])
        self.count = 0
        self._update_socket_positions()
    
    def compute(self):
        error, inc, dec, reset_val = self.get_inputs_safely(0, 1, 2, defaults=[False, False, None])
        if error:
            self.values["Count"] = error
            return
        
        # Reset if reset value is provided
        if reset_val is not None:
            self.count = reset_val
        else:
            # Increment or decrement
            if inc and not dec:
                self.count += 1
            elif dec and not inc:
                self.count -= 1
        
        self.set_output_safely("Count", self.count, IntType())
    
    def get_code_variable_name(self):
        return "counter_count"
    
    def get_code_comment(self):
        return "Counter increment/decrement"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Counter"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = 0"
        return code


class Accumulator(Node):
    """Node that accumulates (sums) input values over time.
    
    Maintains a running sum that persists across executions.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Accumulator")
        self.add_input("Value", [IntType(), FloatType()])
        self.add_input("Reset", [BoolType()])
        self.add_output("Sum", [IntType(), FloatType()])
        self.accumulation = 0
        self._update_socket_positions()
    
    def compute(self):
        error, value, reset = self.get_inputs_safely(0, 1, defaults=[0, False])
        if error:
            self.values["Sum"] = error
            return
        
        if reset:
            self.accumulation = 0
        else:
            self.accumulation += value
        
        # Determine output type based on input
        output_type = FloatType() if isinstance(self.accumulation, float) else IntType()
        self.set_output_safely("Sum", self.accumulation, output_type)
    
    def get_code_variable_name(self):
        return "accumulator_sum"
    
    def get_code_comment(self):
        return "Accumulator sum operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Accumulator"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = 0"
        return code


class Queue(Node):
    """Node implementing a FIFO (First In, First Out) queue.
    
    Can enqueue values and dequeue them in the order they were added.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 120, title="Queue")
        self.add_input("Value", [AnyType()])
        self.add_input("Enqueue", [BoolType()])
        self.add_input("Dequeue", [BoolType()])
        self.add_output("Item", [AnyType()])
        self.add_output("Queue Size", [IntType()])
        self.add_output("Is Empty", [BoolType()])
        self.queue = []
        self._update_socket_positions()
    
    def compute(self):
        error, value, enqueue, dequeue = self.get_inputs_safely(0, 1, 2, defaults=[None, False, False])
        if error:
            self.values["Item"] = error
            self.values["Queue Size"] = error
            self.values["Is Empty"] = error
            return
        
        # Enqueue operation
        if enqueue and value is not None:
            self.queue.append(value)
        
        # Dequeue operation
        dequeued_item = None
        if dequeue and self.queue:
            dequeued_item = self.queue.pop(0)
        
        self.set_output_safely("Item", dequeued_item, AnyType())
        self.set_output_safely("Queue Size", len(self.queue), IntType())
        self.set_output_safely("Is Empty", len(self.queue) == 0, BoolType())
    
    def get_code_variable_name(self):
        return "queue_instance"
    
    def get_code_comment(self):
        return "Queue FIFO operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Queue"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = []"
        return code


class Stack(Node):
    """Node implementing a LIFO (Last In, First Out) stack.
    
    Can push values and pop them in reverse order (last added is first removed).
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 120, title="Stack")
        self.add_input("Value", [AnyType()])
        self.add_input("Push", [BoolType()])
        self.add_input("Pop", [BoolType()])
        self.add_output("Item", [AnyType()])
        self.add_output("Stack Size", [IntType()])
        self.add_output("Is Empty", [BoolType()])
        self.stack = []
        self._update_socket_positions()
    
    def compute(self):
        error, value, push, pop = self.get_inputs_safely(0, 1, 2, defaults=[None, False, False])
        if error:
            self.values["Item"] = error
            self.values["Stack Size"] = error
            self.values["Is Empty"] = error
            return
        
        # Push operation
        if push and value is not None:
            self.stack.append(value)
        
        # Pop operation
        popped_item = None
        if pop and self.stack:
            popped_item = self.stack.pop()
        
        self.set_output_safely("Item", popped_item, AnyType())
        self.set_output_safely("Stack Size", len(self.stack), IntType())
        self.set_output_safely("Is Empty", len(self.stack) == 0, BoolType())
    
    def get_code_variable_name(self):
        return "stack_instance"
    
    def get_code_comment(self):
        return "Stack LIFO operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Stack"""
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = []"
        return code


class Cache(Node, EditableNodeMixin):
    """Node that stores and retrieves cached values by key.
    
    Allows storing values with string keys and retrieving them later.
    Useful for caching computation results.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Cache")
        EditableNodeMixin.__init_editable__(self, "{}")
        self.add_input("Value", [AnyType()])
        self.add_input("Key", [StringType()])
        self.add_input("Store", [BoolType()])
        self.add_input("Retrieve", [BoolType()])
        self.add_output("Retrieved", [AnyType()])
        self.add_output("Cache Size", [IntType()])
        self.cache = {}
        self._update_socket_positions()
    
    def compute(self):
        error, value, key, store, retrieve = self.get_inputs_safely(0, 1, 2, 3, defaults=[None, "", False, False])
        if error:
            self.values["Retrieved"] = error
            self.values["Cache Size"] = error
            return
        
        # Store operation
        if store and key:
            self.cache[key] = value
        
        # Retrieve operation
        retrieved = None
        if retrieve and key in self.cache:
            retrieved = self.cache[key]
        
        self.set_output_safely("Retrieved", retrieved, AnyType())
        self.set_output_safely("Cache Size", len(self.cache), IntType())
    
    def get_code_variable_name(self):
        return "cache_dict"
    
    def get_code_comment(self):
        return "Cache store/retrieve operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Cache"""
        value_var = self._get_upstream_var_name(0) or "None"
        key_var = self._get_upstream_var_name(1) or '""'
        store_var = self._get_upstream_var_name(2) or "False"
        retrieve_var = self._get_upstream_var_name(3) or "False"
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = {{}}\n"
        code += f"{indent}if {store_var} and {key_var}:\n"
        code += f"{indent}    {output_var}[{key_var}] = {value_var}\n"
        code += f"{indent}retrieved_value = {output_var}.get({key_var}) if {retrieve_var} else None"
        return code
    
    def draw(self, surface, font):
        super().draw(surface, font)
        EditableNodeMixin.draw_editable(self, surface, font)


class History(Node, EditableNodeMixin):
    """Node that keeps the last N values in a history buffer.
    
    Stores up to N recent values and provides access to them.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 120, title="History")
        EditableNodeMixin.__init_editable__(self, 10)  # Default history size
        self.add_input("Value", [AnyType()])
        self.add_input("Store", [BoolType()])
        self.add_output("History", [ArrayType()])
        self.add_output("History Size", [IntType()])
        self.history = []
        self.max_history = 10
        self._update_socket_positions()
    
    def compute(self):
        error, value, store = self.get_inputs_safely(0, 1, defaults=[None, True])
        if error:
            self.values["History"] = error
            self.values["History Size"] = error
            return
        
        # Update max_history from editable value
        try:
            self.max_history = int(self.value) if self.value and int(self.value) > 0 else 10
        except (ValueError, TypeError):
            self.max_history = 10
        
        # Store value if requested
        if store and value is not None:
            self.history.append(value)
            # Keep only last N values
            if len(self.history) > self.max_history:
                self.history = self.history[-self.max_history:]
        
        self.set_output_safely("History", self.history, ArrayType())
        self.set_output_safely("History Size", len(self.history), IntType())
    
    def get_code_variable_name(self):
        return "history_buffer"
    
    def get_code_comment(self):
        return "History buffer store operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for History"""
        value_var = self._get_upstream_var_name(0) or "None"
        store_var = self._get_upstream_var_name(1) or "True"
        output_var = self.get_code_variable_name()
        max_size = self.max_history
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = []\n"
        code += f"{indent}if {store_var} and {value_var} is not None:\n"
        code += f"{indent}    {output_var}.append({value_var})\n"
        code += f"{indent}    if len({output_var}) > {max_size}:\n"
        code += f"{indent}        {output_var} = {output_var}[-{max_size}:]"
        return code
    
    def draw(self, surface, font):
        super().draw(surface, font)
        EditableNodeMixin.draw_editable(self, surface, font)


class Debounce(Node, EditableNodeMixin):
    """Node that only outputs a value if it remains stable for a duration.
    
    Useful for filtering noisy input signals that should only trigger
    when they remain constant.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 120, title="Debounce")
        EditableNodeMixin.__init_editable__(self, 3)  # Default: 3 ticks
        self.add_input("Value", [AnyType()])
        self.add_output("Stable Value", [AnyType()])
        self.add_output("Is Stable", [BoolType()])
        self.last_value = None
        self.stable_count = 0
        self.stability_threshold = 3
        self._update_socket_positions()
    
    def compute(self):
        error, value = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["Stable Value"] = error
            self.values["Is Stable"] = error
            return
        
        # Update stability threshold from editable value
        try:
            self.stability_threshold = int(self.value) if self.value and int(self.value) > 0 else 3
        except (ValueError, TypeError):
            self.stability_threshold = 3
        
        # Check if value changed
        if value != self.last_value:
            self.last_value = value
            self.stable_count = 0
            is_stable = False
            stable_value = None
        else:
            self.stable_count += 1
            is_stable = self.stable_count >= self.stability_threshold
            stable_value = value if is_stable else None
        
        self.set_output_safely("Stable Value", stable_value, AnyType())
        self.set_output_safely("Is Stable", is_stable, BoolType())
    
    def get_code_variable_name(self):
        return "debounce_state"
    
    def get_code_comment(self):
        return "Debounce stability check"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Debounce"""
        value_var = self._get_upstream_var_name(0) or "None"
        output_var = self.get_code_variable_name()
        threshold = self.stability_threshold
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}if '{output_var}' not in locals():\n"
        code += f"{indent}    {output_var} = {{'last_value': None, 'count': 0}}\n"
        code += f"{indent}if {value_var} != {output_var}['last_value']:\n"
        code += f"{indent}    {output_var}['last_value'] = {value_var}\n"
        code += f"{indent}    {output_var}['count'] = 0\n"
        code += f"{indent}    is_stable = False\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var}['count'] += 1\n"
        code += f"{indent}    is_stable = {output_var}['count'] >= {threshold}\n"
        code += f"{indent}stable_value = {value_var} if is_stable else None"
        return code
    
    def draw(self, surface, font):
        super().draw(surface, font)
        EditableNodeMixin.draw_editable(self, surface, font)
