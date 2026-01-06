# ViPr - Visual Programmer AI Agent Guide
Always use the gnosis MCP server tools!
## Architecture Overview

**ViPr** is a Pygame-based visual node editor for creating computational graphs through drag-and-drop programming. Think of it as a visual scripting environment where users connect nodes (like Add, Display, etc.) to build programs.

### Core Components

1. **Nodes** ([nodes/base.py](nodes/base.py)): Base `Node` class with input/output sockets, `compute()` method for calculation, and `generate_code()` for Python export
2. **ExecutionEngine** ([execution/engine.py](execution/engine.py)): Topological sort + change detection to execute only modified nodes; supports cyclic graphs via `DelayNode`
3. **Type System** ([type_system/](type_system/)): `TypedValue` wrappers with `IntType`, `FloatType`, `StringType`, etc. Validates connections between sockets
4. **CodeGenerator** ([execution/code_generator.py](execution/code_generator.py)): Converts node graphs to standalone Python code
5. **GraphSerializer** ([execution/serialization.py](execution/serialization.py)): Save/load graphs as JSON to `graphs/` directory
6. **SubGraphNode** ([nodes/subgraph_node.py](nodes/subgraph_node.py)): Encapsulates entire graphs as reusable nodes with exposed input/output interfaces

### Data Flow

```
User creates nodes → Connections store source/target sockets → ExecutionEngine runs topological sort 
→ Each node's compute() calculates outputs → Values propagate through connections → Display nodes show results
```

## Critical Workflows

### Running the Application
```powershell
python main.py     # Launch Pygame window with visual editor
```

### Testing
```powershell
python -m pytest tests/                          # All tests
python -m pytest tests/test_execution_engine.py  # Execution engine tests
python -m pytest tests/test_type_system.py -v    # Type system property tests
```

### User Interaction (Important for UI Development)
- **Left-click node body**: Select (Ctrl+Click shows code generation popup)
- **Drag output→input pin**: Create connection (proximity snapping enabled at 30px threshold)
- **Right-click pin**: Disconnect; right-click empty space opens context menu
- **Right-click drag**: Multi-select with rectangle
- **Middle mouse drag**: Pan canvas; mouse wheel zooms
- **Delete key**: Remove selected nodes
- **Ctrl+S**: Save graph; **Ctrl+L**: Load last saved graph

## Project-Specific Patterns

### Adding New Node Types

**CRITICAL**: Follow this exact pattern when implementing new nodes:

1. **Create the node class** in appropriate file (e.g., `nodes/arithmetic_nodes.py` or `nodes/random_nodes.py`)
   - Subclass `Node`; call `_update_socket_positions()` after adding sockets in `__init__`
   - Implement `compute()` using `get_inputs_safely(*indices, defaults=...)` and `set_output_safely(name, value, type)`
   - Implement `generate_code(indent_level, variable_map)` for code export

2. **Register in [nodes/registry.py](nodes/registry.py)**:
   - Add import at top: `from nodes.my_module import MyNode`
   - Add to `NODE_REGISTRY` dict with lambda factory
   - Add to `CATEGORIZED_NODE_REGISTRY` dict for context menu

### Node Implementation Critical Details

**Socket Access**:
- Properties are `input_sockets` and `output_sockets` (NOT `inputs`/`outputs`)
- Each socket is a dict with keys: `name`, `accepted_types`/`output_types`, `pos`, `rect`, `connection`

**Getting Input Values**:
- Use `get_inputs_safely(*indices, defaults=None)` with integer indices: `error, val1, val2 = self.get_inputs_safely(0, 1, defaults=[0, 0])`
- **CRITICAL**: Returns tuple `(error, *unwrapped_values)` where:
  - First element is `error` (None if no error, TypedValue if error exists)
  - Subsequent elements are **unwrapped values** (int, float, list, etc.) - NOT TypedValue objects
- Always check for error first: `if error: self.values["output"] = error; return`
- **DO NOT** call `.is_error()` or `.value` on the unwrapped values - they are already plain Python values
- **DO NOT** use patterns like `if inputs and not any(v.is_error() for v in inputs)` - this is incorrect

**Setting Output Values**:
- Use `set_output_safely(socket_name, value, value_type)`
- Example: `self.set_output_safely("result", 42, IntType())`

**Code Generation Pattern**:
- Access upstream variables: `variable_map.get(self.input_sockets[INDEX].get('connected_to'), "default_value")`
- Register this node's output: `variable_map[id(self)] = output_var_name`
- Return code string with proper indentation: `indent = "    " * indent_level`

**Common Mistakes to Avoid**:
1. ❌ Using socket names instead of indices in `get_inputs_safely()`
2. ❌ Forgetting to call `_update_socket_positions()` in `__init__`
3. ❌ Not checking for errors before using input values
4. ❌ Using `_get_upstream_var_name()` (doesn't exist - use the pattern above)
5. ❌ Registering node in only one place (must be in BOTH registries)
6. ❌ Calling `.is_error()` on unwrapped values returned by `get_inputs_safely()` (causes AttributeError)
7. ❌ Using pattern `inputs = self.get_inputs_safely(...)` then `if inputs and not any(v.is_error() for v in inputs)`
8. ❌ Passing `defaults` to `add_input()` - defaults are **only** for `get_inputs_safely()` calls
9. ❌ Not wrapping output values with proper type in `set_output_safely()` 
10. ❌ Using toroidal/wrapping boundaries on small grids without understanding the effect
11. ❌ Mixing TypedValue wrapping inconsistently - unwrap values from `get_inputs_safely()` consistently
12. ❌ Not handling optional dependencies gracefully - use try/except at module level and check availability flag

**Critical Implementation Insights (Cellular Automata Nodes)**:
- **Test node setup**: Wrap mock input values in `TypedValue`:
    ```python
    class MockNode:
            def __init__(self, val):
                    self.values = {"value": TypedValue(val, ArrayType())}
    node.input_sockets[0]['connection'] = {
            'source_node': MockNode(value),
            'source_socket': {'name': 'value'}
    }
    ```
- **Boundary conditions**: Decide early: toroidal (wrapping) vs bounded (dead cells). Critical for grids.
- **Empty grid handling**: Check for empty arrays/matrices at start of `compute()`.
- **Code generation for spatial algorithms**: Use explicit boundary checks like `0 <= row + dr < height` instead of modulo wrapping unless intentional.

**Critical Implementation Insights (Esoteric/Interpreter Nodes)**:
- **Build jump tables for loops**: Pre-process bracket pairs before execution for O(1) jumps
- **Execution limits**: Always implement max_steps to prevent infinite loops
- **Error handling**: Return partial results + error messages rather than crashing
- **Multiple outputs**: Nodes can have both result and debug outputs (e.g., tape state, error messages)
- **Code generation for complex logic**: Extract interpreter logic into helper functions within generated code
- **Validation before execution**: Separate validation nodes can catch errors before expensive execution
- **Optimization patterns**: Simple pattern-based optimizations (remove comments, cancel opposites, remove no-ops)
- **Null character filtering**: Filter `\0` characters from string outputs to prevent pygame rendering errors

### Type System Usage

- Connections validate `source_socket['output_types']` against `target_socket['accepted_types']`
- Use `TypedValue(value, IntType())` to wrap outputs
- `AnyType()` accepts all types; `Int` auto-converts to `Float`
- Always check `value.is_error()` before using `value.value`
- **BytesType** for binary data: Bytes ↔ String conversions supported with encoding parameters

### Execution Engine Behavior

- **Change Detection**: Only recomputes nodes when inputs change (via hash comparison)
- **Topological Sort**: Dependency-first execution (no cycles except via `DelayNode`)
- **DelayNode**: Breaks cycles for feedback loops; requires iterative execution (see `_execute_iterative()`)
- Call `execution_engine.mark_dirty(node, nodes, connections)` after value changes
- Call `execution_engine.invalidate_execution_order()` after adding/removing nodes or connections

### Code Generation Conventions

Nodes implement `generate_code(indent_level, variable_map)` returning Python source as string. Key patterns:
- Access upstream variables: `variable_map.get(self.input_sockets[INDEX].get('connected_to'), "default_value")`
- Register output: `variable_map[id(self)] = output_var_name`
- Use helper methods: `_generate_binary_op()`, `_generate_unary_op()`, `_generate_function_call()`

## Key Conventions

- **Coordinate Systems**: 
  - Screen coords (Pygame mouse events) vs World coords (node positions)
  - Use `screen_to_world()` and `world_to_screen()` in [main.py](main.py)
  - Socket positions stored in `sock['pos']` (world coords); `sock['rect']` for collision

- **Connection Structure**:
```python
{
    'source_node': Node,         # Output node
    'source_socket': dict,       # Output socket with 'name', 'output_types', 'pos', 'rect'
    'target_node': Node,         # Input node
    'target_socket': dict        # Input socket with 'name', 'accepted_types', 'connection'
}
```

- **Socket Structure**:
```python
{
    'name': str,
    'accepted_types': [ValueType],    # For inputs
    'output_types': [ValueType],       # For outputs
    'rect': pygame.Rect,               # For collision detection
    'pos': (x, y),                     # Center position
    'connection': dict or None         # For inputs: reference to connection dict
}
```

- **Node IDs**: Use Python's `id(node)` - not persistent across sessions
- **File Paths**: Use forward slashes; all graph files saved to `graphs/` directory
- **Color Coding**: See [constants.py](constants.py) for socket type colors (RED=Int, BLUE=Float, GREEN=Bool, etc.)

## Common Gotchas

1. **Always convert event coordinates** from screen to world space before collision checks with nodes/sockets
2. **SubGraphNode interface mappings** must be rebuilt after loading graphs (see `_rebuild_interfaces()`)
3. **Proximity connecting** uses `PIN_PROXIMITY_THRESHOLD = 30` pixels - affects UX when dragging connections
4. **Pygame Rect-based UI**: All nodes/sockets use `pygame.Rect` for positioning and collision; update socket positions via `_update_socket_positions()` after resize
5. **Test conventions**: Use pytest; see [tests/test_type_system.py](tests/test_type_system.py) for property-based testing examples
6. **Testing node inputs**: When testing nodes directly, don't set `node.values[input_name]` directly. Instead, create mock connections with TypedValue-wrapped values:
   ```python
   def set_test_input(node, input_index, value):
       """Mock a connected input for testing"""
       if not isinstance(value, TypedValue):
           value = TypedValue(value, infer_type(value))
       class MockNode:
           def __init__(self, val):
               self.values = {"value": val}
       mock_source = MockNode(value)
       node.input_sockets[input_index]['connection'] = {
           'source_node': mock_source,
           'source_socket': {'name': 'value'}
       }
   
   # Usage:
   set_test_input(node, 0, [1, 2, 3])
   node.compute()
   ```

## Error Handling & Validation Patterns

**Error Propagation**: Errors are represented as `TypedValue` instances with `ErrorType`. Use `create_error_value(message, node)` to create errors.

**Validation Node Patterns**:
- **Try/Catch**: Catches errors from upstream nodes and provides fallback values
- **Assert**: Creates errors when conditions fail, useful for validation pipelines
- **Validate Range/Type/Email/URL**: Return boolean validation results + pass-through values
- **Coalesce**: Skips `None` values and errors, returning first valid value

**Example Error-Safe Compute**:
```python
def compute(self):
    error, val1, val2 = self.get_inputs_safely(0, 1, defaults=[0, 0])
    if error:
        self.values["output"] = error
        return
    
    # val1 and val2 are already unwrapped - use directly
    result = val1 + val2
    self.set_output_safely("output", result, IntType())
```

**Key Points**:
- Validation nodes should pass through the validated value for chaining
- Use `_get_input_value()` for conditional access (returns TypedValue or None)
- Use `get_inputs_safely()` for automatic error checking and unwrapping
- Errors should be descriptive strings wrapped in `create_error_value()`

## Integration Points

- **Node Registry**: Central registry in [nodes/registry.py](nodes/registry.py) - all nodes must be registered here
- **Execution Engine**: Interfaces with nodes via `compute()` method and `values` dict
- **Serialization**: Nodes must be JSON-serializable; uses node registry to reconstruct from saved data
- **UI Elements**: Context menus ([ui/context_menu.py](ui/context_menu.py)) and popups ([ui/code_view_popup.py](ui/code_view_popup.py), [ui/graph_view_popup.py](ui/graph_view_popup.py))

## External Dependencies

- **pygame**: All rendering and event handling
- **Pillow (PIL)**: Image manipulation nodes ([nodes/image_nodes.py](nodes/image_nodes.py))
- **requests**: HTTP operations (optional) - nodes check REQUESTS_AVAILABLE flag
- **beautifulsoup4**: HTML parsing and web scraping (optional) - nodes check BS4_AVAILABLE flag
- **Python standard library**: `math`, `re`, `datetime`, `json`, `hashlib` for various node types
  - **zlib**: Compression/decompression nodes
  - **gzip**: Gzip compression nodes
  - **binascii**: Hexadecimal encoding/decoding
  - **xml.etree.ElementTree**: XML parsing and generation
  - **re**: Regular expressions for pattern matching (regex nodes, lambda calculus nodes)
  - **urllib.parse**: URL parsing and construction (HTTP nodes)

**Handling Optional Dependencies**:
When a node requires an external library that may not be installed:
1. Import at module level with try/except
2. Set a `LIBRARY_AVAILABLE = True/False` flag
3. Check flag in `compute()` and return error if not available
4. Provide clear error message suggesting installation command
5. Skip tests with `@pytest.mark.skipif(not LIBRARY_AVAILABLE, reason="...")`

Example pattern:
```python
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

class HttpGetNode(Node):
    def compute(self):
        if not REQUESTS_AVAILABLE:
            error_msg = "requests library not installed. Install with: pip install requests"
            self.set_output_safely("response", {"message": error_msg}, ErrorType())
            return
        # ... rest of implementation
```

## Type System Extensions

**BytesType**: Added for binary data handling in compression and encoding nodes. Use when working with:
- Compressed data (zlib, gzip)
- Binary encodings (hex, base64)
- Raw file content
- Bytes ↔ String conversions with encoding support

Socket color for BytesType: Dark orange (255, 140, 0)
ImageType socket color changed to Crimson (220, 20, 60) to avoid conflict

## Educational & Novelty Nodes

**Lambda Calculus Nodes** ([nodes/lambda_calculus_nodes.py](nodes/lambda_calculus_nodes.py)): Visual exploration of λ-calculus for computer science education (abstraction, application, beta reduction, church encodings).

**Turing Machine Nodes** ([nodes/turing_machine_nodes.py](nodes/turing_machine_nodes.py)): Simulate Turing machines with tape visualization.

**Brainfuck Nodes** ([nodes/esoteric_nodes.py](nodes/esoteric_nodes.py)): Esoteric programming language interpreter with validation, optimization, code generation. See [esoteric_nodes.py](nodes/esoteric_nodes.py) for details.

**HTTP & Web Nodes** ([nodes/http_nodes.py](nodes/http_nodes.py)): REST API operations (GET/POST), URL parsing/building, HTML parsing with BeautifulSoup. Requires optional `requests` and `beautifulsoup4`.

**Network Protocol Nodes** ([nodes/telnet_nodes.py](nodes/telnet_nodes.py)): TCP/telnet clients for text-based protocols (MUDs, BBSes, telnet APIs).

**Architecture Pattern for Network Nodes**:
- **Global Connection Registry**: Persistent dict `_TELNET_CONNECTIONS` keyed by "host:port" (survives across frames)
- **Thread Safety**: `threading.Lock()` protects concurrent socket operations
- **Timeout Pattern**: All I/O (connect, receive, read_line) accept timeout; return `ErrorType` on expiration
- **Line Buffering**: Internal receive_buffer accumulates data until `\n` found; `read_line()` is blocking
- **Connection Lifecycle**: Pair `Connect` with `Disconnect` to prevent socket leaks
- **Error Handling**: Network errors wrap in `ErrorType` and propagate through error handling pipeline
- ❌ Forgetting `threading.Lock()` in shared socket operations (causes race conditions)
- ❌ Not checking `is_error()` on values before using network data
- ❌ Not cleaning up connections (socket leaks)
- ❌ Assuming JSON response on telnet (text-based protocols require parsing)
- ❌ Blocking `read_line()` in tight loops without timeouts (hangs UI)
- ✅ Always use `Telnet Is Connected` before operations if reconnection possible
- ✅ Batch commands in Array nodes to reduce socket syscalls
- ✅ Use `Telnet Receive(size=4096)` for large outputs, then `Telnet Parse Output`
- ✅ Call `Telnet Close All` on shutdown to prevent socket exhaustion

## Input Device Nodes (Keyboard & Mouse)

**Input Device Nodes** ([nodes/input_device_nodes.py](nodes/input_device_nodes.py)) capture keyboard, mouse, and gamepad input.

### Architecture for Event-Driven Input Nodes

**Key Design Pattern**:
- Nodes receive Pygame events through `handle_event()` method called by ViPrApplication
- State persists across frames (keys held, mouse position, etc.)
- Events are **not consumed** - multiple input nodes can receive the same event
- Transient events (click, key press) reset in `compute()` to avoid repeat firing

**Critical Input Device Node Patterns**:
- **Never Consume Events**: Always return `False` from `handle_event()` so multiple input nodes work together
- **Transient vs Persistent State**:
  - **Persistent**: `keys_held`, `buttons_pressed`, `last_pos` - carry across frames
  - **Transient**: `clicked`, `released`, `scrolled`, `just_pressed` - reset in `compute()` after output
- **Input Socket for Dynamic Monitoring**: Use `_get_input_value()` to check if parameter is connected
- **Handling Missing Hardware**: Gracefully handle missing gamepad/joystick; return sensible defaults
- **Code Generation Limitation**: Input device nodes cannot be exported to standalone Python (require Pygame event loop)

## Neural Network Nodes

**Neural Network Nodes** ([nodes/neural_network_nodes.py](nodes/neural_network_nodes.py)): Educational neural network implementations for exploring machine learning concepts (Perceptron, MLP layers, weight/bias initialization, activation functions).

**Activation Functions**:
- **Sigmoid**: Clamped to ±500; output (0, 1); best for binary classification output layer
- **ReLU**: max(0, x); output [0, ∞); standard for hidden layers
- **Tanh**: Output (-1, 1); often outperforms sigmoid
- **Linear**: Identity function; use in regression output layers

**Implementation Pattern for Neural Network Nodes**:
- Use `get_inputs_safely()` with integer indices; unwrap values directly
- Weights are matrices (list of lists), inputs are arrays
- Always validate array/matrix dimensions before processing
- Register output via `variable_map[id(self)] = output_var_name`

**Critical Gotchas**:
- ❌ Matrix vs Array confusion: `[[1,2], [3,4]]` not `[1,2,3,4]`
- ❌ Dimension mismatches between layer outputs and inputs
- ❌ Forgetting sigmoid clamp (large values cause overflow)
- ❌ Activation as parameter must be string, not function
- ✅ Layer composition: Output of layer N → input of layer N+1
- ✅ Type safety: Always use `set_output_safely()` with proper types

## LISP Programming Nodes

**LISP Nodes** ([nodes/lisp_nodes.py](nodes/lisp_nodes.py)): Educational LISP interpreter for functional programming and symbolic computation.

LISP (List Processing) is based on symbolic expressions (S-expressions):
- **Atoms**: Numbers, strings, symbols (unquoted symbols evaluate in context)
- **Lists**: Quoted data structures or function calls ((+ 1 2))
- **Quote**: Single quote ' prevents evaluation: 'x returns symbol x, not its value
- **Supported operations**: Arithmetic (+, -, *, /), comparison (<, >, =), list operations (car, cdr, cons, quote), control flow (lambda, if)

**Implementation Pattern for LISP Nodes**:
- Core components: LispAtom, LispList, LispQuote, LispLambda
- Pipeline: tokenize_lisp() → parse_lisp() → evaluate_lisp()
- Environment/scope: Interpreter maintains environment dict; lambdas create child scope

**Critical LISP Node Patterns**:
- **Never Eval Untrusted Code**: Only connect to trusted sources; implement execution limits
- **Quote vs Evaluation**: 'x (quoted) vs x (variable lookup) - critical distinction
- **Error Handling**: Parsing errors (unmatched brackets), evaluation errors wrap in ErrorType
- **Code Generation Limitation**: LISP Interpreter and Parser cannot generate code (require runtime)

**Critical LISP Node Gotchas**:
- ❌ Confusing quote with evaluation: 'x vs x
- ❌ Assuming global variables (not supported by design)
- ❌ Forgetting quotes on data: (1 2 3) tries to call 1 as function
- ❌ Unmatched brackets: Parser returns error
- ✅ Test with LISP Interpreter: Feed code as strings, get string results
- ✅ Chain list operations: CAR/CDR output works with List Builder input
- ✅ Lambda currying: Single-argument lambdas; multi-arg use (lambda (x y) ...)

## General Esoteric Language Architecture

**Pattern for Interpreter Nodes** (Brainfuck, LISP, Whitespace, etc.):
1. **Tokenizer**: Convert code string to tokens
2. **Parser**: Build execution model (AST, bytecode, state machine)
3. **Evaluator**: Execute with state (memory, pointer, environment), max iterations for safety
4. **Error Handling**: Return partial results + error messages (don't crash)
5. **Code Generation**: Either generate Python code or mark unsupported

**Key Safety Patterns**:
- **Execution Limits**: Always implement max_steps or max_iterations
- **Error Accumulation**: Collect errors in string; pass through ErrorType
- **Partial Results**: Return what computed before hitting limit/error
- **Memory Bounds**: Tape size limits, stack depth checks, etc.
- **Input Validation**: Sanitize code before execution (e.g., filter \0 characters)

## Game Nodes

**Game Nodes** ([nodes/game_nodes.py](nodes/game_nodes.py)): Physics, collision detection, and sprite rendering for 2D game development.

### Physics Nodes

Physics nodes handle motion and forces:
- **Apply Velocity**: Updates position based on velocity and delta time (supports scalar and vector)
- **Apply Acceleration**: Updates velocity based on acceleration and delta time
- **Gravity**: Applies gravitational acceleration to vertical velocity
- **Apply Friction**: Applies friction damping to velocity (clamps to prevent negative velocities)

**Critical Physics Patterns**:
- All physics nodes support both scalar (1D) and vector (2D/3D) inputs
- Delta time input for frame-rate independent movement
- Friction uses damping factor: `new_velocity = velocity * (1 - friction * dt)`, clamped to [0, 1]
- Physics operations preserve vector type (list vs tuple)

### Vector Math Nodes

Vector operations for game calculations:
- **Vector2D**: Creates 2D vector from x, y components
- **Vector Magnitude**: Calculates length of vector using Euclidean distance
- **Normalize Vector**: Converts vector to unit length (handles zero vector gracefully)
- **Dot Product**: Calculates dot product of two vectors (same dimensionality required)

**Critical Vector Patterns**:
- Normalization avoids division by zero with threshold check (`mag < 1e-10`)
- Dot product validates vector dimensions match before computation
- All vector nodes support arbitrary dimensions (not just 2D/3D)

### Collision Detection Nodes

Spatial queries for game interactions:
- **AABB Collision**: Axis-aligned bounding box overlap detection (rectangle-rectangle)
- **Circle Collision**: Circle-circle overlap using distance comparison (avoids sqrt with squared comparison)
- **Point In Rect**: Tests if point is inside rectangle
- **Point In Circle**: Tests if point is inside circle
- **Distance**: Calculates Euclidean distance between two points

**Critical Collision Patterns**:
- AABB uses standard overlap test: `x1 < x2 + w2 AND x1 + w1 > x2 AND y1 < y2 + h2 AND y1 + h1 > y2`
- Circle collision uses squared distance to avoid expensive sqrt: `dist_sq < (r1 + r2)²`
- Point-in-rectangle uses inclusive boundaries: `rx <= px <= rx + rw`
- All collision nodes return boolean results

### Sprite/Entity Structure Nodes

Data structure nodes for game entities:
- **Rectangle**: Creates dict with x, y, width, height
- **Circle**: Creates dict with x, y, radius
- **Sprite**: Creates game entity dict with position, velocity, size, and optional image
- **Update Sprite Pos**: Updates sprite position based on velocity and delta time
- **Bounce**: Inverts sprite velocity when hitting boundaries (with position clamping)

**Critical Sprite Patterns**:
- Sprites are dict structures for easy serialization and modification
- Sprite dict keys: `x`, `y`, `velocity_x`, `velocity_y`, `width`, `height`, `image` (optional)
- Update Sprite Pos creates copy of sprite dict (non-destructive)
- Bounce node checks boundaries and inverts appropriate velocity component
- Bounce clamps position to prevent entities from going out of bounds

### Game Node Implementation Insights

**Common Game Development Patterns**:
- Use delta time for frame-rate independence: `new_pos = pos + velocity * dt`
- Separate position update from collision detection (allows testing before committing)
- Bounce pattern: Check boundary → Invert velocity → Clamp position
- Sprite pattern: Store all entity state in single dict for easy passing between nodes

**Code Generation for Game Nodes**:
- All game nodes support code generation for standalone Python scripts
- Generated code includes necessary imports (e.g., `import math` for vector operations)
- Collision detection code is inlined (no external functions needed)
- Sprite operations generate dict manipulation code

**Testing Game Nodes**:
- Use `set_test_input()` helper to mock connected inputs with TypedValue wrapping
- Test edge cases: zero vectors, boundary conditions, overlapping vs non-overlapping
- Verify both scalar and vector modes for physics nodes
- Test bounce behavior at all boundaries (min_x, max_x, min_y, max_y)

**Common Mistakes to Avoid**:
- ❌ Forgetting delta time in physics calculations (leads to frame-rate dependent behavior)
- ❌ Using sqrt in collision detection hot paths (use squared distance instead)
- ❌ Not clamping friction damping factor (can cause negative velocities)
- ❌ Mutating sprite dicts in-place (breaks node purity; use `.copy()`)
- ❌ Testing boundary collision with exclusive boundaries (should be inclusive)
- ✅ Always test both overlapping and non-overlapping cases for collision nodes
- ✅ Validate vector dimensions match before operations like dot product
- ✅ Handle zero-length vectors in normalization (return zero vector, not error)
- ✅ Use squared comparisons for distance-based collision (performance optimization)


## Physics Nodes

**Physics Nodes** ([nodes/physics_nodes.py](nodes/physics_nodes.py)): Advanced physics simulation nodes for force-based dynamics, energy calculations, momentum, springs, and rotational motion.

### Force-Based Physics

Nodes for Newtonian mechanics with forces and mass:
- **Apply Force**: Calculates acceleration from force and mass (F = ma)
- **Net Force**: Sums multiple forces into a net force (vector or scalar)

**Critical Force Patterns**:
- Apply Force handles both scalar and vector forces
- Net Force automatically detects vector vs scalar forces and sums appropriately
- Zero mass produces error to prevent division by zero
- All force calculations preserve dimensionality

### Energy Calculations

Nodes for energy-based physics:
- **Kinetic Energy**: Calculates KE = 0.5 × m × v² (handles vector velocities using magnitude)
- **Potential Energy**: Calculates gravitational PE = m × g × h

**Energy Node Patterns**:
- Kinetic energy with vector velocity uses magnitude squared: `sum(v*v for v in velocity)`
- Energy outputs are always scalar FloatType
- All energy is calculated in consistent units (Joules if SI units used)

### Momentum and Impulse

Nodes for momentum-based physics:
- **Momentum**: Calculates linear momentum p = m × v
- **Apply Impulse**: Changes velocity via impulse: Δv = J/m

**Momentum Patterns**:
- Momentum preserves velocity type (scalar → scalar, vector → vector)
- Impulse node handles dimension matching between velocity and impulse
- Zero mass in impulse produces error
- Impulse provides instant velocity change (useful for collisions, explosions)

### Springs and Damping

Nodes for oscillatory motion and energy dissipation:
- **Spring Force**: Hooke's Law F = -k(x - x₀)
- **Damping Force**: Velocity-proportional damping F = -c × v

**Spring/Damping Patterns**:
- Spring force supports rest length parameter for non-zero equilibrium
- Both nodes handle vector and scalar inputs
- Negative sign in spring force provides restoring force toward equilibrium
- Damping always opposes velocity direction
- Combine spring + damping for realistic oscillator behavior

### Rotational Dynamics

Nodes for rotation and angular motion:
- **Angular Velocity**: Updates ω using angular acceleration: ω' = ω + α × Δt
- **Apply Rotation**: Updates angle from angular velocity: θ' = θ + ω × Δt
- **Torque**: Calculates angular acceleration from torque: α = τ/I
- **Angular Momentum**: Calculates L = I × ω

**Rotational Patterns**:
- All angular quantities use radians (not degrees)
- Moment of inertia (I) determines rotational resistance
- Torque is rotational equivalent of force
- Angular momentum is conserved in closed systems
- Zero inertia produces error to prevent division by zero

### Advanced Motion

Specialized nodes for complex motion scenarios:
- **Centripetal Force**: Calculates F = m × v²/r for circular motion
- **Projectile Velocity**: Decomposes launch velocity into x, y components from speed and angle
- **Air Resistance**: Calculates drag force F = -0.5 × c × v² (opposes motion)

**Advanced Motion Patterns**:
- Centripetal force always points toward center of circular path
- Projectile Velocity takes angle in degrees, converts to radians internally
- Air resistance with vector velocity applies force opposite to velocity direction
- Air resistance magnitude proportional to speed squared (quadratic drag)
- Zero radius in centripetal force produces error

### Physics Node Implementation Guidelines

**Common Physics Simulation Patterns**:
1. **Force accumulation**: Use Net Force to sum gravity, spring, damping, etc.
2. **Update sequence**: Force → Acceleration → Velocity → Position
3. **Energy conservation**: Track KE + PE to verify conservation (if no friction/damping)
4. **Collision response**: Use impulse for instant velocity changes
5. **Oscillators**: Combine spring + damping for realistic mass-spring systems

**Testing Physics Nodes**:
- Test both scalar and vector modes where applicable
- Verify error handling for division by zero (mass, inertia, radius)
- Check dimension matching for vector operations
- Test edge cases: zero velocity, zero force, equilibrium positions
- Verify code generation produces valid Python with proper imports

**Common Mistakes to Avoid**:
- ❌ Mixing radians and degrees in rotational calculations
- ❌ Forgetting to accumulate forces before applying to acceleration
- ❌ Not preserving dimensionality when forces are vectors
- ❌ Using linear physics nodes for rotational problems (different equations)
- ❌ Ignoring delta time in time-based calculations
- ✅ Always check for zero mass/inertia before division
- ✅ Use Net Force to combine multiple force sources
- ✅ Apply forces → acceleration → velocity → position in correct order
- ✅ Remember spring force is restoring (negative sign matters)
- ✅ Match velocity and impulse dimensions in Apply Impulse node

**Example Physics Simulation Chains**:
- **Simple projectile**: Projectile Velocity → Apply Velocity + Gravity
- **Spring-mass oscillator**: Spring Force + Damping Force → Net Force → Apply Force → Apply Acceleration → Apply Velocity
- **Orbital motion**: Centripetal Force → Apply Force → Apply Acceleration (for circular orbits)
- **Rotating rigid body**: Torque → Angular Velocity → Apply Rotation
