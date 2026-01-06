"""
Tests for Brainfuck / Esoteric Programming nodes
"""
import pytest
from nodes.esoteric_nodes import (
    BrainfuckInterpreterNode, BrainfuckValidateNode, BrainfuckOptimizeNode,
    BrainfuckHelloWorldNode, BrainfuckNumberToBFNode, BrainfuckStringToBFNode
)
from type_system import TypedValue, StringType, IntType, ArrayType


def set_test_input(node, input_index, value, value_type=None):
    """Helper to set mock input for testing"""
    if not isinstance(value, TypedValue):
        if value_type is None:
            # Infer type
            if isinstance(value, int):
                value_type = IntType()
            elif isinstance(value, str):
                value_type = StringType()
            elif isinstance(value, list):
                value_type = ArrayType()
        value = TypedValue(value, value_type)
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


class TestBrainfuckInterpreterNode:
    """Test Brainfuck interpreter functionality"""
    
    def test_simple_output(self):
        """Test simple character output"""
        node = BrainfuckInterpreterNode(0, 0)
        # ++++++++++ (10) then output => '\n' (ASCII 10)
        code = "+" * 72 + "."  # 'H' is ASCII 72
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        assert node.values["output"].value == "H"
    
    def test_hello_world(self):
        """Test classic Hello World program"""
        node = BrainfuckInterpreterNode(0, 0)
        # Classic BF Hello World
        code = ("++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>"
                "---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++.")
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        assert node.values["output"].value == "Hello World!\n"
    
    def test_echo_input(self):
        """Test input command"""
        node = BrainfuckInterpreterNode(0, 0)
        # Read input and output it
        code = ",."
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "A", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        assert node.values["output"].value == "A"
    
    def test_loop(self):
        """Test loop functionality"""
        node = BrainfuckInterpreterNode(0, 0)
        # Set cell to 5, then loop 5 times adding 13, giving 65 ('A')
        code = "+++++++++++++[>+++++<-]>."  # 13 loops of 5 additions = 65
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        assert node.values["output"].value == "A"
    
    def test_cell_wraparound(self):
        """Test that cells wrap around at 256"""
        node = BrainfuckInterpreterNode(0, 0)
        # Increment 256 times, should wrap to 0, then increment once to 1
        code = "+" * 257 + "."
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        assert ord(node.values["output"].value) == 1
    
    def test_tape_output(self):
        """Test that tape state is captured"""
        node = BrainfuckInterpreterNode(0, 0)
        code = "+++>++>+"
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["tape"].is_error()
        tape = node.values["tape"].value
        assert tape[0] == 3
        assert tape[1] == 2
        assert tape[2] == 1
    
    def test_unmatched_bracket_open(self):
        """Test error on unmatched [ bracket"""
        node = BrainfuckInterpreterNode(0, 0)
        code = "++[>+++"
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["error"].is_error()
        assert "Unmatched [" in node.values["error"].value
    
    def test_unmatched_bracket_close(self):
        """Test error on unmatched ] bracket"""
        node = BrainfuckInterpreterNode(0, 0)
        code = "++]>+++"
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["error"].is_error()
        assert "Unmatched ]" in node.values["error"].value
    
    def test_pointer_underflow(self):
        """Test error when pointer goes below 0"""
        node = BrainfuckInterpreterNode(0, 0)
        code = "<"
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["error"].is_error()
        assert "before tape start" in node.values["error"].value
    
    def test_empty_code(self):
        """Test empty code runs successfully"""
        node = BrainfuckInterpreterNode(0, 0)
        set_test_input(node, 0, "", StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        assert node.values["output"].value == ""
    
    def test_null_character_filtering(self):
        """Test that null characters are filtered from output"""
        node = BrainfuckInterpreterNode(0, 0)
        # Output null character (should be filtered) then 'A'
        code = "." + "+" * 65 + "."
        set_test_input(node, 0, code, StringType())
        set_test_input(node, 1, "", StringType())
        node.compute()
        
        assert not node.values["output"].is_error()
        # Should only contain 'A', null filtered out
        assert node.values["output"].value == "A"
        assert '\0' not in node.values["output"].value


class TestBrainfuckValidateNode:
    """Test Brainfuck code validation"""
    
    def test_valid_code(self):
        """Test validation of valid code"""
        node = BrainfuckValidateNode(0, 0)
        code = "++[>++<-]>."
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        assert not node.values["valid"].is_error()
        assert node.values["valid"].value == 1
        assert node.values["error"].value == ""
    
    def test_invalid_unmatched_open(self):
        """Test detection of unmatched ["""
        node = BrainfuckValidateNode(0, 0)
        code = "++[>++<-]>[."
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        assert not node.values["valid"].is_error()
        assert node.values["valid"].value == 0
        assert "Unmatched [" in node.values["error"].value
    
    def test_invalid_unmatched_close(self):
        """Test detection of unmatched ]"""
        node = BrainfuckValidateNode(0, 0)
        code = "++]>++<-]>."
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        assert not node.values["valid"].is_error()
        assert node.values["valid"].value == 0
        assert "Unmatched ]" in node.values["error"].value
    
    def test_empty_code(self):
        """Test empty code is valid"""
        node = BrainfuckValidateNode(0, 0)
        set_test_input(node, 0, "", StringType())
        node.compute()
        
        assert node.values["valid"].value == 1
        assert node.values["error"].value == ""


class TestBrainfuckOptimizeNode:
    """Test Brainfuck code optimization"""
    
    def test_remove_comments(self):
        """Test removal of non-BF characters"""
        node = BrainfuckOptimizeNode(0, 0)
        code = "++this is a comment++[>hello++<-]>."
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        assert not node.values["optimized"].is_error()
        # "this is a comment" and "hello" removed, leaving valid BF commands
        assert node.values["optimized"].value == "++++[>++<-]>."
    
    def test_cancel_plus_minus(self):
        """Test cancellation of +- sequences"""
        node = BrainfuckOptimizeNode(0, 0)
        code = "+++-+--+"
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        # Should remove +- and -+ pairs
        result = node.values["optimized"].value
        assert "+-" not in result
        assert "-+" not in result
    
    def test_cancel_left_right(self):
        """Test cancellation of <> sequences"""
        node = BrainfuckOptimizeNode(0, 0)
        code = ">>><><<>"
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        # Should remove <> and >< pairs
        result = node.values["optimized"].value
        assert "<>" not in result
        assert "><" not in result
    
    def test_remove_empty_loops(self):
        """Test removal of empty loops"""
        node = BrainfuckOptimizeNode(0, 0)
        code = "++[]++[]."
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        assert node.values["optimized"].value == "++++."
    
    def test_complex_optimization(self):
        """Test combination of optimizations"""
        node = BrainfuckOptimizeNode(0, 0)
        code = "This is a comment>><<+-++[]-."
        set_test_input(node, 0, code, StringType())
        node.compute()
        
        result = node.values["optimized"].value
        # Comments removed: >><<+-++-. 
        # >><< cancelled: +-++-.
        # +- cancelled: ++-.
        # [] removed: ++-.
        # The optimizer doesn't eliminate the final -
        assert result == "++-."


class TestBrainfuckHelloWorldNode:
    """Test Hello World generator"""
    
    def test_generates_code(self):
        """Test that node generates Hello World code"""
        node = BrainfuckHelloWorldNode(0, 0)
        node.compute()
        
        assert not node.values["code"].is_error()
        code = node.values["code"].value
        assert len(code) > 0
        assert all(c in '+-<>[].,\n' for c in code)
    
    def test_code_executes(self):
        """Test that generated code actually produces Hello World"""
        hw_node = BrainfuckHelloWorldNode(0, 0)
        hw_node.compute()
        
        interp_node = BrainfuckInterpreterNode(0, 0)
        set_test_input(interp_node, 0, hw_node.values["code"].value, StringType())
        set_test_input(interp_node, 1, "", StringType())
        interp_node.compute()
        
        assert not interp_node.values["output"].is_error()
        assert interp_node.values["output"].value == "Hello World!\n"


class TestBrainfuckNumberToBFNode:
    """Test number to Brainfuck conversion"""
    
    def test_zero(self):
        """Test conversion of 0"""
        node = BrainfuckNumberToBFNode(0, 0)
        set_test_input(node, 0, 0, IntType())
        node.compute()
        
        assert node.values["code"].value == ""
    
    def test_small_number(self):
        """Test small numbers use simple + approach"""
        node = BrainfuckNumberToBFNode(0, 0)
        set_test_input(node, 0, 5, IntType())
        node.compute()
        
        assert node.values["code"].value == "+++++"
    
    def test_large_number_optimized(self):
        """Test large numbers use loop optimization"""
        node = BrainfuckNumberToBFNode(0, 0)
        set_test_input(node, 0, 72, IntType())  # 'H'
        node.compute()
        
        code = node.values["code"].value
        # Should be shorter than 72 + symbols
        assert len(code) < 72
        # Should contain a loop
        assert '[' in code and ']' in code
    
    def test_clamping(self):
        """Test that values are clamped to 0-255"""
        node = BrainfuckNumberToBFNode(0, 0)
        set_test_input(node, 0, 300, IntType())
        node.compute()
        
        # Should clamp to 255
        code = node.values["code"].value
        assert len(code) > 0
    
    def test_negative_clamping(self):
        """Test negative values clamp to 0"""
        node = BrainfuckNumberToBFNode(0, 0)
        set_test_input(node, 0, -5, IntType())
        node.compute()
        
        assert node.values["code"].value == ""


class TestBrainfuckStringToBFNode:
    """Test string to Brainfuck conversion"""
    
    def test_single_character(self):
        """Test conversion of single character"""
        node = BrainfuckStringToBFNode(0, 0)
        set_test_input(node, 0, "A", StringType())
        node.compute()
        
        code = node.values["code"].value
        # Should have 65 + symbols followed by .
        assert code.count('+') == 65
        assert code.endswith('.')
    
    def test_multiple_characters(self):
        """Test conversion of multiple characters"""
        node = BrainfuckStringToBFNode(0, 0)
        set_test_input(node, 0, "AB", StringType())
        node.compute()
        
        code = node.values["code"].value
        # Should have output commands
        assert code.count('.') == 2
    
    def test_descending_characters(self):
        """Test conversion with descending ASCII values"""
        node = BrainfuckStringToBFNode(0, 0)
        set_test_input(node, 0, "BA", StringType())  # B=66, A=65
        node.compute()
        
        code = node.values["code"].value
        # Should contain - for going from B to A
        assert '-' in code
        assert code.count('.') == 2
    
    def test_empty_string(self):
        """Test conversion of empty string"""
        node = BrainfuckStringToBFNode(0, 0)
        set_test_input(node, 0, "", StringType())
        node.compute()
        
        assert node.values["code"].value == ""
    
    def test_generated_code_executes(self):
        """Test that generated code produces correct output"""
        str_node = BrainfuckStringToBFNode(0, 0)
        test_string = "Hi!"
        set_test_input(str_node, 0, test_string, StringType())
        str_node.compute()
        
        # Execute the generated code
        interp_node = BrainfuckInterpreterNode(0, 0)
        set_test_input(interp_node, 0, str_node.values["code"].value, StringType())
        set_test_input(interp_node, 1, "", StringType())
        interp_node.compute()
        
        assert not interp_node.values["output"].is_error()
        assert interp_node.values["output"].value == test_string


class TestBrainfuckCodeGeneration:
    """Test code generation for Brainfuck nodes"""
    
    def test_interpreter_code_generation(self):
        """Test that interpreter generates valid Python code"""
        node = BrainfuckInterpreterNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "def _execute_brainfuck" in code
        assert "tape = [0] * 30000" in code
        assert "bf_output" in variable_map.values()
    
    def test_validate_code_generation(self):
        """Test validator code generation"""
        node = BrainfuckValidateNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "bracket_stack" in code
        assert "bf_valid" in variable_map.values()
    
    def test_optimize_code_generation(self):
        """Test optimizer code generation"""
        node = BrainfuckOptimizeNode(0, 0)
        variable_map = {}
        code = node.generate_code(0, variable_map)
        
        assert "valid_commands" in code
        assert "bf_optimized" in variable_map.values()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
