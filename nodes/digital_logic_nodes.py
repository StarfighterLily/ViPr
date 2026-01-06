"""
Digital Logic Components for building computers and state machines.
Includes flip-flops, latches, shift registers, multiplexers, decoders, and adders.
"""
from nodes.base import Node
from type_system import BoolType, IntType, ArrayType, TypedValue


# ============================================================================
# LATCHES AND FLIP-FLOPS (Memory Elements)
# ============================================================================

class SRLatchNode(Node):
    """SR Latch (Set-Reset Latch) - Basic memory element using cross-coupled gates"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="SR Latch")
        self.add_input("S", [BoolType()])  # Set
        self.add_input("R", [BoolType()])  # Reset
        # State is stored in node.values
        self.add_output("Q", [BoolType()])  # Output
        self.add_output("Q_bar", [BoolType()])  # Inverted output
        self._update_socket_positions()
        # Initialize state
        self.values["Q"] = TypedValue(False, BoolType())
        self.values["Q_bar"] = TypedValue(True, BoolType())

    def compute(self):
        error, set_val, reset_val = self.get_inputs_safely(0, 1, defaults=[False, False])
        if error:
            self.values["Q"] = error
            self.values["Q_bar"] = error
            return
        
        # Both Set and Reset high is invalid state
        if set_val and reset_val:
            # Invalid state - latch remains in current state
            pass
        elif set_val:
            self.values["Q"] = TypedValue(True, BoolType())
            self.values["Q_bar"] = TypedValue(False, BoolType())
        elif reset_val:
            self.values["Q"] = TypedValue(False, BoolType())
            self.values["Q_bar"] = TypedValue(True, BoolType())
        # Otherwise state remains unchanged (latch behavior)

    def generate_code(self, indent_level, variable_map):
        """Generate SR Latch code"""
        s_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        r_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        q_var = f"sr_latch_q_{id(self)}"
        q_bar_var = f"sr_latch_q_bar_{id(self)}"
        
        variable_map[id(self)] = q_var
        indent = "    " * indent_level
        code = f"""{indent}# SR Latch (Set-Reset)
{indent}if {s_var} and {r_var}:
{indent}    pass  # Invalid state
{indent}elif {s_var}:
{indent}    {q_var}, {q_bar_var} = True, False
{indent}elif {r_var}:
{indent}    {q_var}, {q_bar_var} = False, True"""
        return code


class DLatchNode(Node):
    """D Latch (Data Latch) with enable signal - Level-triggered memory element"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="D Latch")
        self.add_input("D", [BoolType()])  # Data input
        self.add_input("Enable", [BoolType()])  # Enable/Gate signal
        self.add_output("Q", [BoolType()])  # Output
        self.add_output("Q_bar", [BoolType()])  # Inverted output
        self._update_socket_positions()
        self.values["Q"] = TypedValue(False, BoolType())
        self.values["Q_bar"] = TypedValue(True, BoolType())

    def compute(self):
        error, d_val, enable_val = self.get_inputs_safely(0, 1, defaults=[False, False])
        if error:
            self.values["Q"] = error
            self.values["Q_bar"] = error
            return
        
        if enable_val:
            self.values["Q"] = TypedValue(bool(d_val), BoolType())
            self.values["Q_bar"] = TypedValue(not bool(d_val), BoolType())
        # Otherwise state remains unchanged

    def generate_code(self, indent_level, variable_map):
        """Generate D Latch code"""
        d_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        en_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        q_var = f"d_latch_q_{id(self)}"
        q_bar_var = f"d_latch_q_bar_{id(self)}"
        
        variable_map[id(self)] = q_var
        indent = "    " * indent_level
        code = f"""{indent}# D Latch (Data Latch)
{indent}if {en_var}:
{indent}    {q_var} = {d_var}
{indent}    {q_bar_var} = not {d_var}"""
        return code


class DFlipFlopNode(Node):
    """D Flip-Flop - Edge-triggered memory element (simulated with clock_enable pattern)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="D Flip-Flop")
        self.add_input("D", [BoolType()])  # Data input
        self.add_input("Clock", [BoolType()])  # Clock signal
        self.add_output("Q", [BoolType()])  # Output
        self.add_output("Q_bar", [BoolType()])  # Inverted output
        self._update_socket_positions()
        self.values["Q"] = TypedValue(False, BoolType())
        self.values["Q_bar"] = TypedValue(True, BoolType())
        self._prev_clock = False

    def compute(self):
        error, d_val, clock_val = self.get_inputs_safely(0, 1, defaults=[False, False])
        if error:
            self.values["Q"] = error
            self.values["Q_bar"] = error
            return
        
        # Rising edge detection (0 -> 1 transition)
        if clock_val and not self._prev_clock:
            self.values["Q"] = TypedValue(bool(d_val), BoolType())
            self.values["Q_bar"] = TypedValue(not bool(d_val), BoolType())
        
        self._prev_clock = clock_val

    def generate_code(self, indent_level, variable_map):
        """Generate D Flip-Flop code"""
        d_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        clk_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        q_var = f"d_ff_q_{id(self)}"
        q_bar_var = f"d_ff_q_bar_{id(self)}"
        
        variable_map[id(self)] = q_var
        indent = "    " * indent_level
        code = f"""{indent}# D Flip-Flop (Rising Edge Triggered)
{indent}# Note: In actual simulation, rising edge detection required
{indent}{q_var} = {d_var}
{indent}{q_bar_var} = not {d_var}"""
        return code


class JKFlipFlopNode(Node):
    """JK Flip-Flop - More versatile flip-flop with toggle capability"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 130, 120, title="JK Flip-Flop")
        self.add_input("J", [BoolType()])  # Set input
        self.add_input("K", [BoolType()])  # Reset input
        self.add_input("Clock", [BoolType()])  # Clock signal
        self.add_output("Q", [BoolType()])  # Output
        self.add_output("Q_bar", [BoolType()])  # Inverted output
        self._update_socket_positions()
        self.values["Q"] = TypedValue(False, BoolType())
        self.values["Q_bar"] = TypedValue(True, BoolType())
        self._prev_clock = False

    def compute(self):
        error, j_val, k_val, clock_val = self.get_inputs_safely(0, 1, 2, defaults=[False, False, False])
        if error:
            self.values["Q"] = error
            self.values["Q_bar"] = error
            return
        
        # Rising edge detection
        if clock_val and not self._prev_clock:
            q_state = self.values["Q"].value if isinstance(self.values["Q"], TypedValue) else False
            
            if j_val and k_val:
                # Toggle on both high
                q_state = not q_state
            elif j_val:
                # Set
                q_state = True
            elif k_val:
                # Reset
                q_state = False
            # else: hold state if both low
            
            self.values["Q"] = TypedValue(q_state, BoolType())
            self.values["Q_bar"] = TypedValue(not q_state, BoolType())
        
        self._prev_clock = clock_val

    def generate_code(self, indent_level, variable_map):
        """Generate JK Flip-Flop code"""
        j_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        k_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        clk_var = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        q_var = f"jk_ff_q_{id(self)}"
        q_bar_var = f"jk_ff_q_bar_{id(self)}"
        
        variable_map[id(self)] = q_var
        indent = "    " * indent_level
        code = f"""{indent}# JK Flip-Flop (Rising Edge Triggered)
{indent}if {j_var} and {k_var}:
{indent}    {q_var} = not {q_var}  # Toggle
{indent}elif {j_var}:
{indent}    {q_var} = True  # Set
{indent}elif {k_var}:
{indent}    {q_var} = False  # Reset
{indent}# else: hold state
{indent}{q_bar_var} = not {q_var}"""
        return code


class TFlipFlopNode(Node):
    """T Flip-Flop (Toggle Flip-Flop) - Toggles output when T is high"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="T Flip-Flop")
        self.add_input("T", [BoolType()])  # Toggle input
        self.add_input("Clock", [BoolType()])  # Clock signal
        self.add_output("Q", [BoolType()])  # Output
        self.add_output("Q_bar", [BoolType()])  # Inverted output
        self._update_socket_positions()
        self.values["Q"] = TypedValue(False, BoolType())
        self.values["Q_bar"] = TypedValue(True, BoolType())
        self._prev_clock = False

    def compute(self):
        error, t_val, clock_val = self.get_inputs_safely(0, 1, defaults=[False, False])
        if error:
            self.values["Q"] = error
            self.values["Q_bar"] = error
            return
        
        # Rising edge detection
        if clock_val and not self._prev_clock:
            if t_val:
                q_state = not (self.values["Q"].value if isinstance(self.values["Q"], TypedValue) else False)
                self.values["Q"] = TypedValue(q_state, BoolType())
                self.values["Q_bar"] = TypedValue(not q_state, BoolType())
        
        self._prev_clock = clock_val

    def generate_code(self, indent_level, variable_map):
        """Generate T Flip-Flop code"""
        t_var = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        clk_var = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        q_var = f"t_ff_q_{id(self)}"
        q_bar_var = f"t_ff_q_bar_{id(self)}"
        
        variable_map[id(self)] = q_var
        indent = "    " * indent_level
        code = f"""{indent}# T Flip-Flop (Toggle)
{indent}if {t_var}:
{indent}    {q_var} = not {q_var}
{indent}{q_bar_var} = not {q_var}"""
        return code


# ============================================================================
# SHIFT REGISTERS
# ============================================================================

class ShiftRegister4BitNode(Node):
    """4-bit Shift Register - Shift data left or right"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 140, title="Shift Register 4-bit")
        self.add_input("SerialIn", [BoolType()])  # Serial input
        self.add_input("ShiftEnable", [BoolType()])  # Enable shifting
        self.add_input("ShiftLeft", [BoolType()])  # Direction: True=left, False=right
        self.add_input("Clock", [BoolType()])  # Clock signal
        self.add_output("Q0", [BoolType()])  # Bit 0
        self.add_output("Q1", [BoolType()])  # Bit 1
        self.add_output("Q2", [BoolType()])  # Bit 2
        self.add_output("Q3", [BoolType()])  # Bit 3
        self.add_output("SerialOut", [BoolType()])  # Serial output
        self._update_socket_positions()
        # Initialize 4-bit register (stored as list of bools)
        self.register = [False, False, False, False]
        self._prev_clock = False

    def compute(self):
        error, serial_in, shift_en, shift_left, clock_val = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[False, False, False, False]
        )
        if error:
            self.values["Q0"] = error
            return
        
        # Rising edge detection
        if clock_val and not self._prev_clock:
            if shift_en:
                if shift_left:
                    # Shift left: drop MSB, new LSB is serial_in
                    self.register = self.register[1:] + [serial_in]
                else:
                    # Shift right: drop LSB, new MSB is serial_in
                    self.register = [serial_in] + self.register[:-1]
        
        # Output all bits
        self.values["Q0"] = TypedValue(self.register[0], BoolType())
        self.values["Q1"] = TypedValue(self.register[1], BoolType())
        self.values["Q2"] = TypedValue(self.register[2], BoolType())
        self.values["Q3"] = TypedValue(self.register[3], BoolType())
        self.values["SerialOut"] = TypedValue(self.register[3], BoolType())
        
        self._prev_clock = clock_val

    def generate_code(self, indent_level, variable_map):
        """Generate shift register code"""
        ser_in = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        shift_en = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        shift_left = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        register_var = f"shift_reg_4bit_{id(self)}"
        
        variable_map[id(self)] = register_var
        indent = "    " * indent_level
        code = f"""{indent}# 4-bit Shift Register
{indent}{register_var} = [False, False, False, False]
{indent}if {shift_en}:
{indent}    if {shift_left}:
{indent}        {register_var} = {register_var}[1:] + [{ser_in}]
{indent}    else:
{indent}        {register_var} = [{ser_in}] + {register_var}[:-1]"""
        return code


class ShiftRegister8BitNode(Node):
    """8-bit Shift Register - Shift data with 8 outputs"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 180, title="Shift Register 8-bit")
        self.add_input("SerialIn", [BoolType()])
        self.add_input("ShiftEnable", [BoolType()])
        self.add_input("ShiftLeft", [BoolType()])
        self.add_input("Clock", [BoolType()])
        self.add_input("ParallelLoad", [BoolType()])
        self.add_input("ParallelData", [ArrayType()])  # 8-element array
        
        for i in range(8):
            self.add_output(f"Q{i}", [BoolType()])
        self.add_output("SerialOut", [BoolType()])
        self._update_socket_positions()
        
        self.register = [False] * 8
        self._prev_clock = False

    def compute(self):
        error, ser_in, shift_en, shift_left, clock_val, parallel_load, parallel_data = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, defaults=[False, False, False, False, False, []]
        )
        if error:
            self.values["Q0"] = error
            return
        
        # Rising edge detection
        if clock_val and not self._prev_clock:
            if parallel_load and isinstance(parallel_data, list):
                # Load parallel data
                self.register = [bool(x) for x in parallel_data[:8]]
            elif shift_en:
                if shift_left:
                    self.register = self.register[1:] + [ser_in]
                else:
                    self.register = [ser_in] + self.register[:-1]
        
        # Output all bits
        for i in range(8):
            self.values[f"Q{i}"] = TypedValue(self.register[i], BoolType())
        self.values["SerialOut"] = TypedValue(self.register[7], BoolType())
        
        self._prev_clock = clock_val

    def generate_code(self, indent_level, variable_map):
        """Generate 8-bit shift register code"""
        ser_in = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        shift_en = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        shift_left = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        parallel_load = variable_map.get(self.input_sockets[4].get('connected_to'), "False")
        parallel_data = variable_map.get(self.input_sockets[5].get('connected_to'), "[]")
        register_var = f"shift_reg_8bit_{id(self)}"
        
        variable_map[id(self)] = register_var
        indent = "    " * indent_level
        code = f"""{indent}# 8-bit Shift Register
{indent}{register_var} = [False] * 8
{indent}if {parallel_load}:
{indent}    {register_var} = {parallel_data}[:8]
{indent}elif {shift_en}:
{indent}    if {shift_left}:
{indent}        {register_var} = {register_var}[1:] + [{ser_in}]
{indent}    else:
{indent}        {register_var} = [{ser_in}] + {register_var}[:-1]"""
        return code


# ============================================================================
# MULTIPLEXERS AND DECODERS
# ============================================================================

class Multiplexer2to1Node(Node):
    """2-to-1 Multiplexer (2 inputs, 1 output, 1 select line)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Mux 2-to-1")
        self.add_input("In0", [BoolType()])
        self.add_input("In1", [BoolType()])
        self.add_input("Select", [BoolType()])  # 0->In0, 1->In1
        self.add_output("Out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, in0, in1, sel = self.get_inputs_safely(0, 1, 2, defaults=[False, False, False])
        if error:
            self.values["Out"] = error
            return
        
        out = in1 if sel else in0
        self.values["Out"] = TypedValue(out, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate 2-to-1 mux code"""
        in0 = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        in1 = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        sel = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        out_var = f"mux_2to1_out_{id(self)}"
        
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        code = f"""{indent}# 2-to-1 Multiplexer
{indent}{out_var} = {in1} if {sel} else {in0}"""
        return code


class Multiplexer4to1Node(Node):
    """4-to-1 Multiplexer (4 inputs, 1 output, 2 select lines)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 140, title="Mux 4-to-1")
        self.add_input("In0", [BoolType()])
        self.add_input("In1", [BoolType()])
        self.add_input("In2", [BoolType()])
        self.add_input("In3", [BoolType()])
        self.add_input("Sel0", [BoolType()])  # LSB of select
        self.add_input("Sel1", [BoolType()])  # MSB of select
        self.add_output("Out", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, in0, in1, in2, in3, sel0, sel1 = self.get_inputs_safely(
            0, 1, 2, 3, 4, 5, defaults=[False, False, False, False, False, False]
        )
        if error:
            self.values["Out"] = error
            return
        
        # Convert selects to index
        index = (sel1 << 1) | sel0
        inputs = [in0, in1, in2, in3]
        self.values["Out"] = TypedValue(inputs[index], BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate 4-to-1 mux code"""
        in0 = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        in1 = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        in2 = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        in3 = variable_map.get(self.input_sockets[3].get('connected_to'), "False")
        sel0 = variable_map.get(self.input_sockets[4].get('connected_to'), "False")
        sel1 = variable_map.get(self.input_sockets[5].get('connected_to'), "False")
        out_var = f"mux_4to1_out_{id(self)}"
        
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        code = f"""{indent}# 4-to-1 Multiplexer
{indent}inputs = [{in0}, {in1}, {in2}, {in3}]
{indent}index = ({sel1} << 1) | {sel0}
{indent}{out_var} = inputs[index]"""
        return code


class Decoder2to4Node(Node):
    """2-to-4 Decoder (2 select lines -> 4 outputs)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 120, title="Decoder 2-to-4")
        self.add_input("Sel0", [BoolType()])  # LSB
        self.add_input("Sel1", [BoolType()])  # MSB
        for i in range(4):
            self.add_output(f"Out{i}", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, sel0, sel1 = self.get_inputs_safely(0, 1, defaults=[False, False])
        if error:
            self.values["Out0"] = error
            return
        
        # Decode
        index = (sel1 << 1) | sel0
        for i in range(4):
            self.values[f"Out{i}"] = TypedValue(i == index, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate 2-to-4 decoder code"""
        sel0 = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        sel1 = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        out_var = f"decoder_2to4_{id(self)}"
        
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        code = f"""{indent}# 2-to-4 Decoder
{indent}index = ({sel1} << 1) | {sel0}
{indent}outputs = [i == index for i in range(4)]
{indent}for i, val in enumerate(outputs):
{indent}    print(f'Out{{i}}: {{val}}')"""
        return code


class Decoder3to8Node(Node):
    """3-to-8 Decoder (3 select lines -> 8 outputs)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 160, title="Decoder 3-to-8")
        self.add_input("Sel0", [BoolType()])
        self.add_input("Sel1", [BoolType()])
        self.add_input("Sel2", [BoolType()])
        for i in range(8):
            self.add_output(f"Out{i}", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, sel0, sel1, sel2 = self.get_inputs_safely(0, 1, 2, defaults=[False, False, False])
        if error:
            self.values["Out0"] = error
            return
        
        # Decode
        index = (sel2 << 2) | (sel1 << 1) | sel0
        for i in range(8):
            self.values[f"Out{i}"] = TypedValue(i == index, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate 3-to-8 decoder code"""
        sel0 = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        sel1 = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        sel2 = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        out_var = f"decoder_3to8_{id(self)}"
        
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        code = f"""{indent}# 3-to-8 Decoder
{indent}index = ({sel2} << 2) | ({sel1} << 1) | {sel0}
{indent}outputs = [i == index for i in range(8)]"""
        return code


# ============================================================================
# ADDERS AND ARITHMETIC
# ============================================================================

class HalfAdderNode(Node):
    """Half Adder (1-bit + 1-bit -> Sum + Carry, no carry-in)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Half Adder")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_output("Sum", [BoolType()])  # XOR
        self.add_output("Carry", [BoolType()])  # AND
        self._update_socket_positions()

    def compute(self):
        error, a, b = self.get_inputs_safely(0, 1, defaults=[False, False])
        if error:
            self.values["Sum"] = error
            self.values["Carry"] = error
            return
        
        sum_out = bool(a) ^ bool(b)
        carry_out = bool(a) and bool(b)
        
        self.values["Sum"] = TypedValue(sum_out, BoolType())
        self.values["Carry"] = TypedValue(carry_out, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate half adder code"""
        a = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        b = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        sum_var = f"half_add_sum_{id(self)}"
        carry_var = f"half_add_carry_{id(self)}"
        
        variable_map[id(self)] = sum_var
        indent = "    " * indent_level
        code = f"""{indent}# Half Adder
{indent}{sum_var} = {a} ^ {b}
{indent}{carry_var} = {a} and {b}"""
        return code


class FullAdderNode(Node):
    """Full Adder (2 bits + carry-in -> Sum + Carry-out)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 120, title="Full Adder")
        self.add_input("A", [BoolType()])
        self.add_input("B", [BoolType()])
        self.add_input("CarryIn", [BoolType()])
        self.add_output("Sum", [BoolType()])
        self.add_output("CarryOut", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, a, b, cin = self.get_inputs_safely(0, 1, 2, defaults=[False, False, False])
        if error:
            self.values["Sum"] = error
            self.values["CarryOut"] = error
            return
        
        sum_out = bool(a) ^ bool(b) ^ bool(cin)
        carry_out = (bool(a) and bool(b)) or (bool(cin) and (bool(a) ^ bool(b)))
        
        self.values["Sum"] = TypedValue(sum_out, BoolType())
        self.values["CarryOut"] = TypedValue(carry_out, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate full adder code"""
        a = variable_map.get(self.input_sockets[0].get('connected_to'), "False")
        b = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        cin = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        sum_var = f"full_add_sum_{id(self)}"
        cout_var = f"full_add_cout_{id(self)}"
        
        variable_map[id(self)] = sum_var
        indent = "    " * indent_level
        code = f"""{indent}# Full Adder
{indent}{sum_var} = {a} ^ {b} ^ {cin}
{indent}{cout_var} = ({a} and {b}) or ({cin} and ({a} ^ {b}))"""
        return code


class RippleCarryAdder4BitNode(Node):
    """4-bit Ripple Carry Adder"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 140, title="Adder 4-bit")
        # Inputs: two 4-bit numbers + carry-in
        self.add_input("A", [ArrayType()])  # 4-bit array
        self.add_input("B", [ArrayType()])  # 4-bit array
        self.add_input("CarryIn", [BoolType()])
        
        # Outputs: 4-bit sum + carry-out
        for i in range(4):
            self.add_output(f"Sum{i}", [BoolType()])
        self.add_output("CarryOut", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, a, b, cin = self.get_inputs_safely(0, 1, 2, defaults=[[], [], False])
        if error:
            self.values["Sum0"] = error
            return
        
        # Ensure arrays are at least 4 elements
        a = list(a) + [False] * 4
        b = list(b) + [False] * 4
        
        result = []
        carry = cin
        
        # Process each bit
        for i in range(4):
            bit_a = bool(a[i])
            bit_b = bool(b[i])
            sum_bit = bit_a ^ bit_b ^ carry
            carry = (bit_a and bit_b) or (carry and (bit_a ^ bit_b))
            result.append(sum_bit)
        
        for i in range(4):
            self.values[f"Sum{i}"] = TypedValue(result[i], BoolType())
        self.values["CarryOut"] = TypedValue(carry, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate 4-bit adder code"""
        a = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        b = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        cin = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        result_var = f"adder_4bit_{id(self)}"
        
        variable_map[id(self)] = result_var
        indent = "    " * indent_level
        code = f"""{indent}# 4-bit Ripple Carry Adder
{indent}result = []
{indent}carry = {cin}
{indent}for i in range(4):
{indent}    bit_a = {a}[i] if i < len({a}) else False
{indent}    bit_b = {b}[i] if i < len({b}) else False
{indent}    sum_bit = bit_a ^ bit_b ^ carry
{indent}    carry = (bit_a and bit_b) or (carry and (bit_a ^ bit_b))
{indent}    result.append(sum_bit)
{indent}{result_var} = result"""
        return code


# ============================================================================
# COUNTERS
# ============================================================================

class BinaryCounter4BitNode(Node):
    """4-bit Binary Counter - Counts on clock pulses"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 140, title="Counter 4-bit")
        self.add_input("Clock", [BoolType()])
        self.add_input("Enable", [BoolType()])
        self.add_input("Reset", [BoolType()])
        self.add_input("Load", [BoolType()])
        self.add_input("LoadValue", [ArrayType()])  # Pre-load value
        
        for i in range(4):
            self.add_output(f"Q{i}", [BoolType()])
        self.add_output("Overflow", [BoolType()])
        self._update_socket_positions()
        
        self.count = 0
        self._prev_clock = False

    def compute(self):
        error, clock, enable, reset, load, load_val = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[False, False, False, False, []]
        )
        if error:
            self.values["Q0"] = error
            return
        
        # Reset takes priority
        if reset:
            self.count = 0
        elif clock and not self._prev_clock:
            if load and isinstance(load_val, list):
                # Convert array to binary number
                self.count = 0
                for i, bit in enumerate(load_val[:4]):
                    if bit:
                        self.count |= (1 << i)
            elif enable:
                self.count = (self.count + 1) % 16
        
        # Output count as 4 bits
        for i in range(4):
            self.values[f"Q{i}"] = TypedValue(bool((self.count >> i) & 1), BoolType())
        
        # Overflow when count wraps
        self.values["Overflow"] = TypedValue(self.count == 0 and enable and clock, BoolType())
        
        self._prev_clock = clock

    def generate_code(self, indent_level, variable_map):
        """Generate 4-bit counter code"""
        enable = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        reset = variable_map.get(self.input_sockets[2].get('connected_to'), "False")
        counter_var = f"counter_4bit_{id(self)}"
        
        variable_map[id(self)] = counter_var
        indent = "    " * indent_level
        code = f"""{indent}# 4-bit Binary Counter
{indent}if {reset}:
{indent}    {counter_var} = 0
{indent}elif {enable}:
{indent}    {counter_var} = ({counter_var} + 1) % 16"""
        return code


class ModuloNCounterNode(Node):
    """Modulo-N Counter - Counts from 0 to N-1"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 120, title="Counter Mod-N")
        self.add_input("Clock", [BoolType()])
        self.add_input("Enable", [BoolType()])
        self.add_input("Modulus", [IntType()])  # N value
        self.add_input("Reset", [BoolType()])
        
        self.add_output("Count", [IntType()])
        self.add_output("Overflow", [BoolType()])
        self._update_socket_positions()
        
        self.count = 0
        self._prev_clock = False

    def compute(self):
        error, clock, enable, modulus, reset = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[False, False, 10, False]
        )
        if error:
            self.values["Count"] = error
            return
        
        modulus = max(1, int(modulus))  # Ensure modulus >= 1
        
        if reset:
            self.count = 0
        elif clock and not self._prev_clock:
            if enable:
                self.count = (self.count + 1) % modulus
        
        self.values["Count"] = TypedValue(self.count, IntType())
        self.values["Overflow"] = TypedValue(self.count == 0 and enable, BoolType())
        
        self._prev_clock = clock

    def generate_code(self, indent_level, variable_map):
        """Generate modulo-N counter code"""
        enable = variable_map.get(self.input_sockets[1].get('connected_to'), "False")
        modulus = variable_map.get(self.input_sockets[2].get('connected_to'), "10")
        reset = variable_map.get(self.input_sockets[3].get('connected_to'), "False")
        counter_var = f"counter_modn_{id(self)}"
        
        variable_map[id(self)] = counter_var
        indent = "    " * indent_level
        code = f"""{indent}# Modulo-N Counter
{indent}if {reset}:
{indent}    {counter_var} = 0
{indent}elif {enable}:
{indent}    {counter_var} = ({counter_var} + 1) % {modulus}"""
        return code


# ============================================================================
# MISCELLANEOUS LOGIC COMPONENTS
# ============================================================================

class PriorityEncoderNode(Node):
    """Priority Encoder - Outputs index of highest priority active input"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 180, title="Priority Encoder")
        # 8 inputs with highest index having priority
        for i in range(8):
            self.add_input(f"In{i}", [BoolType()])
        
        self.add_output("Output", [IntType()])  # Index of active input
        self.add_output("Valid", [BoolType()])  # True if any input active
        self._update_socket_positions()

    def compute(self):
        error, *inputs = self.get_inputs_safely(*range(8), defaults=[False]*8)
        if error:
            self.values["Output"] = error
            return
        
        # Find highest priority active input (highest index)
        active_index = -1
        for i in range(7, -1, -1):
            if inputs[i]:
                active_index = i
                break
        
        self.values["Output"] = TypedValue(active_index, IntType())
        self.values["Valid"] = TypedValue(active_index >= 0, BoolType())

    def generate_code(self, indent_level, variable_map):
        """Generate priority encoder code"""
        inputs = [variable_map.get(self.input_sockets[i].get('connected_to'), "False") 
                  for i in range(8)]
        output_var = f"priority_enc_{id(self)}"
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        code = f"""{indent}# Priority Encoder (8 inputs)
{indent}inputs = [{', '.join(inputs)}]
{indent}active_index = -1
{indent}for i in range(7, -1, -1):
{indent}    if inputs[i]:
{indent}        active_index = i
{indent}        break
{indent}{output_var} = active_index"""
        return code


class ClockDividerNode(Node):
    """Clock Divider - Divides clock frequency by N"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 100, title="Clock Divider")
        self.add_input("Clock", [BoolType()])
        self.add_input("DivisorPower", [IntType()])  # Divide by 2^n
        
        self.add_output("DividedClock", [BoolType()])
        self._update_socket_positions()
        
        self.counter = 0
        self._prev_clock = False

    def compute(self):
        error, clock, divisor = self.get_inputs_safely(0, 1, defaults=[False, 1])
        if error:
            self.values["DividedClock"] = error
            return
        
        divisor = max(0, int(divisor))
        divisor_val = 2 ** divisor
        
        if clock and not self._prev_clock:
            self.counter = (self.counter + 1) % divisor_val
        
        output = self.counter < (divisor_val // 2)
        self.values["DividedClock"] = TypedValue(output, BoolType())
        
        self._prev_clock = clock

    def generate_code(self, indent_level, variable_map):
        """Generate clock divider code"""
        divisor = variable_map.get(self.input_sockets[1].get('connected_to'), "1")
        output_var = f"clock_div_{id(self)}"
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        code = f"""{indent}# Clock Divider
{indent}divisor_val = 2 ** {divisor}
{indent}# Outputs pulse every divisor_val cycles"""
        return code
