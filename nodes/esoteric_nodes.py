"""
Esoteric Programming Language Nodes

Implements nodes for executing and debugging esoteric programming languages,
starting with Brainfuck.
"""
from nodes.base import Node
from type_system import (
    IntType, StringType, ArrayType, TypedValue, create_error_value
)


class BrainfuckInterpreterNode(Node):
    """Execute Brainfuck code with optional input
    
    Brainfuck is an esoteric programming language with 8 commands:
    > : Move pointer right
    < : Move pointer left
    + : Increment value at pointer
    - : Decrement value at pointer
    . : Output value at pointer as ASCII character
    , : Read input character and store at pointer
    [ : Jump past matching ] if value at pointer is 0
    ] : Jump back to matching [ if value at pointer is nonzero
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="Brainfuck Interpreter")
        self.add_input("code", [StringType()])
        self.add_input("input", [StringType()])
        self.add_output("output", [StringType()])
        self.add_output("tape", [ArrayType()])
        self.add_output("error", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, code, input_str = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["output"] = error
            self.values["tape"] = error
            self.values["error"] = error
            return
        
        try:
            output, tape, error_msg = self._execute_brainfuck(code, input_str)
            self.set_output_safely("output", output, StringType())
            self.set_output_safely("tape", tape, ArrayType())
            if error_msg:
                self.set_output_safely("error", error_msg, StringType())
            else:
                self.set_output_safely("error", "", StringType())
        except Exception as e:
            error_val = create_error_value(f"Brainfuck execution error: {str(e)}", self)
            self.values["output"] = error_val
            self.values["tape"] = error_val
            self.values["error"] = error_val
    
    def _execute_brainfuck(self, code, input_str, max_steps=1000000):
        """Execute Brainfuck code and return output, tape state, and error message"""
        tape = [0] * 30000  # Standard tape size
        ptr = 0
        output = []
        input_idx = 0
        code_ptr = 0
        steps = 0
        
        # Build jump table for brackets
        jump_table = {}
        bracket_stack = []
        for i, char in enumerate(code):
            if char == '[':
                bracket_stack.append(i)
            elif char == ']':
                if not bracket_stack:
                    return "", tape[:100], "Unmatched ] bracket"
                left = bracket_stack.pop()
                jump_table[left] = i
                jump_table[i] = left
        
        if bracket_stack:
            return "", tape[:100], "Unmatched [ bracket"
        
        # Execute
        while code_ptr < len(code):
            if steps >= max_steps:
                return "".join(output), tape[:100], f"Execution exceeded {max_steps} steps"
            
            cmd = code[code_ptr]
            
            if cmd == '>':
                ptr += 1
                if ptr >= len(tape):
                    return "".join(output), tape[:100], "Pointer moved beyond tape end"
            elif cmd == '<':
                ptr -= 1
                if ptr < 0:
                    return "".join(output), tape[:100], "Pointer moved before tape start"
            elif cmd == '+':
                tape[ptr] = (tape[ptr] + 1) % 256
            elif cmd == '-':
                tape[ptr] = (tape[ptr] - 1) % 256
            elif cmd == '.':
                # Filter null characters to prevent pygame rendering errors
                char = chr(tape[ptr])
                if char != '\0':
                    output.append(char)
            elif cmd == ',':
                if input_idx < len(input_str):
                    tape[ptr] = ord(input_str[input_idx])
                    input_idx += 1
                else:
                    tape[ptr] = 0  # EOF
            elif cmd == '[':
                if tape[ptr] == 0:
                    code_ptr = jump_table[code_ptr]
            elif cmd == ']':
                if tape[ptr] != 0:
                    code_ptr = jump_table[code_ptr]
            
            code_ptr += 1
            steps += 1
        
        return "".join(output), tape[:100], ""
    
    def get_code_variable_name(self):
        return "bf_output"
    
    def generate_code(self, indent_level, variable_map):
        """Generate Python code for Brainfuck execution"""
        code_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        input_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        tape_var = f"{output_var}_tape"
        error_var = f"{output_var}_error"
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Generate the Brainfuck interpreter function
        code = f"""{indent}def _execute_brainfuck(code, input_str, max_steps=1000000):
{indent}    tape = [0] * 30000
{indent}    ptr = 0
{indent}    output = []
{indent}    input_idx = 0
{indent}    code_ptr = 0
{indent}    steps = 0
{indent}    
{indent}    # Build jump table
{indent}    jump_table = {{}}
{indent}    bracket_stack = []
{indent}    for i, char in enumerate(code):
{indent}        if char == '[':
{indent}            bracket_stack.append(i)
{indent}        elif char == ']':
{indent}            if not bracket_stack:
{indent}                return "", tape[:100], "Unmatched ] bracket"
{indent}            left = bracket_stack.pop()
{indent}            jump_table[left] = i
{indent}            jump_table[i] = left
{indent}    
{indent}    if bracket_stack:
{indent}        return "", tape[:100], "Unmatched [ bracket"
{indent}    
{indent}    # Execute
{indent}    while code_ptr < len(code):
{indent}        if steps >= max_steps:
{indent}            return "".join(output), tape[:100], f"Execution exceeded {{max_steps}} steps"
{indent}        
{indent}        cmd = code[code_ptr]
{indent}        
{indent}        if cmd == '>':
{indent}            ptr += 1
{indent}            if ptr >= len(tape):
{indent}                return "".join(output), tape[:100], "Pointer moved beyond tape end"
{indent}        elif cmd == '<':
{indent}            ptr -= 1
{indent}            if ptr < 0:
{indent}                return "".join(output), tape[:100], "Pointer moved before tape start"
{indent}        elif cmd == '+':
{indent}            tape[ptr] = (tape[ptr] + 1) % 256
{indent}        elif cmd == '-':
{indent}            tape[ptr] = (tape[ptr] - 1) % 256
{indent}        elif cmd == '.':
{indent}            char = chr(tape[ptr])
{indent}            if char != '\\0':
{indent}                output.append(char)
{indent}        elif cmd == ',':
{indent}            if input_idx < len(input_str):
{indent}                tape[ptr] = ord(input_str[input_idx])
{indent}                input_idx += 1
{indent}            else:
{indent}                tape[ptr] = 0
{indent}        elif cmd == '[':
{indent}            if tape[ptr] == 0:
{indent}                code_ptr = jump_table[code_ptr]
{indent}        elif cmd == ']':
{indent}            if tape[ptr] != 0:
{indent}                code_ptr = jump_table[code_ptr]
{indent}        
{indent}        code_ptr += 1
{indent}        steps += 1
{indent}    
{indent}    return "".join(output), tape[:100], ""
{indent}
{indent}{output_var}, {tape_var}, {error_var} = _execute_brainfuck({code_var}, {input_var})"""
        
        return code


class BrainfuckValidateNode(Node):
    """Validate Brainfuck code for syntax errors"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="BF Validate")
        self.add_input("code", [StringType()])
        self.add_output("valid", [IntType()])  # 1 if valid, 0 if invalid
        self.add_output("error", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, code = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["valid"] = error
            self.values["error"] = error
            return
        
        # Check for balanced brackets
        bracket_stack = []
        for i, char in enumerate(code):
            if char == '[':
                bracket_stack.append(i)
            elif char == ']':
                if not bracket_stack:
                    self.set_output_safely("valid", 0, IntType())
                    self.set_output_safely("error", f"Unmatched ] at position {i}", StringType())
                    return
                bracket_stack.pop()
        
        if bracket_stack:
            pos = bracket_stack[0]
            self.set_output_safely("valid", 0, IntType())
            self.set_output_safely("error", f"Unmatched [ at position {pos}", StringType())
        else:
            self.set_output_safely("valid", 1, IntType())
            self.set_output_safely("error", "", StringType())
    
    def get_code_variable_name(self):
        return "bf_valid"
    
    def generate_code(self, indent_level, variable_map):
        code_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        error_var = f"{output_var}_error"
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return f"""{indent}# Validate Brainfuck code
{indent}bracket_stack = []
{indent}{error_var} = ""
{indent}for i, char in enumerate({code_var}):
{indent}    if char == '[':
{indent}        bracket_stack.append(i)
{indent}    elif char == ']':
{indent}        if not bracket_stack:
{indent}            {error_var} = f"Unmatched ] at position {{i}}"
{indent}            break
{indent}        bracket_stack.pop()
{indent}if not {error_var} and bracket_stack:
{indent}    {error_var} = f"Unmatched [ at position {{bracket_stack[0]}}"
{indent}{output_var} = 1 if not {error_var} else 0"""


class BrainfuckOptimizeNode(Node):
    """Optimize Brainfuck code by removing comments and redundant operations"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="BF Optimize")
        self.add_input("code", [StringType()])
        self.add_output("optimized", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, code = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["optimized"] = error
            return
        
        # Filter to only valid BF commands
        valid_commands = set('><+-.,[]')
        filtered = ''.join(c for c in code if c in valid_commands)
        
        # Simple optimizations
        optimized = filtered
        # Remove consecutive +- or -+ sequences that cancel out
        while '+-' in optimized or '-+' in optimized:
            optimized = optimized.replace('+-', '').replace('-+', '')
        # Remove consecutive <> or >< sequences that cancel out
        while '<>' in optimized or '><' in optimized:
            optimized = optimized.replace('<>', '').replace('><', '')
        
        # Remove empty loops []
        while '[]' in optimized:
            optimized = optimized.replace('[]', '')
        
        self.set_output_safely("optimized", optimized, StringType())
    
    def get_code_variable_name(self):
        return "bf_optimized"
    
    def generate_code(self, indent_level, variable_map):
        code_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return f"""{indent}# Optimize Brainfuck code
{indent}valid_commands = set('><+-.,[]')
{indent}{output_var} = ''.join(c for c in {code_var} if c in valid_commands)
{indent}while '+-' in {output_var} or '-+' in {output_var}:
{indent}    {output_var} = {output_var}.replace('+-', '').replace('-+', '')
{indent}while '<>' in {output_var} or '><' in {output_var}:
{indent}    {output_var} = {output_var}.replace('<>', '').replace('><', '')
{indent}while '[]' in {output_var}:
{indent}    {output_var} = {output_var}.replace('[]', '')"""


class BrainfuckHelloWorldNode(Node):
    """Generate Hello World program in Brainfuck"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 60, title="BF Hello World")
        self.add_output("code", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        # Classic Hello World in Brainfuck
        hello_world = (
            "++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>"
            "---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++."
        )
        self.set_output_safely("code", hello_world, StringType())
    
    def get_code_variable_name(self):
        return "bf_hello_world"
    
    def generate_code(self, indent_level, variable_map):
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return f'{indent}{output_var} = "++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++."'


class BrainfuckNumberToBFNode(Node):
    """Convert a number (0-255) to Brainfuck code that sets the current cell to that value"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="Number to BF")
        self.add_input("number", [IntType()])
        self.add_output("code", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, num = self.get_inputs_safely(0, defaults=[0])
        if error:
            self.values["code"] = error
            return
        
        # Clamp to byte range
        num = max(0, min(255, num))
        
        # Simple approach: just use + commands
        # More optimal: find factors for loop-based generation
        if num == 0:
            code = ""
        elif num <= 10:
            code = "+" * num
        else:
            # Try to find good factors for loop optimization
            best_code = "+" * num
            for factor in range(2, int(num ** 0.5) + 1):
                if num % factor == 0:
                    quotient = num // factor
                    loop_code = "+" * factor + "[>" + "+" * quotient + "<-]>"
                    if len(loop_code) < len(best_code):
                        best_code = loop_code
            code = best_code
        
        self.set_output_safely("code", code, StringType())
    
    def get_code_variable_name(self):
        return "bf_num_code"
    
    def generate_code(self, indent_level, variable_map):
        num_var = variable_map.get(self.input_sockets[0].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return f"""{indent}# Convert number to Brainfuck code
{indent}_num = max(0, min(255, {num_var}))
{indent}if _num == 0:
{indent}    {output_var} = ""
{indent}elif _num <= 10:
{indent}    {output_var} = "+" * _num
{indent}else:
{indent}    best_code = "+" * _num
{indent}    for factor in range(2, int(_num ** 0.5) + 1):
{indent}        if _num % factor == 0:
{indent}            quotient = _num // factor
{indent}            loop_code = "+" * factor + "[>" + "+" * quotient + "<-]>"
{indent}            if len(loop_code) < len(best_code):
{indent}                best_code = loop_code
{indent}    {output_var} = best_code"""


class BrainfuckStringToBFNode(Node):
    """Convert a string to Brainfuck code that outputs that string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 80, title="String to BF")
        self.add_input("string", [StringType()])
        self.add_output("code", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, text = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["code"] = error
            return
        
        # Convert each character to its ASCII value and generate BF code
        code_parts = []
        current_value = 0
        
        for char in text:
            target = ord(char)
            diff = target - current_value
            
            if diff > 0:
                code_parts.append("+" * diff)
            elif diff < 0:
                code_parts.append("-" * abs(diff))
            
            code_parts.append(".")
            current_value = target
        
        code = "".join(code_parts)
        self.set_output_safely("code", code, StringType())
    
    def get_code_variable_name(self):
        return "bf_string_code"
    
    def generate_code(self, indent_level, variable_map):
        string_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        output_var = self.get_code_variable_name()
        
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return f"""{indent}# Convert string to Brainfuck code
{indent}code_parts = []
{indent}current_value = 0
{indent}for char in {string_var}:
{indent}    target = ord(char)
{indent}    diff = target - current_value
{indent}    if diff > 0:
{indent}        code_parts.append("+" * diff)
{indent}    elif diff < 0:
{indent}        code_parts.append("-" * abs(diff))
{indent}    code_parts.append(".")
{indent}    current_value = target
{indent}{output_var} = "".join(code_parts)"""
