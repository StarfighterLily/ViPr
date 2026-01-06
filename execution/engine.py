"""
Execution Engine with Topological Sort and Change Detection

This module implements an optimized execution engine that uses Kahn's algorithm
for topological sorting to ensure nodes are executed in the correct dependency order,
with cycle detection and change detection to skip unnecessary recomputation.
"""
import hashlib
from collections import deque


class ChangeDetector:
    """Tracks which nodes need recomputation based on input changes"""
    
    def __init__(self):
        self.node_hashes = {}  # node_id -> hash of input values
    
    def has_changed(self, node, connections):
        """Check if node's inputs have changed since last computation
        
        Args:
            node: The node to check
            connections: List of all connections in the graph
            
        Returns:
            bool: True if inputs have changed, False otherwise
        """
        current_hash = self._compute_input_hash(node, connections)
        previous_hash = self.node_hashes.get(node.id)
        
        if current_hash != previous_hash:
            self.node_hashes[node.id] = current_hash
            return True
        return False
    
    def _compute_input_hash(self, node, connections):
        """Compute hash of all input values for a node
        
        Args:
            node: The node whose inputs to hash
            connections: List of all connections in the graph
            
        Returns:
            str: Hash string representing current input state
        """
        input_values = []
        
        # Collect all input values from connected nodes
        for input_socket in node.input_sockets:
            if input_socket['connection'] is not None:
                conn = input_socket['connection']
                source_node = conn['source_node']
                source_socket = conn['source_socket']
                value = source_node.values.get(source_socket['name'], None)
                input_values.append(str(value))
            else:
                input_values.append("None")
        
        # Create hash from concatenated input values
        input_str = "|".join(input_values)
        return hashlib.md5(input_str.encode()).hexdigest()
    
    def mark_dirty(self, node_id):
        """Mark a node as dirty (needs recomputation)
        
        Args:
            node_id: ID of the node to mark dirty
        """
        if node_id in self.node_hashes:
            del self.node_hashes[node_id]
    
    def clear(self):
        """Clear all cached hashes"""
        self.node_hashes.clear()


class ExecutionEngine:
    """Optimized execution engine using topological sort and change detection
    
    Supports both acyclic and cyclic graphs through iterative execution with delay nodes.
    """
    
    def __init__(self):
        self.sorted_nodes = []  # Topologically sorted node list
        self.dirty_nodes = set()  # Nodes that need recomputation
        self.execution_order_valid = False
        self.cycle_detected = False
        self.cycle_nodes = []
        self.change_detector = ChangeDetector()
        self.execution_count = {}  # Track execution counts per node for testing
        
        # Iterative execution settings
        self.max_iterations = 100
        self.convergence_epsilon = 1e-6
        self.iteration_count = 0
    
    def build_execution_order(self, nodes, connections):
        """Build topological sort of nodes using Kahn's algorithm
        
        Attempts a topological sort. If cycles are detected, returns them
        but doesn't fail if there are delay nodes that can break the cycles.
        Cycles are only errors if they don't involve delay nodes.
        
        Args:
            nodes: List of all nodes in the graph
            connections: List of all connections in the graph
            
        Returns:
            tuple: (success: bool, sorted_nodes: list, cycle_nodes: list)
        """
        if not nodes:
            self.sorted_nodes = []
            self.execution_order_valid = True
            self.cycle_detected = False
            self.cycle_nodes = []
            return (True, [], [])
        
        # Find which nodes are delay nodes
        delay_node_ids = set()
        for node in nodes:
            if node.__class__.__name__ == 'DelayNode':
                delay_node_ids.add(node.id)
        
        # Build adjacency list and in-degree map
        adjacency = {node.id: [] for node in nodes}
        in_degree = {node.id: 0 for node in nodes}
        node_map = {node.id: node for node in nodes}
        
        # Build graph structure from connections
        # Skip connections FROM delay nodes when building graph (these create cycles)
        for conn in connections:
            source_id = conn['source_node'].id
            target_id = conn['target_node'].id
            
            # Skip backward edges from delay nodes (they're handled separately in iteration)
            if source_id in delay_node_ids:
                continue
                
            adjacency[source_id].append(target_id)
            in_degree[target_id] += 1
        
        # Kahn's algorithm for topological sort
        queue = deque()
        
        # Start with nodes that have no dependencies (in-degree 0)
        for node_id, degree in in_degree.items():
            if degree == 0:
                queue.append(node_id)
        
        sorted_node_ids = []
        
        while queue:
            # Remove node from queue
            current_id = queue.popleft()
            sorted_node_ids.append(current_id)
            
            # Decrease in-degree for all neighbors
            for neighbor_id in adjacency[current_id]:
                in_degree[neighbor_id] -= 1
                if in_degree[neighbor_id] == 0:
                    queue.append(neighbor_id)
        
        # Check for cycles: if not all nodes were processed, there's a cycle
        remaining_nodes = [nid for nid, degree in in_degree.items() if degree > 0]
        
        if remaining_nodes:
            # Cycle detected - this is only OK if all remaining nodes can be broken by delay nodes
            # For now, mark cycle as detected
            self.cycle_detected = True
            self.cycle_nodes = [node_map[nid] for nid in remaining_nodes]
            
            # Return failure (will be handled by execute() to check for delay nodes)
            return (False, self.sorted_nodes, self.cycle_nodes)
        
        # Convert node IDs back to node objects
        # Don't put delay nodes in sorted_nodes - they're handled separately
        non_delay_node_ids = [nid for nid in sorted_node_ids if nid not in delay_node_ids]
        self.sorted_nodes = [node_map[nid] for nid in non_delay_node_ids]
        self.execution_order_valid = True
        self.cycle_detected = False
        self.cycle_nodes = []
        
        return (True, self.sorted_nodes, [])
    
    def mark_dirty(self, node, nodes, connections):
        """Mark a node and its downstream dependencies as dirty
        
        Args:
            node: The node to mark dirty
            nodes: List of all nodes in the graph
            connections: List of all connections in the graph
        """
        self.dirty_nodes.add(node.id)
        self.change_detector.mark_dirty(node.id)
        
        # Mark all downstream nodes as dirty
        visited = set()
        queue = deque([node.id])
        
        while queue:
            current_id = queue.popleft()
            if current_id in visited:
                continue
            visited.add(current_id)
            
            # Find all nodes that depend on this node
            for conn in connections:
                if conn['source_node'].id == current_id:
                    target_id = conn['target_node'].id
                    if target_id not in visited:
                        self.dirty_nodes.add(target_id)
                        self.change_detector.mark_dirty(target_id)
                        queue.append(target_id)
    
    def execute(self, nodes, connections, force_rebuild=False, max_iterations=100, convergence_epsilon=1e-6):
        """Execute all dirty nodes in topological order
        
        Supports both acyclic graphs (single pass) and cyclic graphs with delay nodes (iterative).
        
        Args:
            nodes: List of all nodes in the graph
            connections: List of all connections in the graph
            force_rebuild: Force rebuild of execution order
            max_iterations: Maximum iterations for cyclic execution (default 100)
            convergence_epsilon: Threshold for convergence detection (default 1e-6)
            
        Returns:
            tuple: (success: bool, error_message: str, error_node: Node or None)
        """
        # Defensive validation: ensure all items in `nodes` are node-like objects
        invalid_items = []
        for idx, node in enumerate(nodes):
            # node should have an `id` attribute (and typically input_sockets/output_sockets)
            if not hasattr(node, 'id'):
                invalid_items.append((idx, node))

        if invalid_items:
            # Build a concise error message to help debugging where the bad value came from
            details = ", ".join([f"idx={i}, type={type(v).__name__}, repr={repr(v)}" for i, v in invalid_items])
            raise TypeError(f"Invalid items in nodes list passed to ExecutionEngine.execute: {details}")

        # Store convergence parameters for this execution
        self.max_iterations = max_iterations
        self.convergence_epsilon = convergence_epsilon
        
        # Reset execution counts for testing
        self.execution_count = {node.id: 0 for node in nodes}
        
        # Find delay nodes FIRST (before building execution order)
        delay_nodes = self._find_delay_nodes(nodes)
        
        # Build or rebuild execution order if needed
        if not self.execution_order_valid or force_rebuild:
            success, sorted_nodes, cycle_nodes = self.build_execution_order(nodes, connections)
            if not success:
                # Cycles detected - check if we have delay nodes to break them
                if not delay_nodes:
                    # No delay nodes to break cycles - this is an error
                    cycle_node_names = [node.title for node in cycle_nodes]
                    error_msg = f"Cycle detected in graph involving nodes: {', '.join(cycle_node_names)}"
                    return (False, error_msg, cycle_nodes[0] if cycle_nodes else None)
                # Otherwise, proceed with iterative execution (sorted_nodes is set even with cycles)
        
        # Execute with appropriate mode
        if delay_nodes:
            # Use iterative execution for graphs with feedback loops
            return self._execute_iterative(nodes, connections, delay_nodes)
        else:
            # Use standard single-pass execution for acyclic graphs
            return self._execute_single_pass(nodes, connections)
    
    def _find_delay_nodes(self, nodes):
        """Find all DelayNode instances in the graph
        
        Args:
            nodes: List of all nodes in the graph
            
        Returns:
            List of DelayNode instances
        """
        from nodes.delay_node import DelayNode
        return [node for node in nodes if isinstance(node, DelayNode)]
    
    def _execute_single_pass(self, nodes, connections):
        """Execute all nodes once in topological order (original behavior)
        
        Args:
            nodes: List of all nodes
            connections: List of all connections
            
        Returns:
            tuple: (success: bool, error_message: str, error_node: Node or None)
        """
        # Execute nodes in topological order
        for node in self.sorted_nodes:
            # Check if node needs recomputation
            always_recompute = getattr(node, "always_recompute", False)
            if always_recompute or node.id in self.dirty_nodes or self.change_detector.has_changed(node, connections):
                try:
                    node.compute()
                    self.execution_count[node.id] += 1
                    
                    # Remove from dirty set after successful computation
                    if node.id in self.dirty_nodes:
                        self.dirty_nodes.discard(node.id)
                        
                except Exception as e:
                    error_msg = f"Error in node '{node.title}': {str(e)}"
                    return (False, error_msg, node)
        
        # After all nodes are executed, handle Send/Receive transmission
        # Collect transmitted values from SendNodes
        send_values = {}  # label -> value mapping
        for node in self.sorted_nodes:
            if node.__class__.__name__ == 'SendNode':
                if "transmitted" in node.values:
                    send_values[node.label] = node.values["transmitted"]
        
        # Distribute values to ReceiveNodes and execute them
        for node in self.sorted_nodes:
            if node.__class__.__name__ == 'ReceiveNode':
                # Set the received value from the matching send node
                node.received_value = send_values.get(node.label, None)
                # Re-execute the receive node with the new value
                try:
                    node.compute()
                except Exception as e:
                    error_msg = f"Error in node '{node.title}': {str(e)}"
                    return (False, error_msg, node)
        
        return (True, "", None)
    
    def _execute_iterative(self, nodes, connections, delay_nodes):
        """Execute with iteration support for cyclic graphs with delay nodes
        
        Iteratively executes all nodes, allowing feedback loops through delay nodes.
        Terminates when convergence is detected or max_iterations is reached.
        
        Args:
            nodes: List of all nodes
            connections: List of all connections
            delay_nodes: List of DelayNode instances to update each iteration
            
        Returns:
            tuple: (success: bool, error_message: str, error_node: Node or None)
        """
        # Reset all delay nodes to initial state
        for delay_node in delay_nodes:
            delay_node.reset()
        
        # Pre-populate delay node outputs with their default values
        # This ensures they're available for iteration 0
        for delay_node in delay_nodes:
            delay_node.values['out'] = delay_node.stored_value
        
        previous_outputs = {}  # For convergence detection
        
        for iteration in range(self.max_iterations):
            self.iteration_count = iteration
            
            # For iteration > 0, update and recompute delay nodes first
            # This makes their updated values available for non-delay nodes
            if iteration > 0:
                for delay_node in delay_nodes:
                    # Update stored value from previous iteration's pending
                    delay_node.update_for_next_iteration()
                    # Recompute to output the newly stored value
                    try:
                        delay_node.compute()
                        self.execution_count[delay_node.id] += 1
                    except Exception as e:
                        error_msg = f"Error at iteration {iteration}, " \
                                   f"node '{delay_node.title}': {str(e)}"
                        return (False, error_msg, delay_node)
            
            # Execute non-delay nodes in topological order
            for node in self.sorted_nodes:
                try:
                    node.compute()
                    self.execution_count[node.id] += 1
                except Exception as e:
                    error_msg = f"Error at iteration {iteration}, " \
                               f"node '{node.title}': {str(e)}"
                    return (False, error_msg, node)
            
            # Execute delay nodes (which read inputs from non-delay nodes)
            for delay_node in delay_nodes:
                try:
                    delay_node.compute()
                    self.execution_count[delay_node.id] += 1
                except Exception as e:
                    error_msg = f"Error at iteration {iteration}, " \
                               f"node '{delay_node.title}': {str(e)}"
                    return (False, error_msg, delay_node)
            
            # Store current outputs for next convergence check
            current_outputs = self._capture_outputs(nodes)
            
            # Check convergence (before updating delay nodes)
            if self._check_convergence(current_outputs, previous_outputs):
                break
            
            previous_outputs = current_outputs
        
        return (True, "", None)
    
    def _capture_outputs(self, nodes):
        """Capture current output values from all nodes for convergence detection
        
        Args:
            nodes: List of all nodes
            
        Returns:
            Dictionary mapping node IDs to their output values
        """
        outputs = {}
        for node in nodes:
            if node.output_sockets:
                outputs[node.id] = []
                for socket in node.output_sockets:
                    socket_name = socket['name']
                    value = node.values.get(socket_name, None)
                    outputs[node.id].append(value)
        return outputs
    
    def _check_convergence(self, current_outputs, previous_outputs):
        """Check if all output values have converged
        
        Convergence means all node outputs have changed less than epsilon.
        Returns False on first iteration (no previous to compare).
        
        Args:
            current_outputs: Current iteration's outputs
            previous_outputs: Previous iteration's outputs
            
        Returns:
            bool: True if converged, False otherwise
        """
        if not previous_outputs:
            return False  # First iteration, no previous to compare
        
        # Check each node's outputs
        for node_id in current_outputs:
            if node_id not in previous_outputs:
                continue
            
            prev_vals = previous_outputs[node_id]
            curr_vals = current_outputs[node_id]
            
            # Different number of outputs = not converged
            if len(prev_vals) != len(curr_vals):
                return False
            
            # Check if all outputs are within epsilon
            for prev_val, curr_val in zip(prev_vals, curr_vals):
                if not self._values_close(prev_val, curr_val):
                    return False
        
        return True  # All values converged
    
    def _values_close(self, val1, val2):
        """Check if two values are numerically close (within epsilon)
        
        Args:
            val1: First value
            val2: Second value
            
        Returns:
            bool: True if values are close enough
        """
        from type_system.value_types import TypedValue
        
        # Unwrap TypedValue wrappers
        v1 = val1.value if isinstance(val1, TypedValue) else val1
        v2 = val2.value if isinstance(val2, TypedValue) else val2
        
        # None values are always "close"
        if v1 is None and v2 is None:
            return True
        
        if v1 is None or v2 is None:
            return False
        
        # Numeric comparison with epsilon
        if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
            return abs(float(v1) - float(v2)) < self.convergence_epsilon
        
        # Exact comparison for other types
        return v1 == v2
        
        # Distribute values to ReceiveNodes and execute them
        for node in self.sorted_nodes:
            if node.__class__.__name__ == 'ReceiveNode':
                # Set the received value from the matching send node
                node.received_value = send_values.get(node.label, None)
                # Re-execute the receive node with the new value
                try:
                    node.compute()
                except Exception as e:
                    error_msg = f"Error in node '{node.title}': {str(e)}"
                    return (False, error_msg, node)
        
        return (True, "", None)
    
    def invalidate_execution_order(self):
        """Mark execution order as needing rebuild"""
        self.execution_order_valid = False
        self.sorted_nodes = []
    
    def mark_all_dirty(self):
        """Mark all nodes as dirty for next execution"""
        for node_id in self.execution_count.keys():
            self.dirty_nodes.add(node_id)
