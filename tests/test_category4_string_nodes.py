"""
Test suite for Category 4 Advanced String Operations nodes.
Tests all 15 new string manipulation nodes added in Category 4.
"""
import pytest
from nodes.string_nodes import (
    IndexOfNode, LastIndexOfNode, ReverseStringNode, SliceNode,
    FormatStringNode, CharCodeNode, TokenizeNode, CaseConvertNode,
    CharCountNode, HTMLEncodeNode, HTMLDecodeNode, URLEncodeNode,
    URLDecodeNode, Base64EncodeNode, Base64DecodeNode
)
from nodes.base import Node
from type_system import StringType, IntType, AnyType, ArrayType, TypedValue


class SimpleSource(Node):
    """A simple source node for testing"""
    def __init__(self, x, y, name="out", value=None, vtype=None):
        super().__init__(x, y, 50, 30, title="src")
        self.add_output(name, [vtype if vtype is not None else AnyType()])
        if isinstance(value, TypedValue):
            self.values[name] = value
        else:
            self.values[name] = TypedValue(value, vtype if vtype is not None else AnyType())
    
    def compute(self):
        pass


def connect(src, src_name, target, target_index):
    """Simulate connecting src output to target input socket index"""
    src_socket = src.output_sockets[0]
    target.input_sockets[target_index]["connection"] = {
        "source_node": src,
        "source_socket": src_socket,
    }


class TestIndexOfNode:
    """Test IndexOfNode - find first position of substring"""
    
    def test_basic_index_of(self):
        str_node = SimpleSource(0, 0, value="hello world", vtype=StringType())
        substr_node = SimpleSource(0, 0, value="world", vtype=StringType())
        node = IndexOfNode(0, 0)
        connect(str_node, "out", node, 0)
        connect(substr_node, "out", node, 1)
        node.compute()
        assert node.values["index"].value == 6
    
    def test_index_of_not_found(self):
        str_node = SimpleSource(0, 0, value="hello world", vtype=StringType())
        substr_node = SimpleSource(0, 0, value="xyz", vtype=StringType())
        node = IndexOfNode(0, 0)
        connect(str_node, "out", node, 0)
        connect(substr_node, "out", node, 1)
        node.compute()
        assert node.values["index"].value == -1
    
    def test_index_of_at_start(self):
        str_node = SimpleSource(0, 0, value="hello world", vtype=StringType())
        substr_node = SimpleSource(0, 0, value="hello", vtype=StringType())
        node = IndexOfNode(0, 0)
        connect(str_node, "out", node, 0)
        connect(substr_node, "out", node, 1)
        node.compute()
        assert node.values["index"].value == 0


class TestLastIndexOfNode:
    """Test LastIndexOfNode - find last position of substring"""
    
    def test_basic_last_index_of(self):
        node = LastIndexOfNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello hello world"}
        node.input_sockets[1]['connection'] = {"value": "hello"}
        node.compute()
        assert node.values["index"].value == 6
    
    def test_last_index_of_not_found(self):
        node = LastIndexOfNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.input_sockets[1]['connection'] = {"value": "xyz"}
        node.compute()
        assert node.values["index"].value == -1


class TestReverseStringNode:
    """Test ReverseStringNode - reverse character order"""
    
    def test_basic_reverse(self):
        str_node = SimpleSource(0, 0, value="hello", vtype=StringType())
        node = ReverseStringNode(0, 0)
        connect(str_node, "out", node, 0)
        node.compute()
        assert node.values["reversed"].value == "olleh"
    
    def test_palindrome_reverse(self):
        str_node = SimpleSource(0, 0, value="racecar", vtype=StringType())
        node = ReverseStringNode(0, 0)
        connect(str_node, "out", node, 0)
        node.compute()
        assert node.values["reversed"].value == "racecar"
    
    def test_empty_reverse(self):
        str_node = SimpleSource(0, 0, value="", vtype=StringType())
        node = ReverseStringNode(0, 0)
        connect(str_node, "out", node, 0)
        node.compute()
        assert node.values["reversed"].value == ""


class TestSliceNode:
    """Test SliceNode - Python-style string slicing"""
    
    def test_basic_slice(self):
        node = SliceNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.input_sockets[1]['connection'] = {"value": 0}
        node.input_sockets[2]['connection'] = {"value": 5}
        node.compute()
        assert node.values["sliced"].value == "hello"
    
    def test_negative_indexing(self):
        node = SliceNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.input_sockets[1]['connection'] = {"value": -5}
        node.input_sockets[2]['connection'] = {"value": None}
        node.compute()
        assert node.values["sliced"].value == "world"
    
    def test_slice_from_middle(self):
        node = SliceNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.input_sockets[1]['connection'] = {"value": 6}
        node.input_sockets[2]['connection'] = {"value": None}
        node.compute()
        assert node.values["sliced"].value == "world"


class TestFormatStringNode:
    """Test FormatStringNode - printf-style formatting"""
    
    def test_percent_formatting(self):
        node = FormatStringNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "Hello %s"}
        node.input_sockets[1]['connection'] = {"value": "World"}
        node.compute()
        assert node.values["formatted"].value == "Hello World"
    
    def test_format_with_number(self):
        node = FormatStringNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "Number: %d"}
        node.input_sockets[1]['connection'] = {"value": 42}
        node.compute()
        assert node.values["formatted"].value == "Number: 42"
    
    def test_braces_formatting(self):
        node = FormatStringNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "Hello {}"}
        node.input_sockets[1]['connection'] = {"value": "World"}
        node.compute()
        assert node.values["formatted"].value == "Hello World"


class TestCharCodeNode:
    """Test CharCodeNode - convert between char and code point"""
    
    def test_char_to_code(self):
        node = CharCodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "A"}
        node.compute()
        assert node.values["output"].value == 65
    
    def test_code_to_char(self):
        node = CharCodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": 65}
        node.compute()
        assert node.values["output"].value == "A"
    
    def test_unicode_char(self):
        node = CharCodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "€"}
        node.compute()
        assert node.values["output"].value == 8364


class TestTokenizeNode:
    """Test TokenizeNode - split by multiple delimiters"""
    
    def test_basic_tokenize(self):
        node = TokenizeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello,world;test"}
        node.input_sockets[1]['connection'] = {"value": ",;"}
        node.compute()
        assert node.values["tokens"].value == ["hello", "world", "test"]
    
    def test_tokenize_spaces(self):
        node = TokenizeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world  test"}
        node.input_sockets[1]['connection'] = {"value": " "}
        node.compute()
        assert node.values["tokens"].value == ["hello", "world", "test"]
    
    def test_tokenize_mixed_delimiters(self):
        node = TokenizeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "a-b_c.d"}
        node.input_sockets[1]['connection'] = {"value": "-_."}
        node.compute()
        assert node.values["tokens"].value == ["a", "b", "c", "d"]


class TestCaseConvertNode:
    """Test CaseConvertNode - convert between naming conventions"""
    
    def test_to_snake_case(self):
        node = CaseConvertNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "HelloWorld"}
        node.input_sockets[1]['connection'] = {"value": "snake"}
        node.compute()
        assert node.values["converted"].value == "hello_world"
    
    def test_to_camel_case(self):
        node = CaseConvertNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello_world"}
        node.input_sockets[1]['connection'] = {"value": "camel"}
        node.compute()
        assert node.values["converted"].value == "helloWorld"
    
    def test_to_pascal_case(self):
        node = CaseConvertNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello_world"}
        node.input_sockets[1]['connection'] = {"value": "pascal"}
        node.compute()
        assert node.values["converted"].value == "HelloWorld"
    
    def test_to_kebab_case(self):
        node = CaseConvertNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "HelloWorld"}
        node.input_sockets[1]['connection'] = {"value": "kebab"}
        node.compute()
        assert node.values["converted"].value == "hello-world"


class TestCharCountNode:
    """Test CharCountNode - count character occurrences"""
    
    def test_basic_count(self):
        node = CharCountNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.input_sockets[1]['connection'] = {"value": "l"}
        node.compute()
        assert node.values["count"].value == 3
    
    def test_count_not_found(self):
        node = CharCountNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.input_sockets[1]['connection'] = {"value": "x"}
        node.compute()
        assert node.values["count"].value == 0
    
    def test_count_spaces(self):
        node = CharCountNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world test"}
        node.input_sockets[1]['connection'] = {"value": " "}
        node.compute()
        assert node.values["count"].value == 2


class TestHTMLEncodeDecodeNodes:
    """Test HTML encoding and decoding nodes"""
    
    def test_html_encode_basic(self):
        node = HTMLEncodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "<div>Hello & goodbye</div>"}
        node.compute()
        assert "&lt;div&gt;" in node.values["encoded"].value
        assert "&amp;" in node.values["encoded"].value
    
    def test_html_decode_basic(self):
        node = HTMLDecodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "&lt;div&gt;Hello &amp; goodbye&lt;/div&gt;"}
        node.compute()
        assert node.values["decoded"].value == "<div>Hello & goodbye</div>"
    
    def test_html_encode_decode_roundtrip(self):
        encode_node = HTMLEncodeNode(0, 0)
        encode_node.input_sockets[0]['connection'] = {"value": "<script>alert('XSS')</script>"}
        encode_node.compute()
        
        decode_node = HTMLDecodeNode(0, 0)
        decode_node.input_sockets[0]['connection'] = {"value": encode_node.values["encoded"].value}
        decode_node.compute()
        
        assert decode_node.values["decoded"].value == "<script>alert('XSS')</script>"


class TestURLEncodeDecodeNodes:
    """Test URL encoding and decoding nodes"""
    
    def test_url_encode_basic(self):
        node = URLEncodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello world"}
        node.compute()
        assert node.values["encoded"].value == "hello%20world"
    
    def test_url_encode_special_chars(self):
        node = URLEncodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "a+b=c"}
        node.compute()
        assert "a%2B" in node.values["encoded"].value
    
    def test_url_decode_basic(self):
        node = URLDecodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello%20world"}
        node.compute()
        assert node.values["decoded"].value == "hello world"
    
    def test_url_encode_decode_roundtrip(self):
        encode_node = URLEncodeNode(0, 0)
        encode_node.input_sockets[0]['connection'] = {"value": "Test & Value"}
        encode_node.compute()
        
        decode_node = URLDecodeNode(0, 0)
        decode_node.input_sockets[0]['connection'] = {"value": encode_node.values["encoded"].value}
        decode_node.compute()
        
        assert decode_node.values["decoded"].value == "Test & Value"


class TestBase64EncodeDecodeNodes:
    """Test Base64 encoding and decoding nodes"""
    
    def test_base64_encode_basic(self):
        node = Base64EncodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "hello"}
        node.compute()
        assert node.values["encoded"].value == "aGVsbG8="
    
    def test_base64_decode_basic(self):
        node = Base64DecodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": "aGVsbG8="}
        node.compute()
        assert node.values["decoded"].value == "hello"
    
    def test_base64_encode_decode_roundtrip(self):
        original = "The quick brown fox jumps over the lazy dog"
        
        encode_node = Base64EncodeNode(0, 0)
        encode_node.input_sockets[0]['connection'] = {"value": original}
        encode_node.compute()
        
        decode_node = Base64DecodeNode(0, 0)
        decode_node.input_sockets[0]['connection'] = {"value": encode_node.values["encoded"].value}
        decode_node.compute()
        
        assert decode_node.values["decoded"].value == original
    
    def test_base64_empty_string(self):
        node = Base64EncodeNode(0, 0)
        node.input_sockets[0]['connection'] = {"value": ""}
        node.compute()
        assert node.values["encoded"].value == ""


class TestCodeGeneration:
    """Test code generation for Category 4 nodes"""
    
    def test_index_of_code_generation(self):
        node = IndexOfNode(0, 0)
        code = node.generate_code(0, {})
        assert "index" in code.lower()
        assert "try:" in code
        assert "ValueError" in code
    
    def test_reverse_string_code_generation(self):
        node = ReverseStringNode(0, 0)
        code = node.generate_code(0, {})
        assert "[::-1]" in code
    
    def test_slice_code_generation(self):
        node = SliceNode(0, 0)
        code = node.generate_code(0, {})
        assert "[" in code and ":" in code
    
    def test_format_string_code_generation(self):
        node = FormatStringNode(0, 0)
        code = node.generate_code(0, {})
        assert "%" in code or "format" in code
    
    def test_tokenize_code_generation(self):
        node = TokenizeNode(0, 0)
        code = node.generate_code(0, {})
        assert "import re" in code
        assert "split" in code
    
    def test_case_convert_code_generation(self):
        node = CaseConvertNode(0, 0)
        code = node.generate_code(0, {})
        assert "import re" in code
        assert "camel" in code or "snake" in code
    
    def test_html_encode_code_generation(self):
        node = HTMLEncodeNode(0, 0)
        code = node.generate_code(0, {})
        assert "import html" in code
        assert "escape" in code
    
    def test_url_encode_code_generation(self):
        node = URLEncodeNode(0, 0)
        code = node.generate_code(0, {})
        assert "urllib.parse" in code
        assert "quote" in code
    
    def test_base64_encode_code_generation(self):
        node = Base64EncodeNode(0, 0)
        code = node.generate_code(0, {})
        assert "import base64" in code
        assert "b64encode" in code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
