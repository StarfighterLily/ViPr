"""
Unit tests for Category 6 Flow Control & Iteration nodes
Tests focused on node instantiation and socket configuration
"""

import pytest
from nodes.flow_control_nodes import (
    MapNode, FilterNode, ReduceNode, ForEachNode, RepeatNode,
    ThrottleNode, DebounceNode, MergeNode, ZipNode
)
from type_system import ArrayType, IntType, FloatType, StringType, AnyType


class TestNodeInstantiation:
    """Test that all nodes can be instantiated properly"""
    
    def test_map_node_creation(self):
        """Test MapNode can be created"""
        node = MapNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 3
        assert len(node.output_sockets) == 1
        assert node.title == "Map"
    
    def test_filter_node_creation(self):
        """Test FilterNode can be created"""
        node = FilterNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 3
        assert len(node.output_sockets) == 1
        assert node.title == "Filter"
    
    def test_reduce_node_creation(self):
        """Test ReduceNode can be created"""
        node = ReduceNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 3
        assert len(node.output_sockets) == 1
        assert node.title == "Reduce"
    
    def test_foreach_node_creation(self):
        """Test ForEachNode can be created"""
        node = ForEachNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 1
        assert len(node.output_sockets) == 3
        assert node.title == "ForEach"
    
    def test_repeat_node_creation(self):
        """Test RepeatNode can be created"""
        node = RepeatNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 4
        assert len(node.output_sockets) == 2
        assert node.title == "Repeat"
    
    def test_throttle_node_creation(self):
        """Test ThrottleNode can be created"""
        node = ThrottleNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 2
        assert len(node.output_sockets) == 1
        assert node.title == "Throttle"
    
    def test_debounce_node_creation(self):
        """Test DebounceNode can be created"""
        node = DebounceNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 2
        assert len(node.output_sockets) == 1
        assert node.title == "Debounce"
    
    def test_merge_node_creation(self):
        """Test MergeNode can be created"""
        node = MergeNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 4
        assert len(node.output_sockets) == 1
        assert node.title == "Merge"
    
    def test_zip_node_creation(self):
        """Test ZipNode can be created"""
        node = ZipNode(100, 200)
        assert node is not None
        assert len(node.input_sockets) == 4
        assert len(node.output_sockets) == 1
        assert node.title == "Zip"


class TestCodeGeneration:
    """Test code generation methods"""
    
    def test_map_code_variable_name(self):
        """Test MapNode code variable name"""
        node = MapNode(0, 0)
        assert node.get_code_variable_name() == "mapped_array"
    
    def test_filter_code_variable_name(self):
        """Test FilterNode code variable name"""
        node = FilterNode(0, 0)
        assert node.get_code_variable_name() == "filtered_array"
    
    def test_reduce_code_variable_name(self):
        """Test ReduceNode code variable name"""
        node = ReduceNode(0, 0)
        assert node.get_code_variable_name() == "reduced_value"
    
    def test_foreach_code_variable_name(self):
        """Test ForEachNode code variable name"""
        node = ForEachNode(0, 0)
        assert node.get_code_variable_name() == "foreach_iteration"
    
    def test_repeat_code_variable_name(self):
        """Test RepeatNode code variable name"""
        node = RepeatNode(0, 0)
        assert node.get_code_variable_name() == "repeated_result"
    
    def test_merge_code_variable_name(self):
        """Test MergeNode code variable name"""
        node = MergeNode(0, 0)
        assert node.get_code_variable_name() == "merged_array"
    
    def test_zip_code_variable_name(self):
        """Test ZipNode code variable name"""
        node = ZipNode(0, 0)
        assert node.get_code_variable_name() == "zipped_array"
    
    def test_map_generates_code(self):
        """Test MapNode can generate code"""
        node = MapNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "mapped_array" in code
    
    def test_filter_generates_code(self):
        """Test FilterNode can generate code"""
        node = FilterNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "filtered_array" in code
    
    def test_reduce_generates_code(self):
        """Test ReduceNode can generate code"""
        node = ReduceNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "reduced_value" in code
    
    def test_foreach_generates_code(self):
        """Test ForEachNode can generate code"""
        node = ForEachNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "enumerate" in code or "for" in code
    
    def test_repeat_generates_code(self):
        """Test RepeatNode can generate code"""
        node = RepeatNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "repeated_result" in code
    
    def test_throttle_generates_code(self):
        """Test ThrottleNode can generate code"""
        node = ThrottleNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
    
    def test_debounce_generates_code(self):
        """Test DebounceNode can generate code"""
        node = DebounceNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
    
    def test_merge_generates_code(self):
        """Test MergeNode can generate code"""
        node = MergeNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "merged_array" in code
    
    def test_zip_generates_code(self):
        """Test ZipNode can generate code"""
        node = ZipNode(0, 0)
        code = node.generate_code(0, {})
        assert isinstance(code, str)
        assert len(code) > 0
        assert "zipped_array" in code


class TestNodeProperties:
    """Test various node properties"""
    
    def test_nodes_have_unique_titles(self):
        """Verify each node type has a unique title"""
        nodes = [
            MapNode(0, 0),
            FilterNode(0, 0),
            ReduceNode(0, 0),
            ForEachNode(0, 0),
            RepeatNode(0, 0),
            ThrottleNode(0, 0),
            DebounceNode(0, 0),
            MergeNode(0, 0),
            ZipNode(0, 0),
        ]
        titles = [n.title for n in nodes]
        assert len(titles) == len(set(titles)), "Node titles should be unique"
    
    def test_nodes_initialize_values_dict(self):
        """Verify nodes initialize their values dictionary"""
        nodes = [
            MapNode(0, 0),
            FilterNode(0, 0),
            ReduceNode(0, 0),
            ForEachNode(0, 0),
            RepeatNode(0, 0),
            ThrottleNode(0, 0),
            DebounceNode(0, 0),
            MergeNode(0, 0),
            ZipNode(0, 0),
        ]
        for node in nodes:
            assert isinstance(node.values, dict)
            assert len(node.values) == len(node.output_sockets)
    
    def test_throttle_node_has_timing_state(self):
        """Test ThrottleNode initializes timing state"""
        node = ThrottleNode(0, 0)
        assert hasattr(node, '_last_output_time')
        assert node._last_output_time == 0
    
    def test_debounce_node_has_timing_state(self):
        """Test DebounceNode initializes timing state"""
        node = DebounceNode(0, 0)
        assert hasattr(node, '_last_value')
        assert hasattr(node, '_last_change_time')
        assert hasattr(node, '_debounced_output')


class TestNodeSockets:
    """Test node socket configuration"""
    
    def test_map_socket_names(self):
        """Test MapNode socket naming"""
        node = MapNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "array" in input_names
        assert "operation" in input_names
        assert "parameter" in input_names
        
        output_names = [s["name"] for s in node.output_sockets]
        assert "result" in output_names
    
    def test_filter_socket_names(self):
        """Test FilterNode socket naming"""
        node = FilterNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "array" in input_names
        assert "condition" in input_names
        assert "threshold" in input_names
    
    def test_reduce_socket_names(self):
        """Test ReduceNode socket naming"""
        node = ReduceNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "array" in input_names
        assert "operation" in input_names
        assert "initial" in input_names
    
    def test_foreach_socket_names(self):
        """Test ForEachNode socket naming"""
        node = ForEachNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "array" in input_names
        
        output_names = [s["name"] for s in node.output_sockets]
        assert "index" in output_names
        assert "value" in output_names
        assert "count" in output_names
    
    def test_repeat_socket_names(self):
        """Test RepeatNode socket naming"""
        node = RepeatNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "initial_value" in input_names
        assert "count" in input_names
        assert "operation" in input_names
        assert "step" in input_names
    
    def test_throttle_socket_names(self):
        """Test ThrottleNode socket naming"""
        node = ThrottleNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "value" in input_names
        assert "interval" in input_names
        
        output_names = [s["name"] for s in node.output_sockets]
        assert "output" in output_names
    
    def test_debounce_socket_names(self):
        """Test DebounceNode socket naming"""
        node = DebounceNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "value" in input_names
        assert "interval" in input_names
        
        output_names = [s["name"] for s in node.output_sockets]
        assert "output" in output_names
    
    def test_merge_socket_names(self):
        """Test MergeNode socket naming"""
        node = MergeNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "input_1" in input_names
        assert "input_2" in input_names
        assert "input_3" in input_names
        assert "input_4" in input_names
        
        output_names = [s["name"] for s in node.output_sockets]
        assert "merged" in output_names
    
    def test_zip_socket_names(self):
        """Test ZipNode socket naming"""
        node = ZipNode(0, 0)
        input_names = [s["name"] for s in node.input_sockets]
        assert "array_1" in input_names
        assert "array_2" in input_names
        assert "array_3" in input_names
        assert "array_4" in input_names
        
        output_names = [s["name"] for s in node.output_sockets]
        assert "result" in output_names


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
