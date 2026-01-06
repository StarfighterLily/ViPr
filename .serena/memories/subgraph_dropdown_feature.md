# SubGraph Dropdown Loading Feature

## Summary
Added a dropdown menu to SubGraphNode that allows users to load saved graph files from the `graphs/` directory directly into the node via right-click interaction.

## Key Changes

### 1. SubGraphNode Enhancements (`nodes/subgraph_node.py`)
- **New Parameter**: Added optional `graph_filename` parameter to `__init__()` to support loading graphs on creation
- **New Methods**:
  - `load_graph_file(filename)`: Loads a graph from a JSON file in the graphs directory
  - `get_available_graphs()`: Returns list of available saved graphs
  - `handle_event()`: Override to detect right-click on node body and open graph selection dropdown
  - `_create_load_graph_action(graph_name)`: Creates a closure for loading a specific graph
- **New Attribute**: `graph_filename` to track which file the graph came from
- **Initialize**: Added `graph_menu = None` to track the currently open dropdown menu

### 2. Main Application Updates (`main.py`)
- **Event Handling**: Added logic to handle graph_menu events for SubGraphNode
  - Detects when a SubGraphNode has an active graph_menu
  - Passes mouse motion and click events to the menu
  - Closes menu after selection
- **Rendering**: Added code to draw graph_menu if present on any SubGraphNode

## How It Works

1. **Right-Click on SubGraphNode**: When a user right-clicks on a SubGraphNode (not on a socket):
   - The `handle_event()` method detects the right-click
   - Calls `get_available_graphs()` to get list of saved graphs
   - Creates a ContextMenu with available graphs as options

2. **Graph Selection**: When user clicks a graph name in the dropdown:
   - The corresponding load action is executed
   - `load_graph_file()` is called with the selected filename
   - The graph is loaded and the SubGraphNode's title is updated

3. **Graph Registry**: 
   - Uses existing `GraphSerializer.list_saved_graphs()` to scan graphs directory
   - Sets node registry before deserialization to ensure nodes can be reconstructed
   - Properly deserializes all node types and connections

## Usage Example
```python
# Right-click on any SubGraphNode in the UI
# A dropdown menu appears showing all saved graphs
# Click on a graph name to load it
```

## Files Modified
- `nodes/subgraph_node.py`: Added dropdown functionality
- `main.py`: Added event handling and rendering for graph menus

## Dependencies
- Uses existing `GraphSerializer` from `execution/serialization.py`
- Uses existing `ContextMenu` from `ui/context_menu.py`
- Leverages existing node registry system
