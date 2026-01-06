# ViPr Project Overview

## Project Purpose
ViPr is a Visual Programmer - a Pygame-based visual programming environment where users can create computational graphs by connecting nodes together. It features:
- A visual node editor with drag-and-drop interface
- Type system with type checking and validation
- Execution engine with topological sort and change detection
- Various node types: arithmetic, conditional, conversion, input/output, logic, string operations

## Tech Stack
- **Language**: Python 3
- **GUI Framework**: Pygame
- **Type System**: Custom implementation with TypedValue wrappers
- **Architecture**: Node-based graph system with ExecutionEngine

## Code Structure
- `main.py`: Main application class (ViPrApplication) with Pygame event loop
- `execution/engine.py`: ExecutionEngine with topological sort and ChangeDetector
- `nodes/`: Node implementations and base classes
  - `base.py`: Base Node class with sockets and type system
  - Various node type files (arithmetic_nodes.py, conditional_nodes.py, etc.)
  - `registry.py`: Node registry system
- `type_system/`: Type checking and validation system
- `ui/`: User interface components
- `tests/`: Unit tests for various components

## Style & Conventions
- Type hints used throughout
- Docstrings for classes and methods
- Snake_case for variables and functions
- PascalCase for class names
- Clear separation of concerns with modular architecture
- Pygame Rect-based UI system for node positioning

## Key Components
1. **Node**: Base class with input/output sockets, values storage, and UI rendering
2. **ExecutionEngine**: Topological sort execution with change detection
3. **ChangeDetector**: Tracks node changes to skip unnecessary recomputation
4. **Type System**: ValueType base class with built-in types (Int, Float, String, Bool, List, Dict, Tuple, Any, Error)
5. **Connection Model**: Graph structure storing connections between node sockets

## Important Context
- Graph is stored as list of nodes and list of connections
- Connections reference source/destination nodes and their sockets
- Each node has unique ID based on Python object id()
- Values computed during execution stored in node.values dict
