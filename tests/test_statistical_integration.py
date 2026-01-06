#!/usr/bin/env python3
"""Test statistical nodes in a simple graph"""

import pygame
from nodes.input_nodes import ArrayNode
from type_system import TypedValue, ArrayType, IntType

pygame.init()

print("=== Testing Statistical Nodes in Graph ===")
print()

# Test 1: Simple Median Node
print("Test 1: Median of [1, 2, 3, 4, 5]")
from nodes.statistical_nodes import MedianNode

array_node = ArrayNode(50, 50, value=[1, 2, 3, 4, 5])
median_node = MedianNode(200, 50)

# Create connection
connection = {
    'source_node': array_node,
    'source_socket': array_node.output_sockets[0],
    'target_node': median_node,
    'target_socket': median_node.input_sockets[0]
}

array_node.output_sockets[0]['connection'] = connection
median_node.input_sockets[0]['connection'] = connection

# Set array node value
array_node.values['out'] = TypedValue([1, 2, 3, 4, 5], ArrayType())

# Execute
median_node.compute()

result = median_node.values['median'].value
print(f"  ✓ Median = {result} (expected 3)")
assert result == 3, f"Expected 3, got {result}"

print()

# Test 2: Z-Score Node
print("Test 2: Z-Score of [1, 2, 3, 4, 5]")
from nodes.statistical_nodes import ZScoreNode

array_node2 = ArrayNode(50, 150, value=[1, 2, 3, 4, 5])
zscore_node = ZScoreNode(200, 150)

connection2 = {
    'source_node': array_node2,
    'source_socket': array_node2.output_sockets[0],
    'target_node': zscore_node,
    'target_socket': zscore_node.input_sockets[0]
}

array_node2.output_sockets[0]['connection'] = connection2
zscore_node.input_sockets[0]['connection'] = connection2

array_node2.values['out'] = TypedValue([1, 2, 3, 4, 5], ArrayType())

zscore_node.compute()

result = zscore_node.values['z_scores'].value
print(f"  ✓ Z-scores = {[round(z, 3) for z in result]}")
# Check that sum is approximately 0
assert abs(sum(result)) < 0.01, f"Z-scores should sum to ~0, got {sum(result)}"

print()

# Test 3: Correlation between two arrays
print("Test 3: Perfect Positive Correlation [1,2,3] vs [1,2,3]")
from nodes.statistical_nodes import CorrelationNode

array_node3a = ArrayNode(50, 250, value=[1, 2, 3])
array_node3b = ArrayNode(150, 250, value=[1, 2, 3])
corr_node = CorrelationNode(300, 250)

# Connection 1: array1 -> correlation
conn3a = {
    'source_node': array_node3a,
    'source_socket': array_node3a.output_sockets[0],
    'target_node': corr_node,
    'target_socket': corr_node.input_sockets[0]
}

# Connection 2: array2 -> correlation
conn3b = {
    'source_node': array_node3b,
    'source_socket': array_node3b.output_sockets[0],
    'target_node': corr_node,
    'target_socket': corr_node.input_sockets[1]
}

array_node3a.output_sockets[0]['connection'] = conn3a
array_node3b.output_sockets[0]['connection'] = conn3b
corr_node.input_sockets[0]['connection'] = conn3a
corr_node.input_sockets[1]['connection'] = conn3b

array_node3a.values['out'] = TypedValue([1, 2, 3], ArrayType())
array_node3b.values['out'] = TypedValue([1, 2, 3], ArrayType())

corr_node.compute()

corr = corr_node.values['correlation'].value
print(f"  ✓ Correlation = {round(corr, 3)} (expected ~1.0)")
assert abs(corr - 1.0) < 0.01, f"Expected ~1.0, got {corr}"

print()

# Test 4: Moving Average
print("Test 4: Moving Average of [1, 2, 3, 4, 5] with window 2")
from nodes.statistical_nodes import MovingAverageNode

array_node4 = ArrayNode(50, 350, value=[1, 2, 3, 4, 5])
window_node = ArrayNode(150, 350, value=2)
ma_node = MovingAverageNode(300, 350)

# Setup connection array -> moving_avg input 0
conn4a = {
    'source_node': array_node4,
    'source_socket': array_node4.output_sockets[0],
    'target_node': ma_node,
    'target_socket': ma_node.input_sockets[0]
}

# Setup connection window -> moving_avg input 1
window_node.values['out'] = TypedValue(2, IntType())
conn4b = {
    'source_node': window_node,
    'source_socket': window_node.output_sockets[0],
    'target_node': ma_node,
    'target_socket': ma_node.input_sockets[1]
}

array_node4.output_sockets[0]['connection'] = conn4a
window_node.output_sockets[0]['connection'] = conn4b
ma_node.input_sockets[0]['connection'] = conn4a
ma_node.input_sockets[1]['connection'] = conn4b

array_node4.values['out'] = TypedValue([1, 2, 3, 4, 5], ArrayType())

ma_node.compute()

result = ma_node.values['result'].value
print(f"  ✓ Moving Average = {result}")
assert result == [1.5, 2.5, 3.5, 4.5], f"Expected [1.5, 2.5, 3.5, 4.5], got {result}"

print()
print("=== All Integration Tests Passed ===")

pygame.quit()
