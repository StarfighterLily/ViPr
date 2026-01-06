import re
from nodes.base import Node
from type_system import StringType, TypedValue, AnyType, IntType, ArrayType, BoolType


class RegexMatchNode(Node):
    """Node for checking if a pattern matches a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Match")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_output("matches", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["matches"] = error
            return
        try:
            result = bool(re.match(val_pattern, str(val_str)))
            self.set_output_safely("matches", result, BoolType())
        except re.error as e:
            self.values["matches"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for match result."""
        return "regex_match_result"
    
    def get_code_comment(self):
        """Generate comment describing the regex match operation."""
        return "Check if pattern matches string"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = bool(re.match(pattern, string))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = bool(re.match({pattern_var}, str({str_var})))"


class RegexSearchNode(Node):
    """Node for searching for a pattern in a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Search")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_output("found", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["found"] = error
            return
        try:
            result = bool(re.search(val_pattern, str(val_str)))
            self.set_output_safely("found", result, BoolType())
        except re.error as e:
            self.values["found"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for search result."""
        return "regex_search_result"
    
    def get_code_comment(self):
        """Generate comment describing the regex search operation."""
        return "Search for pattern in string"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = bool(re.search(pattern, string))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = bool(re.search({pattern_var}, str({str_var})))"


class RegexFindAllNode(Node):
    """Node for finding all matches of a pattern in a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Find All")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_output("matches", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["matches"] = error
            return
        try:
            result = re.findall(val_pattern, str(val_str))
            self.set_output_safely("matches", result, ArrayType())
        except re.error as e:
            self.values["matches"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for find all result."""
        return "regex_matches"
    
    def get_code_comment(self):
        """Generate comment describing the regex find all operation."""
        return "Find all pattern matches"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = re.findall(pattern, string)"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = re.findall({pattern_var}, str({str_var}))"


class RegexReplaceNode(Node):
    """Node for replacing pattern matches in a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Replace")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_input("Replacement", [StringType(), AnyType()])
        self.add_output("result", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern, val_replacement = self.get_inputs_safely(
            0, 1, 2, defaults=["", "", ""]
        )
        if error:
            self.values["result"] = error
            return
        try:
            result = re.sub(val_pattern, str(val_replacement), str(val_str))
            self.set_output_safely("result", result, StringType())
        except re.error as e:
            self.values["result"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for replace result."""
        return "regex_replaced"
    
    def get_code_comment(self):
        """Generate comment describing the regex replace operation."""
        return "Replace pattern matches"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = re.sub(pattern, replacement, string)"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        replacement_var = variable_map.get(self.input_sockets[2].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = re.sub({pattern_var}, str({replacement_var}), str({str_var}))"


class RegexSplitNode(Node):
    """Node for splitting a string by a regex pattern"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Split")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_output("parts", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["parts"] = error
            return
        try:
            result = re.split(val_pattern, str(val_str))
            self.set_output_safely("parts", result, ArrayType())
        except re.error as e:
            self.values["parts"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for split result."""
        return "regex_split_parts"
    
    def get_code_comment(self):
        """Generate comment describing the regex split operation."""
        return "Split string by pattern"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = re.split(pattern, string)"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = re.split({pattern_var}, str({str_var}))"


class RegexExtractNode(Node):
    """Node for extracting matched group from a pattern"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Extract")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_input("Group", [IntType(), AnyType()])
        self.add_output("extracted", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern, val_group = self.get_inputs_safely(
            0, 1, 2, defaults=["", "", 0]
        )
        if error:
            self.values["extracted"] = error
            return
        try:
            match = re.search(val_pattern, str(val_str))
            if match:
                result = match.group(int(val_group))
                self.set_output_safely("extracted", result, StringType())
            else:
                self.set_output_safely("extracted", "", StringType())
        except (re.error, IndexError) as e:
            self.values["extracted"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for extract result."""
        return "regex_extracted"
    
    def get_code_comment(self):
        """Generate comment describing the regex extract operation."""
        return "Extract matched group"

    def generate_code(self, indent_level, variable_map):
        """Generate code for extracting a regex group"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        group_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n"
        code += f"{indent}_match = re.search({pattern_var}, str({str_var}))\n"
        code += f"{indent}{output_var} = _match.group(int({group_var})) if _match else ''"
        return code


class RegexValidateNode(Node):
    """Node for validating if a string fully matches a pattern"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Validate")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_output("valid", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["valid"] = error
            return
        try:
            result = bool(re.fullmatch(val_pattern, str(val_str)))
            self.set_output_safely("valid", result, BoolType())
        except re.error as e:
            self.values["valid"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for validate result."""
        return "regex_is_valid"
    
    def get_code_comment(self):
        """Generate comment describing the regex validate operation."""
        return "Validate string against pattern"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = bool(re.fullmatch(pattern, string))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = bool(re.fullmatch({pattern_var}, str({str_var})))"


class RegexCountNode(Node):
    """Node for counting occurrences of a pattern in a string"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 50, title="Regex Count")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_output("count", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, val_str, val_pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["count"] = error
            return
        try:
            result = len(re.findall(val_pattern, str(val_str)))
            self.set_output_safely("count", result, IntType())
        except re.error as e:
            self.values["count"] = TypedValue(f"Regex error: {e}", StringType())

    def get_code_variable_name(self):
        """Generate semantic variable name for count result."""
        return "regex_count"
    
    def get_code_comment(self):
        """Generate comment describing the regex count operation."""
        return "Count pattern occurrences"

    def generate_code(self, indent_level, variable_map):
        """Generate code: result = len(re.findall(pattern, string))"""
        str_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = len(re.findall({pattern_var}, str({str_var})))"
