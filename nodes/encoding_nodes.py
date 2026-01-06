"""
Category 14: Compression & Encoding Nodes

This module provides nodes for data compression, encoding, and XML manipulation:
- Compression/Decompression using zlib and gzip
- Hexadecimal encoding/decoding
- XML parsing and stringification
"""

import zlib
import gzip
import binascii
import xml.etree.ElementTree as ET
from io import BytesIO
from nodes.base import Node
from type_system import StringType, BytesType, DictType, AnyType, create_error_value


class CompressNode(Node):
    """Compress data using zlib compression"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Compress")
        self.add_input("data", [StringType(), BytesType()])
        self.add_output("compressed", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["compressed"] = error
            return
        
        try:
            # Convert to bytes if necessary
            if isinstance(data, str):
                data = data.encode('utf-8')
            result = zlib.compress(data)
        except Exception as e:
            self.values["compressed"] = create_error_value(f"Compression failed: {str(e)}", self)
            return
            
        self.set_output_safely("compressed", result, BytesType())

    def get_code_variable_name(self):
        return "compressed_data"
    
    def get_code_comment(self):
        return "Compress data using zlib"

    def generate_code(self, indent_level, variable_map):
        data_var = variable_map.get(self.input_sockets[0].get('connected_to'), "b''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import zlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    _data = {data_var}\n"
        code += f"{indent}    if isinstance(_data, str):\n"
        code += f"{indent}        _data = _data.encode('utf-8')\n"
        code += f"{indent}    {output_var} = zlib.compress(_data)\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = b''\n"
        return code


class DecompressNode(Node):
    """Decompress zlib compressed data"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Decompress")
        self.add_input("compressed", [BytesType()])
        self.add_output("data", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, compressed = self.get_inputs_safely(0, defaults=[b""])
        if error:
            self.values["data"] = error
            return
        
        try:
            result = zlib.decompress(compressed)
        except Exception as e:
            self.values["data"] = create_error_value(f"Decompression failed: {str(e)}", self)
            return
            
        self.set_output_safely("data", result, BytesType())

    def get_code_variable_name(self):
        return "decompressed_data"
    
    def get_code_comment(self):
        return "Decompress zlib data"

    def generate_code(self, indent_level, variable_map):
        compressed_var = variable_map.get(self.input_sockets[0].get('connected_to'), "b''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import zlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = zlib.decompress({compressed_var})\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = b''\n"
        return code


class GzipCompressNode(Node):
    """Compress data using gzip compression"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Gzip Compress")
        self.add_input("data", [StringType(), BytesType()])
        self.add_output("compressed", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["compressed"] = error
            return
        
        try:
            # Convert to bytes if necessary
            if isinstance(data, str):
                data = data.encode('utf-8')
            
            # Compress using gzip
            buf = BytesIO()
            with gzip.GzipFile(fileobj=buf, mode='wb') as f:
                f.write(data)
            result = buf.getvalue()
        except Exception as e:
            self.values["compressed"] = create_error_value(f"Gzip compression failed: {str(e)}", self)
            return
            
        self.set_output_safely("compressed", result, BytesType())

    def get_code_variable_name(self):
        return "gzip_compressed"
    
    def get_code_comment(self):
        return "Compress data using gzip"

    def generate_code(self, indent_level, variable_map):
        data_var = variable_map.get(self.input_sockets[0].get('connected_to'), "b''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import gzip\n"
        code += f"{indent}from io import BytesIO\n"
        code += f"{indent}try:\n"
        code += f"{indent}    _data = {data_var}\n"
        code += f"{indent}    if isinstance(_data, str):\n"
        code += f"{indent}        _data = _data.encode('utf-8')\n"
        code += f"{indent}    _buf = BytesIO()\n"
        code += f"{indent}    with gzip.GzipFile(fileobj=_buf, mode='wb') as _f:\n"
        code += f"{indent}        _f.write(_data)\n"
        code += f"{indent}    {output_var} = _buf.getvalue()\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = b''\n"
        return code


class GzipDecompressNode(Node):
    """Decompress gzip compressed data"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Gzip Decompress")
        self.add_input("compressed", [BytesType()])
        self.add_output("data", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, compressed = self.get_inputs_safely(0, defaults=[b""])
        if error:
            self.values["data"] = error
            return
        
        try:
            buf = BytesIO(compressed)
            with gzip.GzipFile(fileobj=buf, mode='rb') as f:
                result = f.read()
        except Exception as e:
            self.values["data"] = create_error_value(f"Gzip decompression failed: {str(e)}", self)
            return
            
        self.set_output_safely("data", result, BytesType())

    def get_code_variable_name(self):
        return "gzip_decompressed"
    
    def get_code_comment(self):
        return "Decompress gzip data"

    def generate_code(self, indent_level, variable_map):
        compressed_var = variable_map.get(self.input_sockets[0].get('connected_to'), "b''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import gzip\n"
        code += f"{indent}from io import BytesIO\n"
        code += f"{indent}try:\n"
        code += f"{indent}    _buf = BytesIO({compressed_var})\n"
        code += f"{indent}    with gzip.GzipFile(fileobj=_buf, mode='rb') as _f:\n"
        code += f"{indent}        {output_var} = _f.read()\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = b''\n"
        return code


class HexEncodeNode(Node):
    """Encode bytes to hexadecimal string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Hex Encode")
        self.add_input("data", [BytesType(), StringType()])
        self.add_output("hex", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[b""])
        if error:
            self.values["hex"] = error
            return
        
        try:
            # Convert to bytes if necessary
            if isinstance(data, str):
                data = data.encode('utf-8')
            result = binascii.hexlify(data).decode('ascii')
        except Exception as e:
            self.values["hex"] = create_error_value(f"Hex encoding failed: {str(e)}", self)
            return
            
        self.set_output_safely("hex", result, StringType())

    def get_code_variable_name(self):
        return "hex_encoded"
    
    def get_code_comment(self):
        return "Encode to hexadecimal"

    def generate_code(self, indent_level, variable_map):
        data_var = variable_map.get(self.input_sockets[0].get('connected_to'), "b''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import binascii\n"
        code += f"{indent}try:\n"
        code += f"{indent}    _data = {data_var}\n"
        code += f"{indent}    if isinstance(_data, str):\n"
        code += f"{indent}        _data = _data.encode('utf-8')\n"
        code += f"{indent}    {output_var} = binascii.hexlify(_data).decode('ascii')\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = ''\n"
        return code


class HexDecodeNode(Node):
    """Decode hexadecimal string to bytes"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Hex Decode")
        self.add_input("hex", [StringType()])
        self.add_output("data", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, hex_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["data"] = error
            return
        
        try:
            result = binascii.unhexlify(hex_str)
        except Exception as e:
            self.values["data"] = create_error_value(f"Hex decoding failed: {str(e)}", self)
            return
            
        self.set_output_safely("data", result, BytesType())

    def get_code_variable_name(self):
        return "hex_decoded"
    
    def get_code_comment(self):
        return "Decode from hexadecimal"

    def generate_code(self, indent_level, variable_map):
        hex_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import binascii\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = binascii.unhexlify({hex_var})\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = b''\n"
        return code


class XMLParseNode(Node):
    """Parse XML string to dictionary"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="XML Parse")
        self.add_input("xml", [StringType()])
        self.add_output("dict", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, xml_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["dict"] = error
            return
        
        try:
            root = ET.fromstring(xml_str)
            result = self._element_to_dict(root)
        except Exception as e:
            self.values["dict"] = create_error_value(f"XML parsing failed: {str(e)}", self)
            return
            
        self.set_output_safely("dict", result, DictType())

    def _element_to_dict(self, element):
        """Convert XML element to dictionary"""
        result = {}
        
        # Add tag name
        result['tag'] = element.tag
        
        # Add attributes
        if element.attrib:
            result['attributes'] = dict(element.attrib)
        
        # Add text content
        if element.text and element.text.strip():
            result['text'] = element.text.strip()
        
        # Add children
        children = list(element)
        if children:
            result['children'] = [self._element_to_dict(child) for child in children]
        
        return result

    def get_code_variable_name(self):
        return "xml_parsed"
    
    def get_code_comment(self):
        return "Parse XML to dictionary"

    def generate_code(self, indent_level, variable_map):
        xml_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import xml.etree.ElementTree as ET\n"
        code += f"{indent}def _element_to_dict(element):\n"
        code += f"{indent}    result = {{'tag': element.tag}}\n"
        code += f"{indent}    if element.attrib:\n"
        code += f"{indent}        result['attributes'] = dict(element.attrib)\n"
        code += f"{indent}    if element.text and element.text.strip():\n"
        code += f"{indent}        result['text'] = element.text.strip()\n"
        code += f"{indent}    children = list(element)\n"
        code += f"{indent}    if children:\n"
        code += f"{indent}        result['children'] = [_element_to_dict(child) for child in children]\n"
        code += f"{indent}    return result\n"
        code += f"{indent}try:\n"
        code += f"{indent}    _root = ET.fromstring({xml_var})\n"
        code += f"{indent}    {output_var} = _element_to_dict(_root)\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = {{}}\n"
        return code


class XMLStringifyNode(Node):
    """Convert dictionary to XML string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="XML Stringify")
        self.add_input("dict", [DictType()])
        self.add_output("xml", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, data_dict = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.values["xml"] = error
            return
        
        try:
            element = self._dict_to_element(data_dict)
            result = ET.tostring(element, encoding='unicode')
        except Exception as e:
            self.values["xml"] = create_error_value(f"XML stringification failed: {str(e)}", self)
            return
            
        self.set_output_safely("xml", result, StringType())

    def _dict_to_element(self, d):
        """Convert dictionary to XML element"""
        tag = d.get('tag', 'root')
        element = ET.Element(tag)
        
        # Add attributes
        if 'attributes' in d:
            for key, value in d['attributes'].items():
                element.set(key, str(value))
        
        # Add text content
        if 'text' in d:
            element.text = str(d['text'])
        
        # Add children
        if 'children' in d:
            for child_dict in d['children']:
                child_element = self._dict_to_element(child_dict)
                element.append(child_element)
        
        return element

    def get_code_variable_name(self):
        return "xml_string"
    
    def get_code_comment(self):
        return "Convert dictionary to XML"

    def generate_code(self, indent_level, variable_map):
        dict_var = variable_map.get(self.input_sockets[0].get('connected_to'), "{}")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import xml.etree.ElementTree as ET\n"
        code += f"{indent}def _dict_to_element(d):\n"
        code += f"{indent}    tag = d.get('tag', 'root')\n"
        code += f"{indent}    element = ET.Element(tag)\n"
        code += f"{indent}    if 'attributes' in d:\n"
        code += f"{indent}        for key, value in d['attributes'].items():\n"
        code += f"{indent}            element.set(key, str(value))\n"
        code += f"{indent}    if 'text' in d:\n"
        code += f"{indent}        element.text = str(d['text'])\n"
        code += f"{indent}    if 'children' in d:\n"
        code += f"{indent}        for child_dict in d['children']:\n"
        code += f"{indent}            element.append(_dict_to_element(child_dict))\n"
        code += f"{indent}    return element\n"
        code += f"{indent}try:\n"
        code += f"{indent}    _element = _dict_to_element({dict_var})\n"
        code += f"{indent}    {output_var} = ET.tostring(_element, encoding='unicode')\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = ''\n"
        return code


class BytesToStringNode(Node):
    """Convert bytes to string using UTF-8 encoding"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="Bytes to String")
        self.add_input("bytes", [BytesType()])
        self.add_input("encoding", [StringType()])
        self.add_output("string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, data, encoding = self.get_inputs_safely(0, 1, defaults=[b"", "utf-8"])
        if error:
            self.values["string"] = error
            return
        
        try:
            result = data.decode(encoding)
        except Exception as e:
            self.values["string"] = create_error_value(f"Bytes to string conversion failed: {str(e)}", self)
            return
            
        self.set_output_safely("string", result, StringType())

    def get_code_variable_name(self):
        return "decoded_string"
    
    def get_code_comment(self):
        return "Convert bytes to string"

    def generate_code(self, indent_level, variable_map):
        bytes_var = variable_map.get(self.input_sockets[0].get('connected_to'), "b''")
        encoding_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'utf-8'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = {bytes_var}.decode({encoding_var})\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = ''\n"
        return code


class StringToBytesNode(Node):
    """Convert string to bytes using UTF-8 encoding"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 60, title="String to Bytes")
        self.add_input("string", [StringType()])
        self.add_input("encoding", [StringType()])
        self.add_output("bytes", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, string, encoding = self.get_inputs_safely(0, 1, defaults=["", "utf-8"])
        if error:
            self.values["bytes"] = error
            return
        
        try:
            result = string.encode(encoding)
        except Exception as e:
            self.values["bytes"] = create_error_value(f"String to bytes conversion failed: {str(e)}", self)
            return
            
        self.set_output_safely("bytes", result, BytesType())

    def get_code_variable_name(self):
        return "encoded_bytes"
    
    def get_code_comment(self):
        return "Convert string to bytes"

    def generate_code(self, indent_level, variable_map):
        string_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        encoding_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'utf-8'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = {string_var}.encode({encoding_var})\n"
        code += f"{indent}except Exception as e:\n"
        code += f"{indent}    {output_var} = b''\n"
        return code
