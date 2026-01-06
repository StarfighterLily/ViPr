"""
Integration test for Category 14 nodes
Verifies all nodes are properly registered and can be instantiated
"""

import pytest
from nodes.registry import NODE_REGISTRY, CATEGORIZED_NODE_REGISTRY


def test_category_14_in_registry():
    """Verify Category 14 is in the categorized registry"""
    assert "Compression & Encoding" in CATEGORIZED_NODE_REGISTRY
    category = CATEGORIZED_NODE_REGISTRY["Compression & Encoding"]
    
    # Check all expected nodes are present
    expected_nodes = [
        "Compress",
        "Decompress",
        "Gzip Compress",
        "Gzip Decompress",
        "Hex Encode",
        "Hex Decode",
        "XML Parse",
        "XML Stringify",
        "Bytes to String",
        "String to Bytes"
    ]
    
    for node_name in expected_nodes:
        assert node_name in category, f"Node '{node_name}' not found in category"
        assert node_name in NODE_REGISTRY, f"Node '{node_name}' not found in main registry"


def test_all_nodes_instantiate():
    """Verify all Category 14 nodes can be instantiated"""
    category = CATEGORIZED_NODE_REGISTRY["Compression & Encoding"]
    
    for node_name, factory in category.items():
        try:
            node = factory((100, 100))
            assert node is not None
            assert hasattr(node, 'compute')
            assert hasattr(node, 'generate_code')
            assert hasattr(node, 'input_sockets')
            assert hasattr(node, 'output_sockets')
        except Exception as e:
            pytest.fail(f"Failed to instantiate {node_name}: {e}")


def test_node_sockets():
    """Verify nodes have correct socket configurations"""
    from nodes.encoding_nodes import (
        CompressNode, DecompressNode, HexEncodeNode, HexDecodeNode,
        XMLParseNode, XMLStringifyNode, BytesToStringNode, StringToBytesNode
    )
    
    # Test CompressNode
    node = CompressNode(0, 0)
    assert len(node.input_sockets) == 1
    assert len(node.output_sockets) == 1
    assert node.input_sockets[0]['name'] == 'data'
    assert node.output_sockets[0]['name'] == 'compressed'
    
    # Test DecompressNode
    node = DecompressNode(0, 0)
    assert len(node.input_sockets) == 1
    assert len(node.output_sockets) == 1
    assert node.input_sockets[0]['name'] == 'compressed'
    assert node.output_sockets[0]['name'] == 'data'
    
    # Test HexEncodeNode
    node = HexEncodeNode(0, 0)
    assert len(node.input_sockets) == 1
    assert len(node.output_sockets) == 1
    assert node.input_sockets[0]['name'] == 'data'
    assert node.output_sockets[0]['name'] == 'hex'
    
    # Test BytesToStringNode (should have 2 inputs)
    node = BytesToStringNode(0, 0)
    assert len(node.input_sockets) == 2
    assert len(node.output_sockets) == 1
    assert node.input_sockets[0]['name'] == 'bytes'
    assert node.input_sockets[1]['name'] == 'encoding'
    assert node.output_sockets[0]['name'] == 'string'
    
    # Test StringToBytesNode (should have 2 inputs)
    node = StringToBytesNode(0, 0)
    assert len(node.input_sockets) == 2
    assert len(node.output_sockets) == 1
    assert node.input_sockets[0]['name'] == 'string'
    assert node.input_sockets[1]['name'] == 'encoding'
    assert node.output_sockets[0]['name'] == 'bytes'


def test_code_generation_integration():
    """Test that code generation works for all nodes"""
    category = CATEGORIZED_NODE_REGISTRY["Compression & Encoding"]
    
    for node_name, factory in category.items():
        node = factory((100, 100))
        try:
            code = node.generate_code(0, {})
            assert isinstance(code, str)
            assert len(code) > 0
            # Verify indentation
            assert "    " in code or "#" in code  # Should have either indentation or comments
        except Exception as e:
            pytest.fail(f"Code generation failed for {node_name}: {e}")


def test_bytes_type_available():
    """Verify BytesType is available in type system"""
    from type_system import BytesType
    
    bytes_type = BytesType()
    assert bytes_type.name == "Bytes"


def test_bytes_type_in_base_node():
    """Verify BytesType has color mapping in base Node class"""
    from nodes.base import Node
    from type_system import BytesType
    
    # Create a dummy node to test socket coloring
    node = Node(0, 0, 100, 100)
    bytes_type = BytesType()
    color = node.socket_type_coloring(bytes_type)
    
    # Should return dark orange
    assert color == (255, 140, 0)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
