"""Turing Machine Simulator Nodes for Educational Purposes"""

import json
from nodes.base import Node
from type_system import StringType, ArrayType, BoolType, IntType, AnyType, TypedValue, create_error_value


class TuringMachineSimulator(Node):
    """
    A Turing Machine simulator node for educational purposes.
    
    Takes a tape (list of symbols), state transitions, and produces final state and tape.
    
    Input:
    - tape: List of symbols (strings) or string to be converted to tape
    - transitions: JSON string defining the state machine
      Format: {"q0": {"0": {"write": "1", "move": "R", "next": "q1"}, ...}, ...}
    - initial_state: Starting state (default "q0")
    - accept_states: List of accepting states (default ["q_accept"])
    - max_steps: Maximum iterations to prevent infinite loops (default 1000)
    
    Output:
    - tape: Final tape as list
    - state: Final state name
    - accepted: Boolean indicating if machine halted in accepting state
    - steps: Number of steps executed
    - trace: Execution trace (first 100 steps) as list of dicts
    
    The tape is bounded to prevent memory issues. Head starts at position 0.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 120, title="Turing Machine")
        self.add_input("tape", [ArrayType(), StringType()])
        self.add_input("transitions", [StringType()])
        self.add_input("initial_state", [StringType()])
        self.add_input("accept_states", [ArrayType()])
        self.add_input("max_steps", [IntType()])
        
        self.add_output("tape", [ArrayType()])
        self.add_output("state", [StringType()])
        self.add_output("accepted", [BoolType()])
        self.add_output("steps", [IntType()])
        self.add_output("trace", [ArrayType()])
        
        self._update_socket_positions()
    
    def compute(self):
        # Get all inputs with safe defaults
        error, tape_input, transitions_str, init_state, accept_states_input, max_steps = \
            self.get_inputs_safely(0, 1, 2, 3, 4, defaults=[
                [], "{}", "q0", ["q_accept"], 1000
            ])
        
        if error:
            self.values["tape"] = error
            self.values["state"] = error
            self.values["accepted"] = error
            self.values["steps"] = error
            self.values["trace"] = error
            return
        
        # Convert tape input to list if string
        if isinstance(tape_input, str):
            tape = list(tape_input)
        elif isinstance(tape_input, list):
            tape = [str(sym) for sym in tape_input]
        else:
            tape = []
        
        # Parse transitions JSON
        try:
            transitions = json.loads(transitions_str) if isinstance(transitions_str, str) else transitions_str
            if not isinstance(transitions, dict):
                self.values["tape"] = create_error_value("Transitions must be a JSON object", self)
                self.values["state"] = create_error_value("Invalid transitions", self)
                self.values["accepted"] = create_error_value("Invalid transitions", self)
                self.values["steps"] = create_error_value("Invalid transitions", self)
                self.values["trace"] = create_error_value("Invalid transitions", self)
                return
        except (json.JSONDecodeError, TypeError) as e:
            self.values["tape"] = create_error_value(f"JSON parse error: {str(e)}", self)
            self.values["state"] = create_error_value(f"JSON parse error: {str(e)}", self)
            self.values["accepted"] = create_error_value(f"JSON parse error: {str(e)}", self)
            self.values["steps"] = create_error_value(f"JSON parse error: {str(e)}", self)
            self.values["trace"] = create_error_value(f"JSON parse error: {str(e)}", self)
            return
        
        # Ensure accept_states is a list
        if not isinstance(accept_states_input, list):
            accept_states = [accept_states_input] if accept_states_input else ["q_accept"]
        else:
            accept_states = [str(s) for s in accept_states_input]
        
        # Validate max_steps
        max_steps = int(max_steps) if isinstance(max_steps, (int, float)) else 1000
        max_steps = max(1, min(max_steps, 100000))  # Bound between 1 and 100k
        
        # Run simulation
        final_tape, final_state, accepted, steps_taken, trace = self._simulate(
            tape, transitions, str(init_state), accept_states, max_steps
        )
        
        self.set_output_safely("tape", final_tape, ArrayType())
        self.set_output_safely("state", final_state, StringType())
        self.set_output_safely("accepted", accepted, BoolType())
        self.set_output_safely("steps", steps_taken, IntType())
        self.set_output_safely("trace", trace, ArrayType())
    
    def _simulate(self, tape, transitions, initial_state, accept_states, max_steps):
        """
        Simulate the Turing machine.
        
        Returns: (final_tape, final_state, accepted, steps_taken, trace)
        """
        # Ensure tape has room to expand (add blanks)
        tape = list(tape) if tape else ["_"]
        head_pos = 0
        current_state = initial_state
        steps_taken = 0
        trace = []
        
        # Tape size limits
        max_tape_size = 10000
        left_expansions = 0
        max_left_expansions = 1000
        
        while steps_taken < max_steps:
            # Record trace (limit to 100 entries)
            if len(trace) < 100:
                trace.append({
                    "step": steps_taken,
                    "state": current_state,
                    "head_pos": head_pos,
                    "tape": tape[:50],  # Limit tape display to first 50 symbols
                    "symbol": tape[head_pos] if head_pos < len(tape) else "_"
                })
            
            # Check if in accepting state
            if current_state in accept_states:
                return tape, current_state, True, steps_taken, trace
            
            # Check if state exists in transitions
            if current_state not in transitions:
                return tape, current_state, False, steps_taken, trace
            
            # Read current symbol
            if head_pos >= len(tape):
                current_symbol = "_"
            else:
                current_symbol = str(tape[head_pos])
            
            # Check if symbol has transition
            state_transitions = transitions[current_state]
            if current_symbol not in state_transitions:
                # No transition for this symbol - halt (reject)
                return tape, current_state, False, steps_taken, trace
            
            # Get transition
            transition = state_transitions[current_symbol]
            
            # Validate transition format
            if not isinstance(transition, dict):
                return tape, current_state, False, steps_taken, trace
            
            write_symbol = str(transition.get("write", current_symbol))
            move = str(transition.get("move", "R")).upper()
            next_state = str(transition.get("next", current_state))
            
            # Write symbol
            if head_pos >= len(tape):
                # Expand tape with blanks
                tape.extend(["_"] * (head_pos - len(tape) + 1))
            tape[head_pos] = write_symbol
            
            # Move head
            if move == "R":
                head_pos += 1
            elif move == "L":
                head_pos -= 1
                # Expand tape leftward if needed
                if head_pos < 0:
                    if left_expansions >= max_left_expansions:
                        return tape, next_state, False, steps_taken, trace
                    tape.insert(0, "_")
                    head_pos = 0
                    left_expansions += 1
            elif move == "S":  # Stay
                pass
            
            # Check tape size
            if len(tape) > max_tape_size:
                return tape, next_state, False, steps_taken, trace
            
            current_state = next_state
            steps_taken += 1
        
        # Exceeded max steps - reject
        return tape, current_state, False, steps_taken, trace
    
    def get_code_variable_name(self):
        return "turing_result"
    
    def get_code_comment(self):
        return "Turing Machine Simulation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for Turing Machine simulator"""
        indent = "    " * indent_level
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        tape_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        trans_var = variable_map.get(self.input_sockets[1].get('connected_to'), '"{}"')
        init_var = variable_map.get(self.input_sockets[2].get('connected_to'), '"q0"')
        accept_var = variable_map.get(self.input_sockets[3].get('connected_to'), '["q_accept"]')
        max_steps_var = variable_map.get(self.input_sockets[4].get('connected_to'), "1000")
        
        code = f"""{indent}# {self.get_code_comment()}
{indent}def simulate_turing(tape, trans, init, accept, max_s):
{indent}    tape = list(tape) if isinstance(tape, str) else tape
{indent}    head = 0
{indent}    state = init
{indent}    steps = 0
{indent}    import json
{indent}    trans = json.loads(trans) if isinstance(trans, str) else trans
{indent}    while steps < max_s:
{indent}        if state in accept:
{indent}            return {{'tape': tape, 'state': state, 'accepted': True, 'steps': steps}}
{indent}        if state not in trans:
{indent}            return {{'tape': tape, 'state': state, 'accepted': False, 'steps': steps}}
{indent}        sym = tape[head] if head < len(tape) else '_'
{indent}        if sym not in trans[state]:
{indent}            return {{'tape': tape, 'state': state, 'accepted': False, 'steps': steps}}
{indent}        tr = trans[state][sym]
{indent}        if head >= len(tape):
{indent}            tape.extend(['_'] * (head - len(tape) + 1))
{indent}        tape[head] = str(tr.get('write', sym))
{indent}        move = str(tr.get('move', 'R')).upper()
{indent}        if move == 'R': head += 1
{indent}        elif move == 'L': head = max(0, head - 1)
{indent}        state = str(tr.get('next', state))
{indent}        steps += 1
{indent}    return {{'tape': tape, 'state': state, 'accepted': False, 'steps': steps}}
{indent}{output_var} = simulate_turing({tape_var}, {trans_var}, {init_var}, {accept_var}, {max_steps_var})"""
        
        return code


class BinaryIncrementMachine(Node):
    """
    A simple Turing machine that increments a binary number.
    
    Input: Binary string or list (e.g., "101" or ['1','0','1'] for 5 in binary)
    Output: 
    - result: Incremented binary number as list
    - overflow: Boolean, True if overflow occurred
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 80, title="Binary Increment")
        self.add_input("binary", [StringType(), ArrayType()])
        self.add_output("result", [ArrayType()])
        self.add_output("overflow", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, binary_input = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            self.values["overflow"] = error
            return
        
        # Convert to list
        if isinstance(binary_input, str):
            tape = list(binary_input)
        elif isinstance(binary_input, list):
            tape = [str(b) for b in binary_input]
        else:
            tape = []
        
        # Run binary increment machine
        result_tape, overflow = self._increment_binary(tape)
        
        self.set_output_safely("result", result_tape, ArrayType())
        self.set_output_safely("overflow", overflow, BoolType())
    
    def _increment_binary(self, tape):
        """
        Simulate Turing machine that increments binary number.
        Transitions from right to left, carrying bit as needed.
        """
        tape = list(tape) if tape else ["0"]
        head_pos = len(tape) - 1  # Start at rightmost
        carry = 1
        max_steps = len(tape) + 10
        step = 0
        
        while step < max_steps and carry and head_pos >= 0:
            sym = tape[head_pos]
            
            if sym == "0":
                tape[head_pos] = "1"
                carry = 0
            elif sym == "1":
                tape[head_pos] = "0"
                carry = 1
            
            head_pos -= 1
            step += 1
        
        overflow = carry == 1
        if overflow:
            tape.insert(0, "1")
        
        return tape, overflow
    
    def get_code_variable_name(self):
        return "binary_increment_result"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for binary increment"""
        indent = "    " * indent_level
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        binary_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"0"')
        
        code = f"""{indent}# Binary Increment Turing Machine
{indent}binary_tape = list({binary_var})
{indent}head = len(binary_tape) - 1
{indent}carry = 1
{indent}while carry and head >= 0:
{indent}    if binary_tape[head] == '0':
{indent}        binary_tape[head] = '1'
{indent}        carry = 0
{indent}    else:
{indent}        binary_tape[head] = '0'
{indent}    head -= 1
{indent}if carry:
{indent}    binary_tape.insert(0, '1')
{indent}{output_var} = binary_tape"""
        
        return code


class PalindromeCheckerMachine(Node):
    """
    A Turing machine that checks if a string is a palindrome.
    
    Input: String or list of symbols
    Output:
    - is_palindrome: Boolean result
    - trace: Execution trace
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 80, title="Palindrome Checker")
        self.add_input("input", [StringType(), ArrayType()])
        self.add_output("is_palindrome", [BoolType()])
        self.add_output("trace", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, input_val = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["is_palindrome"] = error
            self.values["trace"] = error
            return
        
        # Convert to list
        if isinstance(input_val, str):
            symbols = list(input_val)
        elif isinstance(input_val, list):
            symbols = [str(s) for s in input_val]
        else:
            symbols = []
        
        is_pal, trace = self._check_palindrome(symbols)
        
        self.set_output_safely("is_palindrome", is_pal, BoolType())
        self.set_output_safely("trace", trace, ArrayType())
    
    def _check_palindrome(self, symbols):
        """
        Check palindrome by comparing outer symbols moving inward.
        """
        tape = [str(s) for s in symbols]
        trace = []
        left_head = 0
        right_head = len(tape) - 1
        step = 0
        max_steps = len(tape)
        
        while left_head < right_head and step < max_steps:
            left_sym = tape[left_head]
            right_sym = tape[right_head]
            
            trace.append({
                "step": step,
                "left_pos": left_head,
                "right_pos": right_head,
                "left_sym": left_sym,
                "right_sym": right_sym,
                "match": left_sym == right_sym
            })
            
            if left_sym != right_sym:
                return False, trace
            
            left_head += 1
            right_head -= 1
            step += 1
        
        trace.append({
            "step": step,
            "result": "accepted",
            "is_palindrome": True
        })
        
        return True, trace
    
    def get_code_variable_name(self):
        return "palindrome_check"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for palindrome checker"""
        indent = "    " * indent_level
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        
        code = f"""{indent}# Palindrome Checker Turing Machine
{indent}tape = list({input_var})
{indent}left = 0
{indent}right = len(tape) - 1
{indent}{output_var} = True
{indent}while left < right:
{indent}    if tape[left] != tape[right]:
{indent}        {output_var} = False
{indent}        break
{indent}    left += 1
{indent}    right -= 1"""
        
        return code
