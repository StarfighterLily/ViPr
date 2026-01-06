"""
Collection operation nodes for ViPr

This module provides nodes for performing operations on collections:
- Array operations: indexing, slicing, length, append, reverse, insert, remove, sort, filter, etc.
- Tuple operations: creation, unpacking, indexing
- Set operations: union, intersection, difference, add, remove
- Matrix operations: transpose, element access, math ops (add/subtract/multiply/dot), determinant, inverse, rank, eigen, decompositions
"""

from nodes.base import Node
from type_system import (
    TypedValue, AnyType, ArrayType, SetType, TupleType, MatrixType,
    IntType, FloatType, ErrorType, create_error_value
)

try:
    import numpy as _np
except ImportError:
    _np = None


def _validate_matrix(matrix):
    if not isinstance(matrix, list):
        raise TypeError("Matrix must be a list of rows")
    rows = len(matrix)
    if rows == 0:
        return matrix, 0, 0
    if not all(isinstance(row, list) for row in matrix):
        raise TypeError("Matrix rows must be lists")
    cols = len(matrix[0])
    if any(len(row) != cols for row in matrix):
        raise ValueError("Matrix rows must have equal length")
    return matrix, rows, cols


def _matrix_determinant(matrix):
    matrix, rows, cols = _validate_matrix(matrix)
    if rows != cols:
        raise ValueError("Matrix must be square to compute determinant")
    if rows == 0:
        return 1.0
    mat = [list(map(float, row)) for row in matrix]
    sign = 1.0
    for i in range(rows):
        pivot = max(range(i, rows), key=lambda r: abs(mat[r][i]))
        if abs(mat[pivot][i]) < 1e-12:
            return 0.0
        if pivot != i:
            mat[i], mat[pivot] = mat[pivot], mat[i]
            sign *= -1
        pivot_val = mat[i][i]
        for r in range(i + 1, rows):
            factor = mat[r][i] / pivot_val
            for c in range(i, cols):
                mat[r][c] -= factor * mat[i][c]
    det = sign
    for i in range(rows):
        det *= mat[i][i]
    return det


def _matrix_inverse(matrix):
    matrix, rows, cols = _validate_matrix(matrix)
    if rows != cols:
        raise ValueError("Matrix must be square to compute inverse")
    if rows == 0:
        raise ValueError("Cannot invert empty matrix")
    n = rows
    aug = [list(map(float, row)) + [float(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12:
            raise ValueError("Matrix is singular and cannot be inverted")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        pivot_val = aug[col][col]
        aug[col] = [v / pivot_val for v in aug[col]]
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if abs(factor) < 1e-15:
                continue
            aug[r] = [aug[r][c] - factor * aug[col][c] for c in range(2 * n)]
    return [row[n:] for row in aug]


def _matrix_rank(matrix):
    matrix, rows, cols = _validate_matrix(matrix)
    if rows == 0 or cols == 0:
        return 0
    a = [list(map(float, row)) for row in matrix]
    rank = 0
    col = 0
    tol = 1e-12
    while col < cols and rank < rows:
        pivot = max(range(rank, rows), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < tol:
            col += 1
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        pivot_val = a[rank][col]
        for c in range(col, cols):
            a[rank][c] /= pivot_val
        for r in range(rows):
            if r == rank:
                continue
            factor = a[r][col]
            for c in range(col, cols):
                a[r][c] -= factor * a[rank][c]
        rank += 1
        col += 1
    return rank


def _lu_decomposition(matrix):
    matrix, rows, cols = _validate_matrix(matrix)
    if rows != cols:
        raise ValueError("Matrix must be square for LU decomposition")
    n = rows
    a = [list(map(float, row)) for row in matrix]
    l = [[0.0] * n for _ in range(n)]
    u = [[0.0] * n for _ in range(n)]
    p = [[float(i == j) for j in range(n)] for i in range(n)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(a[r][i]))
        if abs(a[pivot][i]) < 1e-12:
            raise ValueError("Matrix is singular and cannot be decomposed")
        if pivot != i:
            a[i], a[pivot] = a[pivot], a[i]
            p[i], p[pivot] = p[pivot], p[i]
            if i > 0:
                l[i][:i], l[pivot][:i] = l[pivot][:i], l[i][:i]
        for j in range(i, n):
            u[i][j] = a[i][j] - sum(l[i][k] * u[k][j] for k in range(i))
        for j in range(i, n):
            l[j][i] = (a[j][i] - sum(l[j][k] * u[k][i] for k in range(i))) / u[i][i]
    return p, l, u


class ArrayIndexNode(Node):
    """Node to access an element at a specific index in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Index")
        self.add_input("array", [ArrayType()])
        self.add_input("index", [IntType()])
        self.add_output("element", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, idx = self.get_inputs_safely(0, 1, defaults=[[], 0])
        if error:
            self.values["element"] = error
            return
        try:
            if not isinstance(idx, int):
                raise TypeError(f"Array index must be integer, not {type(idx).__name__}")
            result = arr[idx]
            self.set_output_safely("element", result, AnyType())
        except (IndexError, TypeError) as e:
            self.values["element"] = create_error_value(f"Array index error: {str(e)}")

    def get_code_variable_name(self):
        return "array_element"
    
    def get_code_comment(self):
        return "Array index operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: element = array[index]"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        index_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {array_var}[{index_var}]"


class ArrayLengthNode(Node):
    """Node to get the length of an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Length")
        self.add_input("array", [ArrayType()])
        self.add_output("length", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["length"] = error
            return
        try:
            result = len(arr)
            self.set_output_safely("length", result, IntType())
        except TypeError as e:
            self.values["length"] = create_error_value(f"Cannot get length: {str(e)}")

    def get_code_variable_name(self):
        return "array_length"
    
    def get_code_comment(self):
        return "Get array length"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: length = len(array)"""
        return self._generate_function_call("len", indent_level, variable_map, 0)


class ArrayAppendNode(Node):
    """Node to append an element to an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Array Append")
        self.add_input("array", [ArrayType()])
        self.add_input("element", [AnyType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, elem = self.get_inputs_safely(0, 1, defaults=[[], None])
        if error:
            self.values["result"] = error
            return
        try:
            new_array = arr.copy() if isinstance(arr, list) else list(arr)
            new_array.append(elem)
            self.set_output_safely("result", new_array, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Cannot append to array: {str(e)}")

    def get_code_variable_name(self):
        return "array_appended"
    
    def get_code_comment(self):
        return "Append element to array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = array.copy(); result.append(element)"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        elem_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {array_var}.copy()\n{indent}{output_var}.append({elem_var})"


class ArrayReverseNode(Node):
    """Node to reverse an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Reverse")
        self.add_input("array", [ArrayType()])
        self.add_output("reversed", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["reversed"] = error
            return
        try:
            result = list(reversed(arr))
            self.set_output_safely("reversed", result, ArrayType())
        except TypeError as e:
            self.values["reversed"] = create_error_value(f"Cannot reverse: {str(e)}")

    def get_code_variable_name(self):
        return "array_reversed"
    
    def get_code_comment(self):
        return "Reverse array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: reversed = list(reversed(array))"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = list(reversed({array_var}))"


class ArraySliceNode(Node):
    """Node to slice an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Array Slice")
        self.add_input("array", [ArrayType()])
        self.add_input("start", [IntType()])
        self.add_input("end", [IntType()])
        self.add_output("slice", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, start, end = self.get_inputs_safely(0, 1, 2, defaults=[[], 0, None])
        if error:
            self.values["slice"] = error
            return
        try:
            if not isinstance(start, int):
                raise TypeError(f"Start index must be integer, not {type(start).__name__}")
            result = arr[start:end]
            self.set_output_safely("slice", list(result), ArrayType())
        except Exception as e:
            self.values["slice"] = create_error_value(f"Cannot slice array: {str(e)}")

    def get_code_variable_name(self):
        return "array_slice"
    
    def get_code_comment(self):
        return "Slice array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: slice = array[start:end]"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        start_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        end_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {array_var}[{start_var}:{end_var}]"


class TupleCreateNode(Node):
    """Node to create a tuple from two elements"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Tuple Create")
        self.add_input("element1", [AnyType()])
        self.add_input("element2", [AnyType()])
        self.add_output("tuple", [TupleType()])
        self._update_socket_positions()

    def compute(self):
        error, elem1, elem2 = self.get_inputs_safely(0, 1, defaults=[None, None])
        if error:
            self.values["tuple"] = error
            return
        result = (elem1, elem2)
        result_type = TupleType([AnyType(), AnyType()])
        self.set_output_safely("tuple", result, result_type)

    def get_code_variable_name(self):
        return "tuple_result"
    
    def get_code_comment(self):
        return "Create tuple"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: tuple = (elem1, elem2)"""
        elem1_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        elem2_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = ({elem1_var}, {elem2_var})"


class TupleIndexNode(Node):
    """Node to access an element at a specific index in a tuple"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Tuple Index")
        self.add_input("tuple", [TupleType()])
        self.add_input("index", [IntType()])
        self.add_output("element", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, tup, idx = self.get_inputs_safely(0, 1, defaults=[(), 0])
        if error:
            self.values["element"] = error
            return
        try:
            if not isinstance(idx, int):
                raise TypeError(f"Tuple index must be integer, not {type(idx).__name__}")
            result = tup[idx]
            self.set_output_safely("element", result, AnyType())
        except (IndexError, TypeError) as e:
            self.values["element"] = create_error_value(f"Tuple index error: {str(e)}")

    def get_code_variable_name(self):
        return "tuple_element"
    
    def get_code_comment(self):
        return "Tuple index operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: element = tuple[index]"""
        tuple_var = variable_map.get(self.input_sockets[0].get('connected_to'), "()")
        index_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {tuple_var}[{index_var}]"


class SetCreateNode(Node):
    """Node to create a set from an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Set Create")
        self.add_input("array", [ArrayType()])
        self.add_output("set", [SetType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["set"] = error
            return
        try:
            result = set(arr)
            self.set_output_safely("set", result, SetType())
        except TypeError as e:
            self.values["set"] = create_error_value(f"Cannot create set: {str(e)}")

    def get_code_variable_name(self):
        return "set_result"
    
    def get_code_comment(self):
        return "Create set from array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: set_result = set(array)"""
        return self._generate_function_call("set", indent_level, variable_map, 0)


class SetUnionNode(Node):
    """Node to compute the union of two sets"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Set Union")
        self.add_input("set_a", [SetType()])
        self.add_input("set_b", [SetType()])
        self.add_output("result", [SetType()])
        self._update_socket_positions()

    def compute(self):
        error, set_a, set_b = self.get_inputs_safely(0, 1, defaults=[set(), set()])
        if error:
            self.values["result"] = error
            return
        try:
            result = set_a | set_b
            self.set_output_safely("result", result, SetType())
        except TypeError as e:
            self.values["result"] = create_error_value(f"Union operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "set_union"
    
    def get_code_comment(self):
        return "Set union operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = set_a | set_b"""
        return self._generate_binary_op("|", indent_level, variable_map)


class SetIntersectionNode(Node):
    """Node to compute the intersection of two sets"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Set Intersection")
        self.add_input("set_a", [SetType()])
        self.add_input("set_b", [SetType()])
        self.add_output("result", [SetType()])
        self._update_socket_positions()

    def compute(self):
        error, set_a, set_b = self.get_inputs_safely(0, 1, defaults=[set(), set()])
        if error:
            self.values["result"] = error
            return
        try:
            result = set_a & set_b
            self.set_output_safely("result", result, SetType())
        except TypeError as e:
            self.values["result"] = create_error_value(f"Intersection operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "set_intersection"
    
    def get_code_comment(self):
        return "Set intersection operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = set_a & set_b"""
        return self._generate_binary_op("&", indent_level, variable_map)


class SetDifferenceNode(Node):
    """Node to compute the difference of two sets"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Set Difference")
        self.add_input("set_a", [SetType()])
        self.add_input("set_b", [SetType()])
        self.add_output("result", [SetType()])
        self._update_socket_positions()

    def compute(self):
        error, set_a, set_b = self.get_inputs_safely(0, 1, defaults=[set(), set()])
        if error:
            self.values["result"] = error
            return
        try:
            result = set_a - set_b
            self.set_output_safely("result", result, SetType())
        except TypeError as e:
            self.values["result"] = create_error_value(f"Difference operation failed: {str(e)}")

    def get_code_variable_name(self):
        return "set_difference"
    
    def get_code_comment(self):
        return "Set difference operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = set_a - set_b"""
        return self._generate_binary_op("-", indent_level, variable_map)


class MatrixTransposeNode(Node):
    """Node to transpose a matrix"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Matrix Transpose")
        self.add_input("matrix", [MatrixType()])
        self.add_output("transposed", [MatrixType()])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["transposed"] = error
            return
        try:
            if not matrix or not isinstance(matrix[0], list):
                raise TypeError("Matrix must be a list of lists")
            result = [list(row) for row in zip(*matrix)]
            rows = len(result)
            cols = len(result[0]) if result else 0
            result_type = MatrixType(AnyType(), rows, cols)
            self.set_output_safely("transposed", result, result_type)
        except Exception as e:
            self.values["transposed"] = create_error_value(f"Transpose failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_transposed"
    
    def get_code_comment(self):
        return "Transpose matrix"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: transposed = [list(row) for row in zip(*matrix)]"""
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = [list(row) for row in zip(*{matrix_var})]"


class MatrixIndexNode(Node):
    """Node to access an element in a matrix by row and column"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Matrix Index")
        self.add_input("matrix", [MatrixType()])
        self.add_input("row", [IntType()])
        self.add_input("col", [IntType()])
        self.add_output("element", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, matrix, row, col = self.get_inputs_safely(0, 1, 2, defaults=[[], 0, 0])
        if error:
            self.values["element"] = error
            return
        try:
            if not isinstance(row, int) or not isinstance(col, int):
                raise TypeError("Row and column indices must be integers")
            result = matrix[row][col]
            self.set_output_safely("element", result, AnyType())
        except (IndexError, TypeError) as e:
            self.values["element"] = create_error_value(f"Matrix index error: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_element"
    
    def get_code_comment(self):
        return "Matrix index operation"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: element = matrix[row][col]"""
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        row_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        col_var = variable_map.get(self.input_sockets[2].get('connected_to'), "0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {matrix_var}[{row_var}][{col_var}]"


class MatrixAddNode(Node):
    """Element-wise matrix addition"""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 80, title="Matrix Add")
        self.add_input("matrix_a", [MatrixType()])
        self.add_input("matrix_b", [MatrixType()])
        self.add_output("result", [MatrixType()])
        self._update_socket_positions()

    def compute(self):
        error, mat_a, mat_b = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["result"] = error
            return
        try:
            mat_a, rows_a, cols_a = _validate_matrix(mat_a)
            mat_b, rows_b, cols_b = _validate_matrix(mat_b)
            if rows_a != rows_b or cols_a != cols_b:
                raise ValueError("Matrices must have the same dimensions for addition")
            result = [[mat_a[i][j] + mat_b[i][j] for j in range(cols_a)] for i in range(rows_a)]
            self.set_output_safely("result", result, MatrixType(AnyType(), rows_a, cols_a))
        except Exception as e:
            self.values["result"] = create_error_value(f"Matrix addition failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_add"

    def get_code_comment(self):
        return "Element-wise matrix addition"

    def generate_code(self, indent_level, variable_map):
        matrix_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        matrix_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = (
            f"{indent}# {comment}\n"
            f"{indent}{output_var} = [[{matrix_a_var}[i][j] + {matrix_b_var}[i][j] for j in range(len({matrix_a_var}[0]))]"
            f" for i in range(len({matrix_a_var}))]"
        )
        return code


class MatrixSubtractNode(Node):
    """Element-wise matrix subtraction"""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, title="Matrix Subtract")
        self.add_input("matrix_a", [MatrixType()])
        self.add_input("matrix_b", [MatrixType()])
        self.add_output("result", [MatrixType()])
        self._update_socket_positions()

    def compute(self):
        error, mat_a, mat_b = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["result"] = error
            return
        try:
            mat_a, rows_a, cols_a = _validate_matrix(mat_a)
            mat_b, rows_b, cols_b = _validate_matrix(mat_b)
            if rows_a != rows_b or cols_a != cols_b:
                raise ValueError("Matrices must have the same dimensions for subtraction")
            result = [[mat_a[i][j] - mat_b[i][j] for j in range(cols_a)] for i in range(rows_a)]
            self.set_output_safely("result", result, MatrixType(AnyType(), rows_a, cols_a))
        except Exception as e:
            self.values["result"] = create_error_value(f"Matrix subtraction failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_subtract"

    def get_code_comment(self):
        return "Element-wise matrix subtraction"

    def generate_code(self, indent_level, variable_map):
        matrix_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        matrix_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = (
            f"{indent}# {comment}\n"
            f"{indent}{output_var} = [[{matrix_a_var}[i][j] - {matrix_b_var}[i][j] for j in range(len({matrix_a_var}[0]))]"
            f" for i in range(len({matrix_a_var}))]"
        )
        return code


class MatrixMultiplyNode(Node):
    """Standard matrix multiplication"""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 90, title="Matrix Multiply")
        self.add_input("matrix_a", [MatrixType()])
        self.add_input("matrix_b", [MatrixType()])
        self.add_output("result", [MatrixType()])
        self._update_socket_positions()

    def compute(self):
        error, mat_a, mat_b = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["result"] = error
            return
        try:
            mat_a, rows_a, cols_a = _validate_matrix(mat_a)
            mat_b, rows_b, cols_b = _validate_matrix(mat_b)
            if cols_a != rows_b:
                raise ValueError("Matrix dimensions are incompatible for multiplication")
            result = []
            for i in range(rows_a):
                row = []
                for j in range(cols_b):
                    val = sum(mat_a[i][k] * mat_b[k][j] for k in range(cols_a))
                    row.append(val)
                result.append(row)
            self.set_output_safely("result", result, MatrixType(AnyType(), rows_a, cols_b))
        except Exception as e:
            self.values["result"] = create_error_value(f"Matrix multiplication failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_multiply"

    def get_code_comment(self):
        return "Matrix multiplication"

    def generate_code(self, indent_level, variable_map):
        matrix_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        matrix_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = (
            f"{indent}# {comment}\n"
            f"{indent}{output_var} = [[sum({matrix_a_var}[i][k] * {matrix_b_var}[k][j] for k in range(len({matrix_b_var}))) "
            f"for j in range(len({matrix_b_var}[0]))] for i in range(len({matrix_a_var}))]"
        )
        return code


class MatrixDotProductNode(Node):
    """Vector dot product"""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, title="Matrix Dot Product")
        self.add_input("vector_a", [ArrayType(), MatrixType()])
        self.add_input("vector_b", [ArrayType(), MatrixType()])
        self.add_output("dot", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, vec_a, vec_b = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["dot"] = error
            return
        try:
            if not isinstance(vec_a, (list, tuple)) or not isinstance(vec_b, (list, tuple)):
                raise TypeError("Dot product expects list or tuple inputs")
            if any(isinstance(v, list) for v in vec_a) or any(isinstance(v, list) for v in vec_b):
                raise TypeError("Dot product expects 1D sequences")
            if len(vec_a) != len(vec_b):
                raise ValueError("Vectors must have the same length for dot product")
            result = sum(a * b for a, b in zip(vec_a, vec_b))
            self.set_output_safely("dot", result, FloatType())
        except Exception as e:
            self.values["dot"] = create_error_value(f"Dot product failed: {str(e)}")

    def get_code_variable_name(self):
        return "dot_product"

    def get_code_comment(self):
        return "Vector dot product"

    def generate_code(self, indent_level, variable_map):
        vec_a_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        vec_b_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = sum(a * b for a, b in zip({vec_a_var}, {vec_b_var}))"


class MatrixDeterminantNode(Node):
    """Matrix determinant"""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 70, title="Matrix Determinant")
        self.add_input("matrix", [MatrixType()])
        self.add_output("determinant", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["determinant"] = error
            return
        try:
            det = _matrix_determinant(matrix)
            self.set_output_safely("determinant", det, FloatType())
        except Exception as e:
            self.values["determinant"] = create_error_value(f"Determinant failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_determinant"

    def get_code_comment(self):
        return "Matrix determinant"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}import numpy as _np\n{indent}{output_var} = float(_np.linalg.det({matrix_var}))"


class MatrixInverseNode(Node):
    """Matrix inverse"""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 80, title="Matrix Inverse")
        self.add_input("matrix", [MatrixType()])
        self.add_output("inverse", [MatrixType()])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["inverse"] = error
            return
        try:
            inv = _matrix_inverse(matrix)
            rows = len(inv)
            cols = len(inv[0]) if inv else 0
            self.set_output_safely("inverse", inv, MatrixType(AnyType(), rows, cols))
        except Exception as e:
            self.values["inverse"] = create_error_value(f"Inverse failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_inverse"

    def get_code_comment(self):
        return "Matrix inverse"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}import numpy as _np\n{indent}{output_var} = _np.linalg.inv({matrix_var}).tolist()"


class MatrixRankNode(Node):
    """Matrix rank"""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 70, title="Matrix Rank")
        self.add_input("matrix", [MatrixType()])
        self.add_output("rank", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["rank"] = error
            return
        try:
            rank = _matrix_rank(matrix)
            self.set_output_safely("rank", rank, IntType())
        except Exception as e:
            self.values["rank"] = create_error_value(f"Rank failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_rank"

    def get_code_comment(self):
        return "Matrix rank"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}import numpy as _np\n{indent}{output_var} = int(_np.linalg.matrix_rank({matrix_var}))"


class MatrixEigenNode(Node):
    """Eigenvalues and eigenvectors"""

    def __init__(self, x, y):
        super().__init__(x, y, 190, 100, title="Matrix Eigen")
        self.add_input("matrix", [MatrixType()])
        self.add_output("result", [TupleType([ArrayType(), MatrixType()])])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        if _np is None:
            self.values["result"] = create_error_value("NumPy is required for eigen decomposition")
            return
        try:
            arr = _np.array(matrix, dtype=float)
            if arr.ndim != 2 or arr.shape[0] != arr.shape[1]:
                raise ValueError("Matrix must be square for eigen decomposition")
            values, vectors = _np.linalg.eig(arr)
            eigenvectors = [vec.tolist() for vec in vectors.T]
            result = (values.tolist(), eigenvectors)
            result_type = TupleType([ArrayType(), ArrayType()])
            self.set_output_safely("result", result, result_type)
        except Exception as e:
            self.values["result"] = create_error_value(f"Eigen decomposition failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_eigen"

    def get_code_comment(self):
        return "Eigenvalues and eigenvectors"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return (
            f"{indent}# {comment}\n"
            f"{indent}import numpy as _np\n"
            f"{indent}_eig_vals, _eig_vecs = _np.linalg.eig(_np.array({matrix_var}, dtype=float))\n"
            f"{indent}{output_var} = (_eig_vals.tolist(), [vec.tolist() for vec in _eig_vecs.T])"
        )


class MatrixQRDecompositionNode(Node):
    """QR decomposition"""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 90, title="Matrix QR")
        self.add_input("matrix", [MatrixType()])
        self.add_output("result", [TupleType([MatrixType(), MatrixType()])])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        if _np is None:
            self.values["result"] = create_error_value("NumPy is required for QR decomposition")
            return
        try:
            q, r = _np.linalg.qr(_np.array(matrix, dtype=float))
            result = (q.tolist(), r.tolist())
            result_type = TupleType([
                MatrixType(AnyType(), q.shape[0], q.shape[1]),
                MatrixType(AnyType(), r.shape[0], r.shape[1])
            ])
            self.set_output_safely("result", result, result_type)
        except Exception as e:
            self.values["result"] = create_error_value(f"QR decomposition failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_qr"

    def get_code_comment(self):
        return "QR decomposition"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return (
            f"{indent}# {comment}\n"
            f"{indent}import numpy as _np\n"
            f"{indent}_qr_q, _qr_r = _np.linalg.qr(_np.array({matrix_var}, dtype=float))\n"
            f"{indent}{output_var} = (_qr_q.tolist(), _qr_r.tolist())"
        )


class MatrixSVDNode(Node):
    """Singular value decomposition"""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="Matrix SVD")
        self.add_input("matrix", [MatrixType()])
        self.add_output("result", [TupleType([MatrixType(), ArrayType(), MatrixType()])])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        if _np is None:
            self.values["result"] = create_error_value("NumPy is required for SVD")
            return
        try:
            u, s, vh = _np.linalg.svd(_np.array(matrix, dtype=float), full_matrices=False)
            result = (u.tolist(), s.tolist(), vh.tolist())
            result_type = TupleType([
                MatrixType(AnyType(), u.shape[0], u.shape[1]),
                ArrayType(),
                MatrixType(AnyType(), vh.shape[0], vh.shape[1])
            ])
            self.set_output_safely("result", result, result_type)
        except Exception as e:
            self.values["result"] = create_error_value(f"SVD failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_svd"

    def get_code_comment(self):
        return "Singular value decomposition"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return (
            f"{indent}# {comment}\n"
            f"{indent}import numpy as _np\n"
            f"{indent}_svd_u, _svd_s, _svd_vh = _np.linalg.svd(_np.array({matrix_var}, dtype=float), full_matrices=False)\n"
            f"{indent}{output_var} = (_svd_u.tolist(), _svd_s.tolist(), _svd_vh.tolist())"
        )


class MatrixLUDecompositionNode(Node):
    """LU decomposition with partial pivoting"""

    def __init__(self, x, y):
        super().__init__(x, y, 190, 100, title="Matrix LU")
        self.add_input("matrix", [MatrixType()])
        self.add_output("result", [TupleType([MatrixType(), MatrixType(), MatrixType()])])
        self._update_socket_positions()

    def compute(self):
        error, matrix = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        try:
            p, l, u = _lu_decomposition(matrix)
            n = len(p)
            result_type = TupleType([
                MatrixType(AnyType(), n, n),
                MatrixType(AnyType(), n, n),
                MatrixType(AnyType(), n, n)
            ])
            self.set_output_safely("result", (p, l, u), result_type)
        except Exception as e:
            self.values["result"] = create_error_value(f"LU decomposition failed: {str(e)}")

    def get_code_variable_name(self):
        return "matrix_lu"

    def get_code_comment(self):
        return "LU decomposition"

    def generate_code(self, indent_level, variable_map):
        matrix_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return (
            f"{indent}# {comment}\n"
            f"{indent}def _lu_decompose(_m):\n"
            f"{indent}    _n = len(_m)\n"
            f"{indent}    _a = [list(map(float, row)) for row in _m]\n"
            f"{indent}    _l = [[0.0] * _n for _ in range(_n)]\n"
            f"{indent}    _u = [[0.0] * _n for _ in range(_n)]\n"
            f"{indent}    _p = [[float(i == j) for j in range(_n)] for i in range(_n)]\n"
            f"{indent}    for i in range(_n):\n"
            f"{indent}        _pivot = max(range(i, _n), key=lambda r: abs(_a[r][i]))\n"
            f"{indent}        if abs(_a[_pivot][i]) < 1e-12:\n"
            f"{indent}            raise ValueError('Matrix is singular and cannot be decomposed')\n"
            f"{indent}        if _pivot != i:\n"
            f"{indent}            _a[i], _a[_pivot] = _a[_pivot], _a[i]\n"
            f"{indent}            _p[i], _p[_pivot] = _p[_pivot], _p[i]\n"
            f"{indent}            if i > 0:\n"
            f"{indent}                _l[i][:i], _l[_pivot][:i] = _l[_pivot][:i], _l[i][:i]\n"
            f"{indent}        for j in range(i, _n):\n"
            f"{indent}            _u[i][j] = _a[i][j] - sum(_l[i][k] * _u[k][j] for k in range(i))\n"
            f"{indent}        for j in range(i, _n):\n"
            f"{indent}            _l[j][i] = (_a[j][i] - sum(_l[j][k] * _u[k][i] for k in range(i))) / _u[i][i]\n"
            f"{indent}    return _p, _l, _u\n"
            f"{indent}{output_var} = _lu_decompose({matrix_var})"
        )


class ArrayInsertNode(Node):
    """Node to insert an element at a specific index in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="Array Insert")
        self.add_input("array", [ArrayType()])
        self.add_input("index", [IntType()])
        self.add_input("element", [AnyType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, idx, elem = self.get_inputs_safely(0, 1, 2, defaults=[[], 0, None])
        if error:
            self.values["result"] = error
            return
        try:
            if not isinstance(idx, int):
                raise TypeError(f"Index must be integer, not {type(idx).__name__}")
            new_array = arr.copy() if isinstance(arr, list) else list(arr)
            new_array.insert(idx, elem)
            self.set_output_safely("result", new_array, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Cannot insert into array: {str(e)}")

    def get_code_variable_name(self):
        return "array_inserted"
    
    def get_code_comment(self):
        return "Insert element into array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = array.copy(); result.insert(index, element)"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        idx_var = variable_map.get(self.input_sockets[1].get('connected_to'), "0")
        elem_var = variable_map.get(self.input_sockets[2].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {array_var}.copy()\n{indent}{output_var}.insert({idx_var}, {elem_var})"


class ArrayRemoveNode(Node):
    """Node to remove an element from an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Array Remove")
        self.add_input("array", [ArrayType()])
        self.add_input("element", [AnyType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, elem = self.get_inputs_safely(0, 1, defaults=[[], None])
        if error:
            self.values["result"] = error
            return
        try:
            new_array = arr.copy() if isinstance(arr, list) else list(arr)
            new_array.remove(elem)
            self.set_output_safely("result", new_array, ArrayType())
        except ValueError as e:
            self.values["result"] = create_error_value(f"Cannot remove from array: {str(e)}")

    def get_code_variable_name(self):
        return "array_removed"
    
    def get_code_comment(self):
        return "Remove element from array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = array.copy(); result.remove(element)"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        elem_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {array_var}.copy()\n{indent}{output_var}.remove({elem_var})"


class ArraySortNode(Node):
    """Node to sort an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Sort")
        self.add_input("array", [ArrayType()])
        self.add_output("sorted", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["sorted"] = error
            return
        try:
            result = sorted(arr)
            self.set_output_safely("sorted", result, ArrayType())
        except TypeError as e:
            self.values["sorted"] = create_error_value(f"Cannot sort array: {str(e)}")

    def get_code_variable_name(self):
        return "array_sorted"
    
    def get_code_comment(self):
        return "Sort array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: sorted = sorted(array)"""
        return self._generate_function_call("sorted", indent_level, variable_map, 0)


class ArraySumNode(Node):
    """Node to sum all numeric values in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Sum")
        self.add_input("array", [ArrayType()])
        self.add_output("sum", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["sum"] = error
            return
        try:
            result = sum(arr)
            self.set_output_safely("sum", result, FloatType())
        except TypeError as e:
            self.values["sum"] = create_error_value(f"Cannot sum array: {str(e)}")

    def get_code_variable_name(self):
        return "array_sum"
    
    def get_code_comment(self):
        return "Sum array elements"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: sum = sum(array)"""
        return self._generate_function_call("sum", indent_level, variable_map, 0)


class ArrayAverageNode(Node):
    """Node to calculate the average of numeric values in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Average")
        self.add_input("array", [ArrayType()])
        self.add_output("average", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["average"] = error
            return
        try:
            if len(arr) == 0:
                raise ValueError("Cannot compute average of empty array")
            result = sum(arr) / len(arr)
            self.set_output_safely("average", result, FloatType())
        except (TypeError, ValueError, ZeroDivisionError) as e:
            self.values["average"] = create_error_value(f"Cannot compute average: {str(e)}")

    def get_code_variable_name(self):
        return "array_average"
    
    def get_code_comment(self):
        return "Calculate array average"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: average = sum(array) / len(array)"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = sum({array_var}) / len({array_var})"


class ArrayMinNode(Node):
    """Node to find the minimum value in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Min")
        self.add_input("array", [ArrayType()])
        self.add_output("min", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["min"] = error
            return
        try:
            if len(arr) == 0:
                raise ValueError("Cannot find minimum of empty array")
            result = min(arr)
            self.set_output_safely("min", result, AnyType())
        except (TypeError, ValueError) as e:
            self.values["min"] = create_error_value(f"Cannot find minimum: {str(e)}")

    def get_code_variable_name(self):
        return "array_min"
    
    def get_code_comment(self):
        return "Find minimum in array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: min = min(array)"""
        return self._generate_function_call("min", indent_level, variable_map, 0)


class ArrayMaxNode(Node):
    """Node to find the maximum value in an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Max")
        self.add_input("array", [ArrayType()])
        self.add_output("max", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["max"] = error
            return
        try:
            if len(arr) == 0:
                raise ValueError("Cannot find maximum of empty array")
            result = max(arr)
            self.set_output_safely("max", result, AnyType())
        except (TypeError, ValueError) as e:
            self.values["max"] = create_error_value(f"Cannot find maximum: {str(e)}")

    def get_code_variable_name(self):
        return "array_max"
    
    def get_code_comment(self):
        return "Find maximum in array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: max = max(array)"""
        return self._generate_function_call("max", indent_level, variable_map, 0)


class ArrayContainsNode(Node):
    """Node to check if an array contains a value"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Array Contains")
        self.add_input("array", [ArrayType()])
        self.add_input("value", [AnyType()])
        self.add_output("contains", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, arr, val = self.get_inputs_safely(0, 1, defaults=[[], None])
        if error:
            self.values["contains"] = error
            return
        try:
            result = val in arr
            self.set_output_safely("contains", result, AnyType())
        except Exception as e:
            self.values["contains"] = create_error_value(f"Contains check failed: {str(e)}")

    def get_code_variable_name(self):
        return "array_contains"
    
    def get_code_comment(self):
        return "Check if array contains value"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: contains = value in array"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        val_var = variable_map.get(self.input_sockets[1].get('connected_to'), "None")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = {val_var} in {array_var}"


class ArrayUniqueNode(Node):
    """Node to remove duplicates from an array"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Array Unique")
        self.add_input("array", [ArrayType()])
        self.add_output("unique", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["unique"] = error
            return
        try:
            # Preserve order while removing duplicates
            seen = set()
            result = []
            for item in arr:
                if item not in seen:
                    seen.add(item)
                    result.append(item)
            self.set_output_safely("unique", result, ArrayType())
        except TypeError as e:
            self.values["unique"] = create_error_value(f"Cannot get unique elements: {str(e)}")

    def get_code_variable_name(self):
        return "array_unique"
    
    def get_code_comment(self):
        return "Remove duplicates from array"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: unique = list(dict.fromkeys(array))"""
        array_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        return f"{indent}# {comment}\n{indent}{output_var} = list(dict.fromkeys({array_var}))"


class ArrayConcatNode(Node):
    """Node to concatenate two arrays"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 70, title="Array Concat")
        self.add_input("array_a", [ArrayType()])
        self.add_input("array_b", [ArrayType()])
        self.add_output("result", [ArrayType()])
        self._update_socket_positions()

    def compute(self):
        error, arr_a, arr_b = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["result"] = error
            return
        try:
            result = list(arr_a) + list(arr_b)
            self.set_output_safely("result", result, ArrayType())
        except Exception as e:
            self.values["result"] = create_error_value(f"Cannot concatenate arrays: {str(e)}")

    def get_code_variable_name(self):
        return "array_concat"
    
    def get_code_comment(self):
        return "Concatenate arrays"
    
    def generate_code(self, indent_level, variable_map):
        """Generate code: result = array_a + array_b"""
        return self._generate_binary_op("+", indent_level, variable_map)
