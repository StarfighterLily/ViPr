"""
Property-based tests for the Execution Engine

These tests verify correctness properties of the execution engine using
hypothesis for property-based testing.
"""
import pytest
from hypothesis import given, strategies as st, settings, assume
from execution.engine import ExecutionEngine, ChangeDetector
from nodes.base import Node
import pygame


# Initialize pygame for node creation (required for pygame.Rect)
pygame.init()


class TestNode(Node):
    """Test node that tracks compute calls"""
    
    def __init__(self, x, y, node_id=None):
        super().__init__(x, y, 100, 60, title=f"TestNode")
        if node_id is not None:
            self.id = node_id
        self.compute_count = 0
        self.add_output("out")
    
    def compute(self):
        """Track how many times compute is called"""
        self.compute_count += 1
        # Simple computation: sum of inputs
        total = 0
        for input_socket in self.input_sockets:
            if input_socket['connection'] is not None:
                conn = input_socket['connection']
                source_value = conn['source_node'].values.get(
                    conn['source_socket']['name'], 0
                )
                total += source_value if isinstance(source_value, (int, float)) else 0
        self.values["out"] = total


def create_linear_graph(num_nodes):
    """Create a linear chain of nodes: n0 -> n1 -> n2 -> ... -> n(num_nodes-1)
    
    Args:
        num_nodes: Number of nodes to create
        
    Returns:
        tuple: (nodes, connections)
    """
    nodes = []
    connections = []
    
    for i in range(num_nodes):
        node = TestNode(i * 100, 100, node_id=i)
        if i > 0:
            node.add_input("in")
        nodes.append(node)
    
    # Create connections
    for i in range(len(nodes) - 1):
        source_node = nodes[i]
        target_node = nodes[i + 1]
        
        conn = {
            'source_node': source_node,
            'source_socket': source_node.output_sockets[0],
            'target_node': target_node,
            'target_socket': target_node.input_sockets[0]
        }
        connections.append(conn)
        target_node.input_sockets[0]['connection'] = conn
    
    return nodes, connections


def create_dag_graph(num_nodes, edges):
    """Create a directed acyclic graph with specified edges
    
    Args:
        num_nodes: Number of nodes
        edges: List of (source_idx, target_idx) tuples
        
    Returns:
        tuple: (nodes, connections)
    """
    nodes = []
    
    # Create nodes
    for i in range(num_nodes):
        node = TestNode(i * 100, 100, node_id=i)
        nodes.append(node)
    
    # Add inputs based on edges
    input_counts = [0] * num_nodes
    for source_idx, target_idx in edges:
        input_counts[target_idx] += 1
    
    for i, count in enumerate(input_counts):
        for _ in range(count):
            nodes[i].add_input(f"in_{_}")
    
    # Create connections
    connections = []
    input_indices = [0] * num_nodes
    
    for source_idx, target_idx in edges:
        source_node = nodes[source_idx]
        target_node = nodes[target_idx]
        input_idx = input_indices[target_idx]
        
        conn = {
            'source_node': source_node,
            'source_socket': source_node.output_sockets[0],
            'target_node': target_node,
            'target_socket': target_node.input_sockets[input_idx]
        }
        connections.append(conn)
        target_node.input_sockets[input_idx]['connection'] = conn
        input_indices[target_idx] += 1
    
    return nodes, connections


def create_cyclic_graph(num_nodes):
    """Create a graph with a cycle: n0 -> n1 -> n2 -> ... -> n0
    
    Args:
        num_nodes: Number of nodes in the cycle (must be >= 2)
        
    Returns:
        tuple: (nodes, connections)
    """
    if num_nodes < 2:
        num_nodes = 2
    
    nodes = []
    connections = []
    
    for i in range(num_nodes):
        node = TestNode(i * 100, 100, node_id=i)
        node.add_input("in")
        nodes.append(node)
    
    # Create cycle
    for i in range(num_nodes):
        source_node = nodes[i]
        target_node = nodes[(i + 1) % num_nodes]
        
        conn = {
            'source_node': source_node,
            'source_socket': source_node.output_sockets[0],
            'target_node': target_node,
            'target_socket': target_node.input_sockets[0]
        }
        connections.append(conn)
        target_node.input_sockets[0]['connection'] = conn
    
    return nodes, connections


# Feature: visual-programming-expansion, Property 1: Single Execution Per Node
@given(st.integers(min_value=1, max_value=20))
@settings(max_examples=100)
def test_single_execution_per_node(num_nodes):
    """Test that each node is executed exactly once per cycle
    
    For any graph, when the execution engine processes it, each node's 
    compute method should be called exactly once per execution cycle.
    
    Validates: Requirements 1.1
    """
    # Create a linear graph
    nodes, connections = create_linear_graph(num_nodes)
    
    # Create execution engine
    engine = ExecutionEngine()
    
    # Execute graph
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    # Verify execution succeeded
    assert success, f"Execution failed: {error_msg}"
    
    # Verify each node was computed exactly once
    for node in nodes:
        assert node.compute_count == 1, \
            f"Node {node.id} was computed {node.compute_count} times, expected 1"


# Feature: visual-programming-expansion, Property 3: Cycle Detection
@given(st.integers(min_value=2, max_value=10))
@settings(max_examples=100)
def test_cycle_detection(num_nodes):
    """Test that cycles in the graph are detected
    
    For any graph containing circular dependencies, the execution engine 
    should detect the cycle and return an error.
    
    Validates: Requirements 1.3
    """
    # Create a cyclic graph
    nodes, connections = create_cyclic_graph(num_nodes)
    
    # Create execution engine
    engine = ExecutionEngine()
    
    # Execute graph - should detect cycle
    success, error_msg, error_node = engine.execute(nodes, connections)
    
    # Verify cycle was detected
    assert not success, "Execution should have failed due to cycle"
    assert "cycle" in error_msg.lower(), f"Error message should mention cycle: {error_msg}"
    assert engine.cycle_detected, "Engine should have cycle_detected flag set"
    assert len(engine.cycle_nodes) > 0, "Engine should identify nodes in cycle"


# Feature: visual-programming-expansion, Property 2: Change Detection Skips Unchanged Nodes
@given(st.integers(min_value=2, max_value=15))
@settings(max_examples=100)
def test_change_detection(num_nodes):
    """Test that unchanged nodes are skipped on re-execution
    
    For any graph, when executed twice without input changes, the second 
    execution should skip recomputation of all nodes.
    
    Validates: Requirements 1.2
    """
    # Create a linear graph
    nodes, connections = create_linear_graph(num_nodes)
    
    # Create execution engine
    engine = ExecutionEngine()
    
    # First execution
    success1, _, _ = engine.execute(nodes, connections)
    assert success1, "First execution should succeed"
    
    # Record compute counts after first execution
    first_counts = [node.compute_count for node in nodes]
    
    # Second execution without changes
    success2, _, _ = engine.execute(nodes, connections)
    assert success2, "Second execution should succeed"
    
    # Verify no additional computations occurred
    for i, node in enumerate(nodes):
        assert node.compute_count == first_counts[i], \
            f"Node {node.id} was recomputed on second execution without changes"


# Feature: visual-programming-expansion, Property 4: Incremental Execution Order Updates
@given(
    st.integers(min_value=3, max_value=10),
    st.integers(min_value=0, max_value=2)
)
@settings(max_examples=100)
def test_incremental_execution_order_updates(initial_nodes, nodes_to_add):
    """Test that execution order remains valid after adding/removing nodes
    
    For any graph, after adding or removing a node, the execution order 
    should remain valid (all dependencies satisfied).
    
    Validates: Requirements 1.4
    """
    # Create initial linear graph
    nodes, connections = create_linear_graph(initial_nodes)
    
    # Create execution engine and build initial order
    engine = ExecutionEngine()
    success1, sorted1, _ = engine.build_execution_order(nodes, connections)
    assert success1, "Initial execution order should be valid"
    
    # Verify initial order is valid (dependencies satisfied)
    node_positions = {node.id: i for i, node in enumerate(sorted1)}
    for conn in connections:
        source_pos = node_positions[conn['source_node'].id]
        target_pos = node_positions[conn['target_node'].id]
        assert source_pos < target_pos, \
            f"Source node {conn['source_node'].id} should come before target {conn['target_node'].id}"
    
    # Add new nodes
    for i in range(nodes_to_add):
        new_node = TestNode(len(nodes) * 100, 100, node_id=len(nodes))
        new_node.add_input("in")
        
        # Connect to last existing node
        if nodes:
            last_node = nodes[-1]
            conn = {
                'source_node': last_node,
                'source_socket': last_node.output_sockets[0],
                'target_node': new_node,
                'target_socket': new_node.input_sockets[0]
            }
            connections.append(conn)
            new_node.input_sockets[0]['connection'] = conn
        
        nodes.append(new_node)
    
    # Rebuild execution order
    engine.invalidate_execution_order()
    success2, sorted2, _ = engine.build_execution_order(nodes, connections)
    assert success2, "Execution order after adding nodes should be valid"
    
    # Verify updated order is valid
    node_positions = {node.id: i for i, node in enumerate(sorted2)}
    for conn in connections:
        source_pos = node_positions[conn['source_node'].id]
        target_pos = node_positions[conn['target_node'].id]
        assert source_pos < target_pos, \
            f"After update: Source node {conn['source_node'].id} should come before target {conn['target_node'].id}"


# Additional test: DAG with multiple paths
@given(st.integers(min_value=4, max_value=8))
@settings(max_examples=50)
def test_dag_execution_order(num_nodes):
    """Test execution order for a DAG with multiple paths"""
    # Create a diamond-shaped DAG: 0 -> 1,2 -> 3
    # Generalize to: 0 -> [1..n-2] -> n-1
    assume(num_nodes >= 4)
    
    edges = []
    # Connect node 0 to all middle nodes
    for i in range(1, num_nodes - 1):
        edges.append((0, i))
    # Connect all middle nodes to last node
    for i in range(1, num_nodes - 1):
        edges.append((i, num_nodes - 1))
    
    nodes, connections = create_dag_graph(num_nodes, edges)
    
    engine = ExecutionEngine()
    success, sorted_nodes, _ = engine.build_execution_order(nodes, connections)
    
    assert success, "DAG execution should succeed"
    
    # Verify node 0 comes first
    assert sorted_nodes[0].id == 0, "Node 0 should be first"
    
    # Verify last node comes last
    assert sorted_nodes[-1].id == num_nodes - 1, "Last node should be last"
    
    # Verify all dependencies are satisfied
    node_positions = {node.id: i for i, node in enumerate(sorted_nodes)}
    for source_idx, target_idx in edges:
        assert node_positions[source_idx] < node_positions[target_idx], \
            f"Node {source_idx} should come before node {target_idx}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
