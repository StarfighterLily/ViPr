# ViPr MCP Server

This server exposes ViPr graphs through the Model Context Protocol so LLM-based
clients can list/load/run graphs, capture snapshots, share graph data, and
programmatically build and modify graphs.

## Running

```bash
pip install -r requirements.txt
python -m mcp_server
```

The server listens over stdio. Point your MCP-compatible client at the command
`python -m mcp_server` (set `VIPR_GRAPHS_DIR` to use a custom graphs folder).

## Tools

### Graph Management

- **`list_graphs`** — List saved graph filenames in the graphs directory.
- **`load_graph`** — args: `filename` (string). Loads a graph into the active session.
- **`graph_summary`** — args: optional `filename`. Returns counts and per-node metadata.
- **`save_graph`** — args: `filename` (string). Saves the active graph to disk.
- **`export_graph`** — args: optional `filename`. Returns the active graph as JSON for sharing.
- **`cleanup_graph`** — args: optional `filename`. Rebuilds connection pointers and drops invalid links.
- **`clear_graph`** — Clears all nodes and connections from the active graph. Returns counts of cleared items.
- **`clear_connections`** — Clears all connections while preserving nodes. Useful for rewiring a graph from scratch.
- **`new_graph`** — Creates a new empty graph with no nodes or connections. Sets active graph to "untitled.json".
- **`reinitialize_session`** — Resets the entire session to a fresh state, clearing all graphs and execution state. Use this for a complete restart.

### Graph Execution

- **`run_graph`** — args: optional `filename`, `overrides` (object keyed by node title or id), `max_iterations`, `convergence_epsilon`. Runs the graph headlessly and returns outputs for every node.
- **`generate_code`** — args: optional `filename`, `include_imports` (boolean, default: true). Generates standalone Python code from the active graph using the CodeGenerator.

### Node Management

- **`create_node`** — args: `node_type` (string), optional `title` (string), `x` (number), `y` (number), `properties` (object). Creates a new node in the active graph. Returns node_id, title, type, and position.
  
  Example:
  ```json
  {
    "node_type": "AddNode",
    "title": "My Adder",
    "x": 100,
    "y": 200,
    "properties": {}
  }
  ```

- **`delete_node`** — args: `node_id` (string) OR `node_title` (string). Removes a node and all its connections from the active graph.

- **`update_node`** — args: `node_id` (string) OR `node_title` (string), optional `new_title` (string), `x` (number), `y` (number), `properties` (object). Updates properties of an existing node.

- **`query_nodes`** — args: optional `node_type` (string), `title_pattern` (regex string), `has_property` (string). Searches for nodes matching the specified criteria. Returns array of matching nodes with their details.

  Example:
  ```json
  {
    "node_type": "AddNode",
    "title_pattern": "Adder.*"
  }
  ```

### Connection Management

- **`connect_nodes`** — args: (`source_node_id` OR `source_node_title`) + optional `source_socket`, (`target_node_id` OR `target_node_title`) + optional `target_socket`. Creates a connection between two nodes' sockets. If socket names are omitted, uses the first available socket.

  Example:
  ```json
  {
    "source_node_title": "My Adder",
    "source_socket": "result",
    "target_node_title": "Display",
    "target_socket": "value"
  }
  ```

### Validation & Discovery

- **`validate_graph`** — args: optional `filename`. Checks the active graph for:
  - Type compatibility errors between connected sockets
  - Cycles (without DelayNode)
  - Disconnected inputs (warnings)
  
  Returns validation results with error and warning arrays.

- **`list_node_types`** — args: optional `category` (string), `search` (string). Lists all available node types with their input/output schemas. When `category` is provided, returns only nodes in that category. When `search` is provided, filters node names by substring match.

  Returns schema for each node type:
  ```json
  {
    "name": "AddNode",
    "title": "Add",
    "inputs": [
      {"name": "a", "types": ["IntType", "FloatType"]},
      {"name": "b", "types": ["IntType", "FloatType"]}
    ],
    "outputs": [
      {"name": "result", "types": ["IntType", "FloatType"]}
    ],
    "description": "Adds two numbers"
  }
  ```

### Visualization

- **`snapshot_graph`** — args: optional `filename`, `output_path`. Produces a PNG snapshot (returned inline and saved to disk).

## Input overrides

`run_graph` accepts `overrides` so you can set values on editable/input nodes
before execution. Keys may be the node `title` or the node `id` (as a string).

Example:
```json
{
  "overrides": {
    "Input A": 42,
    "Input B": 13
  }
}
```

## Programmatic Graph Building

The expanded toolset allows MCP clients (LLMs or agents) to build graphs programmatically:

1. **Create nodes** using `create_node` with desired types and positions
2. **Connect nodes** using `connect_nodes` to wire up the data flow
3. **Validate** the graph structure with `validate_graph`
4. **Execute** the graph with `run_graph` to see results
5. **Generate code** with `generate_code` to export standalone Python
6. **Save** the graph with `save_graph` for reuse

Example workflow:
```json
// 1. Create input nodes
create_node({"node_type": "IntegerNode", "title": "A", "x": 100, "y": 100, "properties": {"value": 10}})
create_node({"node_type": "IntegerNode", "title": "B", "x": 100, "y": 200, "properties": {"value": 20}})

// 2. Create operation node
create_node({"node_type": "AddNode", "title": "Add", "x": 300, "y": 150})

// 3. Create output node
create_node({"node_type": "DisplayNode", "title": "Result", "x": 500, "y": 150})

// 4. Connect nodes
connect_nodes({"source_node_title": "A", "target_node_title": "Add", "target_socket": "a"})
connect_nodes({"source_node_title": "B", "target_node_title": "Add", "target_socket": "b"})
connect_nodes({"source_node_title": "Add", "source_socket": "result", "target_node_title": "Result"})

// 5. Validate
validate_graph({})

// 6. Run
run_graph({})

// 7. Save
save_graph({"filename": "my_calculator.json"})
```

## Snapshots

Snapshots draw the nodes using their stored positions from the saved graph, then
render a simple PNG. Images are emitted both as base64 in the MCP response and
saved to disk (default `graphs/snapshots/<graph>.png`).

## Cleanup behavior

### cleanup_graph
`cleanup_graph` rebuilds input socket `connection` references and removes
connections pointing at missing nodes or sockets. It does not modify node
geometry or titles. Use this to repair corrupted connections.

### clear_graph
`clear_graph` removes all nodes and connections from the active graph, leaving
you with a completely empty session. This is useful when you want to start fresh
without loading a saved graph.

### clear_connections
`clear_connections` removes all connections but preserves all nodes. This is
useful when you want to rewire an existing set of nodes from scratch without
recreating them.

### new_graph
`new_graph` creates a new empty graph with no nodes or connections, setting the
active graph name to "untitled.json". Similar to `clear_graph` but explicitly
indicates you're starting a new graph.

### reinitialize_session
`reinitialize_session` performs a complete reset of the session state, including
clearing the execution engine's internal state. Use this when you need a truly
fresh start, such as when recovering from errors or when switching between
completely different workflows.

## Node Type Discovery

Use `list_node_types` to discover available node types before creating nodes:

```json
// List all node types
list_node_types({})

// List only arithmetic nodes
list_node_types({"category": "Arithmetic"})

// Search for nodes with "matrix" in the name
list_node_types({"search": "matrix"})
```

Available categories include: Arithmetic, Logic, String, Conditional, Collection,
Conversion, Image, File I/O, GUI, Statistical, DateTime, HTTP, Database, Audio,
Neural Network, and many more.
