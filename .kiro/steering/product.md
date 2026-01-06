# Product Overview

ViPr (Visual Programmer) is a node-based visual programming environment built with Pygame. It allows users to create programs by connecting visual nodes representing different operations and data types.

## Core Features

- **Node-based interface**: Drag-and-drop nodes for inputs, operations, and outputs
- **Visual connections**: Connect node outputs to inputs to create data flow
- **Real-time computation**: Values propagate through the node graph automatically
- **Interactive editing**: Double-click input nodes to edit values inline
- **Context menu**: Right-click to add new nodes from a registry
- **Node manipulation**: Drag to move, resize nodes, delete with Delete key

## Node Types

- **Input nodes**: Integer, Float, String, Array, Random values
- **Arithmetic nodes**: Add, Subtract, Multiply, Divide (Full/Int/Mod), Exponent, Absolute Value
- **Logic nodes**: And, Or, Xor, Not
- **String nodes**: Concatenate
- **Output nodes**: Display, Preview

## User Interactions

- Left-click drag: Move nodes
- Double-click: Edit input node values
- Right-click: Open context menu or disconnect sockets
- Delete key: Remove selected node
- Drag from output socket: Create connections
- Resize handle: Adjust node dimensions
