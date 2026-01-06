"""
Specialized math & science nodes (Category 11).
Provides complex arithmetic, symbolic differentiation, graph algorithms,
probability distributions, numerical methods, simple physics updates,
and chemistry helpers.
"""
import heapq
import math
from nodes.base import Node
from type_system import (
    IntType,
    FloatType,
    StringType,
    BoolType,
    ArrayType,
    DictType,
    TupleType,
    AnyType,
    create_error_value,
)

try:  # Optional dependency for symbolic math
    import sympy as _sp

    SYMPY_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency
    SYMPY_AVAILABLE = False


_COMPLEX_TYPE = TupleType([FloatType(), FloatType()])
_GRAPH_TYPE = DictType(AnyType(), DictType(AnyType(), FloatType()))
_VECTOR2_TYPE = TupleType([FloatType(), FloatType()])


def _coerce_complex(value):
    """Normalize any supported complex representation to a (real, imag) tuple."""
    if isinstance(value, complex):
        return (float(value.real), float(value.imag))
    if isinstance(value, (list, tuple)) and len(value) == 2:
        try:
            return (float(value[0]), float(value[1]))
        except Exception:
            return None
    return None


def _coerce_vec2(value):
    """Normalize a 2D vector-like value to a tuple of floats."""
    if isinstance(value, (list, tuple)) and len(value) == 2:
        try:
            return (float(value[0]), float(value[1]))
        except Exception:
            return None
    return None


class ComplexFromPartsNode(Node):
    """Create a complex number from real and imaginary components."""

    def __init__(self, x, y):
        super().__init__(x, y, 150, 60, title="Complex From Parts")
        self.add_inputs(("real", [IntType(), FloatType()]), ("imag", [IntType(), FloatType()]))
        self.add_output("complex", [_COMPLEX_TYPE])
        self._update_socket_positions()

    def compute(self):
        error, real, imag = self.get_inputs_safely(0, 1, defaults=[0.0, 0.0])
        if error:
            self.values["complex"] = error
            return
        complex_value = (float(real), float(imag))
        self.set_output_safely("complex", complex_value, _COMPLEX_TYPE)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        real_var = variable_map.get(self.input_sockets[0].get("connected_to"), "0.0")
        imag_var = variable_map.get(self.input_sockets[1].get("connected_to"), "0.0")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        return f"{indent}{output_var} = (float({real_var}), float({imag_var}))"


class ComplexAddNode(Node):
    """Add two complex numbers represented as (real, imag)."""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 60, title="Complex Add")
        self.add_inputs(("A", [_COMPLEX_TYPE, AnyType()]), ("B", [_COMPLEX_TYPE, AnyType()]))
        self.add_output("complex", [_COMPLEX_TYPE])
        self._update_socket_positions()

    def compute(self):
        error, a, b = self.get_inputs_safely(0, 1, defaults=[(0.0, 0.0), (0.0, 0.0)])
        if error:
            self.values["complex"] = error
            return
        a_t = _coerce_complex(a)
        b_t = _coerce_complex(b)
        if a_t is None or b_t is None:
            self.values["complex"] = create_error_value("Invalid complex input; expected (real, imag)")
            return
        result = (a_t[0] + b_t[0], a_t[1] + b_t[1])
        self.set_output_safely("complex", result, _COMPLEX_TYPE)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        a_var = variable_map.get(self.input_sockets[0].get("connected_to"), "(0.0, 0.0)")
        b_var = variable_map.get(self.input_sockets[1].get("connected_to"), "(0.0, 0.0)")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        return (
            f"{indent}a_r, a_i = {a_var}\n"
            f"{indent}b_r, b_i = {b_var}\n"
            f"{indent}{output_var} = (a_r + b_r, a_i + b_i)"
        )


class ComplexMultiplyNode(Node):
    """Multiply two complex numbers represented as (real, imag)."""

    def __init__(self, x, y):
        super().__init__(x, y, 160, 60, title="Complex Multiply")
        self.add_inputs(("A", [_COMPLEX_TYPE, AnyType()]), ("B", [_COMPLEX_TYPE, AnyType()]))
        self.add_output("complex", [_COMPLEX_TYPE])
        self._update_socket_positions()

    def compute(self):
        error, a, b = self.get_inputs_safely(0, 1, defaults=[(0.0, 0.0), (0.0, 0.0)])
        if error:
            self.values["complex"] = error
            return
        a_t = _coerce_complex(a)
        b_t = _coerce_complex(b)
        if a_t is None or b_t is None:
            self.values["complex"] = create_error_value("Invalid complex input; expected (real, imag)")
            return
        real_part = a_t[0] * b_t[0] - a_t[1] * b_t[1]
        imag_part = a_t[0] * b_t[1] + a_t[1] * b_t[0]
        self.set_output_safely("complex", (real_part, imag_part), _COMPLEX_TYPE)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        a_var = variable_map.get(self.input_sockets[0].get("connected_to"), "(0.0, 0.0)")
        b_var = variable_map.get(self.input_sockets[1].get("connected_to"), "(0.0, 0.0)")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        return (
            f"{indent}a_r, a_i = {a_var}\n"
            f"{indent}b_r, b_i = {b_var}\n"
            f"{indent}{output_var} = (a_r * b_r - a_i * b_i, a_r * b_i + a_i * b_r)"
        )


class ComplexMagnitudeNode(Node):
    """Compute magnitude of a complex number."""

    def __init__(self, x, y):
        super().__init__(x, y, 140, 60, title="Complex Magnitude")
        self.add_input("complex", [_COMPLEX_TYPE, AnyType()])
        self.add_output("magnitude", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, val = self.get_inputs_safely(0, defaults=[(0.0, 0.0)])
        if error:
            self.values["magnitude"] = error
            return
        c_val = _coerce_complex(val)
        if c_val is None:
            self.values["magnitude"] = create_error_value("Invalid complex input; expected (real, imag)")
            return
        mag = math.sqrt(c_val[0] ** 2 + c_val[1] ** 2)
        self.set_output_safely("magnitude", mag, FloatType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        val_var = variable_map.get(self.input_sockets[0].get("connected_to"), "(0.0, 0.0)")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        return (
            f"{indent}import math\n"
            f"{indent}c_r, c_i = {val_var}\n"
            f"{indent}{output_var} = math.sqrt(c_r ** 2 + c_i ** 2)"
        )


class SymbolicDerivativeNode(Node):
    """Compute symbolic derivative of an expression with respect to a variable."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 70, title="Symbolic Derivative")
        self.add_inputs(("expression", [StringType()]), ("variable", [StringType()]))
        self.add_output("derivative", [StringType()])
        self._update_socket_positions()

    def compute(self):
        error, expr, var = self.get_inputs_safely(0, 1, defaults=["x", "x"])
        if error:
            self.values["derivative"] = error
            return
        if not SYMPY_AVAILABLE:
            msg = "sympy not installed. Install with: pip install sympy"
            self.values["derivative"] = create_error_value(msg, self)
            return
        try:
            symbol = _sp.symbols(var)
            derivative = _sp.diff(_sp.sympify(expr), symbol)
            self.set_output_safely("derivative", str(derivative), StringType())
        except Exception as exc:  # pragma: no cover - symbolic failures
            self.values["derivative"] = create_error_value(f"Symbolic diff error: {exc}", self)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        expr_var = variable_map.get(self.input_sockets[0].get("connected_to"), "'x'")
        var_var = variable_map.get(self.input_sockets[1].get("connected_to"), "'x'")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        return (
            f"{indent}try:\n"
            f"{indent}    import sympy as _sp\n"
            f"{indent}    _sym = _sp.symbols({var_var})\n"
            f"{indent}    {output_var} = str(_sp.diff(_sp.sympify({expr_var}), _sym))\n"
            f"{indent}except Exception as _sym_err:\n"
            f"{indent}    {output_var} = f'Error: {{_sym_err}}'"
        )


def _normalize_graph(graph):
    """Ensure graph is dict -> dict mapping with float weights."""
    if not isinstance(graph, dict):
        return None
    normalized = {}
    try:
        for node, neighbors in graph.items():
            if not isinstance(neighbors, dict):
                return None
            normalized[node] = {nbr: float(wt) for nbr, wt in neighbors.items()}
        return normalized
    except Exception:
        return None


class GraphShortestPathNode(Node):
    """Compute shortest path using Dijkstra for weighted graphs."""

    def __init__(self, x, y):
        super().__init__(x, y, 190, 70, title="Shortest Path")
        self.add_inputs(("graph", [_GRAPH_TYPE]), ("start", [AnyType()]), ("end", [AnyType()]))
        self.add_output("path", [ArrayType(AnyType())])
        self.add_output("distance", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, graph, start, end = self.get_inputs_safely(0, 1, 2, defaults=[{}, None, None])
        if error:
            self.values["path"] = error
            self.values["distance"] = error
            return
        normalized = _normalize_graph(graph)
        if normalized is None:
            err = create_error_value("Graph must be dict of dict weights", self)
            self.values["path"] = err
            self.values["distance"] = err
            return
        if start not in normalized or end not in normalized:
            err = create_error_value("Start or end node missing in graph", self)
            self.values["path"] = err
            self.values["distance"] = err
            return

        dist = {node: math.inf for node in normalized}
        prev = {}
        dist[start] = 0.0
        heap = [(0.0, start)]

        while heap:
            current_dist, node = heapq.heappop(heap)
            if current_dist > dist[node]:
                continue
            if node == end:
                break
            for nbr, weight in normalized[node].items():
                alt = current_dist + float(weight)
                if alt < dist.get(nbr, math.inf):
                    dist[nbr] = alt
                    prev[nbr] = node
                    heapq.heappush(heap, (alt, nbr))

        if dist.get(end, math.inf) == math.inf:
            err = create_error_value("No path found between nodes", self)
            self.values["path"] = err
            self.values["distance"] = err
            return

        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()

        self.set_output_safely("path", path, ArrayType(AnyType()))
        self.set_output_safely("distance", float(dist[end]), FloatType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        graph_var = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        start_var = variable_map.get(self.input_sockets[1].get("connected_to"), "None")
        end_var = variable_map.get(self.input_sockets[2].get("connected_to"), "None")
        dist_var = self.get_code_variable_name()
        path_var = f"{dist_var}_path"
        variable_map[id(self)] = dist_var
        return (
            f"{indent}import math, heapq\n"
            f"{indent}_graph = {graph_var}\n"
            f"{indent}_start, _end = {start_var}, {end_var}\n"
            f"{indent}{dist_var} = math.inf\n"
            f"{indent}{path_var} = []\n"
            f"{indent}if isinstance(_graph, dict) and _start in _graph and _end in _graph:\n"
            f"{indent}    _dist = {{node: math.inf for node in _graph}}\n"
            f"{indent}    _prev = {{}}\n"
            f"{indent}    _dist[_start] = 0.0\n"
            f"{indent}    _heap = [(0.0, _start)]\n"
            f"{indent}    while _heap:\n"
            f"{indent}        _cd, _n = heapq.heappop(_heap)\n"
            f"{indent}        if _cd > _dist.get(_n, math.inf):\n"
            f"{indent}            continue\n"
            f"{indent}        if _n == _end:\n"
            f"{indent}            break\n"
            f"{indent}        for _nbr, _w in _graph.get(_n, {{}}).items():\n"
            f"{indent}            _alt = _cd + float(_w)\n"
            f"{indent}            if _alt < _dist.get(_nbr, math.inf):\n"
            f"{indent}                _dist[_nbr] = _alt\n"
            f"{indent}                _prev[_nbr] = _n\n"
            f"{indent}                heapq.heappush(_heap, (_alt, _nbr))\n"
            f"{indent}    if _dist.get(_end, math.inf) < math.inf:\n"
            f"{indent}        {dist_var} = _dist[_end]\n"
            f"{indent}        _path = [_end]\n"
            f"{indent}        while _path[-1] != _start:\n"
            f"{indent}            _path.append(_prev[_path[-1]])\n"
            f"{indent}        _path.reverse()\n"
            f"{indent}        {path_var} = _path\n"
        )


class GraphMSTNode(Node):
    """Compute Minimum Spanning Tree (Prim) for an undirected weighted graph."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 70, title="Minimum Spanning Tree")
        self.add_input("graph", [_GRAPH_TYPE])
        self.add_output("edges", [ArrayType(AnyType())])
        self.add_output("total_weight", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, graph = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.values["edges"] = error
            self.values["total_weight"] = error
            return
        normalized = _normalize_graph(graph)
        if normalized is None:
            err = create_error_value("Graph must be dict of dict weights", self)
            self.values["edges"] = err
            self.values["total_weight"] = err
            return
        if not normalized:
            self.set_output_safely("edges", [], ArrayType(AnyType()))
            self.set_output_safely("total_weight", 0.0, FloatType())
            return

        start = next(iter(normalized))
        visited = {start}
        edges = []
        heap = []
        for nbr, wt in normalized[start].items():
            heapq.heappush(heap, (wt, start, nbr))

        total = 0.0
        while heap:
            wt, u, v = heapq.heappop(heap)
            if v in visited:
                continue
            visited.add(v)
            edges.append((u, v, float(wt)))
            total += float(wt)
            for nbr, w in normalized.get(v, {}).items():
                if nbr not in visited:
                    heapq.heappush(heap, (w, v, nbr))

        self.set_output_safely("edges", edges, ArrayType(AnyType()))
        self.set_output_safely("total_weight", total, FloatType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        graph_var = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        weight_var = self.get_code_variable_name()
        edges_var = f"{weight_var}_edges"
        variable_map[id(self)] = weight_var
        return (
            f"{indent}import heapq\n"
            f"{indent}_graph = {graph_var}\n"
            f"{indent}{weight_var} = 0.0\n"
            f"{indent}{edges_var} = []\n"
            f"{indent}if isinstance(_graph, dict) and _graph:\n"
            f"{indent}    _start = next(iter(_graph))\n"
            f"{indent}    _visited = {{_start}}\n"
            f"{indent}    _heap = []\n"
            f"{indent}    for _nbr, _wt in _graph.get(_start, {{}}).items():\n"
            f"{indent}        heapq.heappush(_heap, (_wt, _start, _nbr))\n"
            f"{indent}    while _heap:\n"
            f"{indent}        _wt, _u, _v = heapq.heappop(_heap)\n"
            f"{indent}        if _v in _visited:\n"
            f"{indent}            continue\n"
            f"{indent}        _visited.add(_v)\n"
            f"{indent}        {edges_var}.append((_u, _v, float(_wt)))\n"
            f"{indent}        {weight_var} += float(_wt)\n"
            f"{indent}        for _nbr, _w in _graph.get(_v, {{}}).items():\n"
            f"{indent}            if _nbr not in _visited:\n"
            f"{indent}                heapq.heappush(_heap, (_w, _v, _nbr))\n"
        )


class GraphConnectivityNode(Node):
    """Check if an undirected graph is connected."""

    def __init__(self, x, y):
        super().__init__(x, y, 160, 60, title="Graph Connectivity")
        self.add_input("graph", [_GRAPH_TYPE])
        self.add_output("connected", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, graph = self.get_inputs_safely(0, defaults=[{}])
        if error:
            self.values["connected"] = error
            return
        normalized = _normalize_graph(graph)
        if normalized is None:
            self.values["connected"] = create_error_value("Graph must be dict of dict weights", self)
            return
        if not normalized:
            self.set_output_safely("connected", False, BoolType())
            return
        start = next(iter(normalized))
        visited = {start}
        stack = [start]
        while stack:
            node = stack.pop()
            for nbr in normalized.get(node, {}):
                if nbr not in visited:
                    visited.add(nbr)
                    stack.append(nbr)
        self.set_output_safely("connected", len(visited) == len(normalized), BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        graph_var = variable_map.get(self.input_sockets[0].get("connected_to"), "{}")
        output_var = self.get_code_variable_name()
        variable_map[id(self)] = output_var
        return (
            f"{indent}_graph = {graph_var}\n"
            f"{indent}{output_var} = False\n"
            f"{indent}if isinstance(_graph, dict) and _graph:\n"
            f"{indent}    _start = next(iter(_graph))\n"
            f"{indent}    _visited = {{_start}}\n"
            f"{indent}    _stack = [_start]\n"
            f"{indent}    while _stack:\n"
            f"{indent}        _n = _stack.pop()\n"
            f"{indent}        for _nbr in _graph.get(_n, {{}}):\n"
            f"{indent}            if _nbr not in _visited:\n"
            f"{indent}                _visited.add(_nbr)\n"
            f"{indent}                _stack.append(_nbr)\n"
            f"{indent}    {output_var} = len(_visited) == len(_graph)\n"
        )


class NormalDistributionNode(Node):
    """Evaluate PDF and CDF of a normal distribution."""

    def __init__(self, x, y):
        super().__init__(x, y, 170, 70, title="Normal Distribution")
        self.add_inputs(("x", [FloatType(), IntType()]), ("mean", [FloatType(), IntType()]), ("std", [FloatType(), IntType()]))
        self.add_output("pdf", [FloatType()])
        self.add_output("cdf", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, x_val, mean, std = self.get_inputs_safely(0, 1, 2, defaults=[0.0, 0.0, 1.0])
        if error:
            self.values["pdf"] = error
            self.values["cdf"] = error
            return
        std = float(std)
        if std <= 0:
            err = create_error_value("Standard deviation must be positive", self)
            self.values["pdf"] = err
            self.values["cdf"] = err
            return
        z = (float(x_val) - float(mean)) / std
        pdf = (1.0 / (std * math.sqrt(2 * math.pi))) * math.exp(-0.5 * z * z)
        cdf = 0.5 * (1 + math.erf(z / math.sqrt(2)))
        self.set_output_safely("pdf", pdf, FloatType())
        self.set_output_safely("cdf", cdf, FloatType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        x_var = variable_map.get(self.input_sockets[0].get("connected_to"), "0.0")
        mean_var = variable_map.get(self.input_sockets[1].get("connected_to"), "0.0")
        std_var = variable_map.get(self.input_sockets[2].get("connected_to"), "1.0")
        output_var = self.get_code_variable_name()
        cdf_var = f"{output_var}_cdf"
        variable_map[id(self)] = output_var
        return (
            f"{indent}import math\n"
            f"{indent}_std = float({std_var})\n"
            f"{indent}if _std <= 0:\n"
            f"{indent}    {output_var} = 0.0\n"
            f"{indent}    {cdf_var} = 0.0\n"
            f"{indent}else:\n"
            f"{indent}    _z = (float({x_var}) - float({mean_var})) / _std\n"
            f"{indent}    {output_var} = (1.0 / (_std * math.sqrt(2 * math.pi))) * math.exp(-0.5 * _z * _z)\n"
            f"{indent}    {cdf_var} = 0.5 * (1 + math.erf(_z / math.sqrt(2)))\n"
        )


class BisectionRootNode(Node):
    """Find a root of a polynomial using the bisection method."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 80, title="Bisection Root")
        self.add_inputs(
            ("coefficients", [ArrayType(FloatType()), ArrayType(IntType())]),
            ("lower", [FloatType(), IntType()]),
            ("upper", [FloatType(), IntType()]),
            ("tolerance", [FloatType(), IntType()]),
            ("max_iter", [IntType()]),
        )
        self.add_output("root", [FloatType()])
        self.add_output("iterations", [IntType()])
        self._update_socket_positions()

    @staticmethod
    def _poly_eval(coeffs, x_val):
        result = 0.0
        for coeff in coeffs:
            result = result * x_val + float(coeff)
        return result

    def compute(self):
        error, coeffs, lower, upper, tol, max_iter = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[[], -1.0, 1.0, 1e-6, 100]
        )
        if error:
            self.values["root"] = error
            self.values["iterations"] = error
            return
        if not coeffs:
            err = create_error_value("Coefficients array cannot be empty", self)
            self.values["root"] = err
            self.values["iterations"] = err
            return
        try:
            coeffs_list = [float(c) for c in coeffs]
        except Exception:
            err = create_error_value("Coefficients must be numeric", self)
            self.values["root"] = err
            self.values["iterations"] = err
            return

        lower = float(lower)
        upper = float(upper)
        tol = float(tol)
        max_iter = int(max_iter)

        f_lower = self._poly_eval(coeffs_list, lower)
        f_upper = self._poly_eval(coeffs_list, upper)
        if f_lower * f_upper > 0:
            err = create_error_value("Bisection requires opposite signs at interval bounds", self)
            self.values["root"] = err
            self.values["iterations"] = err
            return

        root = lower
        iterations = 0
        for i in range(max_iter):
            iterations = i + 1
            mid = (lower + upper) / 2.0
            f_mid = self._poly_eval(coeffs_list, mid)
            root = mid
            if abs(f_mid) < tol or abs(upper - lower) < tol:
                break
            if f_lower * f_mid <= 0:
                upper, f_upper = mid, f_mid
            else:
                lower, f_lower = mid, f_mid

        self.set_output_safely("root", root, FloatType())
        self.set_output_safely("iterations", iterations, IntType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        coeffs_var = variable_map.get(self.input_sockets[0].get("connected_to"), "[]")
        lower_var = variable_map.get(self.input_sockets[1].get("connected_to"), "-1.0")
        upper_var = variable_map.get(self.input_sockets[2].get("connected_to"), "1.0")
        tol_var = variable_map.get(self.input_sockets[3].get("connected_to"), "1e-6")
        iter_var = variable_map.get(self.input_sockets[4].get("connected_to"), "100")
        output_var = self.get_code_variable_name()
        iters_out = f"{output_var}_iters"
        variable_map[id(self)] = output_var
        return (
            f"{indent}def _bisect_eval(coeffs, x_val):\n"
            f"{indent}    _r = 0.0\n"
            f"{indent}    for _c in coeffs:\n"
            f"{indent}        _r = _r * x_val + float(_c)\n"
            f"{indent}    return _r\n"
            f"{indent}_coeffs = list({coeffs_var})\n"
            f"{indent}_lower, _upper = float({lower_var}), float({upper_var})\n"
            f"{indent}_tol = float({tol_var})\n"
            f"{indent}_max_iter = int({iter_var})\n"
            f"{indent}{output_var}, {iters_out} = _lower, 0\n"
            f"{indent}if _coeffs:\n"
            f"{indent}    _f_low = _bisect_eval(_coeffs, _lower)\n"
            f"{indent}    _f_up = _bisect_eval(_coeffs, _upper)\n"
            f"{indent}    if _f_low * _f_up <= 0:\n"
            f"{indent}        for _i in range(_max_iter):\n"
            f"{indent}            {iters_out} = _i + 1\n"
            f"{indent}            _mid = (_lower + _upper) / 2.0\n"
            f"{indent}            _f_mid = _bisect_eval(_coeffs, _mid)\n"
            f"{indent}            {output_var} = _mid\n"
            f"{indent}            if abs(_f_mid) < _tol or abs(_upper - _lower) < _tol:\n"
            f"{indent}                break\n"
            f"{indent}            if _f_low * _f_mid <= 0:\n"
            f"{indent}                _upper, _f_up = _mid, _f_mid\n"
            f"{indent}            else:\n"
            f"{indent}                _lower, _f_low = _mid, _f_mid\n"
        )


class RigidBodyStepNode(Node):
    """Integrate a simple 2D rigid body with acceleration, damping, and dt."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 80, title="Rigid Body Step")
        self.add_inputs(
            ("position", [_VECTOR2_TYPE, AnyType()]),
            ("velocity", [_VECTOR2_TYPE, AnyType()]),
            ("acceleration", [_VECTOR2_TYPE, AnyType()]),
            ("dt", [FloatType(), IntType()]),
            ("damping", [FloatType(), IntType()]),
        )
        self.add_output("position", [_VECTOR2_TYPE])
        self.add_output("velocity", [_VECTOR2_TYPE])
        self._update_socket_positions()

    def compute(self):
        error, pos, vel, acc, dt, damping = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=[(0.0, 0.0), (0.0, 0.0), (0.0, 0.0), 0.016, 0.0]
        )
        if error:
            self.values["position"] = error
            self.values["velocity"] = error
            return
        pos_t = _coerce_vec2(pos)
        vel_t = _coerce_vec2(vel)
        acc_t = _coerce_vec2(acc)
        if pos_t is None or vel_t is None or acc_t is None:
            err = create_error_value("Position, velocity, acceleration must be 2D tuples", self)
            self.values["position"] = err
            self.values["velocity"] = err
            return
        dt = float(dt)
        damping = max(0.0, min(1.0, float(damping)))
        vx = vel_t[0] + acc_t[0] * dt
        vy = vel_t[1] + acc_t[1] * dt
        damping_factor = 1.0 - damping * dt
        damping_factor = max(0.0, damping_factor)
        vx *= damping_factor
        vy *= damping_factor
        px = pos_t[0] + vx * dt
        py = pos_t[1] + vy * dt
        new_pos = (px, py)
        new_vel = (vx, vy)
        self.set_output_safely("position", new_pos, _VECTOR2_TYPE)
        self.set_output_safely("velocity", new_vel, _VECTOR2_TYPE)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        pos_var = variable_map.get(self.input_sockets[0].get("connected_to"), "(0.0, 0.0)")
        vel_var = variable_map.get(self.input_sockets[1].get("connected_to"), "(0.0, 0.0)")
        acc_var = variable_map.get(self.input_sockets[2].get("connected_to"), "(0.0, 0.0)")
        dt_var = variable_map.get(self.input_sockets[3].get("connected_to"), "0.016")
        damp_var = variable_map.get(self.input_sockets[4].get("connected_to"), "0.0")
        output_var = self.get_code_variable_name()
        vel_out = f"{output_var}_vel"
        variable_map[id(self)] = output_var
        return (
            f"{indent}px, py = {pos_var}\n"
            f"{indent}vx, vy = {vel_var}\n"
            f"{indent}ax, ay = {acc_var}\n"
            f"{indent}_dt = float({dt_var})\n"
            f"{indent}_damp = max(0.0, min(1.0, float({damp_var})))\n"
            f"{indent}vx = (vx + ax * _dt) * max(0.0, 1.0 - _damp * _dt)\n"
            f"{indent}vy = (vy + ay * _dt) * max(0.0, 1.0 - _damp * _dt)\n"
            f"{indent}{output_var} = (px + vx * _dt, py + vy * _dt)\n"
            f"{indent}{vel_out} = (vx, vy)\n"
        )


class MolecularWeightNode(Node):
    """Calculate molecular weight from a chemical formula (supports parentheses)."""

    ATOMIC_WEIGHTS = {
        "H": 1.008,
        "C": 12.011,
        "N": 14.007,
        "O": 15.999,
        "Na": 22.989,
        "Mg": 24.305,
        "Al": 26.982,
        "Si": 28.085,
        "P": 30.974,
        "S": 32.06,
        "Cl": 35.45,
        "K": 39.098,
        "Ca": 40.078,
        "Fe": 55.845,
        "Cu": 63.546,
        "Zn": 65.38,
        "Br": 79.904,
        "Ag": 107.8682,
        "I": 126.90447,
    }

    def __init__(self, x, y):
        super().__init__(x, y, 190, 70, title="Molecular Weight")
        self.add_input("formula", [StringType()])
        self.add_output("weight", [FloatType()])
        self.add_output("breakdown", [DictType(StringType(), FloatType())])
        self._update_socket_positions()

    @classmethod
    def _parse_formula(cls, formula):
        stack = [{}]
        i = 0
        length = len(formula)
        while i < length:
            ch = formula[i]
            if ch == "(":
                stack.append({})
                i += 1
            elif ch == ")":
                i += 1
                multiplier = 0
                while i < length and formula[i].isdigit():
                    multiplier = multiplier * 10 + int(formula[i])
                    i += 1
                multiplier = multiplier or 1
                group = stack.pop()
                for element, count in group.items():
                    stack[-1][element] = stack[-1].get(element, 0) + count * multiplier
            elif ch.isalpha():
                element = ch
                i += 1
                if i < length and formula[i].islower():
                    element += formula[i]
                    i += 1
                count = 0
                while i < length and formula[i].isdigit():
                    count = count * 10 + int(formula[i])
                    i += 1
                count = count or 1
                stack[-1][element] = stack[-1].get(element, 0) + count
            else:
                i += 1  # skip unexpected characters
        return stack[0]

    def compute(self):
        error, formula = self.get_inputs_safely(0, defaults=["H2O"])
        if error:
            self.values["weight"] = error
            self.values["breakdown"] = error
            return
        try:
            composition = self._parse_formula(str(formula))
        except Exception as exc:
            err = create_error_value(f"Failed to parse formula: {exc}", self)
            self.values["weight"] = err
            self.values["breakdown"] = err
            return
        weight = 0.0
        for element, count in composition.items():
            if element not in self.ATOMIC_WEIGHTS:
                err = create_error_value(f"Unknown element: {element}", self)
                self.values["weight"] = err
                self.values["breakdown"] = err
                return
            weight += self.ATOMIC_WEIGHTS[element] * count
        self.set_output_safely("weight", weight, FloatType())
        self.set_output_safely("breakdown", {k: float(v) for k, v in composition.items()}, DictType(StringType(), FloatType()))

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        formula_var = variable_map.get(self.input_sockets[0].get("connected_to"), "'H2O'")
        output_var = self.get_code_variable_name()
        breakdown_var = f"{output_var}_composition"
        variable_map[id(self)] = output_var
        weights_repr = repr(self.ATOMIC_WEIGHTS)
        return (
            f"{indent}import re\n"
            f"{indent}_formula = str({formula_var})\n"
            f"{indent}{breakdown_var} = {{}}\n"
            f"{indent}{output_var} = 0.0\n"
            f"{indent}_weights = {weights_repr}\n"
            f"{indent}def _parse_formula(_f):\n"
            f"{indent}    _stack = [{{}}]\n"
            f"{indent}    _i, _n = 0, len(_f)\n"
            f"{indent}    while _i < _n:\n"
            f"{indent}        _ch = _f[_i]\n"
            f"{indent}        if _ch == '(':\n"
            f"{indent}            _stack.append({{}}); _i += 1\n"
            f"{indent}        elif _ch == ')':\n"
            f"{indent}            _i += 1\n"
            f"{indent}            _mul = 0\n"
            f"{indent}            while _i < _n and _f[_i].isdigit():\n"
            f"{indent}                _mul = _mul * 10 + int(_f[_i]); _i += 1\n"
            f"{indent}            _mul = _mul or 1\n"
            f"{indent}            _group = _stack.pop()\n"
            f"{indent}            for _el, _ct in _group.items():\n"
            f"{indent}                _stack[-1][_el] = _stack[-1].get(_el, 0) + _ct * _mul\n"
            f"{indent}        elif _ch.isalpha():\n"
            f"{indent}            _el = _ch; _i += 1\n"
            f"{indent}            if _i < _n and _f[_i].islower():\n"
            f"{indent}                _el += _f[_i]; _i += 1\n"
            f"{indent}            _ct = 0\n"
            f"{indent}            while _i < _n and _f[_i].isdigit():\n"
            f"{indent}                _ct = _ct * 10 + int(_f[_i]); _i += 1\n"
            f"{indent}            _ct = _ct or 1\n"
            f"{indent}            _stack[-1][_el] = _stack[-1].get(_el, 0) + _ct\n"
            f"{indent}        else:\n"
            f"{indent}            _i += 1\n"
            f"{indent}    return _stack[0]\n"
            f"{indent}try:\n"
            f"{indent}    {breakdown_var} = _parse_formula(_formula)\n"
            f"{indent}    {output_var} = 0.0\n"
            f"{indent}    for _el, _ct in {breakdown_var}.items():\n"
            f"{indent}        if _el not in _weights:\n"
            f"{indent}            {output_var} = 0.0\n"
            f"{indent}            break\n"
            f"{indent}        {output_var} += _weights[_el] * _ct\n"
            f"{indent}except Exception:\n"
            f"{indent}    {output_var} = 0.0\n"
        )


class StoichiometryNode(Node):
    """Compute product yield from a simple A->B stoichiometry ratio."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 70, title="Stoichiometry")
        self.add_inputs(
            ("reactant_moles", [FloatType(), IntType()]),
            ("reactant_coeff", [FloatType(), IntType()]),
            ("product_coeff", [FloatType(), IntType()]),
            ("product_molar_mass", [FloatType(), IntType()]),
        )
        self.add_output("product_moles", [FloatType()])
        self.add_output("product_mass", [FloatType()])
        self._update_socket_positions()

    def compute(self):
        error, moles_r, coeff_r, coeff_p, molar_mass_p = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[0.0, 1.0, 1.0, 1.0]
        )
        if error:
            self.values["product_moles"] = error
            self.values["product_mass"] = error
            return
        try:
            coeff_r = float(coeff_r)
            coeff_p = float(coeff_p)
            if coeff_r <= 0 or coeff_p <= 0:
                raise ValueError("Stoichiometric coefficients must be positive")
            moles_r = float(moles_r)
            molar_mass_p = float(molar_mass_p)
        except Exception as exc:
            err = create_error_value(f"Invalid stoichiometry inputs: {exc}", self)
            self.values["product_moles"] = err
            self.values["product_mass"] = err
            return
        product_moles = moles_r * (coeff_p / coeff_r)
        product_mass = product_moles * molar_mass_p
        self.set_output_safely("product_moles", product_moles, FloatType())
        self.set_output_safely("product_mass", product_mass, FloatType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        moles_var = variable_map.get(self.input_sockets[0].get("connected_to"), "0.0")
        coeff_r_var = variable_map.get(self.input_sockets[1].get("connected_to"), "1.0")
        coeff_p_var = variable_map.get(self.input_sockets[2].get("connected_to"), "1.0")
        molar_var = variable_map.get(self.input_sockets[3].get("connected_to"), "1.0")
        output_var = self.get_code_variable_name()
        mass_var = f"{output_var}_mass"
        variable_map[id(self)] = output_var
        return (
            f"{indent}try:\n"
            f"{indent}    _cr = float({coeff_r_var})\n"
            f"{indent}    _cp = float({coeff_p_var})\n"
            f"{indent}    _mr = float({moles_var})\n"
            f"{indent}    _mm = float({molar_var})\n"
            f"{indent}    if _cr <= 0 or _cp <= 0:\n"
            f"{indent}        raise ValueError('Coefficients must be positive')\n"
            f"{indent}    {output_var} = _mr * (_cp / _cr)\n"
            f"{indent}    {mass_var} = {output_var} * _mm\n"
            f"{indent}except Exception:\n"
            f"{indent}    {output_var} = 0.0\n"
            f"{indent}    {mass_var} = 0.0\n"
        )
