# Requirements Document

## Introduction

This document specifies requirements for expanding the ViPr (Visual Programmer) system into a comprehensive, modular, and performant visual programming environment capable of handling any programming task that a typed language could accomplish. The system currently provides basic node-based visual programming with arithmetic, logic, string operations, and I/O capabilities. This expansion will add advanced execution optimization, control flow, data structures, function definitions, type safety, and extensibility features.

## Glossary

- **ViPr System**: The Visual Programmer application that provides a node-based programming interface
- **Node**: A visual programming element that performs computation and has input/output sockets
- **Socket**: A connection point on a node for data flow (input or output)
- **Connection**: A link between an output socket and an input socket that represents data flow
- **Graph**: The complete collection of nodes and connections in a visual program
- **Execution Engine**: The system component responsible for computing node values in the correct order
- **Topological Sort**: An algorithm that orders nodes based on their dependencies
- **Subgraph**: A reusable collection of nodes that can be encapsulated as a single node
- **Control Flow Node**: A node that affects execution order (conditionals, loops, etc.)
- **Type System**: The mechanism for ensuring data compatibility between connected nodes
- **Node Registry**: The system that manages available node types and their creation

## Requirements

### Requirement 1: Execution Engine Optimization

**User Story:** As a visual programmer, I want my programs to execute efficiently, so that I can build complex graphs without performance degradation.

#### Acceptance Criteria

1. WHEN the execution engine processes a graph THEN the ViPr System SHALL compute each node exactly once per execution cycle using topological sort
2. WHEN a node's inputs have not changed THEN the ViPr System SHALL skip recomputation of that node and its unaffected downstream nodes
3. WHEN the graph contains circular dependencies THEN the ViPr System SHALL detect the cycle and report an error to the user
4. WHEN nodes are added or removed from the graph THEN the ViPr System SHALL update the execution order incrementally without recomputing the entire topological sort
5. WHEN executing a graph with 100 nodes THEN the ViPr System SHALL complete execution in under 16 milliseconds to maintain 60 FPS

### Requirement 2: Control Flow Nodes

**User Story:** As a visual programmer, I want to control program flow with conditionals and loops, so that I can implement complex algorithms.

#### Acceptance Criteria

1. WHEN an If node receives a boolean condition input THEN the ViPr System SHALL execute only the branch corresponding to the condition value
2. WHEN a While node receives a boolean condition THEN the ViPr System SHALL repeatedly execute its body subgraph until the condition becomes false
3. WHEN a For node receives start, end, and step values THEN the ViPr System SHALL execute its body subgraph for each iteration value
4. WHEN a loop executes more than 10000 iterations THEN the ViPr System SHALL terminate the loop and report an infinite loop error
5. WHEN control flow nodes are nested THEN the ViPr System SHALL execute them in the correct hierarchical order

### Requirement 3: Data Structure Nodes

**User Story:** As a visual programmer, I want to work with complex data structures, so that I can manipulate collections and structured data.

#### Acceptance Criteria

1. WHEN a List node is created THEN the ViPr System SHALL provide operations for append, remove, get, set, and length
2. WHEN a Dictionary node is created THEN the ViPr System SHALL provide operations for set key-value pairs, get values by key, remove keys, and check key existence
3. WHEN a Tuple node is created THEN the ViPr System SHALL create an immutable ordered collection with indexed access
4. WHEN a data structure operation receives invalid input THEN the ViPr System SHALL output an error value without crashing
5. WHEN data structures are nested THEN the ViPr System SHALL correctly handle operations on nested structures

### Requirement 4: Function Definition and Reusability

**User Story:** As a visual programmer, I want to define reusable functions as subgraphs, so that I can organize code and avoid duplication.

#### Acceptance Criteria

1. WHEN a user selects nodes and creates a subgraph THEN the ViPr System SHALL encapsulate those nodes into a single reusable node
2. WHEN a subgraph node is created THEN the ViPr System SHALL automatically identify input and output ports based on external connections
3. WHEN a subgraph node is instantiated THEN the ViPr System SHALL execute the internal graph with the provided inputs
4. WHEN a subgraph contains another subgraph THEN the ViPr System SHALL support nested execution up to 100 levels deep
5. WHEN a subgraph is modified THEN the ViPr System SHALL update all instances of that subgraph in the current graph

### Requirement 5: Type System and Validation

**User Story:** As a visual programmer, I want type checking on connections, so that I can catch errors before execution.

#### Acceptance Criteria

1. WHEN a user attempts to connect incompatible socket types THEN the ViPr System SHALL prevent the connection and display a type mismatch error
2. WHEN a node outputs a value THEN the ViPr System SHALL tag that value with its runtime type
3. WHEN a connection is established THEN the ViPr System SHALL validate that the source type is compatible with the target type
4. WHEN a node supports multiple input types THEN the ViPr System SHALL accept any of the declared compatible types
5. WHEN type conversion is possible THEN the ViPr System SHALL provide explicit conversion nodes for safe type casting

### Requirement 6: File I/O and External Integration

**User Story:** As a visual programmer, I want to read and write files, so that I can process external data and save results.

#### Acceptance Criteria

1. WHEN a Read File node receives a file path THEN the ViPr System SHALL read the file contents and output them as a string
2. WHEN a Write File node receives a file path and content THEN the ViPr System SHALL write the content to the specified file
3. WHEN a file operation fails THEN the ViPr System SHALL output an error value with a descriptive message
4. WHEN a JSON Parse node receives a JSON string THEN the ViPr System SHALL parse it into a dictionary or list structure
5. WHEN a JSON Stringify node receives a data structure THEN the ViPr System SHALL serialize it to a JSON string

### Requirement 7: Graph Serialization and Persistence

**User Story:** As a visual programmer, I want to save and load my programs, so that I can work on projects over multiple sessions.

#### Acceptance Criteria

1. WHEN a user saves a graph THEN the ViPr System SHALL serialize all nodes, connections, and properties to a JSON file
2. WHEN a user loads a graph file THEN the ViPr System SHALL reconstruct all nodes and connections with their original properties
3. WHEN serializing a graph with subgraphs THEN the ViPr System SHALL include all nested subgraph definitions
4. WHEN loading a graph with missing node types THEN the ViPr System SHALL report which node types are unavailable
5. WHEN a graph file is corrupted THEN the ViPr System SHALL report a parsing error without crashing

### Requirement 8: Variable and State Management

**User Story:** As a visual programmer, I want to store and retrieve values across execution cycles, so that I can maintain program state.

#### Acceptance Criteria

1. WHEN a Set Variable node receives a name and value THEN the ViPr System SHALL store the value in a global variable store
2. WHEN a Get Variable node receives a variable name THEN the ViPr System SHALL retrieve the current value from the variable store
3. WHEN a variable is accessed before being set THEN the ViPr System SHALL return a default null value
4. WHEN variables are scoped to subgraphs THEN the ViPr System SHALL maintain separate variable stores for each subgraph scope
5. WHEN execution completes THEN the ViPr System SHALL preserve variable values for the next execution cycle

### Requirement 9: Debugging and Visualization

**User Story:** As a visual programmer, I want to debug my programs visually, so that I can understand execution flow and identify errors.

#### Acceptance Criteria

1. WHEN execution is paused THEN the ViPr System SHALL highlight the currently executing node
2. WHEN a breakpoint is set on a node THEN the ViPr System SHALL pause execution when that node is reached
3. WHEN execution is paused THEN the ViPr System SHALL display current values for all computed nodes
4. WHEN stepping through execution THEN the ViPr System SHALL execute one node at a time in topological order
5. WHEN an error occurs THEN the ViPr System SHALL highlight the error node and display the error message

### Requirement 10: Node Plugin System

**User Story:** As a developer, I want to create custom nodes through a plugin system, so that I can extend ViPr with domain-specific functionality.

#### Acceptance Criteria

1. WHEN a plugin file is placed in the plugins directory THEN the ViPr System SHALL load and register all node types defined in that plugin
2. WHEN a plugin defines a node class THEN the ViPr System SHALL validate that it inherits from the base Node class
3. WHEN a plugin node is registered THEN the ViPr System SHALL add it to the context menu for user access
4. WHEN a plugin fails to load THEN the ViPr System SHALL log the error and continue loading other plugins
5. WHEN a plugin is removed THEN the ViPr System SHALL gracefully handle graphs containing nodes from that plugin by marking them as unavailable

### Requirement 11: Comparison and Logic Operations

**User Story:** As a visual programmer, I want to compare values and perform logical operations, so that I can implement conditional logic.

#### Acceptance Criteria

1. WHEN a comparison node receives two values THEN the ViPr System SHALL output a boolean result for operations: equals, not equals, greater than, less than, greater or equal, less or equal
2. WHEN a logical AND node receives two boolean inputs THEN the ViPr System SHALL output true only when both inputs are true
3. WHEN a logical OR node receives two boolean inputs THEN the ViPr System SHALL output true when at least one input is true
4. WHEN a logical NOT node receives a boolean input THEN the ViPr System SHALL output the inverted boolean value
5. WHEN comparison nodes receive incompatible types THEN the ViPr System SHALL output false and optionally display a type warning

### Requirement 12: String Manipulation

**User Story:** As a visual programmer, I want comprehensive string operations, so that I can process text data effectively.

#### Acceptance Criteria

1. WHEN a Split node receives a string and delimiter THEN the ViPr System SHALL output a list of substrings
2. WHEN a Join node receives a list and separator THEN the ViPr System SHALL output a concatenated string
3. WHEN a Substring node receives a string, start index, and length THEN the ViPr System SHALL output the specified substring
4. WHEN a Replace node receives a string, search pattern, and replacement THEN the ViPr System SHALL output the string with all occurrences replaced
5. WHEN a string operation receives invalid indices THEN the ViPr System SHALL clamp indices to valid ranges or output an error value

### Requirement 13: Enhanced Node Selection Menu

**User Story:** As a visual programmer, I want an efficient way to find and select nodes from a large catalog, so that I can quickly build programs without scrolling through long lists.

#### Acceptance Criteria

1. WHEN the node registry contains more than 15 node types THEN the ViPr System SHALL organize nodes into hierarchical categories
2. WHEN a user opens the context menu THEN the ViPr System SHALL display top-level categories with expandable submenus
3. WHEN a user types text in the context menu THEN the ViPr System SHALL filter displayed nodes to match the search query
4. WHEN a user creates a node THEN the ViPr System SHALL track node usage frequency
5. WHEN a user opens the context menu THEN the ViPr System SHALL display the 5 most recently used nodes in a separate section
6. WHEN search results contain more than 10 matches THEN the ViPr System SHALL display results in a scrollable list
7. WHEN a user hovers over a node option THEN the ViPr System SHALL display a tooltip with the node description
8. WHEN a user presses Escape while the context menu is open THEN the ViPr System SHALL close the menu without creating a node
