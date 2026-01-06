from nodes.base import Node
from type_system.value_types import AnyType, ArrayType, DictType, StringType, BoolType, create_error_value

class JsonPathNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 220, 80, title="JSON Path")
        self.add_input("json", [AnyType()])
        self.add_input("path", [StringType()])
        self.add_output("value", [AnyType()])
        self._update_socket_positions()

    def _get_by_path(self, data, path):
        if not isinstance(path, str) or path == "":
            return data
        # Simple dot/bracket parser: foo.bar[0].baz
        tokens = []
        i = 0
        while i < len(path):
            if path[i] == '.':
                i += 1
                continue
            if path[i] == '[':
                j = path.find(']', i)
                if j == -1:
                    raise ValueError("Unmatched bracket in path")
                idx_str = path[i+1:j]
                try:
                    idx = int(idx_str)
                except Exception:
                    raise ValueError("Non-integer index in bracket selector")
                tokens.append(idx)
                i = j + 1
            else:
                j = i
                while j < len(path) and path[j] not in '.[':
                    j += 1
                tokens.append(path[i:j])
                i = j
        cur = data
        for t in tokens:
            if isinstance(t, int):
                if isinstance(cur, (list, tuple)) and 0 <= t < len(cur):
                    cur = cur[t]
                else:
                    raise KeyError(f"Index {t} not available")
            else:
                if isinstance(cur, dict) and t in cur:
                    cur = cur[t]
                else:
                    raise KeyError(f"Key '{t}' not found")
        return cur

    def compute(self):
        error, data, path = self.get_inputs_safely(0, 1, defaults=[None, ""])
        if error:
            self.values["value"] = error
            return
        try:
            result = self._get_by_path(data, path)
            self.set_output_safely("value", result, AnyType())
        except Exception as e:
            self.values["value"] = create_error_value(str(e), self)

    def generate_code(self, indent_level, variable_map):
        json_var = variable_map.get(self.input_sockets[0].get('connected_to'), "None")
        path_var = variable_map.get(self.input_sockets[1].get('connected_to'), "''")
        out_var = self.get_code_variable_name()
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        helper = (
            f"{indent}# {comment}\n"
            f"{indent}def _vipr_json_path_get(data, path):\n"
            f"{indent}    tokens = []\n"
            f"{indent}    i = 0\n"
            f"{indent}    while i < len(path):\n"
            f"{indent}        if path[i] == '.':\n"
            f"{indent}            i += 1; continue\n"
            f"{indent}        if path[i] == '[':\n"
            f"{indent}            j = path.find(']', i)\n"
            f"{indent}            idx = int(path[i+1:j])\n"
            f"{indent}            tokens.append(idx)\n"
            f"{indent}            i = j + 1\n"
            f"{indent}        else:\n"
            f"{indent}            j = i\n"
            f"{indent}            while j < len(path) and path[j] not in '.[':\n"
            f"{indent}                j += 1\n"
            f"{indent}            tokens.append(path[i:j])\n"
            f"{indent}            i = j\n"
            f"{indent}    cur = data\n"
            f"{indent}    for t in tokens:\n"
            f"{indent}        if isinstance(t, int):\n"
            f"{indent}            cur = cur[t]\n"
            f"{indent}        else:\n"
            f"{indent}            cur = cur[t]\n"
            f"{indent}    return cur\n"
        )
        code = f"{helper}{indent}{out_var} = _vipr_json_path_get({json_var}, {path_var})"
        return code

class SelectFieldsNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 260, 80, title="Select Fields")
        self.add_input("rows", [ArrayType(DictType())])
        self.add_input("fields", [ArrayType(StringType())])
        self.add_output("result", [ArrayType(DictType())])
        self._update_socket_positions()

    def compute(self):
        error, rows, fields = self.get_inputs_safely(0, 1, defaults=[[], []])
        if error:
            self.values["result"] = error
            return
        try:
            out = []
            for row in rows or []:
                if isinstance(row, dict):
                    projected = {k: row.get(k) for k in (fields or [])}
                    out.append(projected)
            self.set_output_safely("result", out, ArrayType(DictType()))
        except Exception as e:
            self.values["result"] = create_error_value(str(e), self)

    def generate_code(self, indent_level, variable_map):
        rows_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        fields_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        out_var = self.get_code_variable_name()
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = (
            f"{indent}# {comment}\n"
            f"{indent}{out_var} = [{{k: r.get(k) for k in {fields_var}}} for r in {rows_var}]"
        )
        return code

class WhereFilterNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 280, 90, title="Where Filter")
        self.add_input("rows", [ArrayType(DictType())])
        # Provide predicate as string: e.g., "row.get('age',0) > 18"
        self.add_input("predicate", [StringType()])
        self.add_output("result", [ArrayType(DictType())])
        self._update_socket_positions()

    def compute(self):
        error, rows, pred = self.get_inputs_safely(0, 1, defaults=[[], "True"])
        if error:
            self.values["result"] = error
            return
        try:
            out = []
            for row in rows or []:
                if not isinstance(row, dict):
                    continue
                # Safe eval with limited globals
                env = {"row": row}
                expr = pred if isinstance(pred, str) else "True"
                if bool(eval(expr, {"__builtins__": {}}, env)):
                    out.append(row)
            self.set_output_safely("result", out, ArrayType(DictType()))
        except Exception as e:
            self.values["result"] = create_error_value(str(e), self)

    def generate_code(self, indent_level, variable_map):
        rows_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        pred_var = variable_map.get(self.input_sockets[1].get('connected_to'), "'True'")
        out_var = self.get_code_variable_name()
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = (
            f"{indent}# {comment}\n"
            f"{indent}{out_var} = []\n"
            f"{indent}for _row in {rows_var}:\n"
            f"{indent}    env = {{'row': _row}}\n"
            f"{indent}    if bool(eval({pred_var}, {{'__builtins__': {{}}}}, env)):\n"
            f"{indent}        {out_var}.append(_row)"
        )
        return code

class DeduplicateNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 220, 80, title="Deduplicate")
        self.add_input("items", [ArrayType(AnyType())])
        self.add_output("result", [ArrayType(AnyType())])
        self._update_socket_positions()

    def compute(self):
        error, items = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        seen = set()
        out = []
        for x in items or []:
            key = repr(x)
            if key not in seen:
                seen.add(key)
                out.append(x)
        self.set_output_safely("result", out, ArrayType(AnyType()))

    def generate_code(self, indent_level, variable_map):
        items_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        out_var = self.get_code_variable_name()
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = (
            f"{indent}# {comment}\n"
            f"{indent}_seen = set()\n"
            f"{indent}{out_var} = []\n"
            f"{indent}for _x in {items_var}:\n"
            f"{indent}    _k = repr(_x)\n"
            f"{indent}    if _k not in _seen:\n"
            f"{indent}        _seen.add(_k); {out_var}.append(_x)"
        )
        return code

class RemoveNullsNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 220, 80, title="Remove Nulls")
        self.add_input("items", [ArrayType(AnyType())])
        self.add_output("result", [ArrayType(AnyType())])
        self._update_socket_positions()

    def compute(self):
        error, items = self.get_inputs_safely(0, defaults=[[]])
        if error:
            self.values["result"] = error
            return
        out = [x for x in (items or []) if x is not None]
        self.set_output_safely("result", out, ArrayType(AnyType()))

    def generate_code(self, indent_level, variable_map):
        items_var = variable_map.get(self.input_sockets[0].get('connected_to'), "[]")
        out_var = self.get_code_variable_name()
        variable_map[id(self)] = out_var
        indent = "    " * indent_level
        comment = self.get_code_comment()
        code = f"{indent}# {comment}\n{indent}{out_var} = [x for x in {items_var} if x is not None]"
        return code

class SchemaValidateNode(Node):
    def __init__(self, x, y):
        super().__init__(x, y, 300, 100, title="Schema Validate")
        # Either dict or array of dicts
        self.add_input("data", [DictType(), ArrayType(DictType())])
        self.add_input("required", [ArrayType(StringType())])
        self.add_output("is_valid", [BoolType()])
        self.add_output("value", [AnyType()])
        self._update_socket_positions()

    def compute(self):
        error, data, req = self.get_inputs_safely(0, 1, defaults=[{}, []])
        if error:
            self.values["is_valid"] = error
            self.values["value"] = error
            return
        def check_row(row, required):
            if not isinstance(row, dict):
                return False
            for k in required or []:
                if k not in row or row.get(k) is None:
                    return False
            return True
        try:
            valid = True
            if isinstance(data, list):
                valid = all(check_row(r, req) for r in data)
            elif isinstance(data, dict):
                valid = check_row(data, req)
            else:
                valid = False
            self.set_output_safely("is_valid", bool(valid), BoolType())
            # Pass-through value
            self.set_output_safely("value", data, AnyType())
        except Exception as e:
            err = create_error_value(str(e), self)
            self.values["is_valid"] = err
            self.values["value"] = err

    def generate_code(self, indent_level, variable_map):
        data_var = variable_map.get(self.input_sockets[0].get('connected_to'), "{}")
        req_var = variable_map.get(self.input_sockets[1].get('connected_to'), "[]")
        out_valid = self.get_code_variable_name()
        out_value = f"{out_valid}_value"
        variable_map[id(self)] = out_value
        indent = "    " * indent_level
        comment = self.get_code_comment()
        helper = (
            f"{indent}# {comment}\n"
            f"{indent}def _vipr_schema_check(row, required):\n"
            f"{indent}    if not isinstance(row, dict):\n"
            f"{indent}        return False\n"
            f"{indent}    for _k in required:\n"
            f"{indent}        if _k not in row or row.get(_k) is None:\n"
            f"{indent}            return False\n"
            f"{indent}    return True\n"
        )
        code = (
            f"{helper}"
            f"{indent}{out_valid} = False\n"
            f"{indent}if isinstance({data_var}, list):\n"
            f"{indent}    {out_valid} = all(_vipr_schema_check(r, {req_var}) for r in {data_var})\n"
            f"{indent}elif isinstance({data_var}, dict):\n"
            f"{indent}    {out_valid} = _vipr_schema_check({data_var}, {req_var})\n"
            f"{indent}else:\n"
            f"{indent}    {out_valid} = False\n"
            f"{indent}{out_value} = {data_var}"
        )
        return code
