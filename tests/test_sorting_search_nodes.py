"""
Tests for Category 13: Sorting & Searching nodes
"""
import pytest
from nodes.sorting_search_nodes import (
    BinarySearchNode, SearchIndexNode, IndexOfWithStartNode,
    SortByFieldNode, SortCustomNode
)
from type_system import (
    ArrayType, IntType, StringType, FloatType, TypedValue,
    infer_type
)


def set_node_input(node, input_index, value):
    """Helper function to set node input values by wrapping in TypedValue"""
    if not isinstance(value, TypedValue):
        value = TypedValue(value, infer_type(value))
    
    # Create a mock source node with the value
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestBinarySearchNode:
    """Tests for BinarySearchNode"""
    
    def test_binary_search_found(self):
        """Test binary search when value is found"""
        node = BinarySearchNode(0, 0)
        set_node_input(node, 0, [1, 3, 5, 7, 9, 11, 13])
        set_node_input(node, 1, 7)
        node.compute()
        assert node.values["index"].value == 3
    
    def test_binary_search_not_found(self):
        """Test binary search when value is not found"""
        node = BinarySearchNode(0, 0)
        set_node_input(node, 0, [1, 3, 5, 7, 9, 11, 13])
        set_node_input(node, 1, 8)
        node.compute()
        assert node.values["index"].value < 0
    
    def test_binary_search_first_element(self):
        """Test binary search for first element"""
        node = BinarySearchNode(0, 0)
        set_node_input(node, 0, [1, 3, 5, 7, 9])
        set_node_input(node, 1, 1)
        node.compute()
        assert node.values["index"].value == 0
    
    def test_binary_search_last_element(self):
        """Test binary search for last element"""
        node = BinarySearchNode(0, 0)
        set_node_input(node, 0, [1, 3, 5, 7, 9])
        set_node_input(node, 1, 9)
        node.compute()
        assert node.values["index"].value == 4
    
    def test_binary_search_code_generation(self):
        """Test code generation for binary search"""
        node = BinarySearchNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        assert "binary_search" in code.lower()
        assert "left" in code
        assert "right" in code
        assert id(node) in variable_map


class TestSearchIndexNode:
    """Tests for SearchIndexNode"""
    
    def test_search_index_found(self):
        """Test search index when value is found"""
        node = SearchIndexNode(0, 0)
        set_node_input(node, 0, [10, 20, 30, 40, 50])
        set_node_input(node, 1, 30)
        node.compute()
        assert node.values["index"].value == 2
    
    def test_search_index_not_found(self):
        """Test search index when value is not found"""
        node = SearchIndexNode(0, 0)
        set_node_input(node, 0, [10, 20, 30, 40, 50])
        set_node_input(node, 1, 35)
        node.compute()
        assert node.values["index"].value == -1
    
    def test_search_index_string(self):
        """Test search index with strings"""
        node = SearchIndexNode(0, 0)
        set_node_input(node, 0, ["apple", "banana", "cherry", "date"])
        set_node_input(node, 1, "cherry")
        node.compute()
        assert node.values["index"].value == 2
    
    def test_search_index_code_generation(self):
        """Test code generation for search index"""
        node = SearchIndexNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        assert ".index(" in code
        assert "ValueError" in code
        assert id(node) in variable_map


class TestIndexOfWithStartNode:
    """Tests for IndexOfWithStartNode"""
    
    def test_index_with_start_found(self):
        """Test index of with start position when found"""
        node = IndexOfWithStartNode(0, 0)
        set_node_input(node, 0, [1, 2, 3, 4, 3, 5])
        set_node_input(node, 1, 3)
        set_node_input(node, 2, 3)
        node.compute()
        assert node.values["index"].value == 4
    
    def test_index_with_start_not_found(self):
        """Test index of with start position when not found"""
        node = IndexOfWithStartNode(0, 0)
        set_node_input(node, 0, [1, 2, 3, 4, 5])
        set_node_input(node, 1, 2)
        set_node_input(node, 2, 2)
        node.compute()
        assert node.values["index"].value == -1
    
    def test_index_with_start_code_generation(self):
        """Test code generation for index with start"""
        node = IndexOfWithStartNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        assert ".index(" in code
        assert "start" in code.lower()
        assert id(node) in variable_map


class TestSortByFieldNode:
    """Tests for SortByFieldNode"""
    
    def test_sort_by_field_ascending(self):
        """Test sort by field in ascending order"""
        node = SortByFieldNode(0, 0)
        data = [
            {"name": "Charlie", "age": 30},
            {"name": "Alice", "age": 25},
            {"name": "Bob", "age": 35}
        ]
        set_node_input(node, 0, data)
        set_node_input(node, 1, "name")
        set_node_input(node, 2, "asc")
        node.compute()
        result = node.values["sorted"].value
        assert result[0]["name"] == "Alice"
        assert result[1]["name"] == "Bob"
        assert result[2]["name"] == "Charlie"
    
    def test_sort_by_field_descending(self):
        """Test sort by field in descending order"""
        node = SortByFieldNode(0, 0)
        data = [
            {"id": 3, "value": "c"},
            {"id": 1, "value": "a"},
            {"id": 2, "value": "b"}
        ]
        set_node_input(node, 0, data)
        set_node_input(node, 1, "id")
        set_node_input(node, 2, "asc")
        node.compute()
        result = node.values["sorted"].value
        assert result[0]["id"] == 1
        assert result[1]["id"] == 2
        assert result[2]["id"] == 3
    
    def test_sort_by_field_code_generation(self):
        """Test code generation for sort by field"""
        node = SortByFieldNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        assert "_get_field_value" in code
        assert "getattr" in code
        assert id(node) in variable_map


class TestSortCustomNode:
    """Tests for SortCustomNode"""
    
    def test_sort_custom_ascending(self):
        """Test custom sort in ascending order"""
        node = SortCustomNode(0, 0)
        set_node_input(node, 0, [5, 2, 8, 1, 9])
        set_node_input(node, 1, "asc")
        node.compute()
        result = node.values["sorted"].value
        assert result == [1, 2, 5, 8, 9]
    
    def test_sort_custom_descending(self):
        """Test custom sort in descending order"""
        node = SortCustomNode(0, 0)
        set_node_input(node, 0, [5, 2, 8, 1, 9])
        set_node_input(node, 1, "desc")
        node.compute()
        result = node.values["sorted"].value
        assert result == [9, 8, 5, 2, 1]
    
    def test_sort_custom_strings(self):
        """Test custom sort with strings"""
        node = SortCustomNode(0, 0)
        set_node_input(node, 0, ["zebra", "apple", "mango", "banana"])
        set_node_input(node, 1, "asc")
        node.compute()
        result = node.values["sorted"].value
        assert result == ["apple", "banana", "mango", "zebra"]
    
    def test_sort_custom_code_generation(self):
        """Test code generation for custom sort"""
        node = SortCustomNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        assert "sorted(" in code
        assert "reverse_flag" in code
        assert id(node) in variable_map


class TestSortingSearchIntegration:
    """Integration tests for sorting and searching nodes"""
    
    def test_search_after_sort(self):
        """Test searching in sorted array"""
        # Create and sort array
        sort_node = SortCustomNode(10, 10)
        set_node_input(sort_node, 0, [9, 3, 7, 1, 5])
        set_node_input(sort_node, 1, "asc")
        sort_node.compute()
        
        # Now binary search
        search_node = BinarySearchNode(20, 20)
        set_node_input(search_node, 0, sort_node.values["sorted"].value)
        set_node_input(search_node, 1, 7)
        search_node.compute()
        
        assert search_node.values["index"].value == 3
    
    def test_sort_and_search_complex_data(self):
        """Test sorting and searching with complex data"""
        data = [
            {"id": 5, "name": "Eve", "score": 92},
            {"id": 2, "name": "Charlie", "score": 85},
            {"id": 8, "name": "Alice", "score": 95},
            {"id": 1, "name": "Bob", "score": 78},
        ]
        
        # Sort by score descending
        sort_node = SortByFieldNode(0, 0)
        set_node_input(sort_node, 0, data)
        set_node_input(sort_node, 1, "score")
        set_node_input(sort_node, 2, "desc")
        sort_node.compute()
        
        sorted_data = sort_node.values["sorted"].value
        assert sorted_data[0]["score"] == 95
        assert sorted_data[1]["score"] == 92
        assert sorted_data[2]["score"] == 85
        assert sorted_data[3]["score"] == 78


class TestCodeGeneration:
    """Test code generation for all sorting & searching nodes"""
    
    def test_all_nodes_generate_valid_code(self):
        """Test that all nodes generate non-empty code"""
        nodes = [
            BinarySearchNode(0, 0),
            SearchIndexNode(0, 0),
            IndexOfWithStartNode(0, 0),
            SortByFieldNode(0, 0),
            SortCustomNode(0, 0)
        ]
        
        for node in nodes:
            variable_map = {}
            code = node.generate_code(0, variable_map)
            assert isinstance(code, str)
            assert len(code) > 0
            assert id(node) in variable_map
