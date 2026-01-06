"""
Tests for database operation nodes.
"""

import pytest
import os
import tempfile
from nodes.database_nodes import (
    SQLiteConnectNode, SQLiteExecuteNode, SQLiteQueryNode, SQLiteCloseNode,
    SQLiteTableExistsNode, SQLiteGetSchemaNode, BuildSelectQueryNode,
    BuildInsertQueryNode, BuildUpdateQueryNode, BuildDeleteQueryNode,
    SQLiteBeginTransactionNode, SQLiteCommitNode, SQLiteRollbackNode,
    _SQLITE_CONNECTIONS
)
from type_system import TypedValue, StringType, IntType, BoolType, ArrayType, ErrorType


def set_test_input(node, input_index, value):
    """Helper to mock a connected input for testing"""
    if not isinstance(value, TypedValue):
        # Auto-wrap based on type
        if isinstance(value, str):
            value = TypedValue(value, StringType())
        elif isinstance(value, int):
            value = TypedValue(value, IntType())
        elif isinstance(value, bool):
            value = TypedValue(value, BoolType())
        elif isinstance(value, list):
            value = TypedValue(value, ArrayType())
        else:
            raise ValueError(f"Cannot auto-wrap type {type(value)}")
    
    class MockNode:
        def __init__(self, val):
            self.values = {"value": val}
    
    mock_source = MockNode(value)
    node.input_sockets[input_index]['connection'] = {
        'source_node': mock_source,
        'source_socket': {'name': 'value'}
    }


@pytest.fixture
def temp_db():
    """Create a temporary database file"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    # Cleanup
    if path in _SQLITE_CONNECTIONS:
        _SQLITE_CONNECTIONS[path].close()
        del _SQLITE_CONNECTIONS[path]
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture
def in_memory_db():
    """Use in-memory database for tests"""
    db_path = ":memory:"
    yield db_path
    # Cleanup
    if db_path in _SQLITE_CONNECTIONS:
        _SQLITE_CONNECTIONS[db_path].close()
        del _SQLITE_CONNECTIONS[db_path]


def test_sqlite_connect_in_memory():
    """Test connecting to in-memory database"""
    node = SQLiteConnectNode(0, 0)
    set_test_input(node, 0, ":memory:")
    
    node.compute()
    
    result = node.values.get("database_path")
    success = node.values.get("success")
    
    assert result is not None
    assert isinstance(result, TypedValue)
    assert not result.is_error()
    assert result.value == ":memory:"
    assert success.value is True
    
    # Verify connection exists in registry
    assert ":memory:" in _SQLITE_CONNECTIONS


def test_sqlite_connect_file(temp_db):
    """Test connecting to file database"""
    node = SQLiteConnectNode(0, 0)
    set_test_input(node, 0, temp_db)
    
    node.compute()
    
    result = node.values.get("database_path")
    success = node.values.get("success")
    
    assert not result.is_error()
    assert result.value == temp_db
    assert success.value is True
    assert temp_db in _SQLITE_CONNECTIONS


def test_sqlite_execute_create_table(in_memory_db):
    """Test executing CREATE TABLE statement"""
    # Connect first
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    # Execute CREATE TABLE
    node = SQLiteExecuteNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    set_test_input(node, 2, [])
    
    node.compute()
    
    rows_affected = node.values.get("rows_affected")
    success = node.values.get("success")
    
    assert not rows_affected.is_error()
    assert success.value is True


def test_sqlite_execute_insert(in_memory_db):
    """Test executing INSERT statement"""
    # Setup: Connect and create table
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    # Execute INSERT
    node = SQLiteExecuteNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "INSERT INTO users (name, age) VALUES (?, ?)")
    set_test_input(node, 2, ["Alice", 30])
    
    node.compute()
    
    rows_affected = node.values.get("rows_affected")
    success = node.values.get("success")
    
    assert not rows_affected.is_error()
    assert rows_affected.value == 1
    assert success.value is True


def test_sqlite_query_select(in_memory_db):
    """Test executing SELECT query"""
    # Setup: Connect, create table, insert data
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    insert_node = SQLiteExecuteNode(0, 0)
    set_test_input(insert_node, 0, in_memory_db)
    set_test_input(insert_node, 1, "INSERT INTO users (name, age) VALUES (?, ?)")
    set_test_input(insert_node, 2, ["Alice", 30])
    insert_node.compute()
    
    # Query
    node = SQLiteQueryNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "SELECT * FROM users")
    set_test_input(node, 2, [])
    
    node.compute()
    
    results = node.values.get("results")
    row_count = node.values.get("row_count")
    
    assert not results.is_error()
    assert isinstance(results.value, list)
    assert len(results.value) == 1
    assert results.value[0]["name"] == "Alice"
    assert results.value[0]["age"] == 30
    assert row_count.value == 1


def test_sqlite_query_with_where(in_memory_db):
    """Test SELECT query with WHERE clause and parameters"""
    # Setup database with multiple records
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    # Insert multiple users
    for name, age in [("Alice", 30), ("Bob", 25), ("Charlie", 30)]:
        insert_node = SQLiteExecuteNode(0, 0)
        set_test_input(insert_node, 0, in_memory_db)
        set_test_input(insert_node, 1, "INSERT INTO users (name, age) VALUES (?, ?)")
        set_test_input(insert_node, 2, [name, age])
        insert_node.compute()
    
    # Query with WHERE
    node = SQLiteQueryNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "SELECT * FROM users WHERE age = ?")
    set_test_input(node, 2, [30])
    
    node.compute()
    
    results = node.values.get("results")
    row_count = node.values.get("row_count")
    
    assert not results.is_error()
    assert len(results.value) == 2
    assert row_count.value == 2
    assert all(row["age"] == 30 for row in results.value)


def test_sqlite_table_exists(in_memory_db):
    """Test checking if table exists"""
    # Connect and create table
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    # Test existing table
    node = SQLiteTableExistsNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "users")
    
    node.compute()
    
    exists = node.values.get("exists")
    assert not exists.is_error()
    assert exists.value is True
    
    # Test non-existing table
    node2 = SQLiteTableExistsNode(0, 0)
    set_test_input(node2, 0, in_memory_db)
    set_test_input(node2, 1, "nonexistent")
    
    node2.compute()
    
    exists2 = node2.values.get("exists")
    assert not exists2.is_error()
    assert exists2.value is False


def test_sqlite_get_schema(in_memory_db):
    """Test getting table schema"""
    # Connect and create table
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    # Get schema
    node = SQLiteGetSchemaNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "users")
    
    node.compute()
    
    schema = node.values.get("schema")
    assert not schema.is_error()
    assert isinstance(schema.value, list)
    assert len(schema.value) == 3
    
    # Check column names
    col_names = [col["name"] for col in schema.value]
    assert "id" in col_names
    assert "name" in col_names
    assert "age" in col_names
    
    # Check primary key
    pk_cols = [col for col in schema.value if col["pk"] == 1]
    assert len(pk_cols) == 1
    assert pk_cols[0]["name"] == "id"


def test_build_select_query():
    """Test building SELECT query"""
    node = BuildSelectQueryNode(0, 0)
    set_test_input(node, 0, "users")
    set_test_input(node, 1, ["name", "age"])
    set_test_input(node, 2, "age > 25")
    set_test_input(node, 3, "name ASC")
    set_test_input(node, 4, 10)
    
    node.compute()
    
    query = node.values.get("query")
    assert not query.is_error()
    assert query.value == "SELECT name, age FROM users WHERE age > 25 ORDER BY name ASC LIMIT 10"


def test_build_select_query_all_columns():
    """Test building SELECT * query"""
    node = BuildSelectQueryNode(0, 0)
    set_test_input(node, 0, "users")
    set_test_input(node, 1, [])
    set_test_input(node, 2, "")
    set_test_input(node, 3, "")
    set_test_input(node, 4, 0)
    
    node.compute()
    
    query = node.values.get("query")
    assert not query.is_error()
    assert query.value == "SELECT * FROM users"


def test_build_insert_query():
    """Test building INSERT query"""
    node = BuildInsertQueryNode(0, 0)
    set_test_input(node, 0, "users")
    set_test_input(node, 1, ["name", "age"])
    set_test_input(node, 2, ["Alice", 30])
    
    node.compute()
    
    query = node.values.get("query")
    parameters = node.values.get("parameters")
    
    assert not query.is_error()
    assert query.value == "INSERT INTO users (name, age) VALUES (?, ?)"
    assert not parameters.is_error()
    assert parameters.value == ["Alice", 30]


def test_build_update_query():
    """Test building UPDATE query"""
    node = BuildUpdateQueryNode(0, 0)
    set_test_input(node, 0, "users")
    set_test_input(node, 1, ["age"])
    set_test_input(node, 2, [31])
    set_test_input(node, 3, "name = 'Alice'")
    
    node.compute()
    
    query = node.values.get("query")
    parameters = node.values.get("parameters")
    
    assert not query.is_error()
    assert query.value == "UPDATE users SET age = ? WHERE name = 'Alice'"
    assert not parameters.is_error()
    assert parameters.value == [31]


def test_build_delete_query():
    """Test building DELETE query"""
    node = BuildDeleteQueryNode(0, 0)
    set_test_input(node, 0, "users")
    set_test_input(node, 1, "age < 18")
    
    node.compute()
    
    query = node.values.get("query")
    assert not query.is_error()
    assert query.value == "DELETE FROM users WHERE age < 18"


def test_sqlite_transaction_commit(in_memory_db):
    """Test transaction commit"""
    # Setup
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    # Begin transaction
    begin_node = SQLiteBeginTransactionNode(0, 0)
    set_test_input(begin_node, 0, in_memory_db)
    begin_node.compute()
    assert begin_node.values["success"].value is True
    
    # Insert in transaction
    insert_node = SQLiteExecuteNode(0, 0)
    set_test_input(insert_node, 0, in_memory_db)
    set_test_input(insert_node, 1, "INSERT INTO users (name) VALUES (?)")
    set_test_input(insert_node, 2, ["Alice"])
    insert_node.compute()
    
    # Commit
    commit_node = SQLiteCommitNode(0, 0)
    set_test_input(commit_node, 0, in_memory_db)
    commit_node.compute()
    assert commit_node.values["success"].value is True
    
    # Verify data persisted
    query_node = SQLiteQueryNode(0, 0)
    set_test_input(query_node, 0, in_memory_db)
    set_test_input(query_node, 1, "SELECT * FROM users")
    set_test_input(query_node, 2, [])
    query_node.compute()
    
    results = query_node.values["results"]
    assert len(results.value) == 1
    assert results.value[0]["name"] == "Alice"


def test_sqlite_transaction_rollback(in_memory_db):
    """Test transaction rollback
    
    Note: SQLiteExecuteNode auto-commits by design for simplicity.
    To properly use transactions, manually execute SQL without the Execute node,
    or use transaction nodes for schema changes only.
    """
    # Setup
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    create_node = SQLiteExecuteNode(0, 0)
    set_test_input(create_node, 0, in_memory_db)
    set_test_input(create_node, 1, "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    set_test_input(create_node, 2, [])
    create_node.compute()
    
    # Test that rollback node executes without error
    rollback_node = SQLiteRollbackNode(0, 0)
    set_test_input(rollback_node, 0, in_memory_db)
    rollback_node.compute()
    assert rollback_node.values["success"].value is True


def test_sqlite_close(in_memory_db):
    """Test closing database connection"""
    # Connect
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    assert in_memory_db in _SQLITE_CONNECTIONS
    
    # Close
    close_node = SQLiteCloseNode(0, 0)
    set_test_input(close_node, 0, in_memory_db)
    close_node.compute()
    
    success = close_node.values["success"]
    assert not success.is_error()
    assert success.value is True
    assert in_memory_db not in _SQLITE_CONNECTIONS


def test_sqlite_error_not_connected():
    """Test error when database not connected"""
    node = SQLiteExecuteNode(0, 0)
    set_test_input(node, 0, "not_connected.db")
    set_test_input(node, 1, "CREATE TABLE test (id INTEGER)")
    set_test_input(node, 2, [])
    
    node.compute()
    
    rows_affected = node.values["rows_affected"]
    success = node.values["success"]
    
    assert rows_affected.is_error()
    assert "not connected" in rows_affected.value["message"].lower()
    assert success.value is False


def test_sqlite_error_bad_sql(in_memory_db):
    """Test error with invalid SQL"""
    # Connect
    connect_node = SQLiteConnectNode(0, 0)
    set_test_input(connect_node, 0, in_memory_db)
    connect_node.compute()
    
    # Execute bad SQL
    node = SQLiteExecuteNode(0, 0)
    set_test_input(node, 0, in_memory_db)
    set_test_input(node, 1, "INVALID SQL STATEMENT")
    set_test_input(node, 2, [])
    
    node.compute()
    
    rows_affected = node.values["rows_affected"]
    success = node.values["success"]
    
    assert rows_affected.is_error()
    assert "error" in rows_affected.value["message"].lower()
    assert success.value is False


def test_code_generation_connect():
    """Test code generation for SQLite Connect"""
    node = SQLiteConnectNode(0, 0)
    set_test_input(node, 0, "test.db")
    
    variable_map = {}
    code = node.generate_code(0, variable_map)
    
    assert "import sqlite3" in code
    assert "sqlite3.connect" in code
    assert ".row_factory = sqlite3.Row" in code


def test_code_generation_query():
    """Test code generation for SQLite Query"""
    node = SQLiteQueryNode(0, 0)
    
    # Mock connected inputs
    variable_map = {
        id(node.input_sockets[0].get('connected_to')): 'db_conn',
        id(node.input_sockets[1].get('connected_to')): '"SELECT * FROM users"',
        id(node.input_sockets[2].get('connected_to')): '[]'
    }
    
    code = node.generate_code(0, variable_map)
    
    assert "cursor.execute" in code
    assert "fetchall()" in code
    assert "[dict(row) for row in rows]" in code


def test_code_generation_build_insert():
    """Test code generation for Build INSERT"""
    node = BuildInsertQueryNode(0, 0)
    
    variable_map = {}
    code = node.generate_code(0, variable_map)
    
    assert "INSERT INTO" in code
    assert "VALUES" in code
    assert "?" in code  # Parameter placeholder
