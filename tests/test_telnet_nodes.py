"""
Unit tests for Telnet nodes.

Tests basic functionality of telnet connection management, send/receive operations,
and output parsing.
"""

import pytest
import socket
from threading import Thread
import time
from nodes.telnet_nodes import (
    TelnetConnectNode, TelnetSendNode, TelnetReceiveNode,
    TelnetReadLineNode, TelnetSendReceiveNode, TelnetDisconnectNode,
    TelnetIsConnectedNode, TelnetFlushBufferNode, TelnetParseOutputNode,
    TelnetListConnectionsNode, TelnetCloseAllNode,
    TelnetConnection, _TELNET_CONNECTIONS, create_connection_id
)
from type_system import TypedValue, StringType, IntType, FloatType, BoolType, ArrayType, ErrorType


class SimpleEchoServer:
    """Simple telnet echo server for testing."""
    
    def __init__(self, port=9999):
        self.port = port
        self.server_socket = None
        self.running = False
        self.thread = None
    
    def start(self):
        """Start the echo server in a background thread."""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('127.0.0.1', self.port))
        self.server_socket.listen(1)
        self.running = True
        self.thread = Thread(target=self._run, daemon=True)
        self.thread.start()
        time.sleep(0.1)  # Give server time to start
    
    def _run(self):
        """Run the echo server."""
        while self.running:
            try:
                self.server_socket.settimeout(0.5)
                client_socket, addr = self.server_socket.accept()
                Thread(target=self._handle_client, args=(client_socket,), daemon=True).start()
            except socket.timeout:
                continue
            except Exception:
                break
    
    def _handle_client(self, client_socket):
        """Handle a single client connection."""
        try:
            # Send a welcome message
            client_socket.send(b"Welcome to Echo Server\r\n")
            
            while self.running:
                data = client_socket.recv(1024)
                if not data:
                    break
                # Echo back the data
                client_socket.send(data)
        except Exception:
            pass
        finally:
            client_socket.close()
    
    def stop(self):
        """Stop the echo server."""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        if self.thread:
            self.thread.join(timeout=1)


@pytest.fixture(scope="module")
def echo_server():
    """Start an echo server for testing."""
    server = SimpleEchoServer()
    server.start()
    yield server
    server.stop()


class TestTelnetConnection:
    """Test the TelnetConnection class."""
    
    def test_connection_init(self):
        """Test connection initialization."""
        conn = TelnetConnection("localhost", 23, timeout=5.0)
        assert conn.host == "localhost"
        assert conn.port == 23
        assert conn.timeout == 5.0
        assert not conn.connected
        assert conn.line_buffer == ""
        assert conn.receive_buffer == ""
    
    def test_connection_to_invalid_host(self):
        """Test connection to invalid host."""
        conn = TelnetConnection("invalid-host-12345.local", 23, timeout=1.0)
        success, message = conn.connect()
        assert not success
        assert "Invalid hostname" in message or "gaierror" in message.lower()
    
    def test_connection_to_refused_port(self):
        """Test connection to refused port."""
        conn = TelnetConnection("127.0.0.1", 1, timeout=1.0)
        success, message = conn.connect()
        assert not success
        assert "refused" in message.lower() or "permission" in message.lower() or "timeout" in message.lower()
    
    def test_connect_and_disconnect(self, echo_server):
        """Test connecting and disconnecting from echo server."""
        conn = TelnetConnection("127.0.0.1", 9999, timeout=2.0)
        success, message = conn.connect()
        assert success
        assert conn.connected
        
        success, message = conn.disconnect()
        assert success
        assert not conn.connected
    
    def test_send_receive(self, echo_server):
        """Test sending and receiving data."""
        conn = TelnetConnection("127.0.0.1", 9999, timeout=2.0)
        conn.connect()
        
        # Send command
        success, message = conn.send("HELLO")
        assert success
        
        # Receive response (may include welcome message)
        success, data = conn.receive(1024)
        assert success
        assert len(data) > 0  # Got some data
    def test_send_receive_atomic(self, echo_server):
        """Test atomic send and receive."""
        conn = TelnetConnection("127.0.0.1", 9999, timeout=2.0)
        conn.connect()
        
        # First read welcome message to clear buffer
        try:
            conn.receive(1024)
        except:
            pass
        
        # Now send and receive should work
        success, response = conn.send_receive("TEST")
        assert success
        # Echo server should send back a response
        assert len(response) > 0
        
        conn.disconnect()


class TestTelnetConnectNode:
    """Test TelnetConnectNode."""
    
    def test_initialization(self):
        """Test node initialization."""
        node = TelnetConnectNode(0, 0)
        assert node.title == "Telnet Connect"
        assert len(node.input_sockets) == 3
        assert len(node.output_sockets) == 3
    
    def test_connect_to_echo_server(self, echo_server):
        """Test connecting to echo server."""
        node = TelnetConnectNode(0, 0)
        
        # Mock inputs
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, StringType() if isinstance(val, str) else IntType())}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode("127.0.0.1"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(9999),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': MockNode(2.0),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Check outputs
        assert isinstance(node.values["connection_id"], TypedValue)
        assert isinstance(node.values["success"], TypedValue)
        assert node.values["success"].value is True
        
        # Clean up
        conn_id = node.values["connection_id"].value
        if conn_id in _TELNET_CONNECTIONS:
            _TELNET_CONNECTIONS[conn_id].disconnect()
            del _TELNET_CONNECTIONS[conn_id]


class TestTelnetSendNode:
    """Test TelnetSendNode."""
    
    def test_send_without_connection(self):
        """Test sending without an active connection."""
        node = TelnetSendNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, StringType())}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode("nonexistent:9999"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode("HELLO"),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["success"].value is False
        assert "not found" in node.values["message"].value.lower()
    
    def test_send_to_echo_server(self, echo_server):
        """Test sending to echo server."""
        # First connect
        connect_node = TelnetConnectNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                vtype = StringType() if isinstance(val, str) else IntType() if isinstance(val, int) else FloatType()
                self.values = {"value": TypedValue(val, vtype)}
        
        connect_node.input_sockets[0]['connection'] = {
            'source_node': MockNode("127.0.0.1"),
            'source_socket': {'name': 'value'}
        }
        connect_node.input_sockets[1]['connection'] = {
            'source_node': MockNode(9999),
            'source_socket': {'name': 'value'}
        }
        connect_node.input_sockets[2]['connection'] = {
            'source_node': MockNode(2.0),
            'source_socket': {'name': 'value'}
        }
        
        connect_node.compute()
        conn_id = connect_node.values["connection_id"].value
        
        # Then send
        send_node = TelnetSendNode(0, 0)
        send_node.input_sockets[0]['connection'] = {
            'source_node': MockNode(conn_id),
            'source_socket': {'name': 'value'}
        }
        send_node.input_sockets[1]['connection'] = {
            'source_node': MockNode("HELLO"),
            'source_socket': {'name': 'value'}
        }
        
        send_node.compute()
        
        assert send_node.values["success"].value is True
        assert "Sent" in send_node.values["message"].value
        
        # Clean up
        _TELNET_CONNECTIONS[conn_id].disconnect()
        del _TELNET_CONNECTIONS[conn_id]


class TestTelnetParseOutputNode:
    """Test TelnetParseOutputNode."""
    
    def test_parse_plain_text(self):
        """Test parsing plain text output."""
        node = TelnetParseOutputNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, StringType() if isinstance(val, str) else BoolType())}
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode("Line 1\nLine 2\nLine 3"),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(False),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        parsed = node.values["parsed"].value
        lines = node.values["lines"].value
        
        assert "Line 1" in parsed
        assert len(lines) == 3
        assert lines[0] == "Line 1"
    
    def test_parse_with_ansi_codes(self):
        """Test parsing output with ANSI escape codes."""
        node = TelnetParseOutputNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                self.values = {"value": TypedValue(val, StringType() if isinstance(val, str) else BoolType())}
        
        # ANSI colored text
        ansi_text = "\x1b[31mRed Text\x1b[0m\nNormal Text"
        
        node.input_sockets[0]['connection'] = {
            'source_node': MockNode(ansi_text),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': MockNode(True),  # Strip ANSI
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        parsed = node.values["parsed"].value
        
        # ANSI codes should be removed
        assert "\x1b[" not in parsed
        assert "Red Text" in parsed
        assert "Normal Text" in parsed


class TestTelnetListConnectionsNode:
    """Test TelnetListConnectionsNode."""
    
    def test_list_empty_connections(self):
        """Test listing when no connections exist."""
        _TELNET_CONNECTIONS.clear()
        node = TelnetListConnectionsNode(0, 0)
        node.compute()
        
        assert node.values["connection_ids"].value == []
        assert node.values["count"].value == 0
    
    def test_list_active_connections(self, echo_server):
        """Test listing active connections."""
        _TELNET_CONNECTIONS.clear()
        
        # Create a connection
        connect_node = TelnetConnectNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                vtype = StringType() if isinstance(val, str) else IntType() if isinstance(val, int) else FloatType()
                self.values = {"value": TypedValue(val, vtype)}
        
        connect_node.input_sockets[0]['connection'] = {
            'source_node': MockNode("127.0.0.1"),
            'source_socket': {'name': 'value'}
        }
        connect_node.input_sockets[1]['connection'] = {
            'source_node': MockNode(9999),
            'source_socket': {'name': 'value'}
        }
        connect_node.input_sockets[2]['connection'] = {
            'source_node': MockNode(2.0),
            'source_socket': {'name': 'value'}
        }
        
        connect_node.compute()
        
        # List connections
        list_node = TelnetListConnectionsNode(0, 0)
        list_node.compute()
        
        assert list_node.values["count"].value == 1
        assert len(list_node.values["connection_ids"].value) == 1
        
        # Clean up
        conn_id = connect_node.values["connection_id"].value
        _TELNET_CONNECTIONS[conn_id].disconnect()
        del _TELNET_CONNECTIONS[conn_id]


class TestTelnetCloseAllNode:
    """Test TelnetCloseAllNode."""
    
    def test_close_all_connections(self, echo_server):
        """Test closing all active connections."""
        _TELNET_CONNECTIONS.clear()
        
        # Create a connection
        connect_node = TelnetConnectNode(0, 0)
        
        class MockNode:
            def __init__(self, val):
                vtype = StringType() if isinstance(val, str) else IntType() if isinstance(val, int) else FloatType()
                self.values = {"value": TypedValue(val, vtype)}
        
        connect_node.input_sockets[0]['connection'] = {
            'source_node': MockNode("127.0.0.1"),
            'source_socket': {'name': 'value'}
        }
        connect_node.input_sockets[1]['connection'] = {
            'source_node': MockNode(9999),
            'source_socket': {'name': 'value'}
        }
        connect_node.input_sockets[2]['connection'] = {
            'source_node': MockNode(2.0),
            'source_socket': {'name': 'value'}
        }
        
        connect_node.compute()
        
        # Close all
        close_node = TelnetCloseAllNode(0, 0)
        close_node.compute()
        
        assert close_node.values["closed_count"].value >= 0
        assert len(_TELNET_CONNECTIONS) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
