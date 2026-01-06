# Design Document: Visual Programming Expansion

## Overview

This design document outlines the architecture and implementation strategy for expanding the ViPr visual programming system into a comprehensive, performant, and extensible platform. The design focuses on five core pillars:

1. **Performance**: Optimized execution engine using topological sort and change detection
2. **Expressiveness**: Control flow, data structures, and function definitions
3. **Safety**: Type system with validation and error handling
4. **Persistence**: Graph serialization and plugin system
5. **Developer Experience**: Debugging tools and visual feedback

The design maintains backward compatibility with existing nodes while introducing new capabilities through modular extensions.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     ViPr Application                         │
├─────────────────────────────────────────────────────────────┤
│  UI Layer (Pygame)                                           │
│  ├─ Canvas Rendering                                         │
│  ├─ Event Handling                                           │
│  └─ Context Menu & Debugging UI                             │
├─────────────────────────────────────────────────────────────┤
│  Graph Management Layer                                      │
│  ├─ Graph State (nodes, connections)                        │
│  ├─ Serialization/Deserialization                           │
│  └─ Variable Store                                           │
├─────────────────────────────────────────────────────────────┤
│  Execution Engine                                            │
│  ├─ Topological Sort                                         │
│  ├─ Change Detection                                         │
│  ├─ Cycle Detection                                          │
│  └─ Execution Scheduler                                      │
├─────────────────────────────────────────────────────────────┤
│  Type System                                                 │
│  ├─ Type Definitions                                         │
│  ├─ Type Validation                                          │
│  └─ Type Conversion                                          │
├─────────────────────────────────────────────────────────────┤
│  Node System                                                 │
│  ├─ Base Node Class                                          │
│  ├─ Node Registry                                            │
│  ├─ Built-in Nodes (arithmetic, logic, I/O, etc.)          │
│  ├─ Control Flow Nodes                                       │
│  ├─ Data Structure Nodes                                     │
│  └─ Subgraph Nodes                                           │
├─────────────────────────────────────────────────────────────┤
│  Plugin System                                               │
│  ├─ Plugin Loader                                            │
│  ├─ Plugin Validator                                         │
│  └─ Plugin Registry                                          │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```mermaid
graph TD
    A[User Input] --> B[Event Handler]
    B --> C{Event Type}
    C -->|Node Creation| D[Node Registry]
    C -->|Connection| E[Graph Manager]
    C -->|Execution| F[Execution Engine]
    
    D --> E
    E --> G[Type Validator]
    G -->|Valid| E
    G -->|Invalid| H[Error Display]
    
    F --> I[Topological Sort]
    I --> J[Change Detection]
    J --> K[Node Computation]
    K --> L[Update Display]
    
    E --> M[Serialization]
    M --> N[File System]
    N --> O[Deserialization]
    O --> E
```

## Components and Interfaces

### 1. Execution Engine

The execution engine is the core performance-critical component that replaces the naive iterative approach with an optimized topological sort-based system.

#### ExecutionEngine Class

```python
class ExecutionEngine:
    """Optimized execution engine using topological sort and change detection"""
    
    def __init__(self):
        self.sorted_nodes = []  # Topologically sorted node list
        self.dirty_nodes = set()  # Nodes that need recomputation
        self.execution_order_valid = False
        self.cycle_detected = False
        self.cycle_nodes = []
        
    def build_execution_order(self, nodes, connections):
        """Build topological sort of nodes
        
        Returns:
            (success: bool, sorted_nodes: list, cycle_nodes: list)
        """
        pass
    
    def mark_dirty(self, node):
        """Mark a node and its downstream dependencies as dirty"""
        pass
    
    def execute(self, nodes, connections):
        """Execute all dirty nodes in topological order
        
        Returns:
            (success: bool, error_message: str, error_node: Node)
        """
        pass
    
    def invalidate_execution_order(self):
        """Mark execution order as needing rebuild"""
        pass
```

#### Topological Sort Algorithm

Uses Kahn's algorithm with cycle detection:

1. Calculate in-degree for each node (number of incoming connections)
2. Initialize queue with all nodes having in-degree 0
3. Process queue: remove node, add to sorted list, decrease in-degree of neighbors
4. If sorted list length < total nodes, a cycle exists

Time Complexity: O(N + E) where N = nodes, E = edges

#### Change Detection System

```python
class ChangeDetector:
    """Tracks which nodes need recomputation"""
    
    def __init__(self):
        self.node_hashes = {}  # node_id -> hash of input values
        
    def has_changed(self, node):
        """Check if node's inputs have changed since last computation"""
        current_hash = self._compute_input_hash(node)
        previous_hash = self.node_hashes.get(node.id)
        
        if current_hash != previous_hash:
            self.node_hashes[node.id] = current_hash
            return True
        return False
    
    def _compute_input_hash(self, node):
        """Compute hash of all input values"""
        pass
```

### 2. Type System

The type system provides compile-time and runtime type checking for connections.

#### Type Definitions

```python
class ValueType:
    """Base class for all value types"""
    
    def __init__(self, name):
        self.name = name
    
    def is_compatible_with(self, other_type):
        """Check if this type can be assigned to other_type"""
        pass
    
    def can_convert_to(self, other_type):
        """Check if explicit conversion is possible"""
        pass

# Built-in types
class IntType(ValueType):
    pass

class FloatType(ValueType):
    pass

class StringType(ValueType):
    pass

class BoolType(ValueType):
    pass

class ListType(ValueType):
    def __init__(self, element_type):
        super().__init__(f"List[{element_type.name}]")
        self.element_type = element_type

class DictType(ValueType):
    def __init__(self, key_type, value_type):
        super().__init__(f"Dict[{key_type.name}, {value_type.name}]")
        self.key_type = key_type
        self.value_type = value_type

class AnyType(ValueType):
    """Type that accepts any value"""
    pass

class ErrorType(ValueType):
    """Type representing an error value"""
    pass
```

#### TypedValue Wrapper

```python
class TypedValue:
    """Wrapper that associates a value with its type"""
    
    def __init__(self, value, value_type):
        self.value = value
        self.type = value_type
    
    def is_error(self):
        return isinstance(self.type, ErrorType)
```

#### Socket Type Annotations

```python
class Socket:
    """Enhanced socket with type information"""
    
    def __init__(self, name, socket_type, accepted_types=None):
        self.name = name
        self.socket_type = socket_type  # 'input' or 'output'
        self.accepted_types = accepted_types or [AnyType()]
        self.pos = (0, 0)
        self.rect = None
        self.connection = None
```

### 3. Control Flow Nodes

Control flow nodes require special execution semantics that differ from data flow nodes.

#### IfNode

```python
class IfNode(Node):
    """Conditional execution node"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="If")
        self.add_input("condition", [BoolType()])
        self.add_input("then_value", [AnyType()])
        self.add_input("else_value", [AnyType()])
        self.add_output("result", [AnyType()])
    
    def compute(self):
        condition = self._get_input_value(0, False)
        if condition:
            result = self._get_input_value(1, None)
        else:
            result = self._get_input_value(2, None)
        self.values["result"] = result
```

#### WhileNode

```python
class WhileNode(Node):
    """While loop node with subgraph execution"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="While")
        self.add_input("condition", [BoolType()])
        self.add_input("initial_value", [AnyType()])
        self.add_output("final_value", [AnyType()])
        self.subgraph = None  # Reference to loop body subgraph
        self.max_iterations = 10000
    
    def compute(self):
        iteration_count = 0
        current_value = self._get_input_value(1, None)
        
        while self._get_input_value(0, False):
            if iteration_count >= self.max_iterations:
                self.values["final_value"] = TypedValue(
                    "Infinite loop detected",
                    ErrorType()
                )
                return
            
            # Execute subgraph with current_value
            if self.subgraph:
                current_value = self.subgraph.execute(current_value)
            
            iteration_count += 1
        
        self.values["final_value"] = current_value
```

#### ForNode

```python
class ForNode(Node):
    """For loop node with iteration"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 150, 100, title="For")
        self.add_input("start", [IntType()])
        self.add_input("end", [IntType()])
        self.add_input("step", [IntType()])
        self.add_output("index", [IntType()])
        self.add_output("complete", [BoolType()])
        self.subgraph = None
        self.max_iterations = 10000
    
    def compute(self):
        start = self._get_input_value(0, 0)
        end = self._get_input_value(1, 10)
        step = self._get_input_value(2, 1)
        
        if step == 0:
            self.values["complete"] = TypedValue(
                "Step cannot be zero",
                ErrorType()
            )
            return
        
        iteration_count = 0
        for i in range(start, end, step):
            if iteration_count >= self.max_iterations:
                self.values["complete"] = TypedValue(
                    "Infinite loop detected",
                    ErrorType()
                )
                return
            
            self.values["index"] = i
            if self.subgraph:
                self.subgraph.execute(i)
            
            iteration_count += 1
        
        self.values["complete"] = True
```

### 4. Data Structure Nodes

#### ListNode and Operations

```python
class ListCreateNode(Node):
    """Create an empty list"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="List")
        self.add_output("list", [ListType(AnyType())])
    
    def compute(self):
        self.values["list"] = TypedValue([], ListType(AnyType()))

class ListAppendNode(Node):
    """Append element to list"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="List Append")
        self.add_input("list", [ListType(AnyType())])
        self.add_input("element", [AnyType()])
        self.add_output("list", [ListType(AnyType())])
    
    def compute(self):
        lst = self._get_input_value(0, [])
        element = self._get_input_value(1, None)
        
        if isinstance(lst, list):
            new_list = lst.copy()
            new_list.append(element)
            self.values["list"] = TypedValue(new_list, ListType(AnyType()))
        else:
            self.values["list"] = TypedValue(
                "Input is not a list",
                ErrorType()
            )

class ListGetNode(Node):
    """Get element from list by index"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 80, title="List Get")
        self.add_input("list", [ListType(AnyType())])
        self.add_input("index", [IntType()])
        self.add_output("element", [AnyType()])
    
    def compute(self):
        lst = self._get_input_value(0, [])
        index = self._get_input_value(1, 0)
        
        if isinstance(lst, list):
            if 0 <= index < len(lst):
                self.values["element"] = lst[index]
            else:
                self.values["element"] = TypedValue(
                    f"Index {index} out of range",
                    ErrorType()
                )
        else:
            self.values["element"] = TypedValue(
                "Input is not a list",
                ErrorType()
            )
```

#### DictNode and Operations

```python
class DictCreateNode(Node):
    """Create an empty dictionary"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 100, 60, title="Dict")
        self.add_output("dict", [DictType(AnyType(), AnyType())])
    
    def compute(self):
        self.values["dict"] = TypedValue({}, DictType(AnyType(), AnyType()))

class DictSetNode(Node):
    """Set key-value pair in dictionary"""
    
    def __init__(self, x, y):
        super().__init__(x, y, 120, 90, title="Dict Set")
        self.add_input("dict", [DictType(AnyType(), AnyType())])
        self.add_input("key", [AnyType()])
        self.add_input("value", [AnyType()])
        self.add_output("dict", [DictType(AnyType(), AnyType())])
    
    def compute(self):
        dct = self._get_input_value(0, {})
        key = self._get_input_value(1, None)
        value = self._get_input_value(2, None)
        
        if isinstance(dct, dict):
            new_dict = dct.copy()
            new_dict[key] = value
            self.values["dict"] = TypedValue(
                new_dict,
                DictType(AnyType(), AnyType())
            )
        else:
            self.values["dict"] = TypedValue(
                "Input is not a dictionary",
                ErrorType()
            )
```

### 5. Subgraph System

#### SubgraphNode

```python
class SubgraphNode(Node):
    """Node that encapsulates a reusable subgraph"""
    
    def __init__(self, x, y, subgraph_def):
        super().__init__(x, y, 150, 100, title=subgraph_def.name)
        self.subgraph_def = subgraph_def
        self.internal_nodes = []
        self.internal_connections = []
        self.execution_engine = ExecutionEngine()
        
        # Create input/output sockets based on subgraph definition
        for input_port in subgraph_def.input_ports:
            self.add_input(input_port.name, input_port.types)
        
        for output_port in subgraph_def.output_ports:
            self.add_output(output_port.name, output_port.types)
    
    def compute(self):
        # Map external inputs to internal input nodes
        for i, input_socket in enumerate(self.input_sockets):
            value = self._get_input_value(i, None)
            internal_input_node = self.subgraph_def.input_nodes[i]
            internal_input_node.values["out"] = value
        
        # Execute internal graph
        success, error_msg, error_node = self.execution_engine.execute(
            self.internal_nodes,
            self.internal_connections
        )
        
        if not success:
            for output_socket in self.output_sockets:
                self.values[output_socket['name']] = TypedValue(
                    error_msg,
                    ErrorType()
                )
            return
        
        # Map internal output nodes to external outputs
        for i, output_socket in enumerate(self.output_sockets):
            internal_output_node = self.subgraph_def.output_nodes[i]
            self.values[output_socket['name']] = internal_output_node.values.get("in", None)

class SubgraphDefinition:
    """Definition of a reusable subgraph"""
    
    def __init__(self, name):
        self.name = name
        self.nodes = []
        self.connections = []
        self.input_ports = []
        self.output_ports = []
        self.input_nodes = []  # Special nodes that receive external inputs
        self.output_nodes = []  # Special nodes that provide external outputs
```

### 6. Graph Serialization

#### Serialization Format

```python
class GraphSerializer:
    """Handles saving and loading graphs"""
    
    def serialize(self, nodes, connections, subgraph_defs):
        """Serialize graph to JSON-compatible dict"""
        return {
            "version": "1.0",
            "nodes": [self._serialize_node(n) for n in nodes],
            "connections": [self._serialize_connection(c) for c in connections],
            "subgraphs": [self._serialize_subgraph(s) for s in subgraph_defs]
        }
    
    def _serialize_node(self, node):
        return {
            "id": node.id,
            "type": node.__class__.__name__,
            "x": node.rect.x,
            "y": node.rect.y,
            "width": node.rect.width,
            "height": node.rect.height,
            "properties": self._get_node_properties(node)
        }
    
    def _serialize_connection(self, connection):
        return {
            "source_node_id": connection['source_node'].id,
            "source_socket": connection['source_socket']['name'],
            "target_node_id": connection['target_node'].id,
            "target_socket": connection['target_socket']['name']
        }
    
    def deserialize(self, data, node_registry):
        """Deserialize graph from JSON-compatible dict"""
        pass
```

### 7. Variable Store

```python
class VariableStore:
    """Global and scoped variable storage"""
    
    def __init__(self):
        self.global_vars = {}
        self.scope_stack = []  # Stack of scope dictionaries
    
    def set_variable(self, name, value, scope='global'):
        """Set a variable in the specified scope"""
        if scope == 'global':
            self.global_vars[name] = value
        elif self.scope_stack:
            self.scope_stack[-1][name] = value
    
    def get_variable(self, name, default=None):
        """Get variable, checking scopes from innermost to global"""
        # Check scope stack from top to bottom
        for scope in reversed(self.scope_stack):
            if name in scope:
                return scope[name]
        
        # Check global scope
        return self.global_vars.get(name, default)
    
    def push_scope(self):
        """Create a new variable scope"""
        self.scope_stack.append({})
    
    def pop_scope(self):
        """Remove the current variable scope"""
        if self.scope_stack:
            self.scope_stack.pop()
```

### 8. Plugin System

```python
class PluginLoader:
    """Loads and validates node plugins"""
    
    def __init__(self, plugin_dir="plugins"):
        self.plugin_dir = plugin_dir
        self.loaded_plugins = {}
    
    def load_plugins(self, node_registry):
        """Load all plugins from plugin directory"""
        if not os.path.exists(self.plugin_dir):
            return
        
        for filename in os.listdir(self.plugin_dir):
            if filename.endswith('.py'):
                self._load_plugin_file(filename, node_registry)
    
    def _load_plugin_file(self, filename, node_registry):
        """Load a single plugin file"""
        try:
            module_name = filename[:-3]
            spec = importlib.util.spec_from_file_location(
                module_name,
                os.path.join(self.plugin_dir, filename)
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find all Node subclasses in the module
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, Node) and 
                    obj is not Node):
                    # Validate and register
                    if self._validate_node_class(obj):
                        node_registry.register_node(
                            name,
                            lambda pos, cls=obj: cls(pos[0], pos[1])
                        )
                        self.loaded_plugins[name] = module_name
        
        except Exception as e:
            print(f"Failed to load plugin {filename}: {e}")
    
    def _validate_node_class(self, node_class):
        """Validate that node class has required methods"""
        required_methods = ['compute', 'draw']
        for method in required_methods:
            if not hasattr(node_class, method):
                return False
        return True
```

## Data Models

### Node Data Model

```python
class Node:
    """Enhanced base node with type support"""
    
    def __init__(self, x, y, width, height, title="Node"):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.id = id(self)
        
        # Execution state
        self.is_dirty = True
        self.last_input_hash = None
        self.execution_error = None
        
        # Debugging state
        self.has_breakpoint = False
        self.is_highlighted = False
        
        # Sockets with type information
        self.input_sockets = []
        self.output_sockets = []
        self.values = {}
    
    def add_input(self, name, accepted_types=None):
        """Add typed input socket"""
        self.input_sockets.append({
            'name': name,
            'accepted_types': accepted_types or [AnyType()],
            'pos': (0, 0),
            'rect': None,
            'connection': None
        })
    
    def add_output(self, name, output_types=None):
        """Add typed output socket"""
        self.output_sockets.append({
            'name': name,
            'output_types': output_types or [AnyType()],
            'pos': (0, 0),
            'rect': None
        })
        self.values[name] = TypedValue(None, AnyType())
```

### Connection Data Model

```python
class Connection:
    """Enhanced connection with type validation"""
    
    def __init__(self, source_node, source_socket, target_node, target_socket):
        self.source_node = source_node
        self.source_socket = source_socket
        self.target_node = target_node
        self.target_socket = target_socket
        self.is_valid = self._validate_types()
    
    def _validate_types(self):
        """Validate type compatibility"""
        source_types = self.source_socket.get('output_types', [AnyType()])
        target_types = self.target_socket.get('accepted_types', [AnyType()])
        
        # Check if any source type is compatible with any target type
        for source_type in source_types:
            for target_type in target_types:
                if source_type.is_compatible_with(target_type):
                    return True
        
        return False
```

### Graph State Model

```python
class GraphState:
    """Complete graph state"""
    
    def __init__(self):
        self.nodes = []
        self.connections = []
        self.subgraph_definitions = {}
        self.variable_store = VariableStore()
        self.execution_engine = ExecutionEngine()
        self.change_detector = ChangeDetector()
        
        # Debugging state
        self.is_paused = False
        self.current_execution_index = 0
        self.execution_history = []
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Single Execution Per Node

*For any* graph, when the execution engine processes it, each node's compute method should be called exactly once per execution cycle.

**Validates: Requirements 1.1**

### Property 2: Change Detection Skips Unchanged Nodes

*For any* graph, when executed twice without input changes, the second execution should skip recomputation of all nodes.

**Validates: Requirements 1.2**

### Property 3: Cycle Detection

*For any* graph containing circular dependencies, the execution engine should detect the cycle and return an error.

**Validates: Requirements 1.3**

### Property 4: Incremental Execution Order Updates

*For any* graph, after adding or removing a node, the execution order should remain valid (all dependencies satisfied).

**Validates: Requirements 1.4**

### Property 5: If Node Branch Selection

*For any* boolean condition value, an If node should execute only the branch corresponding to that condition value.

**Validates: Requirements 2.1**

### Property 6: While Loop Termination

*For any* While node with a condition that eventually becomes false, the loop should execute the correct number of iterations.

**Validates: Requirements 2.2**

### Property 7: For Loop Iteration Count

*For any* valid start, end, and step values, a For node should execute exactly (end - start) / step iterations.

**Validates: Requirements 2.3**

### Property 8: Nested Control Flow Execution Order

*For any* nested control flow structure, nodes should execute in the correct hierarchical order.

**Validates: Requirements 2.5**

### Property 9: Data Structure Error Handling

*For any* data structure operation with invalid input, the system should return an error value without crashing.

**Validates: Requirements 3.4**

### Property 10: Nested Data Structure Operations

*For any* nested data structure, operations should correctly access and modify nested elements.

**Validates: Requirements 3.5**

### Property 11: Subgraph Encapsulation

*For any* selection of nodes, creating a subgraph should produce a single node that behaves equivalently to the original nodes.

**Validates: Requirements 4.1**

### Property 12: Subgraph Port Identification

*For any* subgraph, the input and output ports should correspond exactly to the external connections of the encapsulated nodes.

**Validates: Requirements 4.2**

### Property 13: Subgraph Execution Equivalence

*For any* subgraph and input values, executing the subgraph should produce the same output as executing the internal nodes directly.

**Validates: Requirements 4.3**

### Property 14: Nested Subgraph Execution

*For any* subgraph containing another subgraph, execution should correctly handle nesting up to 100 levels.

**Validates: Requirements 4.4**

### Property 15: Subgraph Instance Updates

*For any* subgraph modification, all instances of that subgraph should reflect the changes.

**Validates: Requirements 4.5**

### Property 16: Type Mismatch Prevention

*For any* attempt to connect incompatible socket types, the system should prevent the connection.

**Validates: Requirements 5.1**

### Property 17: Output Type Tagging

*For any* node output, the value should be tagged with its runtime type.

**Validates: Requirements 5.2**

### Property 18: Connection Type Validation

*For any* connection, the source type should be compatible with the target type.

**Validates: Requirements 5.3**

### Property 19: Polymorphic Input Acceptance

*For any* node with multiple accepted input types, all declared types should be accepted.

**Validates: Requirements 5.4**

### Property 20: File Read Correctness

*For any* valid file path, the Read File node should output the file contents as a string.

**Validates: Requirements 6.1**

### Property 21: File Write Correctness

*For any* valid file path and content, the Write File node should write the content to the file.

**Validates: Requirements 6.2**

### Property 22: File Operation Error Handling

*For any* invalid file operation, the system should return an error value with a descriptive message.

**Validates: Requirements 6.3**

### Property 23: JSON Parse Correctness

*For any* valid JSON string, the JSON Parse node should produce a data structure that can be serialized back to equivalent JSON.

**Validates: Requirements 6.4**

### Property 24: JSON Round Trip

*For any* data structure, serializing then parsing should produce an equivalent structure.

**Validates: Requirements 6.5**

### Property 25: Graph Serialization Round Trip

*For any* graph, saving then loading should produce an equivalent graph with the same nodes, connections, and properties.

**Validates: Requirements 7.1, 7.2**

### Property 26: Subgraph Serialization Preservation

*For any* graph with subgraphs, serialization should include all nested subgraph definitions, and deserialization should restore them.

**Validates: Requirements 7.3**

### Property 27: Missing Node Type Reporting

*For any* graph file with missing node types, loading should report which types are unavailable.

**Validates: Requirements 7.4**

### Property 28: Variable Storage Round Trip

*For any* variable name and value, setting then getting the variable should return the same value.

**Validates: Requirements 8.1, 8.2**

### Property 29: Variable Scoping

*For any* nested subgraph structure, variables should be correctly scoped to their subgraph.

**Validates: Requirements 8.4**

### Property 30: Variable Persistence

*For any* variable set during execution, the value should be preserved for the next execution cycle.

**Validates: Requirements 8.5**

### Property 31: Breakpoint Pause

*For any* node with a breakpoint, execution should pause when that node is reached.

**Validates: Requirements 9.2**

### Property 32: Paused State Inspection

*For any* paused execution, all computed node values should be accessible.

**Validates: Requirements 9.3**

### Property 33: Step Execution Order

*For any* graph, stepping through execution should execute nodes in topological order.

**Validates: Requirements 9.4**

### Property 34: Error Reporting

*For any* error during execution, the system should report the error with the node and message.

**Validates: Requirements 9.5**

### Property 35: Plugin Loading

*For any* valid plugin file, the system should load and register all node types defined in it.

**Validates: Requirements 10.1**

### Property 36: Plugin Validation

*For any* plugin with invalid node classes, the system should reject those classes.

**Validates: Requirements 10.2**

### Property 37: Plugin Registration

*For any* successfully loaded plugin node, it should appear in the node registry.

**Validates: Requirements 10.3**

### Property 38: Plugin Error Isolation

*For any* plugin that fails to load, other plugins should still load successfully.

**Validates: Requirements 10.4**

### Property 39: Missing Plugin Handling

*For any* graph with nodes from a removed plugin, the system should mark those nodes as unavailable without crashing.

**Validates: Requirements 10.5**

### Property 40: Comparison Operations

*For any* two comparable values, comparison nodes should output correct boolean results for all comparison operations.

**Validates: Requirements 11.1**

### Property 41: Logical AND

*For any* two boolean inputs, the AND node should output true only when both inputs are true.

**Validates: Requirements 11.2**

### Property 42: Logical OR

*For any* two boolean inputs, the OR node should output true when at least one input is true.

**Validates: Requirements 11.3**

### Property 43: Logical NOT

*For any* boolean input, the NOT node should output the inverted value.

**Validates: Requirements 11.4**

### Property 44: Comparison Type Mismatch

*For any* comparison of incompatible types, the system should output false.

**Validates: Requirements 11.5**

### Property 45: String Split Correctness

*For any* string and delimiter, the Split node should produce substrings that can be joined back to the original.

**Validates: Requirements 12.1**

### Property 46: String Join Round Trip

*For any* list of strings and separator, joining then splitting should produce the original list.

**Validates: Requirements 12.2**

### Property 47: Substring Extraction

*For any* string and valid indices, the Substring node should extract the correct substring.

**Validates: Requirements 12.3**

### Property 48: String Replace Correctness

*For any* string, search pattern, and replacement, the Replace node should replace all occurrences.

**Validates: Requirements 12.4**

### Property 49: Category Organization

*For any* node registry with more than 15 nodes, all nodes should be assigned to exactly one category.

**Validates: Requirements 13.1**

### Property 50: Search Filter Accuracy

*For any* search query, all returned nodes should match the query in their name, category, or description.

**Validates: Requirements 13.3**

### Property 51: Recent Nodes Tracking

*For any* node creation, the node type should appear in the recent nodes list after creation.

**Validates: Requirements 13.5**

### Property 52: Search Result Ordering

*For any* search query with multiple matches, results should be ordered by relevance (exact matches first, then partial matches).

**Validates: Requirements 13.3**

## Enhanced Context Menu Design

### Overview

The enhanced context menu addresses scalability issues when the node registry grows beyond 15-20 nodes. The design incorporates:

1. **Hierarchical categorization** for logical grouping
2. **Search/filter functionality** for quick access
3. **Recent nodes tracking** for frequently used nodes
4. **Scrollable interface** for large result sets
5. **Keyboard navigation** for power users

### Node Categorization System

```python
class NodeCategory:
    """Represents a category of nodes"""
    
    def __init__(self, name, description, icon=None):
        self.name = name
        self.description = description
        self.icon = icon
        self.nodes = []
        self.subcategories = []
    
    def add_node(self, node_name, node_factory, description=""):
        """Add a node to this category"""
        self.nodes.append({
            'name': node_name,
            'factory': node_factory,
            'description': description
        })
    
    def add_subcategory(self, subcategory):
        """Add a subcategory"""
        self.subcategories.append(subcategory)

# Default category structure
CATEGORIES = {
    "Input": NodeCategory("Input", "Value input and generation nodes"),
    "Math": NodeCategory("Math", "Arithmetic and mathematical operations"),
    "Logic": NodeCategory("Logic", "Boolean logic and comparison operations"),
    "String": NodeCategory("String", "String manipulation and processing"),
    "Data Structures": NodeCategory("Data Structures", "Lists, dictionaries, and tuples"),
    "Control Flow": NodeCategory("Control Flow", "Conditionals and loops"),
    "Variables": NodeCategory("Variables", "Variable storage and retrieval"),
    "File I/O": NodeCategory("File I/O", "File reading, writing, and JSON operations"),
    "Conversion": NodeCategory("Conversion", "Type conversion nodes"),
    "Output": NodeCategory("Output", "Display and preview nodes"),
    "Custom": NodeCategory("Custom", "User-defined and plugin nodes")
}
```

### Enhanced Context Menu Class

```python
class EnhancedContextMenu:
    """Advanced context menu with search, categories, and recent nodes"""
    
    def __init__(self, pos, node_registry, recent_nodes, all_nodes):
        self.pos = pos
        self.node_registry = node_registry
        self.recent_nodes = recent_nodes  # List of recently used node names
        self.all_nodes = all_nodes
        
        # UI state
        self.search_text = ""
        self.search_active = True  # Start with search focused
        self.selected_category = None
        self.scroll_offset = 0
        self.max_visible_items = 10
        
        # Dimensions
        self.width = 250
        self.search_height = 30
        self.item_height = 25
        self.category_height = 30
        
        # Filtered results
        self.filtered_nodes = []
        self.update_filtered_nodes()
        
        # Calculate menu height
        self.calculate_dimensions()
    
    def calculate_dimensions(self):
        """Calculate menu dimensions based on content"""
        visible_items = min(len(self.filtered_nodes), self.max_visible_items)
        recent_section_height = min(len(self.recent_nodes), 5) * self.item_height + 20
        
        self.height = (
            self.search_height +  # Search box
            recent_section_height +  # Recent nodes section
            visible_items * self.item_height +  # Filtered results
            20  # Padding
        )
        
        self.menu_rect = pygame.Rect(self.pos[0], self.pos[1], self.width, self.height)
    
    def update_filtered_nodes(self):
        """Update filtered node list based on search text"""
        if not self.search_text:
            # Show all nodes organized by category
            self.filtered_nodes = self._get_all_nodes_by_category()
        else:
            # Filter nodes by search text
            self.filtered_nodes = self._search_nodes(self.search_text)
    
    def _search_nodes(self, query):
        """Search nodes by name, category, or description"""
        query_lower = query.lower()
        results = []
        
        for category_name, category in CATEGORIES.items():
            for node_info in category.nodes:
                # Check if query matches name, category, or description
                if (query_lower in node_info['name'].lower() or
                    query_lower in category_name.lower() or
                    query_lower in node_info.get('description', '').lower()):
                    
                    # Calculate relevance score
                    score = 0
                    if node_info['name'].lower() == query_lower:
                        score = 100  # Exact match
                    elif node_info['name'].lower().startswith(query_lower):
                        score = 50  # Starts with query
                    else:
                        score = 10  # Contains query
                    
                    results.append({
                        'node': node_info,
                        'category': category_name,
                        'score': score
                    })
        
        # Sort by relevance score (descending)
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
    
    def _get_all_nodes_by_category(self):
        """Get all nodes organized by category"""
        results = []
        for category_name, category in CATEGORIES.items():
            if category.nodes:
                results.append({
                    'type': 'category_header',
                    'name': category_name,
                    'category': category
                })
                for node_info in category.nodes:
                    results.append({
                        'type': 'node',
                        'node': node_info,
                        'category': category_name
                    })
        return results
    
    def handle_event(self, event):
        """Handle input events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return True  # Close menu
            
            elif event.key == pygame.K_BACKSPACE:
                self.search_text = self.search_text[:-1]
                self.update_filtered_nodes()
                self.calculate_dimensions()
            
            elif event.key == pygame.K_RETURN:
                # Create first filtered node
                if self.filtered_nodes:
                    self._create_node(self.filtered_nodes[0])
                    return True
            
            elif event.unicode and event.unicode.isprintable():
                self.search_text += event.unicode
                self.update_filtered_nodes()
                self.calculate_dimensions()
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                # Check if clicked on a node item
                clicked_item = self._get_clicked_item(event.pos)
                if clicked_item:
                    self._create_node(clicked_item)
                    return True
            
            elif event.button == 4:  # Scroll up
                self.scroll_offset = max(0, self.scroll_offset - 1)
            
            elif event.button == 5:  # Scroll down
                max_scroll = max(0, len(self.filtered_nodes) - self.max_visible_items)
                self.scroll_offset = min(max_scroll, self.scroll_offset + 1)
            
            # Click outside closes menu
            if not self.menu_rect.collidepoint(event.pos):
                return True
        
        return False
    
    def _get_clicked_item(self, mouse_pos):
        """Get the item that was clicked"""
        # Implementation details for hit testing
        pass
    
    def _create_node(self, item):
        """Create a node from a menu item"""
        if item.get('type') == 'node':
            node_info = item['node']
        else:
            node_info = item.get('node')
        
        if node_info:
            new_node = node_info['factory'](self.pos)
            self.all_nodes.append(new_node)
            
            # Track in recent nodes
            self.recent_nodes.insert(0, node_info['name'])
            if len(self.recent_nodes) > 10:
                self.recent_nodes.pop()
    
    def draw(self, surface, font):
        """Draw the enhanced context menu"""
        # Draw background
        pygame.draw.rect(surface, (40, 40, 45), self.menu_rect)
        pygame.draw.rect(surface, (100, 100, 110), self.menu_rect, 2)
        
        y_offset = self.pos[1]
        
        # Draw search box
        search_rect = pygame.Rect(self.pos[0] + 5, y_offset + 5, self.width - 10, self.search_height - 10)
        pygame.draw.rect(surface, (60, 60, 65), search_rect)
        pygame.draw.rect(surface, (120, 120, 130), search_rect, 1)
        
        # Draw search text
        search_display = self.search_text if self.search_text else "Search nodes..."
        search_color = WHITE if self.search_text else (150, 150, 150)
        search_surf = font.render(search_display, True, search_color)
        surface.blit(search_surf, (search_rect.x + 5, search_rect.y + 5))
        
        y_offset += self.search_height + 5
        
        # Draw recent nodes section
        if self.recent_nodes and not self.search_text:
            recent_label = font.render("Recent", True, (180, 180, 180))
            surface.blit(recent_label, (self.pos[0] + 5, y_offset))
            y_offset += 20
            
            for i, node_name in enumerate(self.recent_nodes[:5]):
                item_rect = pygame.Rect(self.pos[0] + 5, y_offset, self.width - 10, self.item_height)
                
                # Highlight on hover
                if item_rect.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(surface, (70, 70, 80), item_rect)
                
                node_surf = font.render(node_name, True, WHITE)
                surface.blit(node_surf, (item_rect.x + 5, item_rect.y + 5))
                y_offset += self.item_height
            
            y_offset += 10
        
        # Draw filtered results
        visible_start = self.scroll_offset
        visible_end = min(visible_start + self.max_visible_items, len(self.filtered_nodes))
        
        for i in range(visible_start, visible_end):
            item = self.filtered_nodes[i]
            
            if item.get('type') == 'category_header':
                # Draw category header
                header_surf = font.render(item['name'], True, (200, 200, 100))
                surface.blit(header_surf, (self.pos[0] + 5, y_offset + 5))
                y_offset += self.category_height
            else:
                # Draw node item
                node_info = item.get('node')
                if node_info:
                    item_rect = pygame.Rect(self.pos[0] + 5, y_offset, self.width - 10, self.item_height)
                    
                    # Highlight on hover
                    if item_rect.collidepoint(pygame.mouse.get_pos()):
                        pygame.draw.rect(surface, (70, 70, 80), item_rect)
                    
                    node_surf = font.render(node_info['name'], True, WHITE)
                    surface.blit(node_surf, (item_rect.x + 10, item_rect.y + 5))
                    
                    # Draw category tag
                    if self.search_text:
                        category_surf = font.render(f"[{item['category']}]", True, (150, 150, 150))
                        surface.blit(category_surf, (item_rect.x + self.width - 100, item_rect.y + 5))
                    
                    y_offset += self.item_height
        
        # Draw scrollbar if needed
        if len(self.filtered_nodes) > self.max_visible_items:
            scrollbar_height = (self.max_visible_items / len(self.filtered_nodes)) * (self.max_visible_items * self.item_height)
            scrollbar_y = (self.scroll_offset / len(self.filtered_nodes)) * (self.max_visible_items * self.item_height)
            scrollbar_rect = pygame.Rect(
                self.pos[0] + self.width - 8,
                self.pos[1] + self.search_height + scrollbar_y,
                6,
                scrollbar_height
            )
            pygame.draw.rect(surface, (120, 120, 130), scrollbar_rect)
```

### Recent Nodes Tracking

```python
class RecentNodesTracker:
    """Tracks recently used nodes for quick access"""
    
    def __init__(self, max_recent=10):
        self.recent_nodes = []
        self.max_recent = max_recent
        self.usage_count = {}  # Track usage frequency
    
    def add_node(self, node_name):
        """Add a node to recent list"""
        # Remove if already in list
        if node_name in self.recent_nodes:
            self.recent_nodes.remove(node_name)
        
        # Add to front
        self.recent_nodes.insert(0, node_name)
        
        # Trim to max size
        if len(self.recent_nodes) > self.max_recent:
            self.recent_nodes.pop()
        
        # Update usage count
        self.usage_count[node_name] = self.usage_count.get(node_name, 0) + 1
    
    def get_recent_nodes(self, count=5):
        """Get the N most recent nodes"""
        return self.recent_nodes[:count]
    
    def get_most_used_nodes(self, count=5):
        """Get the N most frequently used nodes"""
        sorted_nodes = sorted(
            self.usage_count.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return [name for name, count in sorted_nodes[:count]]
```

### Node Registry Enhancement

The node registry needs to be updated to include category information and descriptions:

```python
class NodeRegistryEntry:
    """Enhanced registry entry with metadata"""
    
    def __init__(self, name, factory, category, description="", keywords=None):
        self.name = name
        self.factory = factory
        self.category = category
        self.description = description
        self.keywords = keywords or []

# Enhanced registry structure
ENHANCED_NODE_REGISTRY = {
    "Integer": NodeRegistryEntry(
        name="Integer",
        factory=lambda pos: IntegerNode(pos[0], pos[1], value=0),
        category="Input",
        description="Create an integer value",
        keywords=["number", "int", "value"]
    ),
    "Add": NodeRegistryEntry(
        name="Add",
        factory=lambda pos: AddNode(pos[0], pos[1]),
        category="Math",
        description="Add two numbers together",
        keywords=["plus", "sum", "addition"]
    ),
    # ... more entries
}
```

### Integration with Main Application

The main application needs to be updated to use the enhanced context menu:

```python
class ViPrApplication:
    def __init__(self):
        # ... existing initialization
        self.recent_nodes_tracker = RecentNodesTracker()
        self.context_menu = None
    
    def handle_right_click(self, pos):
        """Open enhanced context menu"""
        self.context_menu = EnhancedContextMenu(
            pos,
            ENHANCED_NODE_REGISTRY,
            self.recent_nodes_tracker.get_recent_nodes(),
            self.nodes
        )
    
    def handle_node_creation(self, node_name):
        """Track node creation"""
        self.recent_nodes_tracker.add_node(node_name)
```

## Error Handling

### Error Value System

All nodes that can fail should return `TypedValue` instances with `ErrorType` instead of raising exceptions. This allows errors to propagate through the graph without halting execution.

```python
class ErrorValue:
    """Represents an error that occurred during computation"""
    
    def __init__(self, message, source_node=None):
        self.message = message
        self.source_node = source_node
        self.type = ErrorType()
    
    def __str__(self):
        return f"Error: {self.message}"
```

### Error Propagation

When a node receives an error value as input, it should:
1. Check if any input is an error
2. If so, propagate the error to all outputs
3. Skip computation

```python
def compute(self):
    # Check for error inputs
    for i, socket in enumerate(self.input_sockets):
        value = self._get_input_value(i, None)
        if isinstance(value, TypedValue) and value.is_error():
            # Propagate error to all outputs
            for output_socket in self.output_sockets:
                self.values[output_socket['name']] = value
            return
    
    # Normal computation
    # ...
```

### Error Categories

1. **Type Errors**: Incompatible types in connections or operations
2. **Runtime Errors**: Division by zero, index out of bounds, etc.
3. **Resource Errors**: File not found, permission denied, etc.
4. **Logic Errors**: Infinite loops, cycles in graph, etc.
5. **Plugin Errors**: Plugin loading failures, invalid node definitions

## Testing Strategy

### Unit Testing

Unit tests will cover individual components:

- **Execution Engine**: Test topological sort, cycle detection, change detection
- **Type System**: Test type compatibility, validation, conversion
- **Node Operations**: Test each node type's compute method
- **Serialization**: Test save/load for various graph structures
- **Plugin System**: Test plugin loading, validation, error handling

### Property-Based Testing

Property-based tests will use the `hypothesis` library for Python to verify correctness properties across many randomly generated inputs.

**Testing Framework**: Hypothesis (Python property-based testing library)

**Configuration**: Each property test should run a minimum of 100 iterations.

**Test Tagging**: Each property-based test must include a comment explicitly referencing the correctness property from this design document using the format: `# Feature: visual-programming-expansion, Property {number}: {property_text}`

Example property test structure:

```python
from hypothesis import given, strategies as st
import hypothesis

# Feature: visual-programming-expansion, Property 1: Single Execution Per Node
@given(st.lists(st.integers(), min_size=1, max_size=20))
@hypothesis.settings(max_examples=100)
def test_single_execution_per_node(node_values):
    """Test that each node is executed exactly once per cycle"""
    # Create graph with nodes
    graph = create_test_graph(node_values)
    
    # Track execution counts
    execution_counts = {node.id: 0 for node in graph.nodes}
    
    # Monkey patch compute to count calls
    for node in graph.nodes:
        original_compute = node.compute
        def counted_compute(n=node):
            execution_counts[n.id] += 1
            original_compute()
        node.compute = counted_compute
    
    # Execute graph
    graph.execute()
    
    # Verify each node executed exactly once
    for node_id, count in execution_counts.items():
        assert count == 1, f"Node {node_id} executed {count} times, expected 1"
```

### Integration Testing

Integration tests will verify:

- Complete workflows (create graph, add nodes, connect, execute, save, load)
- Subgraph creation and execution
- Plugin loading and usage
- Debugging features (breakpoints, stepping)

### Performance Testing

Performance tests will measure:

- Execution time for graphs of various sizes (10, 50, 100, 500 nodes)
- Memory usage for large graphs
- Serialization/deserialization time
- Plugin loading time

Target: Graphs with 100 nodes should execute in under 16ms (60 FPS).

## Implementation Notes

### Phase 1: Core Optimization (Weeks 1-2)

1. Implement `ExecutionEngine` with topological sort
2. Add cycle detection
3. Implement `ChangeDetector`
4. Update `ViPrApplication` to use new execution engine
5. Write property tests for execution correctness

### Phase 2: Type System (Weeks 3-4)

1. Implement `ValueType` hierarchy
2. Add `TypedValue` wrapper
3. Update all existing nodes to use typed values
4. Implement type validation in connection creation
5. Add type conversion nodes
6. Write property tests for type system

### Phase 3: Control Flow (Weeks 5-6)

1. Implement `IfNode`, `WhileNode`, `ForNode`
2. Add loop iteration limits and error handling
3. Update execution engine to handle control flow
4. Write property tests for control flow

### Phase 4: Data Structures (Weeks 7-8)

1. Implement List nodes (Create, Append, Get, Set, Remove, Length)
2. Implement Dict nodes (Create, Set, Get, Remove, Has)
3. Implement Tuple nodes
4. Add error handling for invalid operations
5. Write property tests for data structures

### Phase 5: Subgraphs (Weeks 9-11)

1. Implement `SubgraphDefinition` and `SubgraphNode`
2. Add UI for subgraph creation from selection
3. Implement port identification algorithm
4. Add nested subgraph support
5. Write property tests for subgraphs

### Phase 6: Serialization (Weeks 12-13)

1. Implement `GraphSerializer`
2. Add save/load functionality to UI
3. Handle subgraph serialization
4. Add error handling for corrupted files
5. Write property tests for serialization

### Phase 7: Variables (Week 14)

1. Implement `VariableStore`
2. Add `SetVariableNode` and `GetVariableNode`
3. Implement variable scoping for subgraphs
4. Write property tests for variables

### Phase 8: File I/O (Week 15)

1. Implement `ReadFileNode` and `WriteFileNode`
2. Implement `JSONParseNode` and `JSONStringifyNode`
3. Add error handling for file operations
4. Write property tests for file I/O

### Phase 9: Debugging (Week 16)

1. Add breakpoint support to nodes
2. Implement pause/resume execution
3. Add step execution mode
4. Implement visual highlighting for current node
5. Add value inspection UI

### Phase 10: Plugin System (Week 17)

1. Implement `PluginLoader`
2. Add plugin validation
3. Create example plugins
4. Document plugin API
5. Write property tests for plugin system

### Phase 11: Additional Nodes (Week 18)

1. Implement comparison nodes (Equals, NotEquals, GreaterThan, etc.)
2. Enhance logic nodes (already have And, Or, Xor, Not)
3. Implement string manipulation nodes (Split, Join, Substring, Replace)
4. Write property tests for new nodes

### Phase 12: Polish and Documentation (Week 19-20)

1. Performance optimization
2. UI improvements
3. Comprehensive documentation
4. Example programs
5. Tutorial creation

## Dependencies

- **Python 3.8+**: Core language
- **Pygame 2.0+**: UI and rendering
- **Hypothesis**: Property-based testing
- **pytest**: Unit testing framework
- **json**: Graph serialization (built-in)

## Performance Considerations

### Execution Engine Optimization

- Use topological sort to reduce complexity from O(N²) to O(N + E)
- Implement change detection to skip unchanged subgraphs
- Cache execution order until graph structure changes
- Use hash-based change detection for input values

### Memory Management

- Use weak references for connections to avoid circular references
- Implement node value caching with size limits
- Clear execution history periodically in debug mode

### Rendering Optimization

- Only redraw nodes that have changed
- Use dirty rectangles for partial screen updates
- Implement viewport culling for large graphs
- Cache rendered text surfaces

## Security Considerations

### Plugin System

- Validate plugin code before execution
- Sandbox plugin execution (future enhancement)
- Limit plugin access to file system
- Validate node class inheritance

### File Operations

- Validate file paths to prevent directory traversal
- Limit file sizes for read operations
- Implement permission checks
- Sanitize file names

### Graph Execution

- Limit loop iterations to prevent infinite loops
- Limit recursion depth for nested subgraphs
- Implement execution timeouts
- Validate graph structure before execution

## Future Enhancements

### Advanced Features

1. **Parallel Execution**: Execute independent subgraphs in parallel
2. **GPU Acceleration**: Offload computation to GPU for numeric operations
3. **Network Nodes**: HTTP requests, WebSocket connections
4. **Database Nodes**: SQL queries, NoSQL operations
5. **Machine Learning Nodes**: Model inference, training
6. **Version Control**: Git integration for graph files
7. **Collaborative Editing**: Multi-user graph editing
8. **Visual Profiler**: Performance analysis tools

### UI Improvements

1. **Minimap**: Overview of large graphs
2. **Search**: Find nodes by name or type
3. **Zoom**: Smooth zooming and panning
4. **Themes**: Customizable color schemes
5. **Keyboard Shortcuts**: Improved productivity
6. **Undo/Redo**: Full history management
7. **Node Comments**: Documentation within graphs

### Language Features

1. **Custom Types**: User-defined data types
2. **Generics**: Parameterized types for containers
3. **Pattern Matching**: Advanced control flow
4. **Async/Await**: Asynchronous operations
5. **Exception Handling**: Try/catch nodes
6. **Modules**: Import/export node libraries
