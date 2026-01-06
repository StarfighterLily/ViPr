"""
Test suite for Digital Logic Components
Tests all new digital logic nodes: latches, flip-flops, shift registers, multiplexers, decoders, adders, counters
"""
import pytest
from nodes.digital_logic_nodes import (
    SRLatchNode, DLatchNode, DFlipFlopNode, JKFlipFlopNode, TFlipFlopNode,
    ShiftRegister4BitNode, ShiftRegister8BitNode,
    Multiplexer2to1Node, Multiplexer4to1Node,
    Decoder2to4Node, Decoder3to8Node,
    HalfAdderNode, FullAdderNode, RippleCarryAdder4BitNode,
    BinaryCounter4BitNode, ModuloNCounterNode,
    PriorityEncoderNode, ClockDividerNode
)
from type_system import BoolType, IntType, ArrayType, TypedValue


class TestLatches:
    """Test latch nodes"""
    
    def test_sr_latch_set(self):
        """Test SR Latch set operation"""
        node = SRLatchNode(0, 0)
        # Set the latch
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Q"].value == True
        assert node.values["Q_bar"].value == False

    def test_d_latch_enabled(self):
        """Test D Latch with enable"""
        node = DLatchNode(0, 0)
        # Enable and set D=1
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Q"].value == True


class TestFlipFlops:
    """Test flip-flop nodes"""
    
    def test_d_flipflop_basic(self):
        """Test D Flip-Flop basic operation"""
        node = DFlipFlopNode(0, 0)
        # Simulate rising edge
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Q"].value == True
        assert node.values["Q_bar"].value == False

    def test_jk_flipflop_toggle(self):
        """Test JK Flip-Flop toggle operation"""
        node = JKFlipFlopNode(0, 0)
        node.values["Q"] = TypedValue(False, BoolType())
        
        # Both J and K high -> toggle
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Q"].value == True

    def test_t_flipflop_toggle(self):
        """Test T Flip-Flop toggle"""
        node = TFlipFlopNode(0, 0)
        node.values["Q"] = TypedValue(False, BoolType())
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Q"].value == True


class TestShiftRegisters:
    """Test shift register nodes"""
    
    def test_shift_register_4bit_shift_left(self):
        """Test 4-bit shift register shift left"""
        node = ShiftRegister4BitNode(0, 0)
        node.register = [False, False, False, False]
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        # After shift left with input=1: [0,0,0,1]
        assert node.values["Q0"].value == False
        assert node.values["Q3"].value == True


class TestMultiplexersDecoders:
    """Test multiplexer and decoder nodes"""
    
    def test_mux_2to1_select_0(self):
        """Test 2-to-1 multiplexer select line 0"""
        node = Multiplexer2to1Node(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Out"].value == True

    def test_mux_4to1_select_2(self):
        """Test 4-to-1 multiplexer select line 2 (binary 10)"""
        node = Multiplexer4to1Node(0, 0)
        
        for i in range(4):
            node.input_sockets[i]['connection'] = {
                'source_node': type('', (), {'values': {'value': TypedValue(i == 2, BoolType())}})(),
                'source_socket': {'name': 'value'}
            }
        node.input_sockets[4]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[5]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.values["Out"].value == True

    def test_decoder_2to4(self):
        """Test 2-to-4 decoder"""
        node = Decoder2to4Node(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        # index = 1 (binary 01)
        assert node.values["Out0"].value == False
        assert node.values["Out1"].value == True
        assert node.values["Out2"].value == False
        assert node.values["Out3"].value == False


class TestAdders:
    """Test adder nodes"""
    
    def test_half_adder(self):
        """Test half adder"""
        node = HalfAdderNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        # 1 + 1 = 10 (sum=0, carry=1)
        assert node.values["Sum"].value == False
        assert node.values["Carry"].value == True

    def test_full_adder(self):
        """Test full adder"""
        node = FullAdderNode(0, 0)
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        # 1 + 1 + 1 = 11 (sum=1, carry=1)
        assert node.values["Sum"].value == True
        assert node.values["CarryOut"].value == True


class TestCounters:
    """Test counter nodes"""
    
    def test_4bit_counter_increment(self):
        """Test 4-bit counter increment"""
        node = BinaryCounter4BitNode(0, 0)
        node.count = 5
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.count == 6

    def test_modn_counter(self):
        """Test modulo-N counter"""
        node = ModuloNCounterNode(0, 0)
        node.count = 4
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[2]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(5, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[3]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(False, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        assert node.count == 0  # 4+1 mod 5 = 0


class TestPriorityEncoderAndClockDivider:
    """Test remaining components"""
    
    def test_priority_encoder(self):
        """Test priority encoder"""
        node = PriorityEncoderNode(0, 0)
        
        # Set inputs: [False, False, True, False, False, True, False, False]
        for i in range(8):
            node.input_sockets[i]['connection'] = {
                'source_node': type('', (), {'values': {'value': TypedValue(i in [2, 5], BoolType())}})(),
                'source_socket': {'name': 'value'}
            }
        node.compute()
        # Highest priority is 5
        assert node.values["Output"].value == 5
        assert node.values["Valid"].value == True

    def test_clock_divider(self):
        """Test clock divider"""
        node = ClockDividerNode(0, 0)
        node.counter = 0
        node._prev_clock = False
        
        node.input_sockets[0]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(True, BoolType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.input_sockets[1]['connection'] = {
            'source_node': type('', (), {'values': {'value': TypedValue(1, IntType())}})(),
            'source_socket': {'name': 'value'}
        }
        node.compute()
        # Should increment counter and update output
        assert node.counter == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
