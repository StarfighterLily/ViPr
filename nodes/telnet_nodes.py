"""
Telnet Protocol Nodes for MUD/Network Communication

Comprehensive telnet client implementation with connection management,
line buffering, and MUD-specific optimizations. Useful for connecting to
telnet servers like Nuclear War MUD, historical BBSes, and text-based games.
"""

import socket
import time
import threading
from typing import Dict, Optional, Tuple
from nodes.base import Node
from type_system import TypedValue, IntType, FloatType, StringType, BoolType, ArrayType, ErrorType, AnyType, create_error_value


# Global connection registry to persist connections across node executions
_TELNET_CONNECTIONS: Dict[str, 'TelnetConnection'] = {}


class TelnetConnection:
    """Manages a single telnet connection with buffering and thread-safe operations."""
    
    def __init__(self, host: str, port: int, timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
        self.connected = False
        self.line_buffer = ""
        self.receive_buffer = ""
        self.lock = threading.Lock()
    
    def connect(self) -> Tuple[bool, str]:
        """Establish connection. Returns (success, message)."""
        try:
            if self.connected:
                return True, f"Already connected to {self.host}:{self.port}"
            
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            self.connected = True
            self.line_buffer = ""
            self.receive_buffer = ""
            return True, f"Connected to {self.host}:{self.port}"
        except socket.timeout:
            return False, f"Connection timeout to {self.host}:{self.port}"
        except socket.gaierror:
            return False, f"Invalid hostname: {self.host}"
        except ConnectionRefusedError:
            return False, f"Connection refused by {self.host}:{self.port}"
        except Exception as e:
            return False, f"Connection error: {str(e)}"
    
    def disconnect(self) -> Tuple[bool, str]:
        """Close connection. Returns (success, message)."""
        try:
            if self.socket:
                self.socket.close()
            self.connected = False
            self.socket = None
            return True, "Disconnected"
        except Exception as e:
            return False, f"Disconnect error: {str(e)}"
    
    def send(self, data: str) -> Tuple[bool, str]:
        """Send data to server. Returns (success, message)."""
        if not self.connected:
            return False, "Not connected"
        
        try:
            with self.lock:
                self.socket.sendall((data + "\r\n").encode('utf-8', errors='ignore'))
            return True, f"Sent: {data}"
        except socket.timeout:
            return False, "Send timeout"
        except Exception as e:
            return False, f"Send error: {str(e)}"
    
    def receive(self, size: int = 4096) -> Tuple[bool, str]:
        """Receive data from server. Returns (success, data_or_error)."""
        if not self.connected:
            return False, "Not connected"
        
        try:
            with self.lock:
                data = self.socket.recv(size).decode('utf-8', errors='ignore')
            if not data:
                self.connected = False
                return False, "Connection closed by server"
            self.receive_buffer += data
            return True, data
        except socket.timeout:
            return False, "Receive timeout"
        except Exception as e:
            return False, f"Receive error: {str(e)}"
    
    def read_line(self) -> Tuple[bool, str]:
        """Read a single line from buffer or receive more data. Returns (success, line_or_error)."""
        if not self.connected:
            return False, "Not connected"
        
        try:
            # Try to get a line from existing buffer
            while '\n' not in self.receive_buffer:
                with self.lock:
                    data = self.socket.recv(4096).decode('utf-8', errors='ignore')
                if not data:
                    self.connected = False
                    return False, "Connection closed by server"
                self.receive_buffer += data
            
            line, self.receive_buffer = self.receive_buffer.split('\n', 1)
            line = line.rstrip('\r')
            return True, line
        except socket.timeout:
            return False, "Read timeout"
        except Exception as e:
            return False, f"Read error: {str(e)}"
    
    def send_receive(self, data: str) -> Tuple[bool, str]:
        """Send command and read response line. Returns (success, response_or_error)."""
        success, msg = self.send(data)
        if not success:
            return False, msg
        return self.read_line()
    
    def flush_buffer(self) -> str:
        """Get and clear the receive buffer."""
        result = self.receive_buffer
        self.receive_buffer = ""
        return result


def get_connection(connection_id: str) -> Optional[TelnetConnection]:
    """Get connection from global registry."""
    return _TELNET_CONNECTIONS.get(connection_id)


def create_connection_id(host: str, port: int) -> str:
    """Create a unique connection ID."""
    return f"{host}:{port}"


# ============================================================================
# NODE IMPLEMENTATIONS
# ============================================================================


class TelnetConnectNode(Node):
    """Connect to a telnet server (host and port)."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Connect")
        self.add_input("host", [StringType()])
        self.add_input("port", [IntType()])
        self.add_input("timeout", [FloatType()])
        self.add_output("connection_id", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, host, port, timeout = self.get_inputs_safely(0, 1, 2, defaults=["localhost", 23, 5.0])
        if error:
            self.values["connection_id"] = error
            self.values["success"] = error
            self.values["message"] = error
            return
        
        try:
            port = int(port) if not isinstance(port, int) else port
            timeout = float(timeout) if not isinstance(timeout, float) else timeout
        except (ValueError, TypeError):
            msg = "Invalid port (must be int) or timeout (must be float)"
            self.values["connection_id"] = create_error_value(msg, self)
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(msg, StringType())
            return
        
        # Create connection
        conn_id = create_connection_id(host, port)
        conn = TelnetConnection(host, port, timeout)
        success, message = conn.connect()
        
        if success:
            _TELNET_CONNECTIONS[conn_id] = conn
        
        self.values["connection_id"] = TypedValue(conn_id, StringType())
        self.values["success"] = TypedValue(success, BoolType())
        self.values["message"] = TypedValue(message, StringType())
    
    def get_code_variable_name(self):
        return "telnet_conn_id"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        host_var = variable_map.get(self.input_sockets[0].get('connected_to'), "'localhost'")
        port_var = variable_map.get(self.input_sockets[1].get('connected_to'), "23")
        timeout_var = variable_map.get(self.input_sockets[2].get('connected_to'), "5.0")
        
        code = f"""{indent}# Note: Code generation for telnet connections requires runtime state
{indent}# This is a simplified representation
{indent}telnet_conn_id = f"{{telnet_host}}:{{telnet_port}}"  # Connection ID would be created at runtime
{indent}telnet_success = True  # Placeholder"""
        
        variable_map[id(self)] = "telnet_conn_id"
        return code


class TelnetSendNode(Node):
    """Send a command/text to a telnet connection."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Send")
        self.add_input("connection_id", [StringType()])
        self.add_input("data", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id, data = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["success"] = error
            self.values["message"] = error
            return
        
        conn = get_connection(conn_id)
        if not conn:
            msg = f"Connection not found: {conn_id}"
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(msg, StringType())
            return
        
        success, message = conn.send(data)
        self.values["success"] = TypedValue(success, BoolType())
        self.values["message"] = TypedValue(message, StringType())
    
    def get_code_variable_name(self):
        return "telnet_send_result"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_id_var = variable_map.get(self.input_sockets[0].get('connected_to'), "telnet_conn_id")
        data_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        
        variable_map[id(self)] = "telnet_send_result"
        return f"""{indent}# Send command (runtime execution)
{indent}telnet_send_result = True  # Placeholder"""


class TelnetReceiveNode(Node):
    """Receive raw data from a telnet connection."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Receive")
        self.add_input("connection_id", [StringType()])
        self.add_input("size", [IntType()])
        self.add_output("data", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id, size = self.get_inputs_safely(0, 1, defaults=["", 4096])
        if error:
            self.values["data"] = error
            self.values["success"] = error
            self.values["message"] = error
            return
        
        try:
            size = int(size) if not isinstance(size, int) else size
            size = max(1, min(size, 65536))  # Limit between 1 and 64KB
        except (ValueError, TypeError):
            size = 4096
        
        conn = get_connection(conn_id)
        if not conn:
            msg = f"Connection not found: {conn_id}"
            self.values["data"] = TypedValue("", StringType())
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(msg, StringType())
            return
        
        success, result = conn.receive(size)
        if success:
            self.values["data"] = TypedValue(result, StringType())
            self.values["success"] = TypedValue(True, BoolType())
            self.values["message"] = TypedValue(f"Received {len(result)} bytes", StringType())
        else:
            self.values["data"] = TypedValue("", StringType())
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(result, StringType())
    
    def get_code_variable_name(self):
        return "telnet_data"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        variable_map[id(self)] = "telnet_data"
        return f"""{indent}# Receive data (runtime execution)
{indent}telnet_data = ""  # Placeholder"""


class TelnetReadLineNode(Node):
    """Read a single line from a telnet connection."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Read Line")
        self.add_input("connection_id", [StringType()])
        self.add_output("line", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["line"] = error
            self.values["success"] = error
            self.values["message"] = error
            return
        
        conn = get_connection(conn_id)
        if not conn:
            msg = f"Connection not found: {conn_id}"
            self.values["line"] = TypedValue("", StringType())
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(msg, StringType())
            return
        
        success, result = conn.read_line()
        if success:
            self.values["line"] = TypedValue(result, StringType())
            self.values["success"] = TypedValue(True, BoolType())
            self.values["message"] = TypedValue("Line read", StringType())
        else:
            self.values["line"] = TypedValue("", StringType())
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(result, StringType())
    
    def get_code_variable_name(self):
        return "telnet_line"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        variable_map[id(self)] = "telnet_line"
        return f"""{indent}# Read line (runtime execution)
{indent}telnet_line = ""  # Placeholder"""


class TelnetSendReceiveNode(Node):
    """Send command and get response line in one operation."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="Telnet Send/Receive")
        self.add_input("connection_id", [StringType()])
        self.add_input("command", [StringType()])
        self.add_output("response", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id, command = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["response"] = error
            self.values["success"] = error
            self.values["message"] = error
            return
        
        conn = get_connection(conn_id)
        if not conn:
            msg = f"Connection not found: {conn_id}"
            self.values["response"] = TypedValue("", StringType())
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(msg, StringType())
            return
        
        success, result = conn.send_receive(command)
        if success:
            self.values["response"] = TypedValue(result, StringType())
            self.values["success"] = TypedValue(True, BoolType())
            self.values["message"] = TypedValue("Command sent and response received", StringType())
        else:
            self.values["response"] = TypedValue("", StringType())
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(result, StringType())
    
    def get_code_variable_name(self):
        return "telnet_response"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_id_var = variable_map.get(self.input_sockets[0].get('connected_to'), "telnet_conn_id")
        cmd_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        
        variable_map[id(self)] = "telnet_response"
        return f"""{indent}# Send command and receive response (runtime execution)
{indent}telnet_response = ""  # Placeholder"""


class TelnetDisconnectNode(Node):
    """Close a telnet connection."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Disconnect")
        self.add_input("connection_id", [StringType()])
        self.add_output("success", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["success"] = error
            self.values["message"] = error
            return
        
        conn = get_connection(conn_id)
        if not conn:
            self.values["success"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(f"Connection not found: {conn_id}", StringType())
            return
        
        success, message = conn.disconnect()
        if success:
            del _TELNET_CONNECTIONS[conn_id]
        
        self.values["success"] = TypedValue(success, BoolType())
        self.values["message"] = TypedValue(message, StringType())
    
    def get_code_variable_name(self):
        return "telnet_disconnect_result"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_id_var = variable_map.get(self.input_sockets[0].get('connected_to'), "telnet_conn_id")
        
        variable_map[id(self)] = "telnet_disconnect_result"
        return f"""{indent}# Disconnect (runtime execution)
{indent}telnet_disconnect_result = True  # Placeholder"""


class TelnetIsConnectedNode(Node):
    """Check if a telnet connection is still active."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Is Connected")
        self.add_input("connection_id", [StringType()])
        self.add_output("connected", [BoolType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["connected"] = error
            self.values["message"] = error
            return
        
        conn = get_connection(conn_id)
        if conn is None:
            self.values["connected"] = TypedValue(False, BoolType())
            self.values["message"] = TypedValue(f"Connection not found: {conn_id}", StringType())
        else:
            self.values["connected"] = TypedValue(conn.connected, BoolType())
            status = "Connected" if conn.connected else "Not connected"
            self.values["message"] = TypedValue(status, StringType())
    
    def get_code_variable_name(self):
        return "telnet_connected"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        variable_map[id(self)] = "telnet_connected"
        return f"""{indent}# Check connection status (runtime execution)
{indent}telnet_connected = False  # Placeholder"""


class TelnetFlushBufferNode(Node):
    """Flush and retrieve all buffered data from a connection."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Flush Buffer")
        self.add_input("connection_id", [StringType()])
        self.add_output("buffer_content", [StringType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, conn_id = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["buffer_content"] = error
            self.values["message"] = error
            return
        
        conn = get_connection(conn_id)
        if not conn:
            msg = f"Connection not found: {conn_id}"
            self.values["buffer_content"] = TypedValue("", StringType())
            self.values["message"] = TypedValue(msg, StringType())
            return
        
        content = conn.flush_buffer()
        self.values["buffer_content"] = TypedValue(content, StringType())
        self.values["message"] = TypedValue(f"Flushed {len(content)} bytes", StringType())
    
    def get_code_variable_name(self):
        return "telnet_buffer"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        variable_map[id(self)] = "telnet_buffer"
        return f"""{indent}# Flush buffer (runtime execution)
{indent}telnet_buffer = ""  # Placeholder"""


class TelnetParseOutputNode(Node):
    """Parse telnet output, handling ANSI codes and formatting."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Telnet Parse Output")
        self.add_input("raw_output", [StringType()])
        self.add_input("strip_ansi", [BoolType()])
        self.add_output("parsed", [StringType()])
        self.add_output("lines", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, raw, strip_ansi = self.get_inputs_safely(0, 1, defaults=["", True])
        if error:
            self.values["parsed"] = error
            self.values["lines"] = error
            return
        
        # Strip ANSI escape codes if requested
        parsed = raw
        if strip_ansi:
            import re
            # Remove ANSI escape sequences
            ansi_pattern = r'\x1b\[[0-9;]*[a-zA-Z]'
            parsed = re.sub(ansi_pattern, '', raw)
        
        # Split into lines
        lines = parsed.split('\n')
        
        self.values["parsed"] = TypedValue(parsed, StringType())
        self.values["lines"] = TypedValue(lines, ArrayType())
    
    def get_code_variable_name(self):
        return "telnet_parsed"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        raw_var = variable_map.get(self.input_sockets[0].get('connected_to'), "raw_output")
        strip_var = variable_map.get(self.input_sockets[1].get('connected_to'), "True")
        
        code = f"""{indent}import re
{indent}# Strip ANSI codes if needed
{indent}if {strip_var}:
{indent}    telnet_parsed = re.sub(r'\\x1b\\[[0-9;]*[a-zA-Z]', '', {raw_var})
{indent}else:
{indent}    telnet_parsed = {raw_var}
{indent}telnet_lines = telnet_parsed.split('\\n')"""
        
        variable_map[id(self)] = "telnet_parsed"
        return code


class TelnetListConnectionsNode(Node):
    """List all active telnet connections."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet List Connections")
        self.add_output("connection_ids", [ArrayType()])
        self.add_output("count", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        conn_ids = list(_TELNET_CONNECTIONS.keys())
        self.values["connection_ids"] = TypedValue(conn_ids, ArrayType())
        self.values["count"] = TypedValue(len(conn_ids), IntType())
    
    def get_code_variable_name(self):
        return "telnet_connections"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        variable_map[id(self)] = "telnet_connections"
        return f"""{indent}# Get active connections (runtime state)
{indent}telnet_connections = []  # Placeholder"""


class TelnetCloseAllNode(Node):
    """Close all active telnet connections."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Telnet Close All")
        self.add_output("closed_count", [IntType()])
        self.add_output("message", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        count = 0
        for conn_id, conn in list(_TELNET_CONNECTIONS.items()):
            success, _ = conn.disconnect()
            if success:
                del _TELNET_CONNECTIONS[conn_id]
                count += 1
        
        self.values["closed_count"] = TypedValue(count, IntType())
        self.values["message"] = TypedValue(f"Closed {count} connections", StringType())
    
    def get_code_variable_name(self):
        return "telnet_closed_count"
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        variable_map[id(self)] = "telnet_closed_count"
        return f"""{indent}# Close all connections (runtime execution)
{indent}telnet_closed_count = 0  # Placeholder"""
