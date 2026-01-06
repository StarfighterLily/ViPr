"""
Category 8: Hash & Cryptography Nodes
Provides hashing, checksums, UUID generation, and HMAC operations.
"""
import hashlib
import uuid
import hmac
import os
import binascii
from nodes.base import Node
from type_system import StringType, IntType, TypedValue


class MD5HashNode(Node):
    """Node to compute MD5 hash of a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="MD5 Hash")
        self.add_input("String", [StringType()])
        self.add_output("hash", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["hash"] = error
            return
        try:
            result = hashlib.md5(str(val_str).encode('utf-8')).hexdigest()
        except Exception as e:
            result = ""
        self.set_output_safely("hash", result, StringType())

    def get_code_variable_name(self):
        return "md5_hash"
    
    def get_code_comment(self):
        return "Compute MD5 hash"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import hashlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = hashlib.md5(str({str_var}).encode('utf-8')).hexdigest()\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class SHA256HashNode(Node):
    """Node to compute SHA256 hash of a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="SHA256 Hash")
        self.add_input("String", [StringType()])
        self.add_output("hash", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["hash"] = error
            return
        try:
            result = hashlib.sha256(str(val_str).encode('utf-8')).hexdigest()
        except Exception as e:
            result = ""
        self.set_output_safely("hash", result, StringType())

    def get_code_variable_name(self):
        return "sha256_hash"
    
    def get_code_comment(self):
        return "Compute SHA256 hash"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import hashlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = hashlib.sha256(str({str_var}).encode('utf-8')).hexdigest()\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class SHA1HashNode(Node):
    """Node to compute SHA1 hash of a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="SHA1 Hash")
        self.add_input("String", [StringType()])
        self.add_output("hash", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["hash"] = error
            return
        try:
            result = hashlib.sha1(str(val_str).encode('utf-8')).hexdigest()
        except Exception as e:
            result = ""
        self.set_output_safely("hash", result, StringType())

    def get_code_variable_name(self):
        return "sha1_hash"
    
    def get_code_comment(self):
        return "Compute SHA1 hash"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import hashlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = hashlib.sha1(str({str_var}).encode('utf-8')).hexdigest()\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class SHA512HashNode(Node):
    """Node to compute SHA512 hash of a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="SHA512 Hash")
        self.add_input("String", [StringType()])
        self.add_output("hash", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["hash"] = error
            return
        try:
            result = hashlib.sha512(str(val_str).encode('utf-8')).hexdigest()
        except Exception as e:
            result = ""
        self.set_output_safely("hash", result, StringType())

    def get_code_variable_name(self):
        return "sha512_hash"
    
    def get_code_comment(self):
        return "Compute SHA512 hash"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import hashlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = hashlib.sha512(str({str_var}).encode('utf-8')).hexdigest()\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class CRC32Node(Node):
    """Node to compute CRC32 checksum of a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="CRC32")
        self.add_input("String", [StringType()])
        self.add_output("checksum", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["checksum"] = error
            return
        try:
            import zlib
            crc = zlib.crc32(str(val_str).encode('utf-8')) & 0xffffffff
            result = hex(crc)[2:]  # Remove '0x' prefix
        except Exception as e:
            result = ""
        self.set_output_safely("checksum", result, StringType())

    def get_code_variable_name(self):
        return "crc32_checksum"
    
    def get_code_comment(self):
        return "Compute CRC32 checksum"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import zlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    crc = zlib.crc32(str({str_var}).encode('utf-8')) & 0xffffffff\n"
        code += f"{indent}    {output_var} = hex(crc)[2:]\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class GenerateUUIDNode(Node):
    """Node to generate a random UUID"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Generate UUID")
        self.add_output("uuid", [StringType()])
        self._update_socket_positions()

    def compute(self):
        try:
            result = str(uuid.uuid4())
        except Exception as e:
            result = ""
        self.set_output_safely("uuid", result, StringType())

    def get_code_variable_name(self):
        return "generated_uuid"
    
    def get_code_comment(self):
        return "Generate random UUID"

    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import uuid\n"
        code += f"{indent}{output_var} = str(uuid.uuid4())"
        return code


class GenerateSaltNode(Node):
    """Node to generate a random salt for hashing"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Generate Salt")
        self.add_input("Length", [IntType()])
        self.add_output("salt", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, length = self.get_inputs_safely(0, defaults=[16])
        if error:
            self.values["salt"] = error
            return
        try:
            length = max(1, min(int(length), 1024))  # Clamp to reasonable range
            result = binascii.hexlify(os.urandom(length // 2)).decode('utf-8')
        except Exception as e:
            result = ""
        self.set_output_safely("salt", result, StringType())

    def get_code_variable_name(self):
        return "generated_salt"
    
    def get_code_comment(self):
        return "Generate random salt"

    def generate_code(self, indent_level, variable_map):
        length_var = variable_map.get(self.input_sockets[0].get('connected_to'), "16")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import os\n"
        code += f"{indent}import binascii\n"
        code += f"{indent}try:\n"
        code += f"{indent}    length = max(1, min(int({length_var}), 1024))\n"
        code += f"{indent}    {output_var} = binascii.hexlify(os.urandom(length // 2)).decode('utf-8')\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class HMACNode(Node):
    """Node to compute HMAC (Hash-based Message Authentication Code)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="HMAC")
        self.add_input("Message", [StringType()])
        self.add_input("Key", [StringType()])
        self.add_output("hmac", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, msg, key = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["hmac"] = error
            return
        try:
            result = hmac.new(
                str(key).encode('utf-8'),
                str(msg).encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
        except Exception as e:
            result = ""
        self.set_output_safely("hmac", result, StringType())

    def get_code_variable_name(self):
        return "hmac_result"
    
    def get_code_comment(self):
        return "Compute HMAC-SHA256"

    def generate_code(self, indent_level, variable_map):
        msg_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import hmac\n"
        code += f"{indent}import hashlib\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = hmac.new(str({key_var}).encode('utf-8'), str({msg_var}).encode('utf-8'), hashlib.sha256).hexdigest()\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code
