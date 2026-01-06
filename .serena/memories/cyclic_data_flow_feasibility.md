# ViPr Cyclic Data Flow Feasibility - Key Findings

## Quick Summary
Adding cyclic data flows to ViPr is **FEASIBLE (MODERATE difficulty)** using a delayed feedback model with explicit DelayNode types. Current system uses topological sort that explicitly rejects cycles.

## Current Architecture
- **Execution**: Synchronous topological sort (Kahn's algorithm) - single pass per execution
- **Cycle Handling**: Explicit cycle detection and rejection (fails with error)
- **Type System**: Full type checking with TypedValue wrappers - supports what's needed
- **Code Gen**: Generates sequential Python code - can be extended to loops
- **Change Detection**: Tracks input hashes to skip recomputation - breaks with cycles

## Key Challenges
1. **Infinite Loops**: Need iteration limits + convergence detection
2. **Execution Order**: Topological sort fails - need delayed feedback semantics
3. **Code Generation**: Currently assumes DAG - must wrap in for loop
4. **Type Safety**: Feedback edges must maintain type compatibility
5. **Visualization**: Cycles break clear data flow visualization
6. **Change Detection**: Broken by changing feedback values each iteration

## Recommended Solution: Delayed Feedback Model
Use dedicated **DelayNode** class that:
- Stores previous iteration's value
- Returns it in current iteration
- Makes cycles breakable by topological sort
- Explicit and clear to users

## Implementation Phases
- **Phase 1 (Low Risk, 20% effort)**: DelayNode + iteration loop in engine
  - Fully backward compatible
  - Enables basic feedback loops
  - Working convergence detection
- **Phase 2 (Medium, 40% effort)**: Better visualization, convergence tuning
- **Phase 3 (High Risk, 60% effort)**: Stateful accumulators, state machines

## Minimal Changes Required
- ExecutionEngine: Add iteration loop (20 lines of code)
- DelayNode class: New node type (50 lines)
- CodeGenerator: Loop wrapping (30 lines)
- Type system: No changes (fully supports already)
- Connection model: No changes (fully supports already)

## Generated Code Example
```python
for _iteration in range(max_iterations):
    # Normal topologically-sorted execution
    result = compute(input, delay_value)
    # Convergence check
    if converged():
        break
    delay_value = result  # Prepare for next iteration
```

## Risk Assessment
- ✅ Technical: High feasibility (established patterns)
- ✅ Backward Compatibility: Full (new features only)
- ⚠️ Execution Semantics: Requires careful design (but doable)
- ✅ Implementation: Low-medium complexity for Phase 1

## Alternative Approaches Considered
1. Fixed-point iteration (less clear semantics)
2. Streaming execution mode (requires major rethink)
3. SendNode/ReceiveNode for wireless transmission (already exists, different from cycles)

## Why This Works
- Topological sort still works on modified graph with delays
- Users explicitly see where feedback occurs (no magic)
- Deterministic, bounded execution (no infinite loops)
- Works with existing type system
- Code generation straightforward (loop wrapping)
- Can be extended in phases

## Recommendation
**Proceed with Phase 1** - Low risk, high value. Provides immediate feedback loop support while maintaining simplicity and backward compatibility.
