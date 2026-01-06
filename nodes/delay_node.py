"""Delay node for cyclic data flow - stores previous iteration's value"""
import pygame
from nodes.base import Node
from type_system.value_types import AnyType, TypedValue


class DelayNode(Node):
    """
    Delay node that stores and outputs the previous iteration's value.
    
    This node breaks cycles by introducing a one-iteration delay.
    On the first iteration, outputs the default_value.
    On subsequent iterations, outputs the input from the previous iteration.
    
    This node is fundamental for implementing feedback loops in cyclic graphs.
    When ExecutionEngine detects a DelayNode, it switches to iterative execution mode.
    
    Input socket: "in" (any type)
    Output socket: "out" (same type as input)
    
    Attributes:
        default_value: Value to output on first iteration
        stored_value: Current value (from previous iteration)
        _pending_value: Value waiting to be stored after iteration completes
    """
    
    def __init__(self, x, y, default_value=None):
        super().__init__(x, y, 100, 80, title="Delay")
        self.add_input("in", [AnyType()])
        self.add_output("out", [AnyType()])
        
        # Default value to output on first iteration
        self.default_value = default_value
        
        # Current stored value (from previous iteration)
        # Initialize with default_value wrapped in TypedValue
        self.stored_value = TypedValue(default_value, AnyType())
        
        # Initialize the output value to match stored value
        # (add_output initializes to None, so we override it)
        self.values["out"] = self.stored_value
        
        # Pending value to store after this iteration completes
        # (read from input, stored after compute phase)
        self._pending_value = None
        
        # Track iteration information (for debugging/display)
        self.iteration_count = 0
        
        self._update_socket_positions()
    
    def compute(self):
        """
        Output the stored value from previous iteration.
        
        The input value is read but not immediately stored. It will be stored
        after the ExecutionEngine calls update_for_next_iteration().
        
        This separation ensures:
        1. All nodes in the current iteration use consistent input values
        2. Feedback values are only updated after iteration completes
        3. Deterministic execution order is maintained
        """
        # Output the stored value
        self.values["out"] = self.stored_value
        
        # Read input value for later storage
        input_value = self._get_input_value(0)
        self._pending_value = input_value
    
    def update_for_next_iteration(self):
        """
        Called by ExecutionEngine after all nodes computed in this iteration.
        
        Moves the pending input value to stored value for next iteration.
        This two-phase update ensures consistency during execution.
        
        If no input received (None), keeps previous value unchanged.
        """
        if self._pending_value is not None:
            self.stored_value = self._pending_value
            self._pending_value = None
        else:
            # If no input received, keep previous value
            # This allows optional feedback paths
            pass
        
        # Increment iteration counter
        self.iteration_count += 1
    
    def reset(self):
        """
        Reset to initial state.
        
        Useful for re-running computations or clearing previous state.
        Resets to default_value and clears pending value.
        """
        self.stored_value = TypedValue(self.default_value, AnyType())
        self._pending_value = None
        self.iteration_count = 0
    
    def set_default_value(self, value):
        """
        Set the initial value to output before first iteration.
        
        Args:
            value: Initial value for the delay node
        """
        self.default_value = value
        self.stored_value = TypedValue(value, AnyType())
    
    def get_stored_value(self):
        """
        Get the currently stored value (will be output next compute).
        
        Returns:
            The stored TypedValue
        """
        return self.stored_value
    
    def get_code_variable_name(self):
        """Override to provide custom variable naming for code generation"""
        return f"delay_{self.id}"
    
    def get_code_comment(self):
        """Override to provide helpful comment in generated code"""
        return "Delay node - provides feedback from previous iteration"
    
    def generate_code(self, indent_level=0, variable_map=None):
        """
        Generate code for delay node in iterative execution context.
        
        In iterative execution, delay nodes:
        1. Output the stored value (from previous iteration or default)
        2. Read and store the input for the next iteration
        
        Args:
            indent_level: Indentation level for generated code
            variable_map: Dictionary mapping node IDs to variable names
            
        Returns:
            Generated code as string
        """
        indent = "    " * indent_level
        var_name = self.get_code_variable_name()
        
        # The delay node outputs its stored value
        # The actual update happens at the end of each iteration
        code = f"{indent}# {self.get_code_comment()}\n"
        code += f"{indent}{var_name} = delay_{self.id}\n"
        code += f"{indent}delay_{self.id}_input = {var_name}  " \
                f"# Store input for next iteration"
        
        return code
