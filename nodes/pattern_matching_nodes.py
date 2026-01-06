"""
Advanced Pattern Matching Nodes

Provides sophisticated pattern matching capabilities beyond basic regex:
- Fuzzy matching with tolerance for errors
- String similarity metrics (Levenshtein, Jaro-Winkler, etc.)
- Wildcard/glob pattern matching
- Template-based extraction
- Sequence pattern matching
"""

import re
from difflib import SequenceMatcher
from nodes.base import Node
from type_system import (
    StringType, TypedValue, AnyType, IntType, ArrayType, 
    BoolType, FloatType, DictType, ErrorType, create_error_value
)


def levenshtein_distance(s1, s2):
    """Calculate Levenshtein (edit) distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            # Cost of insertions, deletions, or substitutions
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def jaro_similarity(s1, s2):
    """Calculate Jaro similarity between two strings."""
    if s1 == s2:
        return 1.0
    
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0
    
    # Maximum distance for matches
    max_dist = max(len1, len2) // 2 - 1
    if max_dist < 1:
        max_dist = 1
    
    # Matched characters
    s1_matches = [False] * len1
    s2_matches = [False] * len2
    
    matches = 0
    transpositions = 0
    
    # Find matches
    for i in range(len1):
        start = max(0, i - max_dist)
        end = min(i + max_dist + 1, len2)
        
        for j in range(start, end):
            if s2_matches[j] or s1[i] != s2[j]:
                continue
            s1_matches[i] = True
            s2_matches[j] = True
            matches += 1
            break
    
    if matches == 0:
        return 0.0
    
    # Count transpositions
    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1
    
    return (matches / len1 + matches / len2 + 
            (matches - transpositions / 2) / matches) / 3.0


def jaro_winkler_similarity(s1, s2, scaling=0.1):
    """Calculate Jaro-Winkler similarity (Jaro with prefix bonus)."""
    jaro_sim = jaro_similarity(s1, s2)
    
    # Find length of common prefix (up to 4 chars)
    prefix = 0
    for i in range(min(len(s1), len(s2), 4)):
        if s1[i] == s2[i]:
            prefix += 1
        else:
            break
    
    return jaro_sim + prefix * scaling * (1 - jaro_sim)


class LevenshteinDistanceNode(Node):
    """Calculate edit distance between two strings."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 50, title="Levenshtein Distance")
        self.add_input("String 1", [StringType(), AnyType()])
        self.add_input("String 2", [StringType(), AnyType()])
        self.add_output("distance", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, s1, s2 = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["distance"] = error
            return
        
        s1_str = str(s1)
        s2_str = str(s2)
        distance = levenshtein_distance(s1_str, s2_str)
        self.set_output_safely("distance", distance, IntType())
    
    def get_code_variable_name(self):
        return "levenshtein_distance"
    
    def get_code_comment(self):
        return "Calculate edit distance between strings"
    
    def generate_code(self, indent_level, variable_map):
        s1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        s2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        # Include the helper function
        helper = """def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

"""
        return (f"{helper}{indent}# {self.get_code_comment()}\n"
                f"{indent}{output_var} = levenshtein_distance(str({s1_var}), str({s2_var}))")


class SimilarityScoreNode(Node):
    """Calculate similarity score between two strings using various algorithms."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Similarity Score")
        self.add_input("String 1", [StringType(), AnyType()])
        self.add_input("String 2", [StringType(), AnyType()])
        self.add_input("Method", [StringType()])  # "ratio", "jaro", "jaro_winkler"
        self.add_output("score", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, s1, s2, method = self.get_inputs_safely(0, 1, 2, defaults=["", "", "ratio"])
        if error:
            self.values["score"] = error
            return
        
        s1_str = str(s1)
        s2_str = str(s2)
        method_str = str(method).lower()
        
        try:
            if method_str == "ratio":
                # Python's SequenceMatcher ratio
                score = SequenceMatcher(None, s1_str, s2_str).ratio()
            elif method_str == "jaro":
                score = jaro_similarity(s1_str, s2_str)
            elif method_str == "jaro_winkler":
                score = jaro_winkler_similarity(s1_str, s2_str)
            elif method_str == "levenshtein_normalized":
                # Normalized Levenshtein (1 - distance/max_length)
                max_len = max(len(s1_str), len(s2_str))
                if max_len == 0:
                    score = 1.0
                else:
                    dist = levenshtein_distance(s1_str, s2_str)
                    score = 1.0 - (dist / max_len)
            else:
                self.values["score"] = create_error_value(
                    f"Unknown method: {method_str}. Use 'ratio', 'jaro', 'jaro_winkler', or 'levenshtein_normalized'",
                    self
                )
                return
            
            self.set_output_safely("score", score, FloatType())
        except Exception as e:
            self.values["score"] = create_error_value(f"Similarity calculation error: {e}", self)
    
    def get_code_variable_name(self):
        return "similarity_score"
    
    def get_code_comment(self):
        return "Calculate string similarity score"
    
    def generate_code(self, indent_level, variable_map):
        s1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        s2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        method_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'ratio'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}from difflib import SequenceMatcher\n"
                f"{indent}{output_var} = SequenceMatcher(None, str({s1_var}), str({s2_var})).ratio()")


class FuzzyStringMatchNode(Node):
    """Match string against pattern with tolerance for errors."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Fuzzy Match")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])
        self.add_input("Threshold", [FloatType(), IntType()])  # 0.0-1.0
        self.add_output("matches", [BoolType()])
        self.add_output("score", [FloatType()])
        self._update_socket_positions()
    
    def compute(self):
        error, text, pattern, threshold = self.get_inputs_safely(0, 1, 2, defaults=["", "", 0.8])
        if error:
            self.values["matches"] = error
            self.values["score"] = error
            return
        
        text_str = str(text)
        pattern_str = str(pattern)
        threshold_val = float(threshold)
        
        # Use SequenceMatcher for fuzzy matching
        score = SequenceMatcher(None, text_str.lower(), pattern_str.lower()).ratio()
        matches = score >= threshold_val
        
        self.set_output_safely("matches", matches, BoolType())
        self.set_output_safely("score", score, FloatType())
    
    def get_code_variable_name(self):
        return "fuzzy_match_result"
    
    def get_code_comment(self):
        return "Fuzzy string matching with threshold"
    
    def generate_code(self, indent_level, variable_map):
        text_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        threshold_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0.8")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}from difflib import SequenceMatcher\n"
                f"{indent}{output_var}_score = SequenceMatcher(None, str({text_var}).lower(), str({pattern_var}).lower()).ratio()\n"
                f"{indent}{output_var} = {output_var}_score >= {threshold_var}")


class WildcardMatchNode(Node):
    """Match string against wildcard pattern (glob-style: * and ?)."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 50, title="Wildcard Match")
        self.add_input("String", [StringType(), AnyType()])
        self.add_input("Pattern", [StringType(), AnyType()])  # e.g., "*.txt", "file?.log"
        self.add_output("matches", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, text, pattern = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["matches"] = error
            return
        
        text_str = str(text)
        pattern_str = str(pattern)
        
        # Convert glob pattern to regex
        # Escape special regex chars except * and ?
        regex_pattern = re.escape(pattern_str)
        regex_pattern = regex_pattern.replace(r'\*', '.*').replace(r'\?', '.')
        regex_pattern = '^' + regex_pattern + '$'
        
        try:
            matches = bool(re.match(regex_pattern, text_str))
            self.set_output_safely("matches", matches, BoolType())
        except re.error as e:
            self.values["matches"] = create_error_value(f"Pattern error: {e}", self)
    
    def get_code_variable_name(self):
        return "wildcard_match_result"
    
    def get_code_comment(self):
        return "Wildcard pattern matching (glob-style)"
    
    def generate_code(self, indent_level, variable_map):
        text_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        pattern_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}import re\n"
                f"{indent}{output_var}_pattern = re.escape(str({pattern_var})).replace(r'\\*', '.*').replace(r'\\?', '.')\n"
                f"{indent}{output_var} = bool(re.match('^' + {output_var}_pattern + '$', str({text_var})))")


class TemplateExtractNode(Node):
    """Extract data from text using a template with placeholders."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Template Extract")
        self.add_input("Text", [StringType(), AnyType()])
        self.add_input("Template", [StringType(), AnyType()])  # e.g., "Hello {name}, you are {age} years old"
        self.add_output("matches", [BoolType()])
        self.add_output("data", [DictType()])
        self._update_socket_positions()
    
    def compute(self):
        error, text, template = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["matches"] = error
            self.values["data"] = error
            return
        
        text_str = str(text)
        template_str = str(template)
        
        # Convert template to regex pattern
        # Find all {name} placeholders
        placeholders = re.findall(r'\{(\w+)\}', template_str)
        
        if not placeholders:
            self.values["matches"] = create_error_value("Template has no placeholders", self)
            self.values["data"] = create_error_value("Template has no placeholders", self)
            return
        
        # Escape template and replace {name} with named capture groups
        # We need to look ahead to see what comes after each placeholder
        pattern = re.escape(template_str)
        
        # Process placeholders in reverse to avoid issues with overlapping replacements
        for placeholder in reversed(placeholders):
            escaped_placeholder = r'\{' + placeholder + r'\}'
            # Find what comes after this placeholder in the pattern
            placeholder_pos = pattern.find(escaped_placeholder)
            after_placeholder = pattern[placeholder_pos + len(escaped_placeholder):placeholder_pos + len(escaped_placeholder) + 10]
            
            # If there's a known delimiter after, use it; otherwise match up to it
            # Use [^delimiter]+ to match everything except the next delimiter
            if after_placeholder and after_placeholder[0] not in ['\\', '']:
                # Match everything except the next character
                next_char = after_placeholder[0]
                if next_char in '.+*?[]{}()^$|\\':
                    # If next char is special, match greedily until end or special pattern
                    capture_pattern = f'(?P<{placeholder}>.+)'
                else:
                    # Match everything except the next literal character
                    capture_pattern = f'(?P<{placeholder}>[^{re.escape(next_char)}]+)'
            else:
                # At end of pattern, match everything
                capture_pattern = f'(?P<{placeholder}>.+)'
            
            pattern = pattern.replace(escaped_placeholder, capture_pattern, 1)
        
        try:
            match = re.match(pattern, text_str)
            if match:
                data = match.groupdict()
                self.set_output_safely("matches", True, BoolType())
                self.set_output_safely("data", data, DictType())
            else:
                self.set_output_safely("matches", False, BoolType())
                self.set_output_safely("data", {}, DictType())
        except re.error as e:
            self.values["matches"] = create_error_value(f"Template pattern error: {e}", self)
            self.values["data"] = create_error_value(f"Template pattern error: {e}", self)
    
    def get_code_variable_name(self):
        return "template_extract_result"
    
    def get_code_comment(self):
        return "Extract data using template with placeholders"
    
    def generate_code(self, indent_level, variable_map):
        text_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        template_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}import re\n"
                f"{indent}{output_var}_placeholders = re.findall(r'\\{{(\\w+)\\}}', str({template_var}))\n"
                f"{indent}{output_var}_pattern = re.escape(str({template_var}))\n"
                f"{indent}for ph in {output_var}_placeholders:\n"
                f"{indent}    {output_var}_pattern = {output_var}_pattern.replace(r'\\{{' + ph + r'\\}}', f'(?P<{{ph}}>.+?)')\n"
                f"{indent}{output_var}_match = re.match({output_var}_pattern, str({text_var}))\n"
                f"{indent}{output_var} = {output_var}_match.groupdict() if {output_var}_match else {{}}")


class SequencePatternMatchNode(Node):
    """Match a sequence/array against a pattern with wildcards."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Sequence Pattern")
        self.add_input("Sequence", [ArrayType(), StringType()])
        self.add_input("Pattern", [ArrayType(), StringType()])  # Can contain "*" for any, "?" for wildcard
        self.add_output("matches", [BoolType()])
        self.add_output("groups", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, sequence, pattern = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["matches"] = error
            self.values["groups"] = error
            return
        
        # Convert to lists if strings
        if isinstance(sequence, str):
            seq = list(sequence)
        else:
            seq = list(sequence) if hasattr(sequence, '__iter__') else [sequence]
        
        if isinstance(pattern, str):
            pat = list(pattern)
        else:
            pat = list(pattern) if hasattr(pattern, '__iter__') else [pattern]
        
        # Match pattern
        matches, groups = self._match_pattern(seq, pat)
        
        self.set_output_safely("matches", matches, BoolType())
        self.set_output_safely("groups", groups, ArrayType())
    
    def _match_pattern(self, seq, pat):
        """Match sequence against pattern with wildcards."""
        if not pat:
            return len(seq) == 0, []
        
        if not seq:
            # Pattern can only match empty if all wildcards
            return all(str(p) == "*" for p in pat), []
        
        groups = []
        seq_idx = 0
        pat_idx = 0
        
        while seq_idx < len(seq) and pat_idx < len(pat):
            p = str(pat[pat_idx])
            
            if p == "*":
                # * matches zero or more elements
                # Try to match rest of pattern
                for i in range(seq_idx, len(seq) + 1):
                    sub_match, sub_groups = self._match_pattern(seq[i:], pat[pat_idx + 1:])
                    if sub_match:
                        groups.append(seq[seq_idx:i])
                        groups.extend(sub_groups)
                        return True, groups
                return False, []
            elif p == "?":
                # ? matches exactly one element
                groups.append(seq[seq_idx])
                seq_idx += 1
                pat_idx += 1
            else:
                # Literal match
                if str(seq[seq_idx]) == p:
                    seq_idx += 1
                    pat_idx += 1
                else:
                    return False, []
        
        # Check if we consumed both sequence and pattern
        if seq_idx == len(seq) and pat_idx == len(pat):
            return True, groups
        elif pat_idx < len(pat):
            # Remaining pattern must be all *
            return all(str(pat[i]) == "*" for i in range(pat_idx, len(pat))), groups
        else:
            return False, []
    
    def get_code_variable_name(self):
        return "sequence_pattern_result"
    
    def get_code_comment(self):
        return "Match sequence against pattern with wildcards"
    
    def generate_code(self, indent_level, variable_map):
        seq_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        pat_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}{output_var}_seq = list({seq_var}) if isinstance({seq_var}, str) else list({seq_var})\n"
                f"{indent}{output_var}_pat = list({pat_var}) if isinstance({pat_var}, str) else list({pat_var})\n"
                f"{indent}{output_var} = False  # Simplified pattern matching")


class ContainsPatternNode(Node):
    """Check if text contains any of multiple patterns."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Contains Pattern")
        self.add_input("Text", [StringType(), AnyType()])
        self.add_input("Patterns", [ArrayType()])  # Array of strings/patterns
        self.add_input("Case Sensitive", [BoolType()])
        self.add_output("found", [BoolType()])
        self.add_output("matched_pattern", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, text, patterns, case_sensitive = self.get_inputs_safely(0, 1, 2, defaults=["", [], True])
        if error:
            self.values["found"] = error
            self.values["matched_pattern"] = error
            return
        
        text_str = str(text)
        if not case_sensitive:
            text_str = text_str.lower()
        
        # Ensure patterns is a list
        if not isinstance(patterns, list):
            patterns = [patterns]
        
        found = False
        matched = ""
        
        for pattern in patterns:
            pattern_str = str(pattern)
            search_str = pattern_str if case_sensitive else pattern_str.lower()
            
            if search_str in text_str:
                found = True
                matched = pattern_str
                break
        
        self.set_output_safely("found", found, BoolType())
        self.set_output_safely("matched_pattern", matched, StringType())
    
    def get_code_variable_name(self):
        return "contains_pattern_result"
    
    def get_code_comment(self):
        return "Check if text contains any pattern"
    
    def generate_code(self, indent_level, variable_map):
        text_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        patterns_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        case_var = variable_map.get(self.input_sockets[2].get('connected_to'), "True")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}{output_var}_text = str({text_var}) if {case_var} else str({text_var}).lower()\n"
                f"{indent}{output_var} = any(str(p) if {case_var} else str(p).lower() in {output_var}_text for p in {patterns_var})")


class PatternReplaceNode(Node):
    """Replace patterns in text with substitutions."""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Pattern Replace")
        self.add_input("Text", [StringType(), AnyType()])
        self.add_input("Patterns", [ArrayType()])  # Array of patterns to find
        self.add_input("Replacements", [ArrayType()])  # Array of replacements
        self.add_output("result", [StringType()])
        self.add_output("count", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, text, patterns, replacements = self.get_inputs_safely(0, 1, 2, defaults=["", [], []])
        if error:
            self.values["result"] = error
            self.values["count"] = error
            return
        
        result = str(text)
        
        # Ensure lists
        if not isinstance(patterns, list):
            patterns = [patterns]
        if not isinstance(replacements, list):
            replacements = [replacements]
        
        count = 0
        for i, pattern in enumerate(patterns):
            replacement = replacements[i] if i < len(replacements) else ""
            pattern_str = str(pattern)
            replacement_str = str(replacement)
            
            # Count occurrences before replacement
            count += result.count(pattern_str)
            result = result.replace(pattern_str, replacement_str)
        
        self.set_output_safely("result", result, StringType())
        self.set_output_safely("count", count, IntType())
    
    def get_code_variable_name(self):
        return "pattern_replace_result"
    
    def get_code_comment(self):
        return "Replace patterns in text"
    
    def generate_code(self, indent_level, variable_map):
        text_var = variable_map.get(self.input_sockets[0].get('connected_to'), "''")
        patterns_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        replacements_var = variable_map.get(self.input_sockets[2].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        return (f"{indent}# {self.get_code_comment()}\n"
                f"{indent}{output_var} = str({text_var})\n"
                f"{indent}for i, p in enumerate({patterns_var}):\n"
                f"{indent}    r = {replacements_var}[i] if i < len({replacements_var}) else ''\n"
                f"{indent}    {output_var} = {output_var}.replace(str(p), str(r))")
