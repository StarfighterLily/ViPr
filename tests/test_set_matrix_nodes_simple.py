"""
Simplified tests for Matrix, Union, and Set nodes

This module tests the SetNode, MatrixNode, and various set operation nodes
focusing on their compute() methods and basic functionality.
"""
import pytest
import pygame
from nodes.input_nodes import SetNode, MatrixNode, IntegerNode, ArrayNode
from nodes.collection_nodes import (
    SetCreateNode, SetUnionNode, SetIntersectionNode, SetDifferenceNode,
    MatrixTransposeNode, MatrixIndexNode
)
from type_system import (
    IntType, SetType, MatrixType, AnyType,
    TypedValue, ArrayType
)


# Initialize pygame (required for node creation)
pygame.init()


def connect_nodes(source_node, source_socket_idx, target_node, target_socket_idx):
    """Helper to connect two nodes"""
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[source_socket_idx],
        'target_node': target_node,
        'target_socket': target_node.input_sockets[target_socket_idx]
    }
    target_node.input_sockets[target_socket_idx]['connection'] = connection
    return connection


class TestSetNode:
    """Test SetNode for set input values"""
    
    def test_set_node_creation(self):
        """Test creating a SetNode"""
        node = SetNode(100, 100, value="[1, 2, 3]")
        assert node.title == "Set"
        assert len(node.output_sockets) == 1
        assert node.output_sockets[0]['name'] == "out"
    
    def test_set_node_compute_from_json_list(self):
        """Test SetNode compute with JSON list"""
        node = SetNode(100, 100, value="[1, 2, 3, 3, 2, 1]")
        node.compute()
        
        result = node.values["out"]
        assert result.value == {1, 2, 3}
        assert isinstance(result.type, SetType)
    
    def test_set_node_compute_empty(self):
        """Test SetNode compute with empty value"""
        node = SetNode(100, 100, value="[]")
        node.compute()
        
        result = node.values["out"]
        assert result.value == set()
        assert isinstance(result.type, SetType)
    
    def test_set_node_code_generation(self):
        """Test SetNode code generation"""
        node = SetNode(100, 100, value="[1, 2, 3]")
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "set_" in code
        assert "Set literal" in code


class TestMatrixNode:
    """Test MatrixNode for matrix input values"""
    
    def test_matrix_node_creation(self):
        """Test creating a MatrixNode"""
        node = MatrixNode(100, 100, value="[[1, 2], [3, 4]]")
        assert node.title == "Matrix"
        assert len(node.output_sockets) == 1
    
    def test_matrix_node_compute_from_json(self):
        """Test MatrixNode compute with JSON"""
        node = MatrixNode(100, 100, value="[[1, 2, 3], [4, 5, 6]]")
        node.compute()
        
        result = node.values["out"]
        assert result.value == [[1, 2, 3], [4, 5, 6]]
        assert isinstance(result.type, MatrixType)
    
    def test_matrix_node_compute_empty(self):
        """Test MatrixNode compute with empty value"""
        node = MatrixNode(100, 100, value="[]")
        node.compute()
        
        result = node.values["out"]
        assert result.value == []
    
    def test_matrix_node_code_generation(self):
        """Test MatrixNode code generation"""
        node = MatrixNode(100, 100, value="[[1, 2], [3, 4]]")
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "matrix_" in code
        assert "Matrix (2D list) literal" in code
        assert "[[1, 2], [3, 4]]" in code


class TestSetCreateNode:
    """Test SetCreateNode for converting list to set"""
    
    def test_set_create_basic(self):
        """Test SetCreateNode compute"""
        # Create and compute array node - pass actual list, not string
        list_node = ArrayNode(100, 100, value=[1, 2, 3, 2, 1])
        list_node.compute()
        
        # Create set node and connect
        set_node = SetCreateNode(200, 100)
        connect_nodes(list_node, 0, set_node, 0)
        set_node.compute()
        
        result = set_node.values["set"]
        assert result.value == {1, 2, 3}
        assert isinstance(result.type, SetType)
    
    def test_set_create_empty_list(self):
        """Test SetCreateNode with empty list"""
        list_node = ArrayNode(100, 100, value=[])
        list_node.compute()
        
        set_node = SetCreateNode(200, 100)
        connect_nodes(list_node, 0, set_node, 0)
        set_node.compute()
        
        result = set_node.values["set"]
        assert result.value == set()


class TestSetUnionNode:
    """Test SetUnionNode for union operation"""
    
    def test_set_union_compute(self):
        """Test SetUnionNode compute"""
        # Create two set nodes
        set_a = SetNode(100, 100, value="[1, 2, 3]")
        set_a.compute()
        
        set_b = SetNode(100, 200, value="[3, 4, 5]")
        set_b.compute()
        
        # Create union node and connect
        union_node = SetUnionNode(300, 150)
        connect_nodes(set_a, 0, union_node, 0)
        connect_nodes(set_b, 0, union_node, 1)
        union_node.compute()
        
        result = union_node.values["result"]
        assert result.value == {1, 2, 3, 4, 5}
        assert isinstance(result.type, SetType)
    
    def test_set_union_empty_sets(self):
        """Test SetUnionNode with empty sets"""
        set_a = SetNode(100, 100, value="[]")
        set_a.compute()
        
        set_b = SetNode(100, 200, value="[]")
        set_b.compute()
        
        union_node = SetUnionNode(300, 150)
        connect_nodes(set_a, 0, union_node, 0)
        connect_nodes(set_b, 0, union_node, 1)
        union_node.compute()
        
        result = union_node.values["result"]
        assert result.value == set()


class TestSetIntersectionNode:
    """Test SetIntersectionNode for intersection operation"""
    
    def test_set_intersection_compute(self):
        """Test SetIntersectionNode compute"""
        set_a = SetNode(100, 100, value="[1, 2, 3, 4]")
        set_a.compute()
        
        set_b = SetNode(100, 200, value="[3, 4, 5, 6]")
        set_b.compute()
        
        intersection_node = SetIntersectionNode(300, 150)
        connect_nodes(set_a, 0, intersection_node, 0)
        connect_nodes(set_b, 0, intersection_node, 1)
        intersection_node.compute()
        
        result = intersection_node.values["result"]
        assert result.value == {3, 4}
        assert isinstance(result.type, SetType)
    
    def test_set_intersection_no_overlap(self):
        """Test SetIntersectionNode with no overlap"""
        set_a = SetNode(100, 100, value="[1, 2, 3]")
        set_a.compute()
        
        set_b = SetNode(100, 200, value="[4, 5, 6]")
        set_b.compute()
        
        intersection_node = SetIntersectionNode(300, 150)
        connect_nodes(set_a, 0, intersection_node, 0)
        connect_nodes(set_b, 0, intersection_node, 1)
        intersection_node.compute()
        
        result = intersection_node.values["result"]
        assert result.value == set()


class TestSetDifferenceNode:
    """Test SetDifferenceNode for difference operation"""
    
    def test_set_difference_compute(self):
        """Test SetDifferenceNode compute"""
        set_a = SetNode(100, 100, value="[1, 2, 3, 4, 5]")
        set_a.compute()
        
        set_b = SetNode(100, 200, value="[3, 4, 5]")
        set_b.compute()
        
        difference_node = SetDifferenceNode(300, 150)
        connect_nodes(set_a, 0, difference_node, 0)
        connect_nodes(set_b, 0, difference_node, 1)
        difference_node.compute()
        
        result = difference_node.values["result"]
        assert result.value == {1, 2}
        assert isinstance(result.type, SetType)
    
    def test_set_difference_no_overlap(self):
        """Test SetDifferenceNode with no overlap"""
        set_a = SetNode(100, 100, value="[1, 2, 3]")
        set_a.compute()
        
        set_b = SetNode(100, 200, value="[4, 5, 6]")
        set_b.compute()
        
        difference_node = SetDifferenceNode(300, 150)
        connect_nodes(set_a, 0, difference_node, 0)
        connect_nodes(set_b, 0, difference_node, 1)
        difference_node.compute()
        
        result = difference_node.values["result"]
        assert result.value == {1, 2, 3}


class TestMatrixTransposeNode:
    """Test MatrixTransposeNode for matrix transpose operation"""
    
    def test_matrix_transpose_compute(self):
        """Test MatrixTransposeNode compute"""
        matrix_node = MatrixNode(100, 100, value="[[1, 2, 3], [4, 5, 6]]")
        matrix_node.compute()
        
        transpose_node = MatrixTransposeNode(300, 100)
        connect_nodes(matrix_node, 0, transpose_node, 0)
        transpose_node.compute()
        
        result = transpose_node.values["transposed"]
        assert result.value == [[1, 4], [2, 5], [3, 6]]
        assert isinstance(result.type, MatrixType)
    
    def test_matrix_transpose_square_matrix(self):
        """Test MatrixTransposeNode with square matrix"""
        matrix_node = MatrixNode(100, 100, value="[[1, 2], [3, 4]]")
        matrix_node.compute()
        
        transpose_node = MatrixTransposeNode(300, 100)
        connect_nodes(matrix_node, 0, transpose_node, 0)
        transpose_node.compute()
        
        result = transpose_node.values["transposed"]
        assert result.value == [[1, 3], [2, 4]]
    
    def test_matrix_transpose_single_row(self):
        """Test MatrixTransposeNode with single row"""
        matrix_node = MatrixNode(100, 100, value="[[1, 2, 3, 4]]")
        matrix_node.compute()
        
        transpose_node = MatrixTransposeNode(300, 100)
        connect_nodes(matrix_node, 0, transpose_node, 0)
        transpose_node.compute()
        
        result = transpose_node.values["transposed"]
        assert result.value == [[1], [2], [3], [4]]


class TestMatrixIndexNode:
    """Test MatrixIndexNode for matrix element access"""
    
    def test_matrix_index_compute(self):
        """Test MatrixIndexNode compute"""
        matrix_node = MatrixNode(100, 100, value="[[1, 2, 3], [4, 5, 6], [7, 8, 9]]")
        matrix_node.compute()
        
        row_node = IntegerNode(100, 200, value=1)
        row_node.compute()
        
        col_node = IntegerNode(100, 300, value=2)
        col_node.compute()
        
        index_node = MatrixIndexNode(400, 200)
        connect_nodes(matrix_node, 0, index_node, 0)
        connect_nodes(row_node, 0, index_node, 1)
        connect_nodes(col_node, 0, index_node, 2)
        index_node.compute()
        
        result = index_node.values["element"]
        assert result.value == 6  # matrix[1][2]
    
    def test_matrix_index_first_element(self):
        """Test MatrixIndexNode accessing first element"""
        matrix_node = MatrixNode(100, 100, value="[[1, 2], [3, 4]]")
        matrix_node.compute()
        
        row_node = IntegerNode(100, 200, value=0)
        row_node.compute()
        
        col_node = IntegerNode(100, 300, value=0)
        col_node.compute()
        
        index_node = MatrixIndexNode(400, 200)
        connect_nodes(matrix_node, 0, index_node, 0)
        connect_nodes(row_node, 0, index_node, 1)
        connect_nodes(col_node, 0, index_node, 2)
        index_node.compute()
        
        result = index_node.values["element"]
        assert result.value == 1
    
    def test_matrix_index_negative_indices(self):
        """Test MatrixIndexNode with negative indices"""
        matrix_node = MatrixNode(100, 100, value="[[1, 2, 3], [4, 5, 6]]")
        matrix_node.compute()
        
        row_node = IntegerNode(100, 200, value=-1)
        row_node.compute()
        
        col_node = IntegerNode(100, 300, value=-1)
        col_node.compute()
        
        index_node = MatrixIndexNode(400, 200)
        connect_nodes(matrix_node, 0, index_node, 0)
        connect_nodes(row_node, 0, index_node, 1)
        connect_nodes(col_node, 0, index_node, 2)
        index_node.compute()
        
        result = index_node.values["element"]
        assert result.value == 6  # Last element


class TestCodeGeneration:
    """Test code generation for set and matrix operations"""
    
    def test_set_union_code_generation(self):
        """Test SetUnionNode code generation"""
        node = SetUnionNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "set_union" in code or "|" in code
    
    def test_matrix_transpose_code_generation(self):
        """Test MatrixTransposeNode code generation"""
        node = MatrixTransposeNode(100, 100)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "transposed" in code or "zip" in code


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
