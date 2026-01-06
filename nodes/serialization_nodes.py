"""Serialization and Format Nodes (Category 15)

Implements YAML, TOML, MessagePack, Pickle/Dill, with graceful handling of
optional dependencies. Provides simple Serialize/Deserialize nodes per format.

Conforms to ViPr node patterns:
- Uses get_inputs_safely with indices and defaults
- Uses set_output_safely with proper ValueTypes
- Optional dependency flags and clear error messages
"""

from .base import Node
from type_system import (
    AnyType,
    ArrayType,
    BoolType,
    BytesType,
    DictType,
    ErrorType,
    FloatType,
    IntType,
    StringType,
    TypedValue,
)

# Optional dependencies
try:
    import yaml  # PyYAML
    YAML_AVAILABLE = True
except Exception:
    YAML_AVAILABLE = False

try:
    # Prefer tomllib in Python 3.11+, fall back to tomli for load, and toml for dump
    import tomllib  # type: ignore
    TOML_READ_AVAILABLE = True
except Exception:
    TOML_READ_AVAILABLE = False

try:
    import tomli  # type: ignore
    TOMLI_AVAILABLE = True
except Exception:
    TOMLI_AVAILABLE = False

try:
    import toml  # type: ignore
    TOML_WRITE_AVAILABLE = True
except Exception:
    TOML_WRITE_AVAILABLE = False

try:
    import msgpack  # type: ignore
    MSGPACK_AVAILABLE = True
except Exception:
    MSGPACK_AVAILABLE = False

import pickle

try:
    import dill  # type: ignore
    DILL_AVAILABLE = True
except Exception:
    DILL_AVAILABLE = False

try:
    import avro.schema  # type: ignore
    import avro.io  # type: ignore
    AVRO_AVAILABLE = True
except Exception:
    AVRO_AVAILABLE = False

try:
    import google.protobuf.message  # type: ignore
    PROTOBUF_AVAILABLE = True
except Exception:
    PROTOBUF_AVAILABLE = False


class YamlDumpNode(Node):
    display_name = "YAML Dump"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(240, 220, 180))
        self.add_input("data", [AnyType()])
        self.add_output("yaml", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["yaml"] = error
            return
        if not YAML_AVAILABLE:
            msg = "PyYAML not installed. Install with: pip install PyYAML"
            self.values["yaml"] = TypedValue(msg, ErrorType())
            return
        try:
            text = yaml.safe_dump(data)
            self.set_output_safely("yaml", text, StringType())
        except Exception as e:
            self.values["yaml"] = TypedValue(f"YAML dump error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        out_var = f"yaml_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import yaml\n"
            f"{indent}{out_var} = yaml.safe_dump({upstream})\n"
        )
        return code


class YamlLoadNode(Node):
    display_name = "YAML Load"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(240, 220, 180))
        self.add_input("yaml", [StringType()])
        self.add_output("data", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, text = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["data"] = error
            return
        if not YAML_AVAILABLE:
            msg = "PyYAML not installed. Install with: pip install PyYAML"
            self.values["data"] = TypedValue(msg, ErrorType())
            return
        try:
            data = yaml.safe_load(text)
            self.set_output_safely("data", data, AnyType())
        except Exception as e:
            self.values["data"] = TypedValue(f"YAML load error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "\"\"")
        out_var = f"data_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import yaml\n"
            f"{indent}{out_var} = yaml.safe_load({upstream})\n"
        )
        return code


class TomlDumpNode(Node):
    display_name = "TOML Dump"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(220, 240, 180))
        self.add_input("data", [DictType()])
        self.add_output("toml", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.values["toml"] = error
            return
        if not TOML_WRITE_AVAILABLE:
            msg = "toml library not installed. Install with: pip install toml"
            self.values["toml"] = TypedValue(msg, ErrorType())
            return
        try:
            text = toml.dumps(data)
            self.set_output_safely("toml", text, StringType())
        except Exception as e:
            self.values["toml"] = TypedValue(f"TOML dump error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        out_var = f"toml_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import toml\n"
            f"{indent}{out_var} = toml.dumps({upstream})\n"
        )
        return code


class TomlLoadNode(Node):
    display_name = "TOML Load"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(220, 240, 180))
        self.add_input("toml", [StringType()])
        self.add_output("data", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, text = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["data"] = error
            return
        try:
            if TOML_READ_AVAILABLE:
                data = tomllib.loads(text)
            elif TOMLI_AVAILABLE:
                data = tomli.loads(text)
            else:
                msg = (
                    "TOML reader not available. On Python 3.11+, tomllib is built-in; "
                    "otherwise install tomli: pip install tomli"
                )
                self.values["data"] = TypedValue(msg, ErrorType())
                return
            self.set_output_safely("data", data, DictType())
        except Exception as e:
            self.values["data"] = TypedValue(f"TOML load error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "\"\"")
        out_var = f"data_{id(self)}"
        variable_map[id(self)] = out_var
        # Prefer tomllib; fallback to tomli in generated code when needed
        code = (
            f"{indent}try:\n"
            f"{indent}    import tomllib\n"
            f"{indent}    _toml_loads = tomllib.loads\n"
            f"{indent}except Exception:\n"
            f"{indent}    import tomli\n"
            f"{indent}    _toml_loads = tomli.loads\n"
            f"{indent}{out_var} = _toml_loads({upstream})\n"
        )
        return code


class MessagePackPackNode(Node):
    display_name = "MessagePack Pack"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=240, height=100, color=(200, 220, 255))
        self.add_input("data", [AnyType()])
        self.add_output("bytes", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["bytes"] = error
            return
        if not MSGPACK_AVAILABLE:
            msg = "msgpack not installed. Install with: pip install msgpack"
            self.values["bytes"] = TypedValue(msg, ErrorType())
            return
        try:
            b = msgpack.packb(data, use_bin_type=True)
            self.set_output_safely("bytes", b, BytesType())
        except Exception as e:
            self.values["bytes"] = TypedValue(f"MessagePack pack error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        out_var = f"msgpack_bytes_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import msgpack\n"
            f"{indent}{out_var} = msgpack.packb({upstream}, use_bin_type=True)\n"
        )
        return code


class MessagePackUnpackNode(Node):
    display_name = "MessagePack Unpack"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=240, height=100, color=(200, 220, 255))
        self.add_input("bytes", [BytesType()])
        self.add_output("data", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, b = self.get_inputs_safely(0, defaults=[b"\x00\x00"])
        if error:
            self.values["data"] = error
            return
        if not MSGPACK_AVAILABLE:
            msg = "msgpack not installed. Install with: pip install msgpack"
            self.values["data"] = TypedValue(msg, ErrorType())
            return
        try:
            data = msgpack.unpackb(b, raw=False)
            self.set_output_safely("data", data, AnyType())
        except Exception as e:
            self.values["data"] = TypedValue(f"MessagePack unpack error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "b\"\"")
        out_var = f"msgpack_data_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import msgpack\n"
            f"{indent}{out_var} = msgpack.unpackb({upstream}, raw=False)\n"
        )
        return code


class PickleDumpNode(Node):
    display_name = "Pickle Dump"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(220, 200, 220))
        self.add_input("data", [AnyType()])
        self.add_output("bytes", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["bytes"] = error
            return
        try:
            b = pickle.dumps(data)
            self.set_output_safely("bytes", b, BytesType())
        except Exception as e:
            self.values["bytes"] = TypedValue(f"Pickle dump error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        out_var = f"pickle_bytes_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import pickle\n"
            f"{indent}{out_var} = pickle.dumps({upstream})\n"
        )
        return code


class PickleLoadNode(Node):
    display_name = "Pickle Load"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(220, 200, 220))
        self.add_input("bytes", [BytesType()])
        self.add_output("data", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, b = self.get_inputs_safely(0, defaults=[b"\x80\x04\x00\x00"])
        if error:
            self.values["data"] = error
            return
        try:
            data = pickle.loads(b)
            self.set_output_safely("data", data, AnyType())
        except Exception as e:
            self.values["data"] = TypedValue(f"Pickle load error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "b\"\"")
        out_var = f"pickle_data_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import pickle\n"
            f"{indent}{out_var} = pickle.loads({upstream})\n"
        )
        return code


class DillDumpNode(Node):
    display_name = "Dill Dump"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(200, 200, 240))
        self.add_input("data", [AnyType()])
        self.add_output("bytes", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, data = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["bytes"] = error
            return
        if not DILL_AVAILABLE:
            msg = "dill not installed. Install with: pip install dill"
            self.values["bytes"] = TypedValue(msg, ErrorType())
            return
        try:
            b = dill.dumps(data)
            self.set_output_safely("bytes", b, BytesType())
        except Exception as e:
            self.values["bytes"] = TypedValue(f"Dill dump error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        out_var = f"dill_bytes_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import dill\n"
            f"{indent}{out_var} = dill.dumps({upstream})\n"
        )
        return code


class DillLoadNode(Node):
    display_name = "Dill Load"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=220, height=100, color=(200, 200, 240))
        self.add_input("bytes", [BytesType()])
        self.add_output("data", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, b = self.get_inputs_safely(0, defaults=[b"\x00\x00"])
        if error:
            self.values["data"] = error
            return
        if not DILL_AVAILABLE:
            msg = "dill not installed. Install with: pip install dill"
            self.values["data"] = TypedValue(msg, ErrorType())
            return
        try:
            data = dill.loads(b)
            self.set_output_safely("data", data, AnyType())
        except Exception as e:
            self.values["data"] = TypedValue(f"Dill load error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "b\"\"")
        out_var = f"dill_data_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import dill\n"
            f"{indent}{out_var} = dill.loads({upstream})\n"
        )
        return code


class AvroSerializeNode(Node):
    display_name = "AVRO Serialize (stub)"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=260, height=110, color=(255, 210, 180))
        self.add_input("schema_json", [StringType()])
        self.add_input("record", [DictType()])
        self.add_output("bytes", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, schema_json, record = self.get_inputs_safely(0, 1, defaults=["{}", {}])
        if error:
            self.values["bytes"] = error
            return
        if not AVRO_AVAILABLE:
            msg = "avro not installed. Install with: pip install avro"
            self.values["bytes"] = TypedValue(msg, ErrorType())
            return
        try:
            import io
            schema = avro.schema.parse(schema_json)
            writer = avro.io.DatumWriter(schema)
            bytes_writer = io.BytesIO()
            encoder = avro.io.BinaryEncoder(bytes_writer)
            writer.write(record, encoder)
            self.set_output_safely("bytes", bytes_writer.getvalue(), BytesType())
        except Exception as e:
            self.values["bytes"] = TypedValue(f"AVRO serialize error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        schema_up = variable_map.get(self.input_sockets[0].get("connected_to"), "\"{}\"")
        record_up = variable_map.get(self.input_sockets[1].get("connected_to"), "{}")
        out_var = f"avro_bytes_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}import io\n"
            f"{indent}import avro.schema, avro.io\n"
            f"{indent}_schema = avro.schema.parse({schema_up})\n"
            f"{indent}_writer = avro.io.DatumWriter(_schema)\n"
            f"{indent}_bytes_writer = io.BytesIO()\n"
            f"{indent}_encoder = avro.io.BinaryEncoder(_bytes_writer)\n"
            f"{indent}_writer.write({record_up}, _encoder)\n"
            f"{indent}{out_var} = _bytes_writer.getvalue()\n"
        )
        return code


class ProtobufSerializeNode(Node):
    display_name = "Protobuf Serialize (stub)"
    category = "Format/Serialization"

    def __init__(self, x, y):
        super().__init__(x, y, width=280, height=110, color=(210, 255, 210))
        self.add_input("message_obj", [AnyType()])
        self.add_output("bytes", [BytesType()])
        self._update_socket_positions()

    def compute(self):
        error, msg_obj = self.get_inputs_safely(0, defaults=[None])
        if error:
            self.values["bytes"] = error
            return
        if not PROTOBUF_AVAILABLE:
            msg = "protobuf not installed. Install with: pip install protobuf"
            self.values["bytes"] = TypedValue(msg, ErrorType())
            return
        try:
            if hasattr(msg_obj, "SerializeToString"):
                b = msg_obj.SerializeToString()
                self.set_output_safely("bytes", b, BytesType())
            else:
                self.values["bytes"] = TypedValue(
                    "Input is not a protobuf message instance",
                    ErrorType(),
                )
        except Exception as e:
            self.values["bytes"] = TypedValue(f"Protobuf serialize error: {e}", ErrorType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        upstream = variable_map.get(self.input_sockets[0].get("connected_to"), "None")
        out_var = f"protobuf_bytes_{id(self)}"
        variable_map[id(self)] = out_var
        code = (
            f"{indent}_msg = {upstream}\n"
            f"{indent}{out_var} = _msg.SerializeToString()\n"
        )
        return code
