# Project Structure

## Directory Organization

```
/
├── main.py              # Main application class and game loop
├── run.py               # Entry point script
├── vipr.py              # Obsolete monolithic file (kept for reference)
├── constants.py         # Global constants (colors, screen config, fonts)
├── nodes/               # Node implementations
│   ├── base.py          # Base Node class
│   ├── registry.py      # Node type registry for context menu
│   ├── input_nodes.py   # Input/value nodes (Integer, Float, String, Array)
│   ├── arithmetic_nodes.py  # Math operation nodes
│   ├── logic_nodes.py   # Boolean logic nodes
│   ├── string_nodes.py  # String manipulation nodes
│   └── output_nodes.py  # Display/output nodes
├── ui/                  # UI components
│   └── context_menu.py  # Right-click context menu
└── docs/                # Documentation and planning files
```

## Code Organization Patterns

### Node Architecture

- All nodes inherit from `Node` base class in `nodes/base.py`
- Nodes define inputs/outputs via `add_input()` and `add_output()`
- Each node implements `compute()` method for value calculation
- Editable nodes use `EditableNodeMixin` for inline editing behavior

### Module Responsibilities

- **main.py**: Application lifecycle, event processing, rendering coordination
- **constants.py**: Centralized configuration (no magic numbers in code)
- **nodes/base.py**: Core node behavior (dragging, resizing, socket management)
- **nodes/registry.py**: Factory functions for node creation, extensibility point
- **ui/context_menu.py**: User interaction for node creation

### Key Design Patterns

- **Factory pattern**: Node registry uses lambda factories for instantiation
- **Mixin pattern**: `EditableNodeMixin` adds editing behavior to input nodes
- **Event delegation**: Events flow from application → nodes → specific handlers
- **Data flow**: Connections store references to source/target nodes and sockets

## Adding New Nodes

1. Create node class inheriting from `Node` or specialized base (e.g., `ArithmeticNode`)
2. Implement `__init__()`, `compute()`, and optionally `draw()`
3. Register in `nodes/registry.py` with factory function
4. Import in registry if in new module
