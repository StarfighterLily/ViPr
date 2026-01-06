import pytest
import pygame

from nodes.input_nodes import MatrixNode, ArrayNode
from nodes.collection_nodes import (
    MatrixAddNode, MatrixSubtractNode, MatrixMultiplyNode, MatrixDotProductNode,
    MatrixDeterminantNode, MatrixInverseNode, MatrixRankNode, MatrixEigenNode,
    MatrixQRDecompositionNode, MatrixSVDNode, MatrixLUDecompositionNode,
)
from type_system import MatrixType, IntType, FloatType


pygame.init()


def connect_nodes(source_node, source_socket_idx, target_node, target_socket_idx):
    connection = {
        'source_node': source_node,
        'source_socket': source_node.output_sockets[source_socket_idx],
        'target_node': target_node,
        'target_socket': target_node.input_sockets[target_socket_idx]
    }
    target_node.input_sockets[target_socket_idx]['connection'] = connection
    return connection


def test_matrix_add_compute():
    a = MatrixNode(0, 0, value="[[1, 2], [3, 4]]")
    b = MatrixNode(0, 0, value="[[4, 3], [2, 1]]")
    a.compute()
    b.compute()

    add_node = MatrixAddNode(0, 0)
    connect_nodes(a, 0, add_node, 0)
    connect_nodes(b, 0, add_node, 1)
    add_node.compute()

    result = add_node.values["result"]
    assert result.value == [[5, 5], [5, 5]]
    assert isinstance(result.type, MatrixType)


def test_matrix_subtract_compute():
    a = MatrixNode(0, 0, value="[[5, 5], [5, 5]]")
    b = MatrixNode(0, 0, value="[[1, 2], [3, 4]]")
    a.compute()
    b.compute()

    node = MatrixSubtractNode(0, 0)
    connect_nodes(a, 0, node, 0)
    connect_nodes(b, 0, node, 1)
    node.compute()

    result = node.values["result"]
    assert result.value == [[4, 3], [2, 1]]


def test_matrix_multiply_compute():
    a = MatrixNode(0, 0, value="[[1, 2, 3], [4, 5, 6]]")
    b = MatrixNode(0, 0, value="[[7], [8], [9]]")
    a.compute()
    b.compute()

    node = MatrixMultiplyNode(0, 0)
    connect_nodes(a, 0, node, 0)
    connect_nodes(b, 0, node, 1)
    node.compute()

    result = node.values["result"]
    assert result.value == [[50], [122]]


def test_matrix_dot_product_compute():
    vec_a = ArrayNode(0, 0, value=[1, 2, 3])
    vec_b = ArrayNode(0, 0, value=[4, 5, 6])
    vec_a.compute()
    vec_b.compute()

    node = MatrixDotProductNode(0, 0)
    connect_nodes(vec_a, 0, node, 0)
    connect_nodes(vec_b, 0, node, 1)
    node.compute()

    result = node.values["dot"]
    assert result.value == 32
    assert isinstance(result.type, FloatType)


def test_matrix_determinant_compute():
    matrix = MatrixNode(0, 0, value="[[1, 2], [3, 4]]")
    matrix.compute()

    node = MatrixDeterminantNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    result = node.values["determinant"]
    assert pytest.approx(result.value, rel=1e-8) == -2.0


def test_matrix_inverse_compute():
    matrix = MatrixNode(0, 0, value="[[4, 7], [2, 6]]")
    matrix.compute()

    node = MatrixInverseNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    result = node.values["inverse"]
    assert pytest.approx(result.value[0][0], rel=1e-8) == 0.6
    assert pytest.approx(result.value[0][1], rel=1e-8) == -0.7
    assert pytest.approx(result.value[1][0], rel=1e-8) == -0.2
    assert pytest.approx(result.value[1][1], rel=1e-8) == 0.4


def test_matrix_rank_compute():
    matrix = MatrixNode(0, 0, value="[[1, 2], [2, 4]]")
    matrix.compute()

    node = MatrixRankNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    result = node.values["rank"]
    assert result.value == 1
    assert isinstance(result.type, IntType)


def test_matrix_eigen_compute_numpy():
    np = pytest.importorskip("numpy")
    matrix = MatrixNode(0, 0, value="[[1, 2], [2, 1]]")
    matrix.compute()

    node = MatrixEigenNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    values, vectors = node.values["result"].value
    assert pytest.approx(sorted(values)) == [-1.0, 3.0]
    a = np.array([[1, 2], [2, 1]], dtype=float)
    for val, vec in zip(values, vectors):
        v = np.array(vec)
        assert np.allclose(a.dot(v), val * v)


def test_matrix_qr_compute_numpy():
    np = pytest.importorskip("numpy")
    matrix = MatrixNode(0, 0, value="[[12, -51], [6, 167], [-4, 24]]")
    matrix.compute()

    node = MatrixQRDecompositionNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    q, r = node.values["result"].value
    a = np.array([[12, -51], [6, 167], [-4, 24]], dtype=float)
    q_mat = np.array(q)
    r_mat = np.array(r)
    assert np.allclose(q_mat @ r_mat, a)


def test_matrix_svd_compute_numpy():
    np = pytest.importorskip("numpy")
    matrix = MatrixNode(0, 0, value="[[1, 0, 0], [0, 2, 0], [0, 0, 3]]")
    matrix.compute()

    node = MatrixSVDNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    u, s_vals, vh = node.values["result"].value
    assert pytest.approx(s_vals) == [3.0, 2.0, 1.0]
    # reconstruct to confirm correctness
    s_matrix = np.zeros((len(u), len(vh)))
    for i in range(min(len(s_vals), s_matrix.shape[0], s_matrix.shape[1])):
        s_matrix[i][i] = s_vals[i]
    approx = np.array(u) @ s_matrix @ np.array(vh)
    assert np.allclose(approx, np.array([[1, 0, 0], [0, 2, 0], [0, 0, 3]]))


def test_matrix_lu_compute():
    matrix = MatrixNode(0, 0, value="[[2, 1, 1], [4, -6, 0], [-2, 7, 2]]")
    matrix.compute()

    node = MatrixLUDecompositionNode(0, 0)
    connect_nodes(matrix, 0, node, 0)
    node.compute()

    p, l, u = node.values["result"].value

    def matmul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]

    original = [[2.0, 1.0, 1.0], [4.0, -6.0, 0.0], [-2.0, 7.0, 2.0]]
    left = matmul(p, original)
    right = matmul(l, u)
    for i in range(len(left)):
        for j in range(len(left[0])):
            assert left[i][j] == pytest.approx(right[i][j])
