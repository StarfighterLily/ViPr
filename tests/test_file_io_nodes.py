"""
Tests for File & I/O Operations nodes
"""

import os
import json
import csv
import tempfile
import pytest
from io import StringIO
from nodes.file_io_nodes import (
    FileReadNode, FileExistsNode, DirectoryListNode, FileSizeNode,
    DeleteFileNode, RenameFileNode, CreateDirectoryNode, CopyFileNode,
    JSONParseNode, JSONStringifyNode, CSVReadNode, CSVWriteNode
)
from nodes.input_nodes import StringNode, ArrayNode, DictNode
from type_system.value_types import StringType, IntType, BoolType, AnyType, ArrayType, DictType, TypedValue


def create_connection(source_node, source_socket_idx, target_node, target_socket_idx):
    """Helper to create a proper connection dict"""
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[source_socket_idx],
        'target_node': target_node,
        'target_socket': target_node.input_sockets[target_socket_idx]
    }
    source_node.output_sockets[source_socket_idx]['connection'] = connection
    target_node.input_sockets[target_socket_idx]['connection'] = connection
    return connection


class TestFileReadNode:
    """Test FileReadNode functionality"""
    
    def test_file_read_success(self):
        """Test reading a file successfully"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("Hello, World!")
            filepath = f.name
        
        try:
            input_node = StringNode(0, 0, value=filepath)
            target_node = FileReadNode(100, 0)
            create_connection(input_node, 0, target_node, 0)
            input_node.values['out'] = TypedValue(filepath, StringType())
            
            target_node.compute()
            
            output = target_node.values.get('content')
            assert output is not None
            assert not output.is_error()
            assert output.value == "Hello, World!"
        finally:
            os.remove(filepath)
    
    def test_file_read_not_found(self):
        """Test reading a non-existent file"""
        input_node = StringNode(0, 0, value="/nonexistent/file.txt")
        node = FileReadNode(100, 0)
        create_connection(input_node, 0, node, 0)
        input_node.values['out'] = TypedValue("/nonexistent/file.txt", StringType())
        
        node.compute()
        
        output = node.values.get('content')
        assert output is not None
        assert output.is_error()


class TestFileExistsNode:
    """Test FileExistsNode functionality"""
    
    def test_file_exists_true(self):
        """Test when file exists"""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            filepath = f.name
        
        try:
            input_node = StringNode(0, 0, value=filepath)
            target_node = FileExistsNode(100, 0)
            create_connection(input_node, 0, target_node, 0)
            input_node.values['out'] = TypedValue(filepath, StringType())
            
            target_node.compute()
            
            output = target_node.values.get('exists')
            assert output is not None
            assert not output.is_error()
            assert output.value is True
        finally:
            os.remove(filepath)
    
    def test_file_exists_false(self):
        """Test when file doesn't exist"""
        input_node = StringNode(0, 0, value="/nonexistent/file.txt")
        node = FileExistsNode(100, 0)
        create_connection(input_node, 0, node, 0)
        input_node.values['out'] = TypedValue("/nonexistent/file.txt", StringType())
        
        node.compute()
        
        output = node.values.get('exists')
        assert output is not None
        assert output.value is False


class TestJSONParseNode:
    """Test JSONParseNode functionality"""
    
    def test_json_parse_object(self):
        """Test parsing JSON object"""
        json_str = '{"name": "John", "age": 30}'
        
        input_node = StringNode(0, 0, value=json_str)
        target_node = JSONParseNode(100, 0)
        create_connection(input_node, 0, target_node, 0)
        input_node.values['out'] = TypedValue(json_str, StringType())
        
        target_node.compute()
        
        output = target_node.values.get('object')
        assert output is not None
        assert not output.is_error()
        assert output.value == {"name": "John", "age": 30}
    
    def test_json_parse_array(self):
        """Test parsing JSON array"""
        json_str = '[1, 2, 3, 4, 5]'
        
        input_node = StringNode(0, 0, value=json_str)
        target_node = JSONParseNode(100, 0)
        create_connection(input_node, 0, target_node, 0)
        input_node.values['out'] = TypedValue(json_str, StringType())
        
        target_node.compute()
        
        output = target_node.values.get('object')
        assert output is not None
        assert not output.is_error()
        assert output.value == [1, 2, 3, 4, 5]
    
    def test_json_parse_invalid(self):
        """Test parsing invalid JSON"""
        json_str = '{invalid json}'
        
        input_node = StringNode(0, 0, value=json_str)
        target_node = JSONParseNode(100, 0)
        create_connection(input_node, 0, target_node, 0)
        input_node.values['out'] = TypedValue(json_str, StringType())
        
        target_node.compute()
        
        output = target_node.values.get('object')
        assert output is not None
        assert output.is_error()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
