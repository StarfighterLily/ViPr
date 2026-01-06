from nodes.base import Node
from type_system import StringType, TypedValue, AnyType, IntType, ArrayType, BoolType


class ConcatNode(Node):
    """Node for string concatenation operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Concatenate")
        self.add_input("A", [StringType()])
        self.add_input("B", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a) + str(val_b)
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for concatenation result."""
        return "concatenated_string"
    
    def get_code_comment(self):
        """Generate comment describing the concatenation operation."""
        return "String concatenation"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str1 + str2"""
        input_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        input_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{output_var} = str({input_a_var}) + str({input_b_var})"
        
        return code

class SubstrNode(Node):
    """Node for substring extraction operation
       subtring(A, B, C) extracts a substring from string A starting at index B
       with length C. If C is omitted, extracts to the end of the string.
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Substring")
        self.add_input("A", [StringType()])
        self.add_input("B", [IntType()])
        self.add_input("C", [IntType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b, val_c = self.get_inputs_safely(0, 1, 2, defaults=["", 0, None])
        if error:
            self.values["new_string"] = error
            return
        if val_c is not None:
            result = str(val_a)[val_b:val_b+val_c]
        else:
            result = str(val_a)[val_b:]
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for substring result."""
        return "substring_result"
    
    def get_code_comment(self):
        """Generate comment describing the substring operation."""
        return "Extract substring"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s)[start:start+length] or str(s)[start:]"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        start_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        length_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var})[{start_var}:{start_var}+{length_var}] if {length_var} is not None else str({str_var})[{start_var}:]"

class StrlenNode(Node):
    """Node for string length operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Length")
        self.add_input("A", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["new_string"] = error
            return
        result = str(len(val_a))
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for string length result."""
        return "string_length"
    
    def get_code_comment(self):
        """Generate comment describing the string length operation."""
        return "Get string length"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(len(s))"""
        return self._generate_function_call("len", indent_level, variable_map, 0)

class StrUpperNode(Node):
    """Node for string uppercase operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Uppercase")
        self.add_input("A", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).upper()
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for uppercase result."""
        return "uppercase_string"
    
    def get_code_comment(self):
        """Generate comment describing the uppercase operation."""
        return "Convert to uppercase"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).upper()"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({input_var}).upper()"

class StrLowerNode(Node):
    """Node for string lowercase operation"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Lowercase")
        self.add_input("A", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).lower()
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for lowercase result."""
        return "lowercase_string"
    
    def get_code_comment(self):
        """Generate comment describing the lowercase operation."""
        return "Convert to lowercase"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).lower()"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({input_var}).lower()"

class StartswithNode(Node):
    """Node for checking string prefixes"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Starts With")
        self.add_input("A", [StringType()])
        self.add_input("Prefix", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_prefix = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).startswith(str(val_prefix))
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for startswith result."""
        return "startswith_result"
    
    def get_code_comment(self):
        """Generate comment describing the startswith operation."""
        return "Check if string starts with prefix"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).startswith(str(prefix))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        prefix_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var}).startswith(str({prefix_var}))"

class EndswithNode(Node):
    """Node for checking string postfixes"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Ends With")
        self.add_input("A", [StringType()])
        self.add_input("Postfix", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_postfix = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).endswith(str(val_postfix))
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for endswith result."""
        return "endswith_result"
    
    def get_code_comment(self):
        """Generate comment describing the endswith operation."""
        return "Check if string ends with postfix"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).endswith(str(postfix))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        postfix_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var}).endswith(str({postfix_var}))"

class TrimNode(Node):
    """Node for trimming whitespace from strings"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Trim")
        self.add_input("A", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).strip()
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for trim result."""
        return "trimmed_string"
    
    def get_code_comment(self):
        """Generate comment describing the trim operation."""
        return "Trim whitespace from string"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).strip()"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({input_var}).strip()"

class SplitNode(Node):
    """Node for splitting strings with delimiter into an array of strings"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Split")
        self.add_input("A", [StringType()])
        self.add_input("Delimiter", [StringType()])
        self.add_output("new_string", [ArrayType(StringType())])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_delimiter = self.get_inputs_safely(0, 1, defaults=["", " "])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).split(str(val_delimiter))
        self.set_output_safely("new_string", result, ArrayType(StringType()))

    def get_code_variable_name(self):
        """Generate semantic variable name for split result."""
        return "split_result"
    
    def get_code_comment(self):
        """Generate comment describing the split operation."""
        return "Split string by delimiter"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).split(str(delimiter))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        delim_var = variable_map.get(self.input_sockets[1].get('connected_to'), "' '")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var}).split(str({delim_var}))"

class JoinNode(Node):
    """Node for joining an array of strings into a single string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Join")
        self.add_input("A", [ArrayType(StringType())])
        self.add_input("Delimiter", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_delimiter = self.get_inputs_safely(0, 1, defaults=[[], ""])
        if error:
            self.values["new_string"] = error
            return
        result = val_delimiter.join(val_a)
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for join result."""
        return "joined_string"
    
    def get_code_comment(self):
        """Generate comment describing the join operation."""
        return "Join list of strings with delimiter"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = delimiter.join(list)"""
        list_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        delim_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {delim_var}.join({list_var})"

class ContainsNode(Node):
    """Node for substring existence checking operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Contains")
        self.add_input("A", [StringType()])
        self.add_input("B", [StringType()])
        self.add_output("exists", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["exists"] = error
            return
        result = str(val_b) in str(val_a)
        self.set_output_safely("exists", result, BoolType())

    def get_code_variable_name(self):
        """Generate semantic variable name for contains result."""
        return "contains_result"
    
    def get_code_comment(self):
        """Generate comment describing the contains operation."""
        return "Check if string contains substring"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = substr in string"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        substr_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({substr_var}) in str({str_var})"

class ReplaceNode(Node):
    """Node for substring replacement operation
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Replace")
        self.add_input("A", [StringType()])
        self.add_input("B", [StringType()])
        self.add_input("C", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_b, val_c = self.get_inputs_safely(0, 1, 2, defaults=["", "", ""])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a).replace(str(val_b), str(val_c))
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for replace result."""
        return "replaced_string"
    
    def get_code_comment(self):
        """Generate comment describing the replace operation."""
        return "Replace substring in string"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).replace(str(old), str(new))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        old_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        new_var = variable_map.get(self.input_sockets[2].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var}).replace(str({old_var}), str({new_var}))"

class ParseNumberNode(Node):
    """Node for extracting the first number from a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Parse Number")
        self.add_input("A", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        import re
        error, val_a = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["new_string"] = error
            return
        # Extract the first number (integer or float) from the string
        match = re.search(r'-?\d+\.?\d*', str(val_a))
        result = match.group(0) if match else ""
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for parse number result."""
        return "parsed_number"
    
    def get_code_comment(self):
        """Generate comment describing the parse number operation."""
        return "Extract first number from string"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = re.search(r'-?\\d+\\.?\\d*', str(s)).group(0) if match else ''"""
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import re\n"
        code += f"{indent}_match_{output_var} = re.search(r'-?\\d+\\.?\\d*', str({input_var}))\n"
        code += f"{indent}{output_var} = _match_{output_var}.group(0) if _match_{output_var} else ''"
        return code

class PadLeftNode(Node):
    """Node for padding a string to the left with a character"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Pad Left")
        self.add_input("A", [StringType()])
        self.add_input("Length", [IntType()])
        self.add_input("Char", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_length, val_char = self.get_inputs_safely(0, 1, 2, defaults=["", 0, " "])
        if error:
            self.values["new_string"] = error
            return
        pad_char = str(val_char)[0] if val_char else " "
        result = str(val_a).rjust(val_length, pad_char)
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for pad left result."""
        return "padded_left_string"
    
    def get_code_comment(self):
        """Generate comment describing the pad left operation."""
        return "Pad string to left"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).rjust(length, char)"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        length_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        char_var = variable_map.get(self.input_sockets[2].get('connected_to'), "' '")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}_pad_char_{output_var} = str({char_var})[0] if {char_var} else ' '\n"
        code += f"{indent}{output_var} = str({str_var}).rjust({length_var}, _pad_char_{output_var})"
        return code

class PadRightNode(Node):
    """Node for padding a string to the right with a character"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Pad Right")
        self.add_input("A", [StringType()])
        self.add_input("Length", [IntType()])
        self.add_input("Char", [StringType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_length, val_char = self.get_inputs_safely(0, 1, 2, defaults=["", 0, " "])
        if error:
            self.values["new_string"] = error
            return
        pad_char = str(val_char)[0] if val_char else " "
        result = str(val_a).ljust(val_length, pad_char)
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for pad right result."""
        return "padded_right_string"
    
    def get_code_comment(self):
        """Generate comment describing the pad right operation."""
        return "Pad string to right"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s).ljust(length, char)"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        length_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        char_var = variable_map.get(self.input_sockets[2].get('connected_to'), "' '")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}_pad_char_{output_var} = str({char_var})[0] if {char_var} else ' '\n"
        code += f"{indent}{output_var} = str({str_var}).ljust({length_var}, _pad_char_{output_var})"
        return code

class RepeatNode(Node):
    """Node for repeating a string N times"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Repeat")
        self.add_input("A", [StringType()])
        self.add_input("Times", [IntType()])
        self.add_output("new_string", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_a, val_times = self.get_inputs_safely(0, 1, defaults=["", 0])
        if error:
            self.values["new_string"] = error
            return
        result = str(val_a) * max(0, val_times)
        self.set_output_safely("new_string", result, StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for repeat result."""
        return "repeated_string"
    
    def get_code_comment(self):
        """Generate comment describing the repeat operation."""
        return "Repeat string N times"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = str(s) * times"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        times_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var}) * max(0, {times_var})"


# ===== CATEGORY 4: ADVANCED STRING OPERATIONS =====

class IndexOfNode(Node):
    """Node to find the first position of a substring within a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Index Of")
        self.add_input("String", [StringType()])
        self.add_input("Substring", [StringType()])
        self.add_output("index", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_substr = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["index"] = error
            return
        try:
            result = str(val_str).index(str(val_substr))
        except ValueError:
            result = -1
        self.set_output_safely("index", result, IntType())

    def get_code_variable_name(self):
        return "index_of_result"
    
    def get_code_comment(self):
        return "Find first position of substring"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        substr_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = str({str_var}).index(str({substr_var}))\n"
        code += f"{indent}except ValueError:\n"
        code += f"{indent}    {output_var} = -1"
        return code


class LastIndexOfNode(Node):
    """Node to find the last position of a substring within a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Last Index Of")
        self.add_input("String", [StringType()])
        self.add_input("Substring", [StringType()])
        self.add_output("index", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_substr = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["index"] = error
            return
        try:
            result = str(val_str).rindex(str(val_substr))
        except ValueError:
            result = -1
        self.set_output_safely("index", result, IntType())

    def get_code_variable_name(self):
        return "last_index_of_result"
    
    def get_code_comment(self):
        return "Find last position of substring"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        substr_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = str({str_var}).rindex(str({substr_var}))\n"
        code += f"{indent}except ValueError:\n"
        code += f"{indent}    {output_var} = -1"
        return code


class ReverseStringNode(Node):
    """Node to reverse the character order of a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Reverse String")
        self.add_input("String", [StringType()])
        self.add_output("reversed", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["reversed"] = error
            return
        result = str(val_str)[::-1]
        self.set_output_safely("reversed", result, StringType())

    def get_code_variable_name(self):
        return "reversed_string"
    
    def get_code_comment(self):
        return "Reverse string character order"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var})[::-1]"


class SliceNode(Node):
    """Node for Python-style string slicing with negative indexing support"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="String Slice")
        self.add_input("String", [StringType()])
        self.add_input("Start", [IntType()])
        self.add_input("End", [IntType()])
        self.add_output("sliced", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_start, val_end = self.get_inputs_safely(0, 1, 2, defaults=["", 0, None])
        if error:
            self.values["sliced"] = error
            return
        s = str(val_str)
        if val_end is None:
            result = s[val_start:]
        else:
            result = s[val_start:val_end]
        self.set_output_safely("sliced", result, StringType())

    def get_code_variable_name(self):
        return "sliced_string"
    
    def get_code_comment(self):
        return "Slice string with Python-style indexing"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        start_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        end_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var})[{start_var}:{end_var}]"


class FormatStringNode(Node):
    """Node for printf-style string formatting"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 70, title="Format String")
        self.add_input("Format", [StringType()])
        self.add_input("Value", [AnyType()])
        self.add_output("formatted", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_format, val_value = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["formatted"] = error
            return
        try:
            result = str(val_format) % val_value
        except (TypeError, ValueError):
            # If formatting fails, try .format() style
            try:
                result = str(val_format).format(val_value)
            except:
                result = str(val_format)
        self.set_output_safely("formatted", result, StringType())

    def get_code_variable_name(self):
        return "formatted_string"
    
    def get_code_comment(self):
        return "Format string with value"

    def generate_code(self, indent_level, variable_map):
        format_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        value_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = str({format_var}) % {value_var}\n"
        code += f"{indent}except (TypeError, ValueError):\n"
        code += f"{indent}    try:\n"
        code += f"{indent}        {output_var} = str({format_var}).format({value_var})\n"
        code += f"{indent}    except:\n"
        code += f"{indent}        {output_var} = str({format_var})"
        return code


class CharCodeNode(Node):
    """Node to convert between character and Unicode code point"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Char Code")
        self.add_input("Input", [AnyType()])
        self.add_output("output", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, val_input = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["output"] = error
            return
        # If integer, convert to char; if string, convert to code
        if isinstance(val_input, int):
            result = chr(val_input)
        else:
            s = str(val_input)
            result = ord(s[0]) if s else 0
        self.set_output_safely("output", result, AnyType())

    def get_code_variable_name(self):
        return "char_code_result"
    
    def get_code_comment(self):
        return "Convert between character and code point"

    def generate_code(self, indent_level, variable_map):
        input_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}if isinstance({input_var}, int):\n"
        code += f"{indent}    {output_var} = chr({input_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    _s_{output_var} = str({input_var})\n"
        code += f"{indent}    {output_var} = ord(_s_{output_var}[0]) if _s_{output_var} else 0"
        return code


class TokenizeNode(Node):
    """Node to split string by multiple delimiters"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Tokenize")
        self.add_input("String", [StringType()])
        self.add_input("Delimiters", [StringType()])
        self.add_output("tokens", [ArrayType(StringType())])
        self._update_socket_positions()

    def compute(self):
        import re
        error, val_str, val_delims = self.get_inputs_safely(0, 1, defaults=["", " "])
        if error:
            self.values["tokens"] = error
            return
        # Create regex pattern from delimiters
        delims = str(val_delims)
        if delims:
            pattern = '[' + re.escape(delims) + ']+'
            result = re.split(pattern, str(val_str))
            result = [token for token in result if token]  # Remove empty strings
        else:
            result = [str(val_str)]
        self.set_output_safely("tokens", result, ArrayType(StringType()))

    def get_code_variable_name(self):
        return "tokens"
    
    def get_code_comment(self):
        return "Tokenize string by multiple delimiters"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        delims_var = variable_map.get(self.input_sockets[1].get('connected_to'), "' '")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import re\n"
        code += f"{indent}_delims_{output_var} = str({delims_var})\n"
        code += f"{indent}if _delims_{output_var}:\n"
        code += f"{indent}    _pattern_{output_var} = '[' + re.escape(_delims_{output_var}) + ']+'\n"
        code += f"{indent}    {output_var} = re.split(_pattern_{output_var}, str({str_var}))\n"
        code += f"{indent}    {output_var} = [token for token in {output_var} if token]\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = [str({str_var})]"
        return code


class CaseConvertNode(Node):
    """Node to convert between naming conventions (camelCase, snake_case, kebab-case)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 70, title="Case Convert")
        self.add_input("String", [StringType()])
        self.add_input("ToCase", [StringType()])  # "camel", "snake", "kebab", "pascal", "title"
        self.add_output("converted", [StringType()])
        self._update_socket_positions()

    def compute(self):
        import re
        error, val_str, val_case = self.get_inputs_safely(0, 1, defaults=["", "snake"])
        if error:
            self.values["converted"] = error
            return
        
        s = str(val_str)
        target_case = str(val_case).lower()
        
        # Convert to words first
        words = re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|\b)|[0-9]+', s)
        if not words:
            words = s.split()
        
        if target_case == "camel":
            result = words[0].lower() + ''.join(w.capitalize() for w in words[1:]) if words else ""
        elif target_case == "pascal":
            result = ''.join(w.capitalize() for w in words)
        elif target_case == "snake":
            result = '_'.join(w.lower() for w in words)
        elif target_case == "kebab":
            result = '-'.join(w.lower() for w in words)
        elif target_case == "title":
            result = ' '.join(w.capitalize() for w in words)
        else:
            result = s
        
        self.set_output_safely("converted", result, StringType())

    def get_code_variable_name(self):
        return "case_converted"
    
    def get_code_comment(self):
        return "Convert string case convention"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        case_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'snake'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import re\n"
        code += f"{indent}_s_{output_var} = str({str_var})\n"
        code += f"{indent}_target_case_{output_var} = str({case_var}).lower()\n"
        code += f"{indent}_words_{output_var} = re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|\\b)|[0-9]+', _s_{output_var})\n"
        code += f"{indent}if not _words_{output_var}:\n"
        code += f"{indent}    _words_{output_var} = _s_{output_var}.split()\n"
        code += f"{indent}if _target_case_{output_var} == 'camel':\n"
        code += f"{indent}    {output_var} = _words_{output_var}[0].lower() + ''.join(w.capitalize() for w in _words_{output_var}[1:]) if _words_{output_var} else ''\n"
        code += f"{indent}elif _target_case_{output_var} == 'pascal':\n"
        code += f"{indent}    {output_var} = ''.join(w.capitalize() for w in _words_{output_var})\n"
        code += f"{indent}elif _target_case_{output_var} == 'snake':\n"
        code += f"{indent}    {output_var} = '_'.join(w.lower() for w in _words_{output_var})\n"
        code += f"{indent}elif _target_case_{output_var} == 'kebab':\n"
        code += f"{indent}    {output_var} = '-'.join(w.lower() for w in _words_{output_var})\n"
        code += f"{indent}elif _target_case_{output_var} == 'title':\n"
        code += f"{indent}    {output_var} = ' '.join(w.capitalize() for w in _words_{output_var})\n"
        code += f"{indent}else:\n"
        code += f"{indent}    {output_var} = _s_{output_var}"
        return code


class CharCountNode(Node):
    """Node to count occurrences of a specific character in a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Char Count")
        self.add_input("String", [StringType()])
        self.add_input("Character", [StringType()])
        self.add_output("count", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_char = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["count"] = error
            return
        result = str(val_str).count(str(val_char))
        self.set_output_safely("count", result, IntType())

    def get_code_variable_name(self):
        return "char_count"
    
    def get_code_comment(self):
        return "Count character occurrences"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        char_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = str({str_var}).count(str({char_var}))"


class HTMLEncodeNode(Node):
    """Node to encode HTML special characters"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="HTML Encode")
        self.add_input("String", [StringType()])
        self.add_output("encoded", [StringType()])
        self._update_socket_positions()

    def compute(self):
        import html
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["encoded"] = error
            return
        result = html.escape(str(val_str))
        self.set_output_safely("encoded", result, StringType())

    def get_code_variable_name(self):
        return "html_encoded"
    
    def get_code_comment(self):
        return "HTML encode string"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}import html\n{indent}{output_var} = html.escape(str({str_var}))"


class HTMLDecodeNode(Node):
    """Node to decode HTML entities"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="HTML Decode")
        self.add_input("String", [StringType()])
        self.add_output("decoded", [StringType()])
        self._update_socket_positions()

    def compute(self):
        import html
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["decoded"] = error
            return
        result = html.unescape(str(val_str))
        self.set_output_safely("decoded", result, StringType())

    def get_code_variable_name(self):
        return "html_decoded"
    
    def get_code_comment(self):
        return "HTML decode string"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}import html\n{indent}{output_var} = html.unescape(str({str_var}))"


class URLEncodeNode(Node):
    """Node to URL encode (percent encode) a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="URL Encode")
        self.add_input("String", [StringType()])
        self.add_output("encoded", [StringType()])
        self._update_socket_positions()

    def compute(self):
        from urllib.parse import quote
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["encoded"] = error
            return
        result = quote(str(val_str))
        self.set_output_safely("encoded", result, StringType())

    def get_code_variable_name(self):
        return "url_encoded"
    
    def get_code_comment(self):
        return "URL encode string"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}from urllib.parse import quote\n{indent}{output_var} = quote(str({str_var}))"


class URLDecodeNode(Node):
    """Node to URL decode (percent decode) a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="URL Decode")
        self.add_input("String", [StringType()])
        self.add_output("decoded", [StringType()])
        self._update_socket_positions()

    def compute(self):
        from urllib.parse import unquote
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["decoded"] = error
            return
        result = unquote(str(val_str))
        self.set_output_safely("decoded", result, StringType())

    def get_code_variable_name(self):
        return "url_decoded"
    
    def get_code_comment(self):
        return "URL decode string"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}from urllib.parse import unquote\n{indent}{output_var} = unquote(str({str_var}))"


class Base64EncodeNode(Node):
    """Node to encode a string to Base64"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Base64 Encode")
        self.add_input("String", [StringType()])
        self.add_output("encoded", [StringType()])
        self._update_socket_positions()

    def compute(self):
        import base64
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["encoded"] = error
            return
        try:
            result = base64.b64encode(str(val_str).encode('utf-8')).decode('utf-8')
        except Exception as e:
            result = ""
        self.set_output_safely("encoded", result, StringType())

    def get_code_variable_name(self):
        return "base64_encoded"
    
    def get_code_comment(self):
        return "Base64 encode string"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import base64\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = base64.b64encode(str({str_var}).encode('utf-8')).decode('utf-8')\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code


class Base64DecodeNode(Node):
    """Node to decode a Base64 string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Base64 Decode")
        self.add_input("String", [StringType()])
        self.add_output("decoded", [StringType()])
        self._update_socket_positions()

    def compute(self):
        import base64
        error, val_str = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["decoded"] = error
            return
        try:
            result = base64.b64decode(str(val_str)).decode('utf-8')
        except Exception as e:
            result = ""
        self.set_output_safely("decoded", result, StringType())

    def get_code_variable_name(self):
        return "base64_decoded"
    
    def get_code_comment(self):
        return "Base64 decode string"

    def generate_code(self, indent_level, variable_map):
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}import base64\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = base64.b64decode(str({str_var})).decode('utf-8')\n"
        code += f"{indent}except Exception:\n"
        code += f"{indent}    {output_var} = ''"
        return code