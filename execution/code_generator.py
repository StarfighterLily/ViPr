"""Code generation module for ViPr visual programming environment.

This module provides functionality to convert a visual node graph into executable Python code.
"""

from typing import List, Dict, Set
from nodes.base import Node


class CodeGenerator:
    """Generates Python code from a node graph.
    
    The generator performs topological sorting of nodes and generates Python code
    by calling each node's generate_code() method in the correct order.
    """
    
    def __init__(self, nodes: List[Node], connections: List[Dict]):
        """Initialize the code generator.
        
        Args:
            nodes: List of all nodes in the graph
            connections: List of connection dictionaries with 'from_node', 'from_socket', 'to_node', 'to_socket'
        """
        self.nodes = nodes
        self.connections = connections
        self.variable_map = {}  # Maps node IDs to their output variable names
        
    def _build_dependency_graph(self) -> Dict[int, List[int]]:
        """Build a dependency graph showing which nodes depend on which.
        
        Returns:
            Dictionary mapping node ID to list of node IDs it depends on (its inputs)
        """
        dependencies = {id(node): [] for node in self.nodes}
        
        for conn in self.connections:
            from_node_id = conn['from_node']
            to_node_id = conn['to_node']
            
            # to_node depends on from_node
            if to_node_id in dependencies:
                dependencies[to_node_id].append(from_node_id)
        
        return dependencies
    
    def _topological_sort(self) -> List[Node]:
        """Sort nodes in topological order (dependencies before dependents).
        
        Returns:
            List of nodes in execution order
            
        Raises:
            ValueError: If a cycle is detected in the graph
        """
        dependencies = self._build_dependency_graph()
        
        # Create a map from node ID to node object
        node_map = {id(node): node for node in self.nodes}
        
        # Track visited nodes and nodes in current path (for cycle detection)
        visited = set()
        in_path = set()
        result = []
        
        def visit(node_id: int):
            """Visit a node in depth-first order."""
            if node_id in in_path:
                raise ValueError("Cycle detected in node graph")
            
            if node_id in visited:
                return
            
            in_path.add(node_id)
            
            # Visit all dependencies first
            for dep_id in dependencies.get(node_id, []):
                visit(dep_id)
            
            in_path.remove(node_id)
            visited.add(node_id)
            result.append(node_map[node_id])
        
        # Visit all nodes
        for node in self.nodes:
            visit(id(node))
        
        return result

    def _topological_sort_with_delays(self, delay_nodes) -> List[Node]:
        """Sort nodes in topological order, breaking cycles at delay nodes.
        
        This sort ignores connections coming INTO delay nodes, effectively
        breaking the cycles. The delay nodes themselves provide the feedback
        values from previous iterations.
        
        Args:
            delay_nodes: List of DelayNode instances to use as cycle breakers
            
        Returns:
            List of nodes in execution order (cycles broken at delay nodes)
        """
        dependencies = self._build_dependency_graph()
        
        # Create a set of delay node IDs for quick lookup
        delay_node_ids = set(id(node) for node in delay_nodes)
        
        # Remove edges INTO delay nodes to break cycles
        modified_deps = {}
        for node_id, deps in dependencies.items():
            # Keep only dependencies that are not delay nodes
            modified_deps[node_id] = [d for d in deps if d not in delay_node_ids]
        
        # Create a map from node ID to node object
        node_map = {id(node): node for node in self.nodes}
        
        # Track visited nodes
        visited = set()
        result = []
        
        def visit(node_id: int):
            """Visit a node in depth-first order."""
            if node_id in visited:
                return
            
            visited.add(node_id)
            
            # Visit all dependencies first (using modified graph)
            for dep_id in modified_deps.get(node_id, []):
                visit(dep_id)
            
            result.append(node_map[node_id])
        
        # Visit all nodes
        for node in self.nodes:
            visit(id(node))
        
        return result
    
    def _setup_socket_connections(self):
        """Setup socket connection references for code generation.
        
        This updates each input socket to know which node it's connected to,
        which is needed for the generate_code methods to look up variable names.
        """
        # Clear existing connections
        for node in self.nodes:
            for input_socket in node.input_sockets:
                input_socket['connected_to'] = None
        
        # Set up connections
        for conn in self.connections:
            from_node_id = conn['from_node']
            to_node_id = conn['to_node']
            to_socket_idx = conn['to_socket']
            
            # Find the destination node and socket
            for node in self.nodes:
                if id(node) == to_node_id:
                    if to_socket_idx < len(node.input_sockets):
                        node.input_sockets[to_socket_idx]['connected_to'] = from_node_id
                    break
    
    def _categorize_nodes(self, sorted_nodes):
        """Categorize nodes by type for better code organization.
        
        Args:
            sorted_nodes: List of nodes in topological order
            
        Returns:
            Dictionary mapping categories to lists of nodes
        """
        from nodes.input_nodes import IntegerNode, FloatNode, StringNode, BoolNode
        from nodes.output_nodes import DisplayNode, PreviewNode
        from nodes.arithmetic_nodes import AddNode, SubtractNode, MultiplyNode
        from nodes.conditional_nodes import IfNode, EqualNode, GreaterThanNode, LessThanNode
        from nodes.string_nodes import ConcatNode
        
        categories = {
            'inputs': [],
            'calculations': [],
            'outputs': []
        }
        
        input_types = (IntegerNode, FloatNode, StringNode, BoolNode)
        output_types = (DisplayNode, PreviewNode)
        
        for node in sorted_nodes:
            if isinstance(node, input_types):
                categories['inputs'].append(node)
            elif isinstance(node, output_types):
                categories['outputs'].append(node)
            else:
                categories['calculations'].append(node)
        
        return categories
    
    def generate(self, indent_level: int = 0, use_sections: bool = True) -> str:
        """Generate Python code from the node graph.
        
        Args:
            indent_level: Initial indentation level (default 0)
            use_sections: Whether to add section headers (default True)
            
        Returns:
            Generated Python code as a string
        """
        # Setup socket connections for code generation
        self._setup_socket_connections()
        
        # Check for delay nodes first (before topological sort)
        delay_nodes = self._find_delay_nodes()
        
        # Sort nodes in topological order
        # Note: With delay nodes, we need to handle potential cycles
        try:
            sorted_nodes = self._topological_sort()
        except ValueError:
            # Cycle detected - only valid if we have delay nodes to break it
            if not delay_nodes:
                raise
            # With delay nodes, sort ignoring edges into delay nodes
            sorted_nodes = self._topological_sort_with_delays(delay_nodes)
        
        # Collect required imports based on node usage
        required_imports = self._collect_required_imports()

        if delay_nodes:
            # Generate code with iteration for cyclic graphs
            body = self._generate_with_iteration(sorted_nodes, delay_nodes, indent_level)
        elif use_sections and len(sorted_nodes) > 1:
            # Generate code with sections for acyclic graphs
            body = self._generate_with_sections(sorted_nodes, indent_level)
        else:
            # Generate simple code for acyclic graphs
            body = self._generate_simple(sorted_nodes, indent_level)

        # Prepend imports if needed
        if required_imports:
            imports_block = "\n".join(required_imports) + "\n\n"
            return imports_block + body
        return body
    
    def _generate_simple(self, sorted_nodes, indent_level):
        """Generate code without section headers."""
        code_lines = []
        
        for node in sorted_nodes:
            try:
                code_line = node.generate_code(indent_level, self.variable_map)
                if code_line:  # Some nodes might return empty string
                    code_lines.append(code_line)
            except NotImplementedError:
                # Skip nodes that don't have code generation implemented
                code_lines.append(f"{'    ' * indent_level}# {node.title}: Code generation not implemented")
        
        return "\n".join(code_lines)

    def _collect_required_imports(self) -> list:
        """Collect import statements required by nodes in the graph.

        Returns:
            List of import lines as strings (e.g., ['import re']).
        """
        imports: Set[str] = set()

        try:
            # Import here to avoid hard dep if regex nodes aren't present
            from nodes.regex_nodes import (
                RegexMatchNode,
                RegexSearchNode,
                RegexFindAllNode,
                RegexReplaceNode,
                RegexSplitNode,
                RegexExtractNode,
                RegexValidateNode,
                RegexCountNode,
            )
            regex_types = (
                RegexMatchNode,
                RegexSearchNode,
                RegexFindAllNode,
                RegexReplaceNode,
                RegexSplitNode,
                RegexExtractNode,
                RegexValidateNode,
                RegexCountNode,
            )
        except Exception:
            regex_types = tuple()

        # Determine if any regex nodes are used
        if regex_types:
            for node in self.nodes:
                if isinstance(node, regex_types):
                    imports.add("import re")
                    break

        # Extendable: add more imports for other specialized node families here

        return sorted(imports)

    def _find_delay_nodes(self):
        """Find all DelayNode instances in the graph.
        
        Returns:
            List of DelayNode instances, empty list if none found
        """
        from nodes.delay_node import DelayNode
        return [node for node in self.nodes if isinstance(node, DelayNode)]
    
    def _generate_with_iteration(self, sorted_nodes, delay_nodes, indent_level):
        """Generate code with iteration loop for cyclic graphs with delay nodes.
        
        Args:
            sorted_nodes: Topologically sorted list of nodes
            delay_nodes: List of DelayNode instances
            indent_level: Indentation level for generated code
            
        Returns:
            Generated Python code with iteration loop
        """
        indent = "    " * indent_level
        code_lines = []
        
        # Initialize delay node states before loop
        code_lines.append(f"{indent}# Initialize delay nodes for iteration")
        for delay_node in delay_nodes:
            var_name = f"delay_{delay_node.id}"
            default_val = repr(delay_node.default_value)
            code_lines.append(f"{indent}{var_name} = {default_val}")
        
        code_lines.append(f"{indent}previous_outputs = {{}}")
        code_lines.append("")
        
        # Iteration loop
        code_lines.append(f"{indent}for _iteration in range(max_iterations):")
        code_lines.append(f"{indent}    # === Iteration {'{_iteration}'} ===")
        
        # Generate node computations (indented one more level)
        for node in sorted_nodes:
            try:
                code_line = node.generate_code(indent_level + 1, self.variable_map)
                if code_line:
                    code_lines.append(code_line)
            except NotImplementedError:
                code_lines.append(f"{indent}    # {node.title}: Code generation not implemented")
        
        # Convergence check
        code_lines.append(f"{indent}    # Check for convergence")
        code_lines.append(f"{indent}    converged = True")
        
        # Compare previous outputs with current
        for node in sorted_nodes:
            if node not in delay_nodes and node.output_sockets:
                node_id = node.id
                var_name = f"node_{node_id}"
                
                # Check if outputs match previous values
                code_lines.append(f"{indent}    if '{node_id}' in previous_outputs:")
                code_lines.append(f"{indent}        if previous_outputs['{node_id}'] != {var_name}:")
                code_lines.append(f"{indent}            converged = False")
                code_lines.append(f"{indent}    previous_outputs['{node_id}'] = {var_name}")
        
        code_lines.append(f"{indent}    if converged and _iteration > 0:")
        code_lines.append(f"{indent}        break  # Converged, exit loop")
        
        # Update delay nodes for next iteration
        code_lines.append(f"{indent}    # Update delay nodes for next iteration")
        for delay_node in delay_nodes:
            var_name = f"delay_{delay_node.id}"
            # Input to delay node comes from a connection
            # For now, we'll reference the input directly
            code_lines.append(f"{indent}    {var_name} = delay_{delay_node.id}_input")
        
        return "\n".join(code_lines)
    
    def _generate_with_sections(self, sorted_nodes, indent_level):
        """Generate code with section headers for better organization."""
        categories = self._categorize_nodes(sorted_nodes)
        code_lines = []
        indent = "    " * indent_level
        
        # Input section
        if categories['inputs']:
            code_lines.append(f"{indent}# ===== Input Values =====")
            for node in categories['inputs']:
                try:
                    code_line = node.generate_code(indent_level, self.variable_map)
                    if code_line:
                        code_lines.append(code_line)
                except NotImplementedError:
                    code_lines.append(f"{indent}# {node.title}: Code generation not implemented")
            code_lines.append("")  # Blank line after section
        
        # Calculations section
        if categories['calculations']:
            code_lines.append(f"{indent}# ===== Calculations =====")
            for node in categories['calculations']:
                try:
                    code_line = node.generate_code(indent_level, self.variable_map)
                    if code_line:
                        code_lines.append(code_line)
                except NotImplementedError:
                    code_lines.append(f"{indent}# {node.title}: Code generation not implemented")
            code_lines.append("")  # Blank line after section
        
        # Output section
        if categories['outputs']:
            code_lines.append(f"{indent}# ===== Output =====")
            for node in categories['outputs']:
                try:
                    code_line = node.generate_code(indent_level, self.variable_map)
                    if code_line:
                        code_lines.append(code_line)
                except NotImplementedError:
                    code_lines.append(f"{indent}# {node.title}: Code generation not implemented")
        
        return "\n".join(code_lines)
    
    def generate_function(self, function_name: str = "generated_function", 
                         input_params: List[str] = None,
                         add_docstring: bool = True,
                         add_type_hints: bool = False) -> str:
        """Generate a complete Python function from the node graph.
        
        Args:
            function_name: Name for the generated function
            input_params: List of parameter names for the function (optional)
            add_docstring: Whether to add a descriptive docstring (default True)
            add_type_hints: Whether to add type hints (default False)
            
        Returns:
            Complete Python function definition as a string
        """
        if input_params is None:
            input_params = []
        
        # Generate function signature
        params_str = ", ".join(input_params)
        function_code = [f"def {function_name}({params_str}):"]
        
        # Add docstring if requested
        if add_docstring:
            docstring = self._generate_docstring(function_name, input_params)
            function_code.append(docstring)
        
        # Generate function body
        body = self.generate(indent_level=1)
        
        if body:
            function_code.append(body)
        else:
            function_code.append("    pass")
        
        return "\n".join(function_code)
    
    def _generate_docstring(self, function_name: str, input_params: List[str]) -> str:
        """Generate a comprehensive docstring for the function.
        
        Args:
            function_name: Name of the function
            input_params: List of parameter names
            
        Returns:
            Formatted docstring
        """
        lines = ['    """']
        lines.append(f"    {function_name.replace('_', ' ').title()}")
        lines.append("    ")
        lines.append("    Generated from ViPr visual programming graph.")
        
        # Count node types
        from nodes.input_nodes import IntegerNode, FloatNode, StringNode, BoolNode
        from nodes.output_nodes import DisplayNode
        from nodes.arithmetic_nodes import AddNode, SubtractNode, MultiplyNode
        
        node_types = {}
        for node in self.nodes:
            node_type = node.__class__.__name__
            node_types[node_type] = node_types.get(node_type, 0) + 1
        
        if node_types:
            lines.append(f"    Graph contains: {', '.join(f'{count}x {name}' for name, count in sorted(node_types.items()))}")
        
        if input_params:
            lines.append("    ")
            lines.append("    Args:")
            for param in input_params:
                lines.append(f"        {param}: Input parameter")
        
        lines.append("    ")
        lines.append("    Returns:")
        lines.append("        Computed result from the visual graph")
        lines.append('    """')
        
        return "\n".join(lines)
