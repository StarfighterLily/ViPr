"""Tests for Turing Machine Simulator nodes"""

import pytest
import json
from nodes.turing_machine_nodes import (
    TuringMachineSimulator, BinaryIncrementMachine, PalindromeCheckerMachine
)
from type_system import TypedValue, StringType, ArrayType, IntType


class TestBinaryIncrementMachine:
    """Test the binary increment Turing machine"""
    
    def test_increment_zero(self):
        """Test incrementing 0 (binary '0') to 1"""
        node = BinaryIncrementMachine(0, 0)
        # Mock input
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("0", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        result = node.values["result"].value
        assert result == ["1"]
        assert node.values["overflow"].value == False
    
    def test_increment_binary_number(self):
        """Test incrementing binary 101 (5) to 110 (6)"""
        node = BinaryIncrementMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("101", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        result = node.values["result"].value
        assert result == ["1", "1", "0"]
        assert node.values["overflow"].value == False
    
    def test_increment_all_ones_overflow(self):
        """Test incrementing binary 111 (7) causes overflow to 1000"""
        node = BinaryIncrementMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("111", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        result = node.values["result"].value
        assert result == ["1", "0", "0", "0"]
        assert node.values["overflow"].value == True
    
    def test_increment_empty_tape(self):
        """Test incrementing empty tape defaults to 0"""
        node = BinaryIncrementMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue([], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        result = node.values["result"].value
        assert result == ["1"]
        assert node.values["overflow"].value == False


class TestPalindromeCheckerMachine:
    """Test the palindrome checker Turing machine"""
    
    def test_palindrome_simple(self):
        """Test simple palindrome 'aba'"""
        node = PalindromeCheckerMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("aba", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        assert node.values["is_palindrome"].value == True
        trace = node.values["trace"].value
        assert isinstance(trace, list)
        assert len(trace) > 0
    
    def test_non_palindrome(self):
        """Test non-palindrome 'abc'"""
        node = PalindromeCheckerMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("abc", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        assert node.values["is_palindrome"].value == False
        trace = node.values["trace"].value
        assert isinstance(trace, list)
    
    def test_palindrome_single_char(self):
        """Test single character is palindrome"""
        node = PalindromeCheckerMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("x", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        assert node.values["is_palindrome"].value == True
    
    def test_palindrome_empty_string(self):
        """Test empty string is palindrome"""
        node = PalindromeCheckerMachine(0, 0)
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        
        assert node.values["is_palindrome"].value == True


class TestTuringMachineSimulator:
    """Test the general Turing machine simulator"""
    
    def test_simple_accept_machine(self):
        """Test machine that accepts immediately"""
        node = TuringMachineSimulator(0, 0)
        
        # Mock inputs
        transitions = {
            "q0": {
                "0": {"write": "0", "move": "R", "next": "q_accept"}
            }
        }
        
        # Set inputs manually for testing
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["0"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(json.dumps(transitions), StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("q0", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["q_accept"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[4]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(1000, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["accepted"].value == True
        assert node.values["state"].value == "q_accept"
        assert node.values["steps"].value >= 1
    
    def test_binary_unary_machine(self):
        """Test machine that converts binary string to unary (count of 1s)"""
        node = TuringMachineSimulator(0, 0)
        
        # Simple machine: count 1s and output unary
        transitions = {
            "q0": {
                "0": {"write": "0", "move": "R", "next": "q0"},
                "1": {"write": "X", "move": "R", "next": "q0"},
                "_": {"write": "_", "move": "L", "next": "q_accept"}
            }
        }
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["1", "0", "1"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(json.dumps(transitions), StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("q0", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["q_accept"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[4]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(1000, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        assert node.values["accepted"].value == True
        # Should have replaced both 1s with X
        tape = node.values["tape"].value
        assert tape.count("X") == 2
    
    def test_max_steps_limit(self):
        """Test that machine halts after max_steps"""
        node = TuringMachineSimulator(0, 0)
        
        # Infinite loop machine (always move right)
        transitions = {
            "q0": {
                "0": {"write": "0", "move": "R", "next": "q0"},
                "_": {"write": "0", "move": "R", "next": "q0"}
            }
        }
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["0"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(json.dumps(transitions), StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("q0", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["q_accept"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[4]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(10, IntType())}})(),  # Only 10 steps
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Should not accept (exceeded max steps)
        assert node.values["accepted"].value == False
        # Should have executed 10 steps
        assert node.values["steps"].value == 10
    
    def test_invalid_transitions_json(self):
        """Test handling of invalid transitions JSON"""
        node = TuringMachineSimulator(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["0"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("not valid json", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue("q0", StringType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(["q_accept"], ArrayType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[4]['connection'] = {
            'source_node': type('MockNode', (), {'values': {"value": TypedValue(1000, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        
        node.compute()
        
        # Should produce error outputs
        assert node.values["tape"].is_error()
        assert node.values["state"].is_error()
        assert node.values["accepted"].is_error()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
