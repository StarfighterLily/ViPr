# Brainfuck Nodes - Quick Reference Guide

## Overview

Brainfuck is an esoteric programming language created in 1993 by Urban Müller. Despite having only 8 commands, it is Turing-complete and can theoretically compute anything that any other programming language can compute.

ViPr provides a complete set of Brainfuck nodes for educational exploration and demonstration of interpreter implementation patterns.

## Brainfuck Language Basics

### Commands

| Command | Description |
|---------|-------------|
| `>` | Move the pointer to the right |
| `<` | Move the pointer to the left |
| `+` | Increment the memory cell at the pointer |
| `-` | Decrement the memory cell at the pointer |
| `.` | Output the character signified by the cell at the pointer |
| `,` | Input a character and store it in the cell at the pointer |
| `[` | Jump past the matching `]` if the cell at the pointer is 0 |
| `]` | Jump back to the matching `[` if the cell at the pointer is nonzero |

### Memory Model

- **Tape**: 30,000 cells initialized to 0
- **Cell Size**: 8-bit (0-255), wraps around
- **Pointer**: Starts at cell 0

## Available Nodes

### 1. Brainfuck Interpreter

**Inputs:**
- `code` (String): Brainfuck source code to execute
- `input` (String): Input characters for `,` commands

**Outputs:**
- `output` (String): Characters output by `.` commands
- `tape` (Array): First 100 cells of memory tape after execution
- `error` (String): Error message if execution failed (empty if successful)

**Features:**
- Executes Brainfuck code with full language support
- Validates bracket matching before execution
- Provides tape state visualization
- Limits execution to 1,000,000 steps to prevent infinite loops
- Handles pointer overflow/underflow errors

**Example Use:**
```
[String: "++++++++[>++++[>++>+++>..."] → [Brainfuck Interpreter] → [Display]
                                               ↓
                                         "Hello World!\n"
```

### 2. BF Validate

**Inputs:**
- `code` (String): Brainfuck code to validate

**Outputs:**
- `valid` (Int): 1 if valid, 0 if invalid
- `error` (String): Error description (empty if valid)

**Purpose:**
- Checks for balanced brackets `[` and `]`
- Identifies position of unmatched brackets
- Use before interpreter to catch syntax errors early

**Example:**
```
Valid:   "++[>++<-]>."    → valid=1, error=""
Invalid: "++[>++<->>."    → valid=0, error="Unmatched [ at position 2"
```

### 3. BF Optimize

**Inputs:**
- `code` (String): Brainfuck code to optimize

**Outputs:**
- `optimized` (String): Optimized Brainfuck code

**Optimizations Applied:**
1. **Remove comments**: Strip all non-BF characters
2. **Cancel opposites**: Remove `+-`, `-+`, `<>`, `><` sequences
3. **Remove empty loops**: Eliminate `[]` patterns

**Example:**
```
Input:  "This is a comment++-->><<[].end"
Output: "."
```

### 4. BF Hello World

**Inputs:** None

**Outputs:**
- `code` (String): Classic Brainfuck Hello World program

**Purpose:**
- Provides a working example of Brainfuck code
- Can be fed directly into Brainfuck Interpreter
- Demonstrates nested loops and output

**Generated Code:**
```brainfuck
++++++++[>++++[>++>+++>+++>+<<<<-]>+>+>->>+[<]<-]>>.>
---.+++++++..+++.>>.<-.<.+++.------.--------.>>+.>++.
```

### 5. Number to BF

**Inputs:**
- `number` (Int): Number to convert (0-255)

**Outputs:**
- `code` (String): BF code that sets current cell to that value

**Optimization:**
- For numbers ≤ 10: Uses simple `+` repetition
- For larger numbers: Finds optimal factors for loop-based generation
- Example: 72 → `+++++++++[>++++++++<-]>` (9 * 8 loop) instead of 72 `+` symbols

**Example:**
```
Input:  65  ('A')
Output: "+++++++++++++[>+++++<-]>"  (13 loops of 5 = 65)
```

### 6. String to BF

**Inputs:**
- `string` (String): Text to convert to BF code

**Outputs:**
- `code` (String): BF code that outputs the input string

**Strategy:**
- Tracks current cell value
- Generates minimal `+` or `-` commands to reach each character's ASCII value
- Outputs each character with `.`
- Optimizes transitions between characters

**Example:**
```
Input:  "Hi!"
Output: "++++++++[>+++++++++<-]>.++.>+++++++++++++++++++++++++++++++++.>."
```
(Sets first char to 'H', increments to 'i', then generates '!')

## Usage Patterns

### Pattern 1: Execute BF Code
```
[String Input: BF Code] → [Brainfuck Interpreter] → [Display]
```

### Pattern 2: Validate Before Execute
```
[String Input: BF Code] → [BF Validate] → [If valid=1] → [Brainfuck Interpreter]
                               ↓
                          [Display Error]
```

### Pattern 3: Generate and Run
```
[String: "Hello"] → [String to BF] → [Brainfuck Interpreter] → [Display]
```

### Pattern 4: Optimize and Execute
```
[String: Raw BF] → [BF Optimize] → [Brainfuck Interpreter] → [Display]
```

### Pattern 5: Number to Character
```
[Integer: 65] → [Number to BF] → [BF Interpreter] → [Display: "A"]
```

## Educational Applications

### 1. **Learning Brainfuck**
- Use BF Hello World to see working examples
- Modify code and observe results
- Validate syntax with BF Validate node

### 2. **Understanding Interpreters**
- Examine how loop detection works (jump tables)
- See execution step limits in action
- Observe tape state visualization

### 3. **Code Generation**
- Convert high-level data (strings, numbers) to BF
- Study optimization techniques
- Understand ASCII encoding

### 4. **Debugging**
- Use tape output to visualize memory state
- Check validation before expensive execution
- Combine optimize → validate → execute pipeline

## Common Brainfuck Programs

### Addition (Add cell 0 to cell 1)
```brainfuck
[->+<]
```
Decrements cell 0 while incrementing cell 1 until cell 0 is zero.

### Multiplication (Multiply cell 0 by cell 1, store in cell 2)
```brainfuck
[>[>+>+<<-]>>[<<+>>-]<<<-]
```

### Echo Input
```brainfuck
,.[,.]
```
Reads and outputs characters until EOF.

### Count to 10
```brainfuck
++++++++++[>++++++++++<-]>.
```

## Implementation Details

### Jump Table Construction

The interpreter pre-processes all brackets to build a jump table:

```python
jump_table = {}
bracket_stack = []
for i, char in enumerate(code):
    if char == '[':
        bracket_stack.append(i)
    elif char == ']':
        left = bracket_stack.pop()
        jump_table[left] = i  # [ jumps to ]
        jump_table[i] = left  # ] jumps back to [
```

This enables O(1) jumps instead of scanning for matching brackets each time.

### Execution Limits

To prevent infinite loops, execution stops after 1,000,000 steps:

```python
while code_ptr < len(code):
    if steps >= max_steps:
        return output, tape, "Execution exceeded limit"
    # ... execute command ...
    steps += 1
```

### Cell Wrapping

Cells are 8-bit and wrap around at 256:

```python
tape[ptr] = (tape[ptr] + 1) % 256  # Increment with wrap
tape[ptr] = (tape[ptr] - 1) % 256  # Decrement with wrap
```

### Null Character Filtering

Null characters (ASCII 0) are automatically filtered from output to prevent rendering errors in display nodes. This means `.` commands when the cell value is 0 will not produce output.

### Error Handling

The interpreter returns partial results even on error:

- **Bracket mismatch**: Returns "" + empty tape + error message
- **Pointer underflow**: Returns output so far + partial tape + error
- **Pointer overflow**: Returns output so far + partial tape + error

This allows debugging even when code has errors.

## Performance Characteristics

| Node | Time Complexity | Space Complexity |
|------|----------------|------------------|
| Interpreter | O(steps × code_length) | O(tape_size) = O(30000) |
| Validate | O(code_length) | O(bracket_depth) |
| Optimize | O(code_length²) worst case | O(code_length) |
| Number to BF | O(√n) | O(1) |
| String to BF | O(string_length) | O(string_length) |

## Troubleshooting

### "Execution exceeded 1000000 steps"
**Problem**: Infinite loop in BF code
**Solution**: 
- Check loop conditions
- Verify loop counter is modified inside loop
- Use BF Validate to check bracket matching

### "Unmatched [ bracket"
**Problem**: More `[` than `]`
**Solution**: Count brackets manually or use BF Validate node

### "Pointer moved before tape start"
**Problem**: Too many `<` commands
**Solution**: Ensure pointer stays ≥ 0

### "Pointer moved beyond tape end"
**Problem**: Too many `>` commands
**Solution**: Ensure pointer stays < 30000

## Code Generation

All Brainfuck nodes support code generation to standalone Python:

```python
def generate_code(self, indent_level, variable_map):
    # Returns Python code equivalent to node behavior
    # Includes full interpreter implementation for BF Interpreter node
    ...
```

This allows entire visual programs to be exported as Python scripts.

## Further Reading

- **Brainfuck Wikipedia**: https://en.wikipedia.org/wiki/Brainfuck
- **Esolang Wiki**: https://esolangs.org/wiki/Brainfuck
- **Tutorial**: http://www.muppetlabs.com/~breadbox/bf/

## Related Nodes

- **Lambda Calculus Nodes**: Another theoretical computation model
- **Turing Machine Nodes**: Alternative computational model
- **String Nodes**: For input/output manipulation
- **Validation Nodes**: For error handling pipelines
