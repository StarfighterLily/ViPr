"""
Database operation nodes for ViPr.

Provides SQLite database operations including connection management,
query execution, query building, and transaction support.
"""

import json
import sqlite3
import threading
from nodes.base import Node
from type_system import (
    IntType, FloatType, StringType, BoolType, ArrayType, DictType,
    AnyType, ErrorType, TypedValue
)

# Optional dependencies for external backends
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    redis = None
    REDIS_AVAILABLE = False

try:
    from pymemcache.client.base import Client as MemcacheClient
    MEMCACHE_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    MemcacheClient = None
    MEMCACHE_AVAILABLE = False

try:
    import psycopg2
    import psycopg2.extras
    POSTGRES_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    psycopg2 = None
    POSTGRES_AVAILABLE = False

try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    mysql = None
    MYSQL_AVAILABLE = False

# Global connection registry - persists across frames
# Key: database_path (string)
# Value: sqlite3.Connection object
_SQLITE_CONNECTIONS = {}
_SQLITE_LOCK = threading.Lock()

# External backend registries
_REDIS_CONNECTIONS = {}
_REDIS_LOCK = threading.Lock()

_MEMCACHE_CONNECTIONS = {}
_MEMCACHE_LOCK = threading.Lock()

_POSTGRES_CONNECTIONS = {}
_POSTGRES_LOCK = threading.Lock()

_MYSQL_CONNECTIONS = {}
_MYSQL_LOCK = threading.Lock()


def create_error_value(message, node=None):
    """Create an error TypedValue with a descriptive message."""
    return TypedValue({"message": str(message)}, ErrorType())


def _normalize_params(params):
    """Ensure parameters are a list/tuple for DB drivers."""
    if params is None:
        return []
    if isinstance(params, (list, tuple)):
        return list(params)
    return [params]


class SQLiteConnectNode(Node):
    """
    Connect to SQLite database (creates if doesn't exist).
    
    Inputs:
    - database_path (String): Path to database file (":memory:" for in-memory)
    
    Outputs:
    - database_path (String): Database path for use in other nodes
    - success (Bool): Whether connection succeeded
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 80, title="SQLite Connect")
        self.add_input("database_path", [StringType()])
        self.add_output("database_path", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path = self.get_inputs_safely(0, defaults=[":memory:"])
        if error:
            self.values["database_path"] = error
            self.values["success"] = TypedValue(False, BoolType())
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    conn = sqlite3.connect(db_path, check_same_thread=False)
                    conn.row_factory = sqlite3.Row  # Enable column access by name
                    _SQLITE_CONNECTIONS[db_path] = conn
            
            self.set_output_safely("database_path", db_path, StringType())
            self.set_output_safely("success", True, BoolType())
        except Exception as e:
            error_msg = f"SQLite connect error: {str(e)}"
            self.values["database_path"] = create_error_value(error_msg, self)
            self.set_output_safely("success", False, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        
        output_var = f"sqlite_conn_{id(self)}"
        path_var = f"db_path_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}import sqlite3\n"
        code += f"{indent}{path_var} = {db_path_var}\n"
        code += f"{indent}{output_var} = sqlite3.connect({path_var})\n"
        code += f"{indent}{output_var}.row_factory = sqlite3.Row\n"
        
        return code


class SQLiteExecuteNode(Node):
    """
    Execute SQL statement (CREATE, INSERT, UPDATE, DELETE).
    
    Inputs:
    - database_path (String): Database connection path
    - sql (String): SQL statement to execute
    - parameters (Array): Optional parameters for parameterized queries
    
    Outputs:
    - rows_affected (Int): Number of rows affected
    - success (Bool): Whether execution succeeded
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="SQLite Execute")
        self.add_input("database_path", [StringType()])
        self.add_input("sql", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("rows_affected", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path, sql, params = self.get_inputs_safely(0, 1, 2, defaults=[":memory:", "", []])
        if error:
            self.values["rows_affected"] = error
            self.values["success"] = TypedValue(False, BoolType())
            return
        
        # Ensure params is a list
        if params is None:
            params = []
        elif not isinstance(params, (list, tuple)):
            params = [params]
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["rows_affected"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    self.values["success"] = TypedValue(False, BoolType())
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(sql, params)
                conn.commit()
                rows_affected = cursor.rowcount
            
            self.set_output_safely("rows_affected", rows_affected, IntType())
            self.set_output_safely("success", True, BoolType())
        except Exception as e:
            error_msg = f"SQLite execute error: {str(e)}"
            self.values["rows_affected"] = create_error_value(error_msg, self)
            self.set_output_safely("success", False, BoolType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        sql_var = variable_map.get(
            self.input_sockets[1].get('connected_to'),
            '""'
        )
        params_var = variable_map.get(
            self.input_sockets[2].get('connected_to'),
            '[]'
        )
        
        output_var = f"rows_affected_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}cursor = {db_path_var}.cursor()\n"
        code += f"{indent}cursor.execute({sql_var}, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}{db_path_var}.commit()\n"
        code += f"{indent}{output_var} = cursor.rowcount\n"
        
        return code


class SQLiteQueryNode(Node):
    """
    Execute SELECT query and return results.
    
    Inputs:
    - database_path (String): Database connection path
    - sql (String): SELECT query
    - parameters (Array): Optional parameters for parameterized queries
    
    Outputs:
    - results (Array): Array of dictionaries (one per row)
    - row_count (Int): Number of rows returned
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="SQLite Query")
        self.add_input("database_path", [StringType()])
        self.add_input("sql", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("results", [ArrayType()])
        self.add_output("row_count", [IntType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path, sql, params = self.get_inputs_safely(0, 1, 2, defaults=[":memory:", "", []])
        if error:
            self.values["results"] = error
            self.values["row_count"] = TypedValue(0, IntType())
            return
        
        # Ensure params is a list
        if params is None:
            params = []
        elif not isinstance(params, (list, tuple)):
            params = [params]
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["results"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    self.values["row_count"] = TypedValue(0, IntType())
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(sql, params)
                
                # Convert rows to list of dicts
                rows = cursor.fetchall()
                results = [dict(row) for row in rows]
            
            self.set_output_safely("results", results, ArrayType())
            self.set_output_safely("row_count", len(results), IntType())
        except Exception as e:
            error_msg = f"SQLite query error: {str(e)}"
            self.values["results"] = create_error_value(error_msg, self)
            self.set_output_safely("row_count", 0, IntType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        sql_var = variable_map.get(
            self.input_sockets[1].get('connected_to'),
            '""'
        )
        params_var = variable_map.get(
            self.input_sockets[2].get('connected_to'),
            '[]'
        )
        
        output_var = f"query_results_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}cursor = {db_path_var}.cursor()\n"
        code += f"{indent}cursor.execute({sql_var}, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}rows = cursor.fetchall()\n"
        code += f"{indent}{output_var} = [dict(row) for row in rows]\n"
        
        return code


class SQLiteCloseNode(Node):
    """
    Close SQLite database connection.
    
    Inputs:
    - database_path (String): Database connection path to close
    
    Outputs:
    - success (Bool): Whether close succeeded
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, title="SQLite Close")
        self.add_input("database_path", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path = self.get_inputs_safely(0, defaults=[":memory:"])
        if error:
            self.values["success"] = error
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path in _SQLITE_CONNECTIONS:
                    conn = _SQLITE_CONNECTIONS[db_path]
                    conn.close()
                    del _SQLITE_CONNECTIONS[db_path]
            
            self.set_output_safely("success", True, BoolType())
        except Exception as e:
            error_msg = f"SQLite close error: {str(e)}"
            self.values["success"] = create_error_value(error_msg, self)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        
        output_var = f"close_success_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{db_path_var}.close()\n"
        code += f"{indent}{output_var} = True\n"
        
        return code


class SQLiteTableExistsNode(Node):
    """
    Check if a table exists in the database.
    
    Inputs:
    - database_path (String): Database connection path
    - table_name (String): Name of table to check
    
    Outputs:
    - exists (Bool): Whether table exists
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 70, title="SQLite Table Exists")
        self.add_input("database_path", [StringType()])
        self.add_input("table_name", [StringType()])
        self.add_output("exists", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path, table_name = self.get_inputs_safely(0, 1, defaults=[":memory:", ""])
        if error:
            self.values["exists"] = error
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["exists"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                    (table_name,)
                )
                exists = cursor.fetchone() is not None
            
            self.set_output_safely("exists", exists, BoolType())
        except Exception as e:
            error_msg = f"SQLite table exists error: {str(e)}"
            self.values["exists"] = create_error_value(error_msg, self)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        table_var = variable_map.get(
            self.input_sockets[1].get('connected_to'),
            '""'
        )
        
        output_var = f"table_exists_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}cursor = {db_path_var}.cursor()\n"
        code += f"{indent}cursor.execute(\"SELECT name FROM sqlite_master WHERE type='table' AND name=?\", ({table_var},))\n"
        code += f"{indent}{output_var} = cursor.fetchone() is not None\n"
        
        return code


class SQLiteGetSchemaNode(Node):
    """
    Get schema information for a table.
    
    Inputs:
    - database_path (String): Database connection path
    - table_name (String): Name of table
    
    Outputs:
    - schema (Array): Array of dicts with column info (cid, name, type, notnull, dflt_value, pk)
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 70, title="SQLite Get Schema")
        self.add_input("database_path", [StringType()])
        self.add_input("table_name", [StringType()])
        self.add_output("schema", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path, table_name = self.get_inputs_safely(0, 1, defaults=[":memory:", ""])
        if error:
            self.values["schema"] = error
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["schema"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(f"PRAGMA table_info({table_name})")
                
                rows = cursor.fetchall()
                schema = [dict(row) for row in rows]
            
            self.set_output_safely("schema", schema, ArrayType())
        except Exception as e:
            error_msg = f"SQLite get schema error: {str(e)}"
            self.values["schema"] = create_error_value(error_msg, self)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        table_var = variable_map.get(
            self.input_sockets[1].get('connected_to'),
            '""'
        )
        
        output_var = f"schema_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}cursor = {db_path_var}.cursor()\n"
        code += f"{indent}cursor.execute(f\"PRAGMA table_info({{{table_var}}})\")\n"
        code += f"{indent}rows = cursor.fetchall()\n"
        code += f"{indent}{output_var} = [dict(row) for row in rows]\n"
        
        return code


class BuildSelectQueryNode(Node):
    """
    Build a SELECT SQL query.
    
    Inputs:
    - table (String): Table name
    - columns (Array): Column names (empty for SELECT *)
    - where (String): WHERE clause (without WHERE keyword)
    - order_by (String): ORDER BY clause (without ORDER BY keyword)
    - limit (Int): LIMIT value (0 for no limit)
    
    Outputs:
    - query (String): Generated SQL query
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 120, title="Build SELECT Query")
        self.add_input("table", [StringType()])
        self.add_input("columns", [ArrayType()])
        self.add_input("where", [StringType()])
        self.add_input("order_by", [StringType()])
        self.add_input("limit", [IntType()])
        self.add_output("query", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, table, columns, where, order_by, limit = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=["", [], "", "", 0]
        )
        if error:
            self.values["query"] = error
            return
        
        # Build SELECT clause
        if not columns or len(columns) == 0:
            cols_str = "*"
        else:
            cols_str = ", ".join(str(c) for c in columns)
        
        query = f"SELECT {cols_str} FROM {table}"
        
        # Add WHERE clause
        if where and where.strip():
            query += f" WHERE {where}"
        
        # Add ORDER BY clause
        if order_by and order_by.strip():
            query += f" ORDER BY {order_by}"
        
        # Add LIMIT clause
        if limit and limit > 0:
            query += f" LIMIT {limit}"
        
        self.set_output_safely("query", query, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        table_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        columns_var = variable_map.get(self.input_sockets[1].get('connected_to'), '[]')
        where_var = variable_map.get(self.input_sockets[2].get('connected_to'), '""')
        order_var = variable_map.get(self.input_sockets[3].get('connected_to'), '""')
        limit_var = variable_map.get(self.input_sockets[4].get('connected_to'), '0')
        
        output_var = f"select_query_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}cols_str = '*' if not {columns_var} else ', '.join(str(c) for c in {columns_var})\n"
        code += f"{indent}{output_var} = f\"SELECT {{cols_str}} FROM {{{table_var}}}\"\n"
        code += f"{indent}if {where_var} and {where_var}.strip():\n"
        code += f"{indent}    {output_var} += f\" WHERE {{{where_var}}}\"\n"
        code += f"{indent}if {order_var} and {order_var}.strip():\n"
        code += f"{indent}    {output_var} += f\" ORDER BY {{{order_var}}}\"\n"
        code += f"{indent}if {limit_var} and {limit_var} > 0:\n"
        code += f"{indent}    {output_var} += f\" LIMIT {{{limit_var}}}\"\n"
        
        return code


class BuildInsertQueryNode(Node):
    """
    Build an INSERT SQL query.
    
    Inputs:
    - table (String): Table name
    - columns (Array): Column names
    - values (Array): Values to insert
    
    Outputs:
    - query (String): Generated SQL query
    - parameters (Array): Parameter values for parameterized query
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 90, title="Build INSERT Query")
        self.add_input("table", [StringType()])
        self.add_input("columns", [ArrayType()])
        self.add_input("values", [ArrayType()])
        self.add_output("query", [StringType()])
        self.add_output("parameters", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, table, columns, values = self.get_inputs_safely(0, 1, 2, defaults=["", [], []])
        if error:
            self.values["query"] = error
            self.values["parameters"] = TypedValue([], ArrayType())
            return
        
        if not columns or len(columns) == 0:
            error_msg = "INSERT query requires at least one column"
            self.values["query"] = create_error_value(error_msg, self)
            self.values["parameters"] = TypedValue([], ArrayType())
            return
        
        cols_str = ", ".join(str(c) for c in columns)
        placeholders = ", ".join("?" * len(columns))
        
        query = f"INSERT INTO {table} ({cols_str}) VALUES ({placeholders})"
        
        # Ensure values list matches columns length
        params = list(values) if values else []
        if len(params) < len(columns):
            params.extend([None] * (len(columns) - len(params)))
        elif len(params) > len(columns):
            params = params[:len(columns)]
        
        self.set_output_safely("query", query, StringType())
        self.set_output_safely("parameters", params, ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        table_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        columns_var = variable_map.get(self.input_sockets[1].get('connected_to'), '[]')
        values_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        
        output_var = f"insert_query_{id(self)}"
        params_var = f"insert_params_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}cols_str = ', '.join(str(c) for c in {columns_var})\n"
        code += f"{indent}placeholders = ', '.join('?' * len({columns_var}))\n"
        code += f"{indent}{output_var} = f\"INSERT INTO {{{table_var}}} ({{cols_str}}) VALUES ({{placeholders}})\"\n"
        code += f"{indent}{params_var} = list({values_var}) if {values_var} else []\n"
        code += f"{indent}if len({params_var}) < len({columns_var}):\n"
        code += f"{indent}    {params_var}.extend([None] * (len({columns_var}) - len({params_var})))\n"
        code += f"{indent}elif len({params_var}) > len({columns_var}):\n"
        code += f"{indent}    {params_var} = {params_var}[:len({columns_var})]\n"
        
        return code


class BuildUpdateQueryNode(Node):
    """
    Build an UPDATE SQL query.
    
    Inputs:
    - table (String): Table name
    - columns (Array): Column names to update
    - values (Array): New values
    - where (String): WHERE clause (without WHERE keyword)
    
    Outputs:
    - query (String): Generated SQL query
    - parameters (Array): Parameter values for parameterized query
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 100, title="Build UPDATE Query")
        self.add_input("table", [StringType()])
        self.add_input("columns", [ArrayType()])
        self.add_input("values", [ArrayType()])
        self.add_input("where", [StringType()])
        self.add_output("query", [StringType()])
        self.add_output("parameters", [ArrayType()])
        self._update_socket_positions()
    
    def compute(self):
        error, table, columns, values, where = self.get_inputs_safely(
            0, 1, 2, 3, defaults=["", [], [], ""]
        )
        if error:
            self.values["query"] = error
            self.values["parameters"] = TypedValue([], ArrayType())
            return
        
        if not columns or len(columns) == 0:
            error_msg = "UPDATE query requires at least one column"
            self.values["query"] = create_error_value(error_msg, self)
            self.values["parameters"] = TypedValue([], ArrayType())
            return
        
        # Build SET clause
        set_pairs = [f"{col} = ?" for col in columns]
        set_str = ", ".join(set_pairs)
        
        query = f"UPDATE {table} SET {set_str}"
        
        # Add WHERE clause
        if where and where.strip():
            query += f" WHERE {where}"
        
        # Ensure values list matches columns length
        params = list(values) if values else []
        if len(params) < len(columns):
            params.extend([None] * (len(columns) - len(params)))
        elif len(params) > len(columns):
            params = params[:len(columns)]
        
        self.set_output_safely("query", query, StringType())
        self.set_output_safely("parameters", params, ArrayType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        table_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        columns_var = variable_map.get(self.input_sockets[1].get('connected_to'), '[]')
        values_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        where_var = variable_map.get(self.input_sockets[3].get('connected_to'), '""')
        
        output_var = f"update_query_{id(self)}"
        params_var = f"update_params_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}set_pairs = [f\"{{col}} = ?\" for col in {columns_var}]\n"
        code += f"{indent}set_str = ', '.join(set_pairs)\n"
        code += f"{indent}{output_var} = f\"UPDATE {{{table_var}}} SET {{set_str}}\"\n"
        code += f"{indent}if {where_var} and {where_var}.strip():\n"
        code += f"{indent}    {output_var} += f\" WHERE {{{where_var}}}\"\n"
        code += f"{indent}{params_var} = list({values_var}) if {values_var} else []\n"
        code += f"{indent}if len({params_var}) < len({columns_var}):\n"
        code += f"{indent}    {params_var}.extend([None] * (len({columns_var}) - len({params_var})))\n"
        code += f"{indent}elif len({params_var}) > len({columns_var}):\n"
        code += f"{indent}    {params_var} = {params_var}[:len({columns_var})]\n"
        
        return code


class BuildDeleteQueryNode(Node):
    """
    Build a DELETE SQL query.
    
    Inputs:
    - table (String): Table name
    - where (String): WHERE clause (without WHERE keyword)
    
    Outputs:
    - query (String): Generated SQL query
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 70, title="Build DELETE Query")
        self.add_input("table", [StringType()])
        self.add_input("where", [StringType()])
        self.add_output("query", [StringType()])
        self._update_socket_positions()
    
    def compute(self):
        error, table, where = self.get_inputs_safely(0, 1, defaults=["", ""])
        if error:
            self.values["query"] = error
            return
        
        query = f"DELETE FROM {table}"
        
        # Add WHERE clause
        if where and where.strip():
            query += f" WHERE {where}"
        
        self.set_output_safely("query", query, StringType())
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        table_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        where_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        
        output_var = f"delete_query_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{output_var} = f\"DELETE FROM {{{table_var}}}\"\n"
        code += f"{indent}if {where_var} and {where_var}.strip():\n"
        code += f"{indent}    {output_var} += f\" WHERE {{{where_var}}}\"\n"
        
        return code


class SQLiteBeginTransactionNode(Node):
    """
    Begin a transaction.
    
    Inputs:
    - database_path (String): Database connection path
    
    Outputs:
    - success (Bool): Whether transaction began
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 200, 60, title="SQLite Begin Transaction")
        self.add_input("database_path", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path = self.get_inputs_safely(0, defaults=[":memory:"])
        if error:
            self.values["success"] = error
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["success"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                conn.execute("BEGIN")
            
            self.set_output_safely("success", True, BoolType())
        except Exception as e:
            error_msg = f"SQLite begin transaction error: {str(e)}"
            self.values["success"] = create_error_value(error_msg, self)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        
        output_var = f"begin_tx_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{db_path_var}.execute('BEGIN')\n"
        code += f"{indent}{output_var} = True\n"
        
        return code


class SQLiteCommitNode(Node):
    """
    Commit a transaction.
    
    Inputs:
    - database_path (String): Database connection path
    
    Outputs:
    - success (Bool): Whether commit succeeded
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, title="SQLite Commit")
        self.add_input("database_path", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path = self.get_inputs_safely(0, defaults=[":memory:"])
        if error:
            self.values["success"] = error
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["success"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                conn.commit()
            
            self.set_output_safely("success", True, BoolType())
        except Exception as e:
            error_msg = f"SQLite commit error: {str(e)}"
            self.values["success"] = create_error_value(error_msg, self)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        
        output_var = f"commit_tx_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{db_path_var}.commit()\n"
        code += f"{indent}{output_var} = True\n"
        
        return code


class SQLiteRollbackNode(Node):
    """
    Rollback a transaction.
    
    Inputs:
    - database_path (String): Database connection path
    
    Outputs:
    - success (Bool): Whether rollback succeeded
    """
    
    def __init__(self, x, y):
        super().__init__(x, y, 180, 60, title="SQLite Rollback")
        self.add_input("database_path", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()
    
    def compute(self):
        error, db_path = self.get_inputs_safely(0, defaults=[":memory:"])
        if error:
            self.values["success"] = error
            return
        
        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["success"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    return
                
                conn = _SQLITE_CONNECTIONS[db_path]
                conn.rollback()
            
            self.set_output_safely("success", True, BoolType())
        except Exception as e:
            error_msg = f"SQLite rollback error: {str(e)}"
            self.values["success"] = create_error_value(error_msg, self)
    
    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(
            self.input_sockets[0].get('connected_to'),
            '":memory:"'
        )
        
        output_var = f"rollback_tx_{id(self)}"
        variable_map[id(self)] = output_var
        
        code = f"{indent}{db_path_var}.rollback()\n"
        code += f"{indent}{output_var} = True\n"
        
        return code


class SQLiteMigrationNode(Node):
    """Apply versioned migrations stored as an ordered list of dicts."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 110, title="SQLite Migrate")
        self.add_input("database_path", [StringType()])
        self.add_input("migrations", [ArrayType()])
        self.add_input("target_version", [IntType()])
        self.add_output("applied_versions", [ArrayType()])
        self.add_output("current_version", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, db_path, migrations, target_version = self.get_inputs_safely(
            0, 1, 2, defaults=[":memory:", [], 0]
        )
        if error:
            self.values["applied_versions"] = error
            self.values["current_version"] = TypedValue(0, IntType())
            self.set_output_safely("success", False, BoolType())
            return

        if not isinstance(migrations, list):
            self.values["applied_versions"] = create_error_value(
                "Migrations must be provided as a list of dicts", self
            )
            self.values["current_version"] = TypedValue(0, IntType())
            self.set_output_safely("success", False, BoolType())
            return

        try:
            with _SQLITE_LOCK:
                if db_path not in _SQLITE_CONNECTIONS:
                    self.values["applied_versions"] = create_error_value(
                        f"Database '{db_path}' not connected. Use SQLite Connect first.", self
                    )
                    self.values["current_version"] = TypedValue(0, IntType())
                    self.set_output_safely("success", False, BoolType())
                    return

                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(
                    "CREATE TABLE IF NOT EXISTS schema_migrations ("  # stable schema tracking
                    "version INTEGER PRIMARY KEY, "
                    "name TEXT, "
                    "applied_at TEXT DEFAULT CURRENT_TIMESTAMP)"
                )
                cursor.execute("SELECT version FROM schema_migrations")
                applied_versions = {row[0] for row in cursor.fetchall()}

                valid_migrations = [
                    m for m in migrations
                    if isinstance(m, dict) and "version" in m and "sql" in m
                ]
                valid_migrations.sort(key=lambda m: m.get("version", 0))

                to_apply = []
                for migration in valid_migrations:
                    version = migration.get("version")
                    if version in applied_versions:
                        continue
                    if target_version and version > target_version:
                        break
                    to_apply.append(migration)

                newly_applied = []
                for migration in to_apply:
                    version = migration.get("version")
                    name = migration.get("name", f"migration_{version}")
                    sql = migration.get("sql")
                    try:
                        cursor.execute("BEGIN")
                        cursor.execute(sql)
                        cursor.execute(
                            "INSERT INTO schema_migrations(version, name) VALUES (?, ?)",
                            (version, name)
                        )
                        conn.commit()
                        newly_applied.append(version)
                    except Exception as exc:  # rollback on first failure
                        conn.rollback()
                        self.values["applied_versions"] = create_error_value(
                            f"Migration {version} failed: {exc}", self
                        )
                        current_version = max(applied_versions) if applied_versions else 0
                        self.values["current_version"] = TypedValue(current_version, IntType())
                        self.set_output_safely("success", False, BoolType())
                        return

            all_versions = sorted(applied_versions.union(newly_applied))
            current_version = all_versions[-1] if all_versions else 0
            self.set_output_safely("applied_versions", all_versions, ArrayType())
            self.set_output_safely("current_version", current_version, IntType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["applied_versions"] = create_error_value(str(exc), self)
            self.values["current_version"] = TypedValue(0, IntType())
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_path_var = variable_map.get(self.input_sockets[0].get('connected_to'), '":memory:"')
        migrations_var = variable_map.get(self.input_sockets[1].get('connected_to'), '[]')
        target_var = variable_map.get(self.input_sockets[2].get('connected_to'), '0')

        applied_var = f"applied_versions_{id(self)}"
        current_var = f"current_version_{id(self)}"
        success_var = f"migrate_success_{id(self)}"
        variable_map[id(self)] = applied_var

        code = f"{indent}# SQLite migrations\n"
        code += f"{indent}applied_versions_rows = []\n"
        code += f"{indent}cur = {db_path_var}.cursor()\n"
        code += f"{indent}cur.execute(\"CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, name TEXT, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)\")\n"
        code += f"{indent}cur.execute(\"SELECT version FROM schema_migrations\")\n"
        code += f"{indent}applied_versions_rows = [row[0] for row in cur.fetchall()]\n"
        code += f"{indent}applied_versions_set = set(applied_versions_rows)\n"
        code += f"{indent}migrations_sorted = sorted([m for m in {migrations_var} if isinstance(m, dict) and 'version' in m and 'sql' in m], key=lambda m: m.get('version', 0))\n"
        code += f"{indent}to_apply = []\n"
        code += f"{indent}for m in migrations_sorted:\n"
        code += f"{indent}    if m['version'] in applied_versions_set:\n"
        code += f"{indent}        continue\n"
        code += f"{indent}    if {target_var} and m['version'] > {target_var}:\n"
        code += f"{indent}        break\n"
        code += f"{indent}    to_apply.append(m)\n"
        code += f"{indent}for m in to_apply:\n"
        code += f"{indent}    cur.execute('BEGIN')\n"
        code += f"{indent}    cur.execute(m['sql'])\n"
        code += f"{indent}    cur.execute('INSERT INTO schema_migrations(version, name) VALUES (?, ?)', (m['version'], m.get('name', 'migration_' + str(m['version']))))\n"
        code += f"{indent}    {db_path_var}.commit()\n"
        code += f"{indent}{applied_var} = sorted(applied_versions_set.union([m['version'] for m in to_apply]))\n"
        code += f"{indent}{current_var} = {applied_var}[-1] if {applied_var} else 0\n"
        code += f"{indent}{success_var} = True\n"
        return code


class RedisConnectNode(Node):
    """Connect to Redis using redis-py (optional dependency)."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 110, title="Redis Connect")
        self.add_input("host", [StringType()])
        self.add_input("port", [IntType()])
        self.add_input("db", [IntType()])
        self.add_input("password", [StringType()])
        self.add_output("connection", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not REDIS_AVAILABLE:
            error_val = create_error_value("redis library not installed. Install with: pip install redis", self)
            self.values["connection"] = error_val
            self.set_output_safely("success", False, BoolType())
            return

        error, host, port, db_index, password = self.get_inputs_safely(
            0, 1, 2, 3, defaults=["localhost", 6379, 0, ""]
        )
        if error:
            self.values["connection"] = error
            self.set_output_safely("success", False, BoolType())
            return

        conn_key = f"{host}:{port}/{db_index}"
        try:
            with _REDIS_LOCK:
                if conn_key not in _REDIS_CONNECTIONS:
                    client = redis.Redis(
                        host=host,
                        port=port,
                        db=db_index,
                        password=password or None,
                        decode_responses=True,
                    )
                    client.ping()
                    _REDIS_CONNECTIONS[conn_key] = client

            self.set_output_safely("connection", conn_key, StringType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["connection"] = create_error_value(f"Redis connect error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        host_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"localhost"')
        port_var = variable_map.get(self.input_sockets[1].get('connected_to'), '6379')
        db_var = variable_map.get(self.input_sockets[2].get('connected_to'), '0')
        pwd_var = variable_map.get(self.input_sockets[3].get('connected_to'), 'None')

        output_var = f"redis_conn_{id(self)}"
        conn_key_var = f"redis_key_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}import redis\n"
        code += f"{indent}{conn_key_var} = f\"{{{host_var}}}:{{{port_var}}}/{{{db_var}}}\"\n"
        code += f"{indent}{output_var} = redis.Redis(host={host_var}, port={port_var}, db={db_var}, password={pwd_var}, decode_responses=True)\n"
        code += f"{indent}{output_var}.ping()\n"
        return code


class RedisSetNode(Node):
    """Set a key in Redis with optional expiration."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 90, title="Redis Set")
        self.add_input("connection", [StringType()])
        self.add_input("key", [StringType()])
        self.add_input("value", [AnyType()])
        self.add_input("expire_seconds", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not REDIS_AVAILABLE:
            self.values["success"] = create_error_value(
                "redis library not installed. Install with: pip install redis", self
            )
            return

        error, conn_key, key, value, expire_seconds = self.get_inputs_safely(
            0, 1, 2, 3, defaults=["localhost:6379/0", "", None, 0]
        )
        if error:
            self.values["success"] = error
            return

        with _REDIS_LOCK:
            client = _REDIS_CONNECTIONS.get(conn_key)
        if client is None:
            self.values["success"] = create_error_value(
                f"Redis connection '{conn_key}' not found. Connect first.", self
            )
            return

        try:
            ex_val = expire_seconds if expire_seconds and expire_seconds > 0 else None
            client.set(key, value, ex=ex_val)
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["success"] = create_error_value(f"Redis set error: {exc}", self)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'redis_conn')
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        value_var = variable_map.get(self.input_sockets[2].get('connected_to'), 'None')
        expire_var = variable_map.get(self.input_sockets[3].get('connected_to'), '0')
        success_var = f"redis_set_success_{id(self)}"
        variable_map[id(self)] = success_var

        code = f"{indent}ex_val = {expire_var} if {expire_var} and {expire_var} > 0 else None\n"
        code += f"{indent}{conn_var}.set({key_var}, {value_var}, ex=ex_val)\n"
        code += f"{indent}{success_var} = True\n"
        return code


class RedisGetNode(Node):
    """Get a key from Redis, returning default when missing."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 80, title="Redis Get")
        self.add_input("connection", [StringType()])
        self.add_input("key", [StringType()])
        self.add_input("default", [AnyType()])
        self.add_output("value", [AnyType()])
        self.add_output("found", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not REDIS_AVAILABLE:
            self.values["value"] = create_error_value(
                "redis library not installed. Install with: pip install redis", self
            )
            self.set_output_safely("found", False, BoolType())
            return

        error, conn_key, key, default_val = self.get_inputs_safely(
            0, 1, 2, defaults=["localhost:6379/0", "", None]
        )
        if error:
            self.values["value"] = error
            self.set_output_safely("found", False, BoolType())
            return

        with _REDIS_LOCK:
            client = _REDIS_CONNECTIONS.get(conn_key)
        if client is None:
            self.values["value"] = create_error_value(
                f"Redis connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("found", False, BoolType())
            return

        try:
            result = client.get(key)
            found = result is not None
            if result is None:
                result = default_val
            self.set_output_safely("value", result, AnyType())
            self.set_output_safely("found", found, BoolType())
        except Exception as exc:
            self.values["value"] = create_error_value(f"Redis get error: {exc}", self)
            self.set_output_safely("found", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'redis_conn')
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        default_var = variable_map.get(self.input_sockets[2].get('connected_to'), 'None')
        value_var = f"redis_val_{id(self)}"
        found_var = f"redis_found_{id(self)}"
        variable_map[id(self)] = value_var

        code = f"{indent}{value_var} = {conn_var}.get({key_var})\n"
        code += f"{indent}{found_var} = {value_var} is not None\n"
        code += f"{indent}if {value_var} is None:\n"
        code += f"{indent}    {value_var} = {default_var}\n"
        return code


class RedisDeleteNode(Node):
    """Delete a key in Redis."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 80, title="Redis Delete")
        self.add_input("connection", [StringType()])
        self.add_input("key", [StringType()])
        self.add_output("deleted", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not REDIS_AVAILABLE:
            self.values["deleted"] = create_error_value(
                "redis library not installed. Install with: pip install redis", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        error, conn_key, key = self.get_inputs_safely(0, 1, defaults=["localhost:6379/0", ""])
        if error:
            self.values["deleted"] = error
            self.set_output_safely("success", False, BoolType())
            return

        with _REDIS_LOCK:
            client = _REDIS_CONNECTIONS.get(conn_key)
        if client is None:
            self.values["deleted"] = create_error_value(
                f"Redis connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        try:
            deleted = client.delete(key)
            self.set_output_safely("deleted", deleted, IntType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["deleted"] = create_error_value(f"Redis delete error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'redis_conn')
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        deleted_var = f"redis_deleted_{id(self)}"
        success_var = f"redis_delete_success_{id(self)}"
        variable_map[id(self)] = deleted_var

        code = f"{indent}{deleted_var} = {conn_var}.delete({key_var})\n"
        code += f"{indent}{success_var} = True\n"
        return code


class MemcachedConnectNode(Node):
    """Connect to Memcached using pymemcache (optional dependency)."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 90, title="Memcached Connect")
        self.add_input("host", [StringType()])
        self.add_input("port", [IntType()])
        self.add_output("connection", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not MEMCACHE_AVAILABLE:
            err = create_error_value(
                "pymemcache library not installed. Install with: pip install pymemcache", self
            )
            self.values["connection"] = err
            self.set_output_safely("success", False, BoolType())
            return

        error, host, port = self.get_inputs_safely(0, 1, defaults=["localhost", 11211])
        if error:
            self.values["connection"] = error
            self.set_output_safely("success", False, BoolType())
            return

        conn_key = f"{host}:{port}"
        try:
            with _MEMCACHE_LOCK:
                if conn_key not in _MEMCACHE_CONNECTIONS:
                    client = MemcacheClient((host, port))
                    client.set("__vipr_ping__", "1", expire=5)
                    _MEMCACHE_CONNECTIONS[conn_key] = client
            self.set_output_safely("connection", conn_key, StringType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["connection"] = create_error_value(f"Memcached connect error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        host_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"localhost"')
        port_var = variable_map.get(self.input_sockets[1].get('connected_to'), '11211')
        output_var = f"memcache_conn_{id(self)}"
        conn_key_var = f"memcache_key_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}from pymemcache.client.base import Client\n"
        code += f"{indent}{conn_key_var} = f\"{{{host_var}}}:{{{port_var}}}\"\n"
        code += f"{indent}{output_var} = Client(({host_var}, int({port_var})))\n"
        code += f"{indent}{output_var}.set('__vipr_ping__', '1', expire=5)\n"
        return code


class MemcachedSetNode(Node):
    """Set a value in Memcached."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 80, title="Memcached Set")
        self.add_input("connection", [StringType()])
        self.add_input("key", [StringType()])
        self.add_input("value", [AnyType()])
        self.add_input("expire_seconds", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not MEMCACHE_AVAILABLE:
            self.values["success"] = create_error_value(
                "pymemcache library not installed. Install with: pip install pymemcache", self
            )
            return

        error, conn_key, key, value, expire_seconds = self.get_inputs_safely(
            0, 1, 2, 3, defaults=["localhost:11211", "", None, 0]
        )
        if error:
            self.values["success"] = error
            return

        with _MEMCACHE_LOCK:
            client = _MEMCACHE_CONNECTIONS.get(conn_key)
        if client is None:
            self.values["success"] = create_error_value(
                f"Memcached connection '{conn_key}' not found. Connect first.", self
            )
            return

        try:
            expire_val = int(expire_seconds) if expire_seconds and expire_seconds > 0 else 0
            client.set(key, value, expire=expire_val)
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["success"] = create_error_value(f"Memcached set error: {exc}", self)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'memcache_conn')
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        value_var = variable_map.get(self.input_sockets[2].get('connected_to'), 'None')
        expire_var = variable_map.get(self.input_sockets[3].get('connected_to'), '0')
        success_var = f"memcache_set_success_{id(self)}"
        variable_map[id(self)] = success_var

        code = f"{indent}{conn_var}.set({key_var}, {value_var}, expire=int({expire_var}) if {expire_var} else 0)\n"
        code += f"{indent}{success_var} = True\n"
        return code


class MemcachedGetNode(Node):
    """Get a value from Memcached."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 80, title="Memcached Get")
        self.add_input("connection", [StringType()])
        self.add_input("key", [StringType()])
        self.add_input("default", [AnyType()])
        self.add_output("value", [AnyType()])
        self.add_output("found", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not MEMCACHE_AVAILABLE:
            self.values["value"] = create_error_value(
                "pymemcache library not installed. Install with: pip install pymemcache", self
            )
            self.set_output_safely("found", False, BoolType())
            return

        error, conn_key, key, default_val = self.get_inputs_safely(
            0, 1, 2, defaults=["localhost:11211", "", None]
        )
        if error:
            self.values["value"] = error
            self.set_output_safely("found", False, BoolType())
            return

        with _MEMCACHE_LOCK:
            client = _MEMCACHE_CONNECTIONS.get(conn_key)
        if client is None:
            self.values["value"] = create_error_value(
                f"Memcached connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("found", False, BoolType())
            return

        try:
            result = client.get(key)
            found = result is not None
            if isinstance(result, bytes):
                result = result.decode("utf-8", errors="ignore")
            if result is None:
                result = default_val
            self.set_output_safely("value", result, AnyType())
            self.set_output_safely("found", found, BoolType())
        except Exception as exc:
            self.values["value"] = create_error_value(f"Memcached get error: {exc}", self)
            self.set_output_safely("found", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'memcache_conn')
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        default_var = variable_map.get(self.input_sockets[2].get('connected_to'), 'None')
        value_var = f"memcache_val_{id(self)}"
        found_var = f"memcache_found_{id(self)}"
        variable_map[id(self)] = value_var

        code = f"{indent}{value_var} = {conn_var}.get({key_var})\n"
        code += f"{indent}{found_var} = {value_var} is not None\n"
        code += f"{indent}if isinstance({value_var}, bytes):\n"
        code += f"{indent}    {value_var} = {value_var}.decode('utf-8', errors='ignore')\n"
        code += f"{indent}if {value_var} is None:\n"
        code += f"{indent}    {value_var} = {default_var}\n"
        return code


class MemcachedDeleteNode(Node):
    """Delete a value from Memcached."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 80, title="Memcached Delete")
        self.add_input("connection", [StringType()])
        self.add_input("key", [StringType()])
        self.add_output("deleted", [BoolType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not MEMCACHE_AVAILABLE:
            self.values["deleted"] = create_error_value(
                "pymemcache library not installed. Install with: pip install pymemcache", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        error, conn_key, key = self.get_inputs_safely(0, 1, defaults=["localhost:11211", ""])
        if error:
            self.values["deleted"] = error
            self.set_output_safely("success", False, BoolType())
            return

        with _MEMCACHE_LOCK:
            client = _MEMCACHE_CONNECTIONS.get(conn_key)
        if client is None:
            self.values["deleted"] = create_error_value(
                f"Memcached connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        try:
            deleted = client.delete(key)
            self.set_output_safely("deleted", bool(deleted), BoolType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["deleted"] = create_error_value(f"Memcached delete error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'memcache_conn')
        key_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        deleted_var = f"memcache_deleted_{id(self)}"
        success_var = f"memcache_delete_success_{id(self)}"
        variable_map[id(self)] = deleted_var

        code = f"{indent}{deleted_var} = bool({conn_var}.delete({key_var}))\n"
        code += f"{indent}{success_var} = True\n"
        return code


class PostgresConnectNode(Node):
    """Connect to PostgreSQL (optional psycopg2 dependency)."""

    def __init__(self, x, y):
        super().__init__(x, y, 240, 110, title="PostgreSQL Connect")
        self.add_input("host", [StringType()])
        self.add_input("port", [IntType()])
        self.add_input("database", [StringType()])
        self.add_input("user", [StringType()])
        self.add_input("password", [StringType()])
        self.add_output("connection", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not POSTGRES_AVAILABLE:
            err = create_error_value(
                "psycopg2 not installed. Install with: pip install psycopg2-binary", self
            )
            self.values["connection"] = err
            self.set_output_safely("success", False, BoolType())
            return

        error, host, port, database, user, password = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=["localhost", 5432, "postgres", "postgres", ""]
        )
        if error:
            self.values["connection"] = error
            self.set_output_safely("success", False, BoolType())
            return

        conn_key = f"{user}@{host}:{port}/{database}"
        try:
            with _POSTGRES_LOCK:
                if conn_key not in _POSTGRES_CONNECTIONS:
                    conn = psycopg2.connect(
                        host=host,
                        port=port,
                        dbname=database,
                        user=user,
                        password=password or None,
                        cursor_factory=psycopg2.extras.RealDictCursor,
                    )
                    conn.autocommit = True
                    _POSTGRES_CONNECTIONS[conn_key] = conn
            self.set_output_safely("connection", conn_key, StringType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["connection"] = create_error_value(f"PostgreSQL connect error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        host_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"localhost"')
        port_var = variable_map.get(self.input_sockets[1].get('connected_to'), '5432')
        db_var = variable_map.get(self.input_sockets[2].get('connected_to'), '"postgres"')
        user_var = variable_map.get(self.input_sockets[3].get('connected_to'), '"postgres"')
        pwd_var = variable_map.get(self.input_sockets[4].get('connected_to'), 'None')
        output_var = f"pg_conn_{id(self)}"
        conn_key_var = f"pg_key_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}import psycopg2\n"
        code += f"{indent}import psycopg2.extras\n"
        code += f"{indent}{conn_key_var} = f\"{{{user_var}}}@{{{host_var}}}:{{{port_var}}}/{{{db_var}}}\"\n"
        code += f"{indent}{output_var} = psycopg2.connect(host={host_var}, port={port_var}, dbname={db_var}, user={user_var}, password={pwd_var}, cursor_factory=psycopg2.extras.RealDictCursor)\n"
        code += f"{indent}{output_var}.autocommit = True\n"
        return code


class PostgresExecuteNode(Node):
    """Execute SQL against PostgreSQL."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 90, title="PostgreSQL Execute")
        self.add_input("connection", [StringType()])
        self.add_input("sql", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("rows_affected", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not POSTGRES_AVAILABLE:
            self.values["rows_affected"] = create_error_value(
                "psycopg2 not installed. Install with: pip install psycopg2-binary", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        error, conn_key, sql, params = self.get_inputs_safely(0, 1, 2, defaults=["", "", []])
        if error:
            self.values["rows_affected"] = error
            self.set_output_safely("success", False, BoolType())
            return

        params = _normalize_params(params)
        with _POSTGRES_LOCK:
            conn = _POSTGRES_CONNECTIONS.get(conn_key)
        if conn is None:
            self.values["rows_affected"] = create_error_value(
                f"PostgreSQL connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows_affected = cursor.rowcount
            conn.commit()
            self.set_output_safely("rows_affected", rows_affected, IntType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["rows_affected"] = create_error_value(f"PostgreSQL execute error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'pg_conn')
        sql_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        params_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        output_var = f"pg_rows_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}cur = {conn_var}.cursor()\n"
        code += f"{indent}cur.execute({sql_var}, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}{conn_var}.commit()\n"
        code += f"{indent}{output_var} = cur.rowcount\n"
        return code


class PostgresQueryNode(Node):
    """Run a SELECT query against PostgreSQL."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 90, title="PostgreSQL Query")
        self.add_input("connection", [StringType()])
        self.add_input("sql", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("results", [ArrayType()])
        self.add_output("row_count", [IntType()])
        self._update_socket_positions()

    def compute(self):
        if not POSTGRES_AVAILABLE:
            self.values["results"] = create_error_value(
                "psycopg2 not installed. Install with: pip install psycopg2-binary", self
            )
            self.set_output_safely("row_count", 0, IntType())
            return

        error, conn_key, sql, params = self.get_inputs_safely(0, 1, 2, defaults=["", "", []])
        if error:
            self.values["results"] = error
            self.set_output_safely("row_count", 0, IntType())
            return

        params = _normalize_params(params)
        with _POSTGRES_LOCK:
            conn = _POSTGRES_CONNECTIONS.get(conn_key)
        if conn is None:
            self.values["results"] = create_error_value(
                f"PostgreSQL connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("row_count", 0, IntType())
            return

        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]
            self.set_output_safely("results", results, ArrayType())
            self.set_output_safely("row_count", len(results), IntType())
        except Exception as exc:
            self.values["results"] = create_error_value(f"PostgreSQL query error: {exc}", self)
            self.set_output_safely("row_count", 0, IntType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'pg_conn')
        sql_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        params_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        results_var = f"pg_results_{id(self)}"
        variable_map[id(self)] = results_var

        code = f"{indent}cur = {conn_var}.cursor()\n"
        code += f"{indent}cur.execute({sql_var}, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}rows = cur.fetchall()\n"
        code += f"{indent}{results_var} = [dict(row) for row in rows]\n"
        code += f"{indent}pg_row_count_{id(self)} = len({results_var})\n"
        return code


class PostgresCloseNode(Node):
    """Close a PostgreSQL connection."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 70, title="PostgreSQL Close")
        self.add_input("connection", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, conn_key = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["success"] = error
            return

        with _POSTGRES_LOCK:
            conn = _POSTGRES_CONNECTIONS.pop(conn_key, None)
        if conn is None:
            self.values["success"] = create_error_value(
                f"PostgreSQL connection '{conn_key}' not found.", self
            )
            return
        try:
            conn.close()
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["success"] = create_error_value(f"PostgreSQL close error: {exc}", self)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'pg_conn')
        success_var = f"pg_close_success_{id(self)}"
        variable_map[id(self)] = success_var
        code = f"{indent}{conn_var}.close()\n"
        code += f"{indent}{success_var} = True\n"
        return code


class MySQLConnectNode(Node):
    """Connect to MySQL (optional mysql-connector dependency)."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 110, title="MySQL Connect")
        self.add_input("host", [StringType()])
        self.add_input("port", [IntType()])
        self.add_input("database", [StringType()])
        self.add_input("user", [StringType()])
        self.add_input("password", [StringType()])
        self.add_output("connection", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not MYSQL_AVAILABLE:
            err = create_error_value(
                "mysql-connector-python not installed. Install with: pip install mysql-connector-python", self
            )
            self.values["connection"] = err
            self.set_output_safely("success", False, BoolType())
            return

        error, host, port, database, user, password = self.get_inputs_safely(
            0, 1, 2, 3, 4, defaults=["localhost", 3306, "mysql", "root", ""]
        )
        if error:
            self.values["connection"] = error
            self.set_output_safely("success", False, BoolType())
            return

        conn_key = f"{user}@{host}:{port}/{database}"
        try:
            with _MYSQL_LOCK:
                if conn_key not in _MYSQL_CONNECTIONS:
                    conn = mysql.connector.connect(
                        host=host,
                        port=port,
                        database=database,
                        user=user,
                        password=password or None,
                    )
                    _MYSQL_CONNECTIONS[conn_key] = conn
            self.set_output_safely("connection", conn_key, StringType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["connection"] = create_error_value(f"MySQL connect error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        host_var = variable_map.get(self.input_sockets[0].get('connected_to'), '"localhost"')
        port_var = variable_map.get(self.input_sockets[1].get('connected_to'), '3306')
        db_var = variable_map.get(self.input_sockets[2].get('connected_to'), '"mysql"')
        user_var = variable_map.get(self.input_sockets[3].get('connected_to'), '"root"')
        pwd_var = variable_map.get(self.input_sockets[4].get('connected_to'), 'None')
        output_var = f"mysql_conn_{id(self)}"
        conn_key_var = f"mysql_key_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}import mysql.connector\n"
        code += f"{indent}{conn_key_var} = f\"{{{user_var}}}@{{{host_var}}}:{{{port_var}}}/{{{db_var}}}\"\n"
        code += f"{indent}{output_var} = mysql.connector.connect(host={host_var}, port={port_var}, database={db_var}, user={user_var}, password={pwd_var})\n"
        return code


class MySQLExecuteNode(Node):
    """Execute SQL against MySQL."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 90, title="MySQL Execute")
        self.add_input("connection", [StringType()])
        self.add_input("sql", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("rows_affected", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        if not MYSQL_AVAILABLE:
            self.values["rows_affected"] = create_error_value(
                "mysql-connector-python not installed. Install with: pip install mysql-connector-python", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        error, conn_key, sql, params = self.get_inputs_safely(0, 1, 2, defaults=["", "", []])
        if error:
            self.values["rows_affected"] = error
            self.set_output_safely("success", False, BoolType())
            return

        params = _normalize_params(params)
        with _MYSQL_LOCK:
            conn = _MYSQL_CONNECTIONS.get(conn_key)
        if conn is None:
            self.values["rows_affected"] = create_error_value(
                f"MySQL connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        try:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            conn.commit()
            rows_affected = cursor.rowcount
            self.set_output_safely("rows_affected", rows_affected, IntType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["rows_affected"] = create_error_value(f"MySQL execute error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'mysql_conn')
        sql_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        params_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        output_var = f"mysql_rows_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}cur = {conn_var}.cursor()\n"
        code += f"{indent}cur.execute({sql_var}, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}{conn_var}.commit()\n"
        code += f"{indent}{output_var} = cur.rowcount\n"
        return code


class MySQLQueryNode(Node):
    """Run a SELECT query against MySQL."""

    def __init__(self, x, y):
        super().__init__(x, y, 200, 90, title="MySQL Query")
        self.add_input("connection", [StringType()])
        self.add_input("sql", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("results", [ArrayType()])
        self.add_output("row_count", [IntType()])
        self._update_socket_positions()

    def compute(self):
        if not MYSQL_AVAILABLE:
            self.values["results"] = create_error_value(
                "mysql-connector-python not installed. Install with: pip install mysql-connector-python", self
            )
            self.set_output_safely("row_count", 0, IntType())
            return

        error, conn_key, sql, params = self.get_inputs_safely(0, 1, 2, defaults=["", "", []])
        if error:
            self.values["results"] = error
            self.set_output_safely("row_count", 0, IntType())
            return

        params = _normalize_params(params)
        with _MYSQL_LOCK:
            conn = _MYSQL_CONNECTIONS.get(conn_key)
        if conn is None:
            self.values["results"] = create_error_value(
                f"MySQL connection '{conn_key}' not found. Connect first.", self
            )
            self.set_output_safely("row_count", 0, IntType())
            return

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            self.set_output_safely("results", rows, ArrayType())
            self.set_output_safely("row_count", len(rows), IntType())
        except Exception as exc:
            self.values["results"] = create_error_value(f"MySQL query error: {exc}", self)
            self.set_output_safely("row_count", 0, IntType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'mysql_conn')
        sql_var = variable_map.get(self.input_sockets[1].get('connected_to'), '""')
        params_var = variable_map.get(self.input_sockets[2].get('connected_to'), '[]')
        results_var = f"mysql_results_{id(self)}"
        variable_map[id(self)] = results_var

        code = f"{indent}cur = {conn_var}.cursor(dictionary=True)\n"
        code += f"{indent}cur.execute({sql_var}, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}{results_var} = cur.fetchall()\n"
        code += f"{indent}mysql_row_count_{id(self)} = len({results_var})\n"
        return code


class MySQLCloseNode(Node):
    """Close a MySQL connection."""

    def __init__(self, x, y):
        super().__init__(x, y, 180, 70, title="MySQL Close")
        self.add_input("connection", [StringType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, conn_key = self.get_inputs_safely(0, defaults=[""])
        if error:
            self.values["success"] = error
            return

        with _MYSQL_LOCK:
            conn = _MYSQL_CONNECTIONS.pop(conn_key, None)
        if conn is None:
            self.values["success"] = create_error_value(
                f"MySQL connection '{conn_key}' not found.", self
            )
            return
        try:
            conn.close()
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["success"] = create_error_value(f"MySQL close error: {exc}", self)

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        conn_var = variable_map.get(self.input_sockets[0].get('connected_to'), 'mysql_conn')
        success_var = f"mysql_close_success_{id(self)}"
        variable_map[id(self)] = success_var
        code = f"{indent}{conn_var}.close()\n"
        code += f"{indent}{success_var} = True\n"
        return code


class ModelDefineNode(Node):
    """Define a lightweight model schema for ORM-like helpers."""

    def __init__(self, x, y):
        super().__init__(x, y, 220, 90, title="Model Define")
        self.add_input("table", [StringType()])
        self.add_input("fields", [DictType()])
        self.add_input("primary_key", [StringType()])
        self.add_output("model", [DictType()])
        self._update_socket_positions()

    def compute(self):
        error, table, fields, primary_key = self.get_inputs_safely(
            0, 1, 2, defaults=["", {}, "id"]
        )
        if error:
            self.values["model"] = error
            return

        if not isinstance(fields, dict):
            self.values["model"] = create_error_value("Fields must be a dict of column definitions", self)
            return

        model = {
            "table": table,
            "fields": fields,
            "primary_key": primary_key or "id",
        }
        self.set_output_safely("model", model, DictType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        table_var = variable_map.get(self.input_sockets[0].get('connected_to'), '""')
        fields_var = variable_map.get(self.input_sockets[1].get('connected_to'), '{}')
        pk_var = variable_map.get(self.input_sockets[2].get('connected_to'), '"id"')
        output_var = f"model_def_{id(self)}"
        variable_map[id(self)] = output_var
        code = f"{indent}{output_var} = {{'table': {table_var}, 'fields': {fields_var}, 'primary_key': {pk_var} or 'id'}}\n"
        return code


class ModelInsertNode(Node):
    """Insert a record based on a model definition (SQLite-backed)."""

    def __init__(self, x, y):
        super().__init__(x, y, 230, 110, title="Model Insert")
        self.add_input("database_path", [StringType()])
        self.add_input("model", [DictType()])
        self.add_input("values", [DictType()])
        self.add_output("inserted_id", [IntType()])
        self.add_output("success", [BoolType()])
        self._update_socket_positions()

    def compute(self):
        error, db_path, model, values = self.get_inputs_safely(
            0, 1, 2, defaults=[":memory:", {}, {}]
        )
        if error:
            self.values["inserted_id"] = error
            self.set_output_safely("success", False, BoolType())
            return

        if db_path not in _SQLITE_CONNECTIONS:
            self.values["inserted_id"] = create_error_value(
                f"Database '{db_path}' not connected. Use SQLite Connect first.", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        table = model.get("table") if isinstance(model, dict) else None
        fields = model.get("fields") if isinstance(model, dict) else None
        if not table or not isinstance(fields, dict):
            self.values["inserted_id"] = create_error_value(
                "Model is invalid. Provide Model Define output.", self
            )
            self.set_output_safely("success", False, BoolType())
            return

        columns = list(fields.keys())
        placeholders = ", ".join(["?"] * len(columns))
        insert_sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
        params = [values.get(col) for col in columns]

        try:
            with _SQLITE_LOCK:
                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(insert_sql, params)
                conn.commit()
                inserted_id = cursor.lastrowid
            self.set_output_safely("inserted_id", inserted_id, IntType())
            self.set_output_safely("success", True, BoolType())
        except Exception as exc:
            self.values["inserted_id"] = create_error_value(f"Model insert error: {exc}", self)
            self.set_output_safely("success", False, BoolType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_var = variable_map.get(self.input_sockets[0].get('connected_to'), '":memory:"')
        model_var = variable_map.get(self.input_sockets[1].get('connected_to'), '{}')
        values_var = variable_map.get(self.input_sockets[2].get('connected_to'), '{}')
        output_var = f"model_insert_id_{id(self)}"
        variable_map[id(self)] = output_var

        code = f"{indent}cols = list({model_var}.get('fields', {{}}).keys())\n"
        code += f"{indent}placeholders = ', '.join(['?'] * len(cols))\n"
        code += f"{indent}insert_sql = f\"INSERT INTO {{{model_var}['table']}} ({{', '.join(cols)}}) VALUES ({{placeholders}})\"\n"
        code += f"{indent}params = [({values_var}).get(c) for c in cols]\n"
        code += f"{indent}cur = {db_var}.cursor()\n"
        code += f"{indent}cur.execute(insert_sql, params)\n"
        code += f"{indent}{db_var}.commit()\n"
        code += f"{indent}{output_var} = cur.lastrowid\n"
        return code


class ModelQueryNode(Node):
    """Query using a model definition (SQLite-backed)."""

    def __init__(self, x, y):
        super().__init__(x, y, 230, 110, title="Model Query")
        self.add_input("database_path", [StringType()])
        self.add_input("model", [DictType()])
        self.add_input("where", [StringType()])
        self.add_input("parameters", [ArrayType(), AnyType()])
        self.add_output("results", [ArrayType()])
        self.add_output("row_count", [IntType()])
        self._update_socket_positions()

    def compute(self):
        error, db_path, model, where_clause, params = self.get_inputs_safely(
            0, 1, 2, 3, defaults=[":memory:", {}, "", []]
        )
        if error:
            self.values["results"] = error
            self.set_output_safely("row_count", 0, IntType())
            return

        if db_path not in _SQLITE_CONNECTIONS:
            self.values["results"] = create_error_value(
                f"Database '{db_path}' not connected. Use SQLite Connect first.", self
            )
            self.set_output_safely("row_count", 0, IntType())
            return

        table = model.get("table") if isinstance(model, dict) else None
        if not table:
            self.values["results"] = create_error_value("Model is invalid. Provide Model Define output.", self)
            self.set_output_safely("row_count", 0, IntType())
            return

        params = _normalize_params(params)
        where_clause = where_clause.strip() if where_clause else ""
        query = f"SELECT * FROM {table}"
        if where_clause:
            query += f" WHERE {where_clause}"

        try:
            with _SQLITE_LOCK:
                conn = _SQLITE_CONNECTIONS[db_path]
                cursor = conn.cursor()
                cursor.execute(query, params)
                rows = cursor.fetchall()
                results = [dict(row) for row in rows]
            self.set_output_safely("results", results, ArrayType())
            self.set_output_safely("row_count", len(results), IntType())
        except Exception as exc:
            self.values["results"] = create_error_value(f"Model query error: {exc}", self)
            self.set_output_safely("row_count", 0, IntType())

    def generate_code(self, indent_level, variable_map):
        indent = "    " * indent_level
        db_var = variable_map.get(self.input_sockets[0].get('connected_to'), '":memory:"')
        model_var = variable_map.get(self.input_sockets[1].get('connected_to'), '{}')
        where_var = variable_map.get(self.input_sockets[2].get('connected_to'), '""')
        params_var = variable_map.get(self.input_sockets[3].get('connected_to'), '[]')
        results_var = f"model_query_results_{id(self)}"
        variable_map[id(self)] = results_var

        code = f"{indent}where_clause = ({where_var} or '').strip()\n"
        code += f"{indent}query = f\"SELECT * FROM {{{model_var}['table']}}\"\n"
        code += f"{indent}if where_clause:\n"
        code += f"{indent}    query += f\" WHERE {{{where_var}}}\"\n"
        code += f"{indent}cur = {db_var}.cursor()\n"
        code += f"{indent}cur.execute(query, {params_var} if isinstance({params_var}, (list, tuple)) else [{params_var}])\n"
        code += f"{indent}rows = cur.fetchall()\n"
        code += f"{indent}{results_var} = [dict(row) for row in rows]\n"
        code += f"{indent}model_row_count_{id(self)} = len({results_var})\n"
        return code
