"""Unit tests for conditional and comparison nodes"""

from nodes.conditional_nodes import (
    EqualNode, NotEqualNode, GreaterThanNode, LessThanNode,
    GreaterOrEqualNode, LessOrEqualNode, IfNode,
)
from nodes.base import Node
from type_system import (
    IntType,
    FloatType,
    StringType,
    BoolType,
    AnyType,
    TypedValue,
    create_error_value,
)


class SimpleSource(Node):
    """A tiny source node used in tests. It exposes one output and pre-populates
    the `values` entry with a `TypedValue` (or an error TypedValue)."""

    def __init__(self, x, y, name="out", value=None, vtype=None):
        super().__init__(x, y, 50, 30, title="src")
        self.add_output(name, [vtype if vtype is not None else AnyType()])

        # Accept either a raw python value or an already-constructed TypedValue
        if isinstance(value, TypedValue):
            self.values[name] = value
        else:
            # if an error value (dict) was passed through, allow create_error_value
            if isinstance(value, dict) and value.get("type") == "error":
                # allow direct error dict (from create_error_value)
                self.values[name] = value
            else:
                self.values[name] = TypedValue(value, vtype if vtype is not None else AnyType())

    def compute(self):
        # source holds its value; nothing to compute
        return


def connect(src, src_name, target, target_index):
    """Simulate connecting `src` output to `target` input socket index."""
    src_socket = src.output_sockets[0]
    target.input_sockets[target_index]["connection"] = {
        "source_node": src,
        "source_socket": src_socket,
    }


def test_equal_and_not_equal_ints():
    a = SimpleSource(0, 0, value=5, vtype=IntType())
    b = SimpleSource(0, 0, value=5, vtype=IntType())

    node_eq = EqualNode(0, 0)
    node_neq = NotEqualNode(0, 0)

    connect(a, "out", node_eq, 0)
    connect(b, "out", node_eq, 1)
    connect(a, "out", node_neq, 0)
    connect(b, "out", node_neq, 1)

    node_eq.compute()
    node_neq.compute()

    assert isinstance(node_eq.values["out"], TypedValue)
    assert node_eq.values["out"].value is True

    assert isinstance(node_neq.values["out"], TypedValue)
    assert node_neq.values["out"].value is False


def test_greater_less_and_bounds():
    a = SimpleSource(0, 0, value=3, vtype=IntType())
    b = SimpleSource(0, 0, value=4, vtype=IntType())

    gt = GreaterThanNode(0, 0)
    lt = LessThanNode(0, 0)
    ge = GreaterOrEqualNode(0, 0)
    le = LessOrEqualNode(0, 0)

    connect(a, "out", gt, 0)
    connect(b, "out", gt, 1)
    connect(a, "out", lt, 0)
    connect(b, "out", lt, 1)
    connect(a, "out", ge, 0)
    connect(b, "out", ge, 1)
    connect(a, "out", le, 0)
    connect(b, "out", le, 1)

    gt.compute()
    lt.compute()
    ge.compute()
    le.compute()

    assert gt.values["out"].value is False
    assert lt.values["out"].value is True
    assert ge.values["out"].value is False
    assert le.values["out"].value is True


def test_string_comparisons():
    s1 = SimpleSource(0, 0, value="apple", vtype=StringType())
    s2 = SimpleSource(0, 0, value="banana", vtype=StringType())

    lt = LessThanNode(0, 0)
    gt = GreaterThanNode(0, 0)

    connect(s1, "out", lt, 0)
    connect(s2, "out", lt, 1)
    connect(s1, "out", gt, 0)
    connect(s2, "out", gt, 1)

    lt.compute()
    gt.compute()

    assert lt.values["out"].value is True
    assert gt.values["out"].value is False


def test_if_node_selects_and_propagates():
    cond_true = SimpleSource(0, 0, value=True, vtype=BoolType())
    cond_false = SimpleSource(0, 0, value=False, vtype=BoolType())
    true_src = SimpleSource(0, 0, value=123, vtype=IntType())
    false_src = SimpleSource(0, 0, value=999, vtype=IntType())

    # condition true
    if_node = IfNode(0, 0)
    connect(cond_true, "out", if_node, 0)
    connect(true_src, "out", if_node, 1)
    connect(false_src, "out", if_node, 2)
    if_node.compute()

    assert isinstance(if_node.values["out"], TypedValue)
    assert if_node.values["out"].value == 123

    # condition false
    if_node = IfNode(0, 0)
    connect(cond_false, "out", if_node, 0)
    connect(true_src, "out", if_node, 1)
    connect(false_src, "out", if_node, 2)
    if_node.compute()
    assert if_node.values["out"].value == 999

    # propagate error from condition
    err = create_error_value("bad cond")
    err_src = SimpleSource(0, 0, value=err, vtype=None)
    if_node = IfNode(0, 0)
    connect(err_src, "out", if_node, 0)
    connect(true_src, "out", if_node, 1)
    connect(false_src, "out", if_node, 2)
    if_node.compute()
    assert if_node.values["out"].is_error()
