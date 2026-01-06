"""
Comprehensive test demonstrating SubGraphNode functionality:
1. Auto-generating input/output sockets from loaded subgraph content
2. Using internal default values when no external connection
3. Overriding internal values with external connections
4. Propagating values through the internal graph
5. Correctly exposing outputs to external nodes
"""
import sys
sys.path.insert(0, '.')

from nodes.subgraph_node import SubGraphNode
from nodes.input_nodes import IntegerNode
from nodes.arithmetic_nodes import AddNode
from nodes.output_nodes import DisplayNode
from execution.engine import ExecutionEngine

print("=== Comprehensive SubGraphNode Test ===\n")

# Create the internal subgraph manually (like it would be loaded from JSON)
int1 = IntegerNode(0, 0, value=5)
int2 = IntegerNode(100, 0, value=10)
add_node = AddNode(200, 0)
display = DisplayNode(300, 0)

# Create connections inside the subgraph
int1_to_add_a = {
    'source_node': int1,
    'source_socket': 'out',
    'target_node': add_node,
    'target_socket': 'a'
}
int2_to_add_b = {
    'source_node': int2,
    'source_socket': 'out',
    'target_node': add_node,
    'target_socket': 'b'
}
add_to_display = {
    'source_node': add_node,
    'source_socket': 'sum',
    'target_node': display,
    'target_socket': 'in'
}

# Create SubGraphNode (empty, will be filled manually)
sgnode = SubGraphNode(500, 0, subgraph_name="TestSubgraph")
sgnode.subgraph_nodes = [int1, int2, add_node, display]
sgnode.subgraph_connections = [int1_to_add_a, int2_to_add_b, add_to_display]
sgnode._rebuild_interfaces()

print(f"[OK] SubGraphNode created with internal graph")
print(f"  Input sockets: {[s['name'] for s in sgnode.input_sockets]}")
print(f"  Output sockets: {[s['name'] for s in sgnode.output_sockets]}")
print()

# Test 1: No external connections - use internal defaults
print("TEST 1: No external connections (use internal defaults)")
print("-" * 50)
print(f"  Subgraph nodes: {[n.title for n in sgnode.subgraph_nodes]}")
print(f"  Subgraph connections: {[(c['source_node'].title, c['source_socket'], c['target_node'].title, c['target_socket']) for c in sgnode.subgraph_connections]}")
sgnode.compute()
output_val = list(sgnode.values.values())[0]
print(f"  Add node input A: {add_node._get_input_value(0)}")
print(f"  Add node input B: {add_node._get_input_value(1)}")
print(f"  Internal: int1={int1.value}, int2={int2.value}")
print(f"  Add result: {output_val}")
print(f"  Display shows: {display.display_value}")
assert display.display_value == 15, f"Expected 15, got {display.display_value}"
print("[OK] PASS: Internal defaults work (5 + 10 = 15)\n")
print()

# Test 2: Override int1 with external input (100)
print("TEST 2: Override int1 with external input (100)")
print("-" * 50)
ext_int1 = IntegerNode(0, 0)
ext_int1.value = 100
# Connect external input to sgnode's first input
sgnode.input_sockets[0]['connection'] = {
    'source_node': ext_int1,
    'source_socket': 'out',
    'target_node': sgnode,
    'target_socket': sgnode.input_sockets[0]['name']
}
sgnode.compute()
output_val = list(sgnode.values.values())[0]
print(f"  External: ext_int1={ext_int1.value}")
print(f"  Internal: int1={int1.value}, int2={int2.value}")
print(f"  Add result: {output_val}")
print(f"  Display shows: {display.display_value}")
assert display.display_value == 110, f"Expected 110, got {display.display_value}"
print("[OK] PASS: External override works (100 + 10 = 110)\n")

# Test 3: Override int2 with external input (50)
print("TEST 3: Override int2 with external input (50)")
print("-" * 50)
ext_int2 = IntegerNode(0, 0)
ext_int2.value = 50
# Connect external input to sgnode's second input
sgnode.input_sockets[1]['connection'] = {
    'source_node': ext_int2,
    'source_socket': 'out',
    'target_node': sgnode,
    'target_socket': sgnode.input_sockets[1]['name']
}
sgnode.compute()
output_val = list(sgnode.values.values())[0]
print(f"  External: ext_int1={ext_int1.value}, ext_int2={ext_int2.value}")
print(f"  Internal: int1={int1.value}, int2={int2.value}")
print(f"  Add result: {output_val}")
print(f"  Display shows: {display.display_value}")
assert display.display_value == 150, f"Expected 150, got {display.display_value}"
print("[OK] PASS: Both external overrides work (100 + 50 = 150)\n")

# Test 4: Disconnect external inputs - revert to internal defaults
print("TEST 4: Disconnect external inputs (revert to internal defaults)")
print("-" * 50)
sgnode.input_sockets[0]['connection'] = None
sgnode.input_sockets[1]['connection'] = None
# Reset internal values
int1.value = 7
int2.value = 3
sgnode.compute()
output_val = list(sgnode.values.values())[0]
print(f"  External: disconnected")
print(f"  Internal: int1={int1.value}, int2={int2.value}")
print(f"  Add result: {output_val}")
print(f"  Display shows: {display.display_value}")
assert display.display_value == 10, f"Expected 10, got {display.display_value}"
print("[OK] PASS: Reversion to internal defaults works (7 + 3 = 10)\n")

# Test 5: Multiple socket names are unique
print("TEST 5: Verify unique output socket names")
print("-" * 50)
socket_names = [s['name'] for s in sgnode.output_sockets]
unique_names = set(socket_names)
print(f"  Output socket names: {socket_names}")
print(f"  Unique count: {len(unique_names)}")
assert len(socket_names) == len(unique_names), "Socket names should be unique!"
print("[OK] PASS: All output socket names are unique\n")

print("=" * 50)
print("[OK][OK][OK] ALL TESTS PASSED [OK][OK][OK]")
print("=" * 50)
