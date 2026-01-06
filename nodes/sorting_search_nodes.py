"""
Sorting and Searching nodes for ViPr

This module provides nodes for sorting and searching operations on arrays:
- Binary Search - Fast search in sorted array (return index)
- Search Index - Find index of value in array
- Sort By Field - Sort array of objects by field name
- Sort Custom - Custom sort with comparison function
- Index Of (with start position) - Find with offset
"""

from nodes.base import Node
from type_system import (
    TypedValue, AnyType, ArrayType, IntType, FloatType, StringType,
    ErrorType, create_error_value
)


class BinarySearchNode(Node):
    """Node to perform binary search on a sorted array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Binary Search")
        self.add_input("array", [ArrayType()])
        self.add_input("value", [IntType(), FloatType(), StringType()])
        self.add_output("index", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, arr, target = self.get_inputs_safely(0, 1, defaults=[[], None])
        if error:
            self.values["index"] = error
            return
        
        try:
            # Binary search implementation
            left, right = 0, len(arr) - 1
            while left <= right:
                mid = (left + right) // 2
                mid_val = arr[mid]
                
                if mid_val == target:
                    self.set_output_safely("index", mid, IntType())
                    return
                elif mid_val < target:
                    left = mid + 1
                else:
                    right = mid - 1
            
            # Not found - return negative insertion point minus 1 (Python convention)
            self.set_output_safely("index", -(left + 1), IntType())
        except (TypeError, IndexError) as e:
            self.values["index"] = create_error_value(
                f"Binary search failed: {str(e)}"
            )
    
    def get_code_variable_name(self):
        return "binary_search_result"
    
    def get_code_comment(self):
        return "Binary search for value in sorted array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for binary search"""
        arr_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        target_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}# Binary search for value in sorted array\n"
        code += f"{indent}{output_var} = None\n"
        code += f"{indent}left, right = 0, len({arr_var}) - 1\n"
        code += f"{indent}while left <= right:\n"
        code += f"{indent}    mid = (left + right) // 2\n"
        code += f"{indent}    mid_val = {arr_var}[mid]\n"
        code += f"{indent}    if mid_val == {target_var}:\n"
        code += f"{indent}        {output_var} = mid\n"
        code += f"{indent}        break\n"
        code += f"{indent}    elif mid_val < {target_var}:\n"
        code += f"{indent}        left = mid + 1\n"
        code += f"{indent}    else:\n"
        code += f"{indent}        right = mid - 1\n"
        code += f"{indent}if {output_var} is None:\n"
        code += f"{indent}    {output_var} = -(left + 1)"
        
        return code


class SearchIndexNode(Node):
    """Node to find the index of a value in an array (linear search)"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Search Index")
        self.add_input("array", [ArrayType()])
        self.add_input("value", [AnyType()])
        self.add_output("index", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, arr, target = self.get_inputs_safely(0, 1, defaults=[[], None])
        if error:
            self.values["index"] = error
            return
        
        try:
            result = arr.index(target)
            self.set_output_safely("index", result, IntType())
        except ValueError:
            # Not found - return -1
            self.set_output_safely("index", -1, IntType())
        except (TypeError, IndexError) as e:
            self.values["index"] = create_error_value(
                f"Search failed: {str(e)}"
            )
    
    def get_code_variable_name(self):
        return "search_index_result"
    
    def get_code_comment(self):
        return "Find index of value in array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for search index"""
        arr_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        target_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}# Find index of value in array\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = {arr_var}.index({target_var})\n"
        code += f"{indent}except ValueError:\n"
        code += f"{indent}    {output_var} = -1"
        
        return code


class IndexOfWithStartNode(Node):
    """Node to find index of value in array starting from a given position"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Index Of (Start)")
        self.add_input("array", [ArrayType()])
        self.add_input("value", [AnyType()])
        self.add_input("start", [IntType()])
        self.add_output("index", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, arr, target, start = self.get_inputs_safely(0, 1, 2, defaults=[[], None, 0])
        if error:
            self.values["index"] = error
            return
        
        try:
            start = max(0, int(start))
            result = arr.index(target, start)
            self.set_output_safely("index", result, IntType())
        except ValueError:
            # Not found - return -1
            self.set_output_safely("index", -1, IntType())
        except (TypeError, IndexError) as e:
            self.values["index"] = create_error_value(
                f"Search failed: {str(e)}"
            )
    
    def get_code_variable_name(self):
        return "index_with_start_result"
    
    def get_code_comment(self):
        return "Find index of value starting from position"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for index with start position"""
        arr_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        target_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        start_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}# Find index starting from position\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = {arr_var}.index({target_var}, max(0, int({start_var})))\n"
        code += f"{indent}except ValueError:\n"
        code += f"{indent}    {output_var} = -1"
        
        return code


class SortByFieldNode(Node):
    """Node to sort array of objects/dicts by a specified field"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Sort By Field")
        self.add_input("array", [ArrayType()])
        self.add_input("field", [StringType()])
        self.add_input("reverse", [StringType()])  # "asc" or "desc"
        self.add_output("sorted", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, arr, field, reverse = self.get_inputs_safely(
            0, 1, 2, defaults=[[], "id", "asc"]
        )
        if error:
            self.values["sorted"] = error
            return
        
        try:
            field_str = str(field).strip()
            reverse_str = str(reverse).lower().strip()
            is_reverse = reverse_str in ("desc", "descending", "reverse", "true", "1")
            
            # Sort by field - handles both dicts and objects
            def get_field_value(obj):
                if isinstance(obj, dict):
                    return obj.get(field_str)
                else:
                    return getattr(obj, field_str, None)
            
            result = sorted(arr, key=get_field_value, reverse=is_reverse)
            self.set_output_safely("sorted", result, ArrayType())
        except (TypeError, AttributeError, KeyError) as e:
            self.values["sorted"] = create_error_value(
                f"Sort by field failed: {str(e)}"
            )
    
    def get_code_variable_name(self):
        return "array_sorted_by_field"
    
    def get_code_comment(self):
        return "Sort array by field"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for sort by field"""
        arr_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        field_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'id'")
        reverse_var = variable_map.get(self.input_sockets[2].get('connected_to'), "'asc'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}# Sort array by field\n"
        code += f"{indent}def _get_field_value(obj):\n"
        code += f"{indent}    if isinstance(obj, dict):\n"
        code += f"{indent}        return obj.get({field_var})\n"
        code += f"{indent}    else:\n"
        code += f"{indent}        return getattr(obj, {field_var}, None)\n"
        code += f"{indent}reverse_flag = str({reverse_var}).lower() in ('desc', 'descending', 'reverse', 'true', '1')\n"
        code += f"{indent}{output_var} = sorted({arr_var}, key=_get_field_value, reverse=reverse_flag)"
        
        return code


class SortCustomNode(Node):
    """Node to sort array with custom comparison logic"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 160, 100, title="Sort Custom")
        self.add_input("array", [ArrayType()])
        self.add_input("reverse", [StringType()])  # "asc" or "desc"
        self.add_output("sorted", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, arr, reverse = self.get_inputs_safely(0, 1, defaults=[[], "asc"])
        if error:
            self.values["sorted"] = error
            return
        
        try:
            reverse_str = str(reverse).lower().strip()
            is_reverse = reverse_str in ("desc", "descending", "reverse", "true", "1")
            
            # Try to sort naturally - handles numbers, strings, tuples
            result = sorted(arr, reverse=is_reverse)
            self.set_output_safely("sorted", result, ArrayType())
        except TypeError:
            # If items aren't comparable, try converting to strings
            try:
                reverse_str = str(reverse).lower().strip()
                is_reverse = reverse_str in ("desc", "descending", "reverse", "true", "1")
                result = sorted(arr, key=str, reverse=is_reverse)
                self.set_output_safely("sorted", result, ArrayType())
            except Exception as e:
                self.values["sorted"] = create_error_value(
                    f"Custom sort failed: {str(e)}"
                )
    
    def get_code_variable_name(self):
        return "array_sorted_custom"
    
    def get_code_comment(self):
        return "Sort array with custom logic"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code for custom sort"""
        arr_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        reverse_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'asc'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        
        code = f"{indent}# Sort array with custom logic\n"
        code += f"{indent}reverse_flag = str({reverse_var}).lower() in ('desc', 'descending', 'reverse', 'true', '1')\n"
        code += f"{indent}try:\n"
        code += f"{indent}    {output_var} = sorted({arr_var}, reverse=reverse_flag)\n"
        code += f"{indent}except TypeError:\n"
        code += f"{indent}    {output_var} = sorted({arr_var}, key=str, reverse=reverse_flag)"
        
        return code
