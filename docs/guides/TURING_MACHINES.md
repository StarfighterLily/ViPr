# Turing Machine Nodes for ViPr

Educational node implementations for exploring Turing machine concepts visually in the ViPr node editor.

## Overview

Three nodes have been added to the **Turing Machines** category:

### 1. **Turing Machine Simulator** 🤖
The most powerful and flexible node - simulates any Turing machine you define.

**Inputs:**
- `tape` (Array or String): Initial tape contents
- `transitions` (String): JSON defining state machine transitions
- `initial_state` (String): Starting state, default `"q0"`
- `accept_states` (Array): List of accepting states, default `["q_accept"]`
- `max_steps` (Integer): Maximum iterations, default `1000`

**Outputs:**
- `tape` (Array): Final tape after execution
- `state` (String): Final state
- `accepted` (Boolean): True if halted in accepting state
- `steps` (Integer): Number of steps executed
- `trace` (Array): First 100 steps of execution (for debugging)

**Transition JSON Format:**
```json
{
  "state_name": {
    "symbol": {
      "write": "replacement_symbol",
      "move": "R|L|S",
      "next": "next_state"
    }
  }
}
```

Where:
- `R` = Move right
- `L` = Move left  
- `S` = Stay in place

**Example: Binary to Unary Converter**
```json
{
  "q0": {
    "0": {"write": "0", "move": "R", "next": "q0"},
    "1": {"write": "X", "move": "R", "next": "q0"},
    "_": {"write": "_", "move": "S", "next": "q_accept"}
  }
}
```
This reads binary and replaces 1s with X (effectively counting them in unary form).

---

### 2. **Binary Increment Machine** 📈
Increments a binary number using Turing machine principles.

**Inputs:**
- `binary` (String or Array): Binary number to increment

**Outputs:**
- `result` (Array): Incremented binary number as list of symbols
- `overflow` (Boolean): True if overflow occurred

**How it works:**
- Starts at rightmost bit
- Carries through 1s, setting them to 0
- Sets first 0 to 1 and stops
- If all bits were 1, prepends "1" and sets overflow flag

**Examples:**
- `"101"` (5) → `["1","1","0"]` (6)
- `"111"` (7) → `["1","0","0","0"]` (8, with overflow)
- `"0"` (0) → `["1"]` (1)

---

### 3. **Palindrome Checker Machine** 🔄
Checks if a string is a palindrome using a two-pointer Turing machine approach.

**Inputs:**
- `input` (String or Array): String or symbols to check

**Outputs:**
- `is_palindrome` (Boolean): True if input is a palindrome
- `trace` (Array): Detailed comparison trace

**How it works:**
- Compares outer symbols moving inward
- Returns False immediately if mismatch found
- Returns True if all comparisons match

**Examples:**
- `"racecar"` → `True`
- `"hello"` → `False`
- `"a"` → `True`
- `""` → `True`

---

## Educational Benefits

These nodes teach core computer science concepts:

### 1. **Turing Completeness**
The general simulator demonstrates that any computable function can be expressed as a Turing machine - a fundamental result in computability theory.

### 2. **Finite State Machines**
All three nodes exemplify state transitions, the foundation of language theory and compiler design.

### 3. **Tape Manipulation**
Observe how read/write heads interact with tape, the basis of sequential computation and memory access patterns.

### 4. **Algorithmic Thinking**
Watch algorithms (binary increment, palindrome checking) unfold step-by-step at the machine instruction level.

### 5. **Formal Language Recognition**
See how machines can accept or reject inputs based on formal rules - relevant to parsing, validation, and computation theory.

---

## Usage Examples

### Example 1: Check Palindromes

```
[String Input: "racecar"] 
    ↓
[Palindrome Checker Machine]
    ↓
[Display] → is_palindrome: True
            trace: [steps...]
```

### Example 2: Binary Arithmetic

```
[String Input: "101"] 
    ↓
[Binary Increment Machine]
    ↓
[Display] → result: ["1","1","0"]
            overflow: False
```

### Example 3: General Computation

```
[Array Input: [1,0,1]]
[JSON Transitions]
[State Selection]
[Accept States]
[Max Steps]
    ↓
[Turing Machine Simulator]
    ↓
[Display] → tape, state, accepted, steps, trace
```

---

## Implementation Details

### Code Generation
All three nodes support Python code generation via the `generate_code()` method:

- **Palindrome Checker**: Generates a simple nested loop comparison
- **Binary Increment**: Generates carry logic loop
- **Turing Simulator**: Generates a complete interpreter with transition table

Export your visual graphs to standalone Python with `Ctrl+Click` on a node!

### Error Handling
- Invalid JSON transitions → Error output
- Tape size limit: 10,000 symbols (prevents memory exhaustion)
- Step limit: Configurable (default 1,000, max 100,000)
- Unsupported state/symbol → Halt and reject

### Performance
- Optimized tape expansion (doesn't allocate full size upfront)
- Efficient trace collection (limits to 100 steps)
- Change detection in execution engine

---

## Advanced Usage

### Custom Machines
Design any computable function using the simulator:

```json
{
  "q0": {
    "a": {"write": "X", "move": "R", "next": "q1"},
    "b": {"write": "b", "move": "R", "next": "q0"}
  },
  "q1": {
    "_": {"write": "_", "move": "S", "next": "q_accept"}
  }
}
```

### Debugging
- Use the `trace` output to see step-by-step execution
- Check the `state` output to verify machine stopped where expected
- Monitor `steps` to detect infinite loops caught by `max_steps`

### Chaining
Connect machines together for complex computations:

```
[Input] → [TM 1] → [Convert Output] → [TM 2] → [Display]
```

---

## Files

- `nodes/turing_machine_nodes.py` - Node implementations
- `tests/test_turing_machine_nodes.py` - Comprehensive test suite
- `examples_turing_machines.py` - Working examples
- `nodes/registry.py` - Node registration (updated)

---

## Running Tests

```powershell
python -m pytest tests/test_turing_machine_nodes.py -v
```

All 12 tests should pass.

---

## Running Examples

```powershell
python examples_turing_machines.py
```

Demonstrates palindrome checking, binary increment, and general simulation.

---

## Future Extensions

Potential enhancements:
- Multi-tape machines
- Two-way infinite tape with bounded memory tracking
- Machine composition/subroutines
- Visual tape inspector node
- Halt state detection modes
- Detailed step debugger

---

## References

- **Turing Machines**: Sipser, M. "Introduction to the Theory of Computation"
- **Computability Theory**: Classic foundational material on decidability
- **State Machines**: Fundamental to language theory and systems design

Enjoy exploring computation at its most fundamental level! 🎓
