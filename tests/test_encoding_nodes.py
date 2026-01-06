"""
Tests for Category 14: Compression & Encoding Nodes
"""

import pytest
from nodes.encoding_nodes import (
    CompressNode, DecompressNode, GzipCompressNode, GzipDecompressNode,
    HexEncodeNode, HexDecodeNode, XMLParseNode, XMLStringifyNode,
    BytesToStringNode, StringToBytesNode
)
from type_system import TypedValue, StringType, BytesType, DictType, infer_type


def set_test_input(node, input_index, value):
    """Helper to mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        value = TypedValue(value, infer_type(value))
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestCompressionNodes:
    """Test zlib compression/decompression nodes"""
    
    def test_compress_string(self):
        """Test compressing a string"""
        node = CompressNode(0, 0)
        set_test_input(node, 0, "Hello, World!")
        node.compute()
        
        result = node.values.get("compressed")
        assert result is not None
        assert not result.is_error()
        assert isinstance(result.value, bytes)
        assert len(result.value) > 0
    
    def test_compress_bytes(self):
        """Test compressing bytes"""
        node = CompressNode(0, 0)
        set_test_input(node, 0, b"Test data for compression")
        node.compute()
        
        result = node.values.get("compressed")
        assert result is not None
        assert not result.is_error()
        assert isinstance(result.value, bytes)
    
    def test_decompress(self):
        """Test decompression"""
        import zlib
        
        # Compress data manually
        original = b"Test decompression data"
        compressed = zlib.compress(original)
        
        # Decompress using node
        node = DecompressNode(0, 0)
        set_test_input(node, 0, compressed)
        node.compute()
        
        result = node.values.get("data")
        assert result is not None
        assert not result.is_error()
        assert result.value == original
    
    def test_compress_decompress_roundtrip(self):
        """Test compress then decompress returns original data"""
        original = "This is test data for round-trip testing!"
        
        # Compress
        compress_node = CompressNode(0, 0)
        set_test_input(compress_node, 0, original)
        compress_node.compute()
        compressed = compress_node.values.get("compressed")
        
        assert not compressed.is_error()
        
        # Decompress
        decompress_node = DecompressNode(0, 0)
        set_test_input(decompress_node, 0, compressed.value)
        decompress_node.compute()
        decompressed = decompress_node.values.get("data")
        
        assert not decompressed.is_error()
        assert decompressed.value == original.encode('utf-8')


class TestGzipNodes:
    """Test gzip compression/decompression nodes"""
    
    def test_gzip_compress(self):
        """Test gzip compression"""
        node = GzipCompressNode(0, 0)
        set_test_input(node, 0, "Gzip test data")
        node.compute()
        
        result = node.values.get("compressed")
        assert result is not None
        assert not result.is_error()
        assert isinstance(result.value, bytes)
        # Gzip magic number
        assert result.value[:2] == b'\x1f\x8b'
    
    def test_gzip_decompress(self):
        """Test gzip decompression"""
        import gzip
        from io import BytesIO
        
        # Compress data manually
        original = b"Gzip decompression test"
        buf = BytesIO()
        with gzip.GzipFile(fileobj=buf, mode='wb') as f:
            f.write(original)
        compressed = buf.getvalue()
        
        # Decompress using node
        node = GzipDecompressNode(0, 0)
        set_test_input(node, 0, compressed)
        node.compute()
        
        result = node.values.get("data")
        assert result is not None
        assert not result.is_error()
        assert result.value == original
    
    def test_gzip_roundtrip(self):
        """Test gzip compress then decompress"""
        original = "Gzip round-trip test data!"
        
        # Compress
        compress_node = GzipCompressNode(0, 0)
        set_test_input(compress_node, 0, original)
        compress_node.compute()
        compressed = compress_node.values.get("compressed")
        
        assert not compressed.is_error()
        
        # Decompress
        decompress_node = GzipDecompressNode(0, 0)
        set_test_input(decompress_node, 0, compressed.value)
        decompress_node.compute()
        decompressed = decompress_node.values.get("data")
        
        assert not decompressed.is_error()
        assert decompressed.value == original.encode('utf-8')


class TestHexEncodingNodes:
    """Test hexadecimal encoding/decoding nodes"""
    
    def test_hex_encode_bytes(self):
        """Test hex encoding of bytes"""
        node = HexEncodeNode(0, 0)
        set_test_input(node, 0, b"Hello")
        node.compute()
        
        result = node.values.get("hex")
        assert result is not None
        assert not result.is_error()
        assert result.value == "48656c6c6f"
    
    def test_hex_encode_string(self):
        """Test hex encoding of string"""
        node = HexEncodeNode(0, 0)
        set_test_input(node, 0, "ABC")
        node.compute()
        
        result = node.values.get("hex")
        assert result is not None
        assert not result.is_error()
        assert result.value == "414243"
    
    def test_hex_decode(self):
        """Test hex decoding"""
        node = HexDecodeNode(0, 0)
        set_test_input(node, 0, "48656c6c6f")
        node.compute()
        
        result = node.values.get("data")
        assert result is not None
        assert not result.is_error()
        assert result.value == b"Hello"
    
    def test_hex_roundtrip(self):
        """Test hex encode then decode"""
        original = b"Test 123"
        
        # Encode
        encode_node = HexEncodeNode(0, 0)
        set_test_input(encode_node, 0, original)
        encode_node.compute()
        encoded = encode_node.values.get("hex")
        
        assert not encoded.is_error()
        
        # Decode
        decode_node = HexDecodeNode(0, 0)
        set_test_input(decode_node, 0, encoded.value)
        decode_node.compute()
        decoded = decode_node.values.get("data")
        
        assert not decoded.is_error()
        assert decoded.value == original
    
    def test_hex_decode_invalid(self):
        """Test hex decoding with invalid input"""
        node = HexDecodeNode(0, 0)
        set_test_input(node, 0, "not-hex")
        node.compute()
        
        result = node.values.get("data")
        assert result is not None
        assert result.is_error()


class TestXMLNodes:
    """Test XML parsing and stringification nodes"""
    
    def test_xml_parse_simple(self):
        """Test parsing simple XML"""
        xml_str = "<root>Hello</root>"
        node = XMLParseNode(0, 0)
        set_test_input(node, 0, xml_str)
        node.compute()
        
        result = node.values.get("dict")
        assert result is not None
        assert not result.is_error()
        assert result.value['tag'] == 'root'
        assert result.value['text'] == 'Hello'
    
    def test_xml_parse_with_attributes(self):
        """Test parsing XML with attributes"""
        xml_str = '<person name="John" age="30">Developer</person>'
        node = XMLParseNode(0, 0)
        set_test_input(node, 0, xml_str)
        node.compute()
        
        result = node.values.get("dict")
        assert result is not None
        assert not result.is_error()
        assert result.value['tag'] == 'person'
        assert result.value['attributes']['name'] == 'John'
        assert result.value['attributes']['age'] == '30'
        assert result.value['text'] == 'Developer'
    
    def test_xml_parse_nested(self):
        """Test parsing nested XML"""
        xml_str = "<root><child>value</child></root>"
        node = XMLParseNode(0, 0)
        set_test_input(node, 0, xml_str)
        node.compute()
        
        result = node.values.get("dict")
        assert result is not None
        assert not result.is_error()
        assert result.value['tag'] == 'root'
        assert 'children' in result.value
        assert result.value['children'][0]['tag'] == 'child'
        assert result.value['children'][0]['text'] == 'value'
    
    def test_xml_stringify_simple(self):
        """Test stringifying simple dictionary"""
        data = {
            'tag': 'root',
            'text': 'Hello'
        }
        node = XMLStringifyNode(0, 0)
        set_test_input(node, 0, data)
        node.compute()
        
        result = node.values.get("xml")
        assert result is not None
        assert not result.is_error()
        assert '<root>' in result.value
        assert 'Hello' in result.value
    
    def test_xml_stringify_with_attributes(self):
        """Test stringifying with attributes"""
        data = {
            'tag': 'person',
            'attributes': {'name': 'John', 'age': '30'},
            'text': 'Developer'
        }
        node = XMLStringifyNode(0, 0)
        set_test_input(node, 0, data)
        node.compute()
        
        result = node.values.get("xml")
        assert result is not None
        assert not result.is_error()
        assert 'person' in result.value
        assert 'name="John"' in result.value
        assert 'age="30"' in result.value
    
    def test_xml_roundtrip(self):
        """Test parse then stringify"""
        original = '<root><child name="test">value</child></root>'
        
        # Parse
        parse_node = XMLParseNode(0, 0)
        set_test_input(parse_node, 0, original)
        parse_node.compute()
        parsed = parse_node.values.get("dict")
        
        assert not parsed.is_error()
        
        # Stringify
        stringify_node = XMLStringifyNode(0, 0)
        set_test_input(stringify_node, 0, parsed.value)
        stringify_node.compute()
        stringified = stringify_node.values.get("xml")
        
        assert not stringified.is_error()
        # Should contain the same elements (order may vary)
        assert 'root' in stringified.value
        assert 'child' in stringified.value
        assert 'value' in stringified.value
    
    def test_xml_parse_invalid(self):
        """Test parsing invalid XML"""
        node = XMLParseNode(0, 0)
        set_test_input(node, 0, "<invalid>unclosed")
        node.compute()
        
        result = node.values.get("dict")
        assert result is not None
        assert result.is_error()


class TestBytesStringConversion:
    """Test bytes to string and string to bytes conversion nodes"""
    
    def test_bytes_to_string_utf8(self):
        """Test converting bytes to string with UTF-8"""
        node = BytesToStringNode(0, 0)
        set_test_input(node, 0, b"Hello, World!")
        set_test_input(node, 1, "utf-8")
        node.compute()
        
        result = node.values.get("string")
        assert result is not None
        assert not result.is_error()
        assert result.value == "Hello, World!"
    
    def test_bytes_to_string_default_encoding(self):
        """Test bytes to string with default encoding"""
        node = BytesToStringNode(0, 0)
        set_test_input(node, 0, b"Test")
        node.compute()
        
        result = node.values.get("string")
        assert result is not None
        assert not result.is_error()
        assert result.value == "Test"
    
    def test_string_to_bytes_utf8(self):
        """Test converting string to bytes with UTF-8"""
        node = StringToBytesNode(0, 0)
        set_test_input(node, 0, "Hello, World!")
        set_test_input(node, 1, "utf-8")
        node.compute()
        
        result = node.values.get("bytes")
        assert result is not None
        assert not result.is_error()
        assert result.value == b"Hello, World!"
    
    def test_string_to_bytes_default_encoding(self):
        """Test string to bytes with default encoding"""
        node = StringToBytesNode(0, 0)
        set_test_input(node, 0, "Test")
        node.compute()
        
        result = node.values.get("bytes")
        assert result is not None
        assert not result.is_error()
        assert result.value == b"Test"
    
    def test_bytes_string_roundtrip(self):
        """Test string to bytes to string roundtrip"""
        original = "Round-trip test! 🎉"
        
        # String to bytes
        str_to_bytes = StringToBytesNode(0, 0)
        set_test_input(str_to_bytes, 0, original)
        set_test_input(str_to_bytes, 1, "utf-8")
        str_to_bytes.compute()
        bytes_result = str_to_bytes.values.get("bytes")
        
        assert not bytes_result.is_error()
        
        # Bytes to string
        bytes_to_str = BytesToStringNode(0, 0)
        set_test_input(bytes_to_str, 0, bytes_result.value)
        set_test_input(bytes_to_str, 1, "utf-8")
        bytes_to_str.compute()
        string_result = bytes_to_str.values.get("string")
        
        assert not string_result.is_error()
        assert string_result.value == original
    
    def test_bytes_to_string_invalid_encoding(self):
        """Test bytes to string with invalid encoding"""
        node = BytesToStringNode(0, 0)
        # Latin-1 bytes that aren't valid UTF-8
        set_test_input(node, 0, b'\xff\xfe')
        set_test_input(node, 1, "utf-8")
        node.compute()
        
        result = node.values.get("string")
        assert result is not None
        assert result.is_error()


class TestCodeGeneration:
    """Test code generation for encoding nodes"""
    
    def test_compress_codegen(self):
        """Test code generation for compress node"""
        node = CompressNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import zlib" in code
        assert "zlib.compress" in code
        assert "compressed_data" in code
    
    def test_hex_encode_codegen(self):
        """Test code generation for hex encode node"""
        node = HexEncodeNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import binascii" in code
        assert "binascii.hexlify" in code
        assert "hex_encoded" in code
    
    def test_xml_parse_codegen(self):
        """Test code generation for XML parse node"""
        node = XMLParseNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import xml.etree.ElementTree as ET" in code
        assert "ET.fromstring" in code
        assert "_element_to_dict" in code
    
    def test_bytes_to_string_codegen(self):
        """Test code generation for bytes to string conversion"""
        node = BytesToStringNode(0, 0)
        code = node.generate_code(0, {})
        
        assert ".decode(" in code
        assert "decoded_string" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
