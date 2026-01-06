"""
Tests for Category 8 Hash & Cryptography Nodes
Tests MD5, SHA1, SHA256, SHA512, CRC32, UUID generation, salt generation, and HMAC
"""
import pytest
import hashlib
import uuid as uuid_module
import hmac
import zlib
import binascii
import os
from nodes.crypto_nodes import (
    MD5HashNode, SHA1HashNode, SHA256HashNode, SHA512HashNode,
    CRC32Node, GenerateUUIDNode, GenerateSaltNode, HMACNode
)
from nodes.input_nodes import StringNode, IntegerNode
from type_system import StringType, TypedValue, IntType


class TestMD5HashNode:
    """Test MD5 hash node"""
    
    def test_md5_basic(self):
        """Test basic MD5 hashing"""
        node = MD5HashNode(0, 0)
        source = StringNode(0, 0, value="hello")
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["hash"]
        expected = hashlib.md5("hello".encode('utf-8')).hexdigest()
        
        assert isinstance(result, TypedValue)
        assert result.value == expected
        assert isinstance(result.type, StringType)
    
    def test_md5_empty_string(self):
        """Test MD5 hash of empty string"""
        node = MD5HashNode(0, 0)
        source = StringNode(0, 0, value="")
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["hash"]
        expected = hashlib.md5("".encode('utf-8')).hexdigest()
        
        assert result.value == expected
    
    def test_md5_special_characters(self):
        """Test MD5 with special characters"""
        test_string = "!@#$%^&*()"
        node = MD5HashNode(0, 0)
        source = StringNode(0, 0, value=test_string)
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["hash"]
        expected = hashlib.md5(test_string.encode('utf-8')).hexdigest()
        
        assert result.value == expected


class TestSHA1HashNode:
    """Test SHA1 hash node"""
    
    def test_sha1_basic(self):
        """Test basic SHA1 hashing"""
        node = SHA1HashNode(0, 0)
        source = StringNode(0, 0, value="test")
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["hash"]
        expected = hashlib.sha1("test".encode('utf-8')).hexdigest()
        
        assert result.value == expected


class TestSHA256HashNode:
    """Test SHA256 hash node"""
    
    def test_sha256_basic(self):
        """Test basic SHA256 hashing"""
        node = SHA256HashNode(0, 0)
        source = StringNode(0, 0, value="password123")
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["hash"]
        expected = hashlib.sha256("password123".encode('utf-8')).hexdigest()
        
        assert result.value == expected
        assert len(result.value) == 64  # SHA256 produces 64 hex characters


class TestSHA512HashNode:
    """Test SHA512 hash node"""
    
    def test_sha512_basic(self):
        """Test basic SHA512 hashing"""
        node = SHA512HashNode(0, 0)
        source = StringNode(0, 0, value="secure")
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["hash"]
        expected = hashlib.sha512("secure".encode('utf-8')).hexdigest()
        
        assert result.value == expected
        assert len(result.value) == 128  # SHA512 produces 128 hex characters


class TestCRC32Node:
    """Test CRC32 checksum node"""
    
    def test_crc32_basic(self):
        """Test basic CRC32 checksum"""
        node = CRC32Node(0, 0)
        source = StringNode(0, 0, value="checksum")
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["checksum"]
        crc = zlib.crc32("checksum".encode('utf-8')) & 0xffffffff
        expected = hex(crc)[2:]
        
        assert result.value == expected
        assert isinstance(result.type, StringType)
    
    def test_crc32_different_inputs(self):
        """Test CRC32 with different inputs produces different results"""
        node1 = CRC32Node(0, 0)
        source1 = StringNode(0, 0, value="test1")
        source1.compute()
        connection1 = {
            'source_node': source1,
            'source_socket': source1.output_sockets[0],
            'target_node': node1,
            'target_socket': node1.input_sockets[0]
        }
        node1.input_sockets[0]['connection'] = connection1
        node1.compute()
        
        node2 = CRC32Node(0, 0)
        source2 = StringNode(0, 0, value="test2")
        source2.compute()
        connection2 = {
            'source_node': source2,
            'source_socket': source2.output_sockets[0],
            'target_node': node2,
            'target_socket': node2.input_sockets[0]
        }
        node2.input_sockets[0]['connection'] = connection2
        node2.compute()
        
        assert node1.values["checksum"].value != node2.values["checksum"].value


class TestGenerateUUIDNode:
    """Test UUID generation node"""
    
    def test_uuid_generation(self):
        """Test UUID generation creates valid UUID"""
        node = GenerateUUIDNode(0, 0)
        node.compute()
        result = node.values["uuid"]
        
        assert isinstance(result, TypedValue)
        assert isinstance(result.type, StringType)
        # Parse UUID to verify it's valid
        generated_uuid = uuid_module.UUID(result.value)
        assert str(generated_uuid) == result.value
    
    def test_uuid_uniqueness(self):
        """Test that multiple UUID generations produce different UUIDs"""
        node1 = GenerateUUIDNode(0, 0)
        node1.compute()
        uuid1 = node1.values["uuid"].value
        
        node2 = GenerateUUIDNode(0, 0)
        node2.compute()
        uuid2 = node2.values["uuid"].value
        
        assert uuid1 != uuid2
    
    def test_uuid_format(self):
        """Test that generated UUID has correct format"""
        node = GenerateUUIDNode(0, 0)
        node.compute()
        result = node.values["uuid"].value
        
        # UUID format: 8-4-4-4-12 hex digits
        parts = result.split('-')
        assert len(parts) == 5
        assert len(parts[0]) == 8
        assert len(parts[1]) == 4
        assert len(parts[2]) == 4
        assert len(parts[3]) == 4
        assert len(parts[4]) == 12


class TestGenerateSaltNode:
    """Test salt generation node"""
    
    def test_salt_generation_default_length(self):
        """Test salt generation with default length"""
        node = GenerateSaltNode(0, 0)
        source = IntegerNode(0, 0, value=16)
        source.compute()
        
        connection = {
            'source_node': source,
            'source_socket': source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = connection
        
        node.compute()
        result = node.values["salt"]
        
        assert isinstance(result, TypedValue)
        assert isinstance(result.type, StringType)
        assert len(result.value) > 0
        # Verify it's valid hex
        try:
            binascii.unhexlify(result.value)
            assert True
        except ValueError:
            assert False
    
    def test_salt_different_lengths(self):
        """Test salt generation with different length inputs"""
        node1 = GenerateSaltNode(0, 0)
        source1 = IntegerNode(0, 0, value=8)
        source1.compute()
        connection1 = {
            'source_node': source1,
            'source_socket': source1.output_sockets[0],
            'target_node': node1,
            'target_socket': node1.input_sockets[0]
        }
        node1.input_sockets[0]['connection'] = connection1
        node1.compute()
        salt1 = node1.values["salt"].value
        
        node2 = GenerateSaltNode(0, 0)
        source2 = IntegerNode(0, 0, value=32)
        source2.compute()
        connection2 = {
            'source_node': source2,
            'source_socket': source2.output_sockets[0],
            'target_node': node2,
            'target_socket': node2.input_sockets[0]
        }
        node2.input_sockets[0]['connection'] = connection2
        node2.compute()
        salt2 = node2.values["salt"].value
        
        # Longer input should generally produce longer output
        assert len(salt1) <= len(salt2)
    
    def test_salt_uniqueness(self):
        """Test that multiple salt generations are different"""
        node1 = GenerateSaltNode(0, 0)
        source1 = IntegerNode(0, 0, value=16)
        source1.compute()
        connection1 = {
            'source_node': source1,
            'source_socket': source1.output_sockets[0],
            'target_node': node1,
            'target_socket': node1.input_sockets[0]
        }
        node1.input_sockets[0]['connection'] = connection1
        node1.compute()
        
        node2 = GenerateSaltNode(0, 0)
        source2 = IntegerNode(0, 0, value=16)
        source2.compute()
        connection2 = {
            'source_node': source2,
            'source_socket': source2.output_sockets[0],
            'target_node': node2,
            'target_socket': node2.input_sockets[0]
        }
        node2.input_sockets[0]['connection'] = connection2
        node2.compute()
        
        assert node1.values["salt"].value != node2.values["salt"].value


class TestHMACNode:
    """Test HMAC node"""
    
    def test_hmac_basic(self):
        """Test basic HMAC computation"""
        node = HMACNode(0, 0)
        
        msg_source = StringNode(0, 0, value="message")
        msg_source.compute()
        key_source = StringNode(0, 0, value="secret")
        key_source.compute()
        
        msg_connection = {
            'source_node': msg_source,
            'source_socket': msg_source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[0]
        }
        node.input_sockets[0]['connection'] = msg_connection
        
        key_connection = {
            'source_node': key_source,
            'source_socket': key_source.output_sockets[0],
            'target_node': node,
            'target_socket': node.input_sockets[1]
        }
        node.input_sockets[1]['connection'] = key_connection
        
        node.compute()
        result = node.values["hmac"]
        
        expected = hmac.new(
            "secret".encode('utf-8'),
            "message".encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        assert isinstance(result, TypedValue)
        assert result.value == expected
        assert isinstance(result.type, StringType)
    
    def test_hmac_different_keys_different_results(self):
        """Test that different keys produce different HMACs"""
        def create_hmac_node(msg, key):
            node = HMACNode(0, 0)
            msg_source = StringNode(0, 0, value=msg)
            msg_source.compute()
            key_source = StringNode(0, 0, value=key)
            key_source.compute()
            
            msg_connection = {
                'source_node': msg_source,
                'source_socket': msg_source.output_sockets[0],
                'target_node': node,
                'target_socket': node.input_sockets[0]
            }
            node.input_sockets[0]['connection'] = msg_connection
            
            key_connection = {
                'source_node': key_source,
                'source_socket': key_source.output_sockets[0],
                'target_node': node,
                'target_socket': node.input_sockets[1]
            }
            node.input_sockets[1]['connection'] = key_connection
            
            node.compute()
            return node.values["hmac"].value
        
        hmac1 = create_hmac_node("message", "key1")
        hmac2 = create_hmac_node("message", "key2")
        
        assert hmac1 != hmac2
    
    def test_hmac_different_messages_different_results(self):
        """Test that different messages produce different HMACs"""
        def create_hmac_node(msg, key):
            node = HMACNode(0, 0)
            msg_source = StringNode(0, 0, value=msg)
            msg_source.compute()
            key_source = StringNode(0, 0, value=key)
            key_source.compute()
            
            msg_connection = {
                'source_node': msg_source,
                'source_socket': msg_source.output_sockets[0],
                'target_node': node,
                'target_socket': node.input_sockets[0]
            }
            node.input_sockets[0]['connection'] = msg_connection
            
            key_connection = {
                'source_node': key_source,
                'source_socket': key_source.output_sockets[0],
                'target_node': node,
                'target_socket': node.input_sockets[1]
            }
            node.input_sockets[1]['connection'] = key_connection
            
            node.compute()
            return node.values["hmac"].value
        
        hmac1 = create_hmac_node("message1", "key")
        hmac2 = create_hmac_node("message2", "key")
        
        assert hmac1 != hmac2


class TestNodeProperties:
    """Test properties and code generation for crypto nodes"""
    
    def test_md5_properties(self):
        """Test MD5 node properties"""
        node = MD5HashNode(10, 20)
        assert node.title == "MD5 Hash"
        assert len(node.input_sockets) == 1
        assert len(node.output_sockets) == 1
        assert node.get_code_variable_name() == "md5_hash"
        assert "MD5" in node.get_code_comment()
    
    def test_sha256_properties(self):
        """Test SHA256 node properties"""
        node = SHA256HashNode(0, 0)
        assert node.title == "SHA256 Hash"
        assert node.get_code_variable_name() == "sha256_hash"
    
    def test_uuid_properties(self):
        """Test UUID node properties"""
        node = GenerateUUIDNode(0, 0)
        assert node.title == "Generate UUID"
        assert len(node.input_sockets) == 0
        assert len(node.output_sockets) == 1
        assert node.get_code_variable_name() == "generated_uuid"
    
    def test_hmac_properties(self):
        """Test HMAC node properties"""
        node = HMACNode(0, 0)
        assert node.title == "HMAC"
        assert len(node.input_sockets) == 2
        assert len(node.output_sockets) == 1
        assert node.get_code_variable_name() == "hmac_result"


class TestCodeGeneration:
    """Test code generation for crypto nodes"""
    
    def test_md5_code_generation(self):
        """Test MD5 code generation"""
        node = MD5HashNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import hashlib" in code
        assert "md5" in code.lower()
        assert "hexdigest()" in code
    
    def test_sha256_code_generation(self):
        """Test SHA256 code generation"""
        node = SHA256HashNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import hashlib" in code
        assert "sha256" in code.lower()
    
    def test_uuid_code_generation(self):
        """Test UUID code generation"""
        node = GenerateUUIDNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import uuid" in code
        assert "uuid.uuid4()" in code
    
    def test_hmac_code_generation(self):
        """Test HMAC code generation"""
        node = HMACNode(0, 0)
        code = node.generate_code(0, {})
        
        assert "import hmac" in code
        assert "import hashlib" in code
        assert "sha256" in code.lower()
