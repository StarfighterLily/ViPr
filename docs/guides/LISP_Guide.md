# LISP Programming Nodes Guide

## Overview

LISP (List Processing) is one of the oldest programming languages, designed around symbolic expressions (S-expressions). The ViPr LISP nodes provide an educational visual environment for exploring functional programming and symbolic computation.

## Architecture

### Core Components

**[nodes/lisp_nodes.py](../nodes/lisp_nodes.py)** contains:

1. **Expression Types**:
   - `LispAtom`: Numbers, strings, symbols (e.g., `42`, `"hello"`, `x`)
   - `LispList`: S-expression lists (e.g., `(+ 1 2)`)
   - `LispQuote`: Quoted expressions to prevent evaluation (e.g., `'x`)
   - `LispLambda`: Anonymous functions with parameters and body

2. **Processing Pipeline**:
   - `tokenize_lisp()`: Converts code string to tokens
   - `parse_lisp()`: Builds expression tree from tokens
   - `evaluate_lisp()`: Recursively evaluates expressions with environment

### 25+ LISP Nodes

The LISP programming environment includes core interpreter nodes and specialized utility nodes organized by category.

#### Core Interpreter Nodes (2)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP Interpreter** | Execute LISP code with full evaluation | `code` (string) | `result`, `value`, `error` |
| **LISP Parser** | Parse code into abstract syntax tree | `code` (string) | `ast`, `error` |

#### List Operation Nodes (6)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP CAR** | Extract first element of list | `list` (array) | `element` |
| **LISP CDR** | Extract rest of list | `list` (array) | `rest` (array) |
| **LISP CONS** | Construct list by prepending element | `element`, `list` | `result` (array) |
| **LISP Length** | Get number of elements in list | `list` (array) | `length` (int) |
| **LISP Append** | Concatenate two lists | `list1`, `list2` (arrays) | `result` (array) |
| **LISP Reverse** | Reverse a list | `list` (array) | `result` (array) |

#### List Utility Nodes (1)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP Null?** | Check if list is empty | `list` (array) | `is_null` (bool) |

#### List Builder Nodes (2)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP List Builder** | Convert array to LISP list notation | `elements` (array) | `list` (string) |
| **LISP Quote** | Quote expression to prevent evaluation | `expression` (string) | `quoted` (string) |

#### Type Checking Nodes (4)

Predicates for checking value types:

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP Atom?** | Check if value is an atom (not a list) | `value` (any) | `is_atom` (bool) |
| **LISP List?** | Check if value is a list | `value` (any) | `is_list` (bool) |
| **LISP Number?** | Check if value is a number | `value` (any) | `is_number` (bool) |
| **LISP String?** | Check if value is a string | `value` (any) | `is_string` (bool) |

#### String Operation Nodes (5)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP String-Append** | Concatenate strings | `str1`, `str2` (strings) | `result` (string) |
| **LISP String-Length** | Get string length | `string` (string) | `length` (int) |
| **LISP Upcase** | Convert string to uppercase | `string` (string) | `result` (string) |
| **LISP Downcase** | Convert string to lowercase | `string` (string) | `result` (string) |

#### Arithmetic Helper Nodes (5)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP Abs** | Absolute value | `number` (int/float) | `result` (float) |
| **LISP Max** | Maximum of two numbers | `num1`, `num2` | `result` (float) |
| **LISP Min** | Minimum of two numbers | `num1`, `num2` | `result` (float) |
| **LISP Expt** | Exponentiation (power) | `base`, `exponent` | `result` (float) |
| **LISP Mod** | Modulo operation | `dividend`, `divisor` | `result` (float) |

#### Function Builder Nodes (1)

| Node | Purpose | Inputs | Outputs |
|------|---------|--------|---------|
| **LISP Lambda Builder** | Create lambda function expressions | `params`, `body` (strings) | `lambda` (string) |

## Supported Operations

### Arithmetic (Enhanced)
```lisp
(+ 1 2 3)           ; Returns 6
(- 10 3)            ; Returns 7
(* 2 3 4)           ; Returns 24
(/ 12 4)            ; Returns 3.0
(mod 10 3)          ; Returns 1 (modulo)
(abs -5)            ; Returns 5 (absolute value)
(max 3 7 2)         ; Returns 7 (maximum)
(min 3 7 2)         ; Returns 2 (minimum)
(expt 2 3)          ; Returns 8 (2^3, exponentiation)
```

### Comparison (Extended)
```lisp
(< 1 2 3)           ; Returns #t (true)
(> 3 2)             ; Returns #t
(<= 2 2)            ; Returns #t
(>= 2 2)            ; Returns #t
(= 5 5)             ; Returns #t (equality)
```

### List Operations (Extended)
```lisp
(list 1 2 3)        ; Create list: (1 2 3)
(car '(1 2 3))      ; Head: 1
(cdr '(1 2 3))      ; Tail: (2 3)
(cons 0 '(1 2 3))   ; Prepend: (0 1 2 3)
(length '(1 2 3))   ; Returns 3 (length of list)
(null? '())         ; Returns #t (empty list check)
(append '(1 2) '(3 4))  ; Returns (1 2 3 4) (concatenate)
(reverse '(1 2 3))  ; Returns (3 2 1) (reverse)
(quote (1 2 3))     ; Quote: (1 2 3)
'(1 2 3)            ; Shorthand for quote
```

### Type Checking
```lisp
(atom? 42)          ; Returns #t (is atom/scalar)
(list? '(1 2))      ; Returns #t (is list)
(number? 42)        ; Returns #t (is number)
(string? "hello")   ; Returns #t (is string)
```

### String Operations (New)
```lisp
(string-append "hello" " " "world")  ; Returns "hello world"
(string-length "hello")              ; Returns 5
(upcase "hello")                     ; Returns "HELLO"
(downcase "HELLO")                   ; Returns "hello"
```

### Lambda & Control Flow
```lisp
(lambda (x) (+ x 1))        ; Define function
((lambda (x) (* x x)) 5)    ; Apply lambda: returns 25
(if (> 3 2) "yes" "no")     ; Conditional: returns "yes"
(let ((x 5) (y 3)) (+ x y)) ; Local bindings: returns 8
```

## Usage Examples

### Example 1: Arithmetic Evaluation
```
Input: "(+ 2 3)"
↓ LISP Interpreter
Output: "5"
```

### Example 2: List Processing Pipeline
```
Array [10, 20, 30]
↓ LISP List Builder
Result: "(10 20 30)"
↓ LISP Interpreter
Output: (10 20 30)
```

### Example 3: Lambda Functions
```
LISP Lambda Builder:
  params: "x"
  body: "(* x x)"
↓ Output: "(lambda (x) (* x x))"
↓ LISP Interpreter receives: "((lambda (x) (* x x)) 5)"
Result: "25"
```

### Example 4: Conditional Logic
```
Input: "(if (< 2 3) \"less\" \"greater\")"
↓ LISP Interpreter
Output: "\"less\""
```

## Integration Patterns

### Building Complex Expressions

1. **Use StringNode for raw LISP code**:
   ```
   StringNode("(+ 1 2)") → LISP Interpreter → Display
   ```

2. **Use List Builder for dynamic lists**:
   ```
   ArrayNode([1,2,3]) → LISP List Builder → LISP Interpreter
   ```

3. **Use Lambda Builder for functions**:
   ```
   LISP Lambda Builder(params="x", body="(+ x 1)") 
     → String("((lambda (x) (+ x 1)) 5)") 
     → LISP Interpreter → Display
   ```

4. **Use CAR/CDR for list manipulation**:
   ```
   Array → LISP List Builder → LISP CAR → Display (first element)
   ```

### New Node Patterns (Enhanced)

5. **List Processing Pipelines**:
   ```
   Array [1,2,3]
     → LISP List Builder → "(1 2 3)"
     → LISP Append with [4,5] → [1,2,3,4,5]
     → LISP Reverse → [5,4,3,2,1]
     → LISP Length → 5
   ```

6. **Type Checking Chains**:
   ```
   Value (any)
     → LISP Number? → Check if numeric
     → IF True → Process with Max/Min
     → IF False → LISP String? → Process with String-Append
   ```

7. **String Transformation**:
   ```
   String "hello world"
     → LISP Upcase → "HELLO WORLD"
     → LISP String-Length → 11
     → Display
   ```

8. **Arithmetic Chains**:
   ```
   10 → LISP Abs → LISP Mod 3 → LISP Expt 2 → Result
   ```

9. **Combined List & String Operations**:
   ```
   Array ["hello", "world"]
     → LISP List Builder → "(hello world)"
     → String processing with String-Append separators
     → Result: Combined string
   ```

## Technical Details

### Evaluation Model

**Atoms** evaluate to themselves or their bound values:
- Numbers: `42` → 42
- Strings: `"hello"` → "hello"  
- Symbols: `x` → value of x in environment

**Lists** evaluate as function calls:
- First element = function/operator
- Remaining elements = arguments
- Arguments are evaluated left-to-right
- Result of function is returned

**Special Forms** (don't evaluate all arguments):
- `quote`: Returns argument unevaluated
- `lambda`: Returns function object without executing body
- `if`: Evaluates condition, then either branch

### Environment & Scope

- Lambda functions create child scopes
- Parameters bound in local environment
- No global variables (by design - keeps semantics simple)
- Each evaluation has independent environment

### Error Handling

- **Parse errors**: Unmatched brackets, invalid tokens
- **Evaluation errors**: Undefined symbols, wrong argument counts
- All errors wrapped in `ErrorType` and propagate downstream

## Critical Patterns

### Quote vs Evaluation
```lisp
'x          ; Quoted symbol: returns 'x' (the symbol itself)
x           ; Evaluated: returns value bound to x
'(1 2 3)    ; Quoted list: returns data structure
(1 2 3)     ; ERROR: tries to call 1 as function
(list 1 2 3) ; Dynamic construction: returns (1 2 3)
```

### List Operations with Quote
```lisp
(car '(a b c))      ; Returns 'a'
(cdr '(a b c))      ; Returns (b c)
(cons 'x '(a b))    ; Returns (x a b)
```

### Lambda Application
```lisp
(lambda (x) (+ x 1))         ; Creates function (not called)
((lambda (x) (+ x 1)) 5)     ; Applies function to 5, returns 6
(lambda (x y) (+ x y))       ; Multi-parameter function
```

## Limitations & Design Choices

1. **No global variables**: Each lambda creates a fresh environment
2. **Single-pass evaluation**: No lazy evaluation or memoization
3. **No tail-call optimization**: Deep recursion may overflow
4. **Limited standard library**: Only basic arithmetic and list ops
5. **No symbol interning**: Each symbol is treated as a fresh atom
6. **No macros**: All operations are functions or special forms

## Testing

Comprehensive test coverage is provided in two files:

### Main Tests: [tests/test_lisp_nodes.py](../tests/test_lisp_nodes.py)

Original test suite with 46 tests covering:
- **Tokenizer tests** (5 tests): Token generation from source code
- **Parser tests** (7 tests): AST construction from tokens
- **Evaluator tests** (17 tests): Expression evaluation with various operations
- **Node tests** (8 tests): Individual node functionality
- **Integration tests** (2 tests): Multi-node pipelines

### Enhanced Tests: [tests/test_lisp_nodes_enhanced.py](../tests/test_lisp_nodes_enhanced.py)

New comprehensive test suite with 49 tests covering all enhanced features:
- **Interpreter Extended Tests** (5 tests): LET bindings, string ops, math ops, type checks, list operations
- **LISP Length Node Tests** (3 tests): Arrays, empty arrays, LISP list strings
- **LISP Null Check Tests** (3 tests): Empty/non-empty arrays, None values
- **LISP Append Node Tests** (3 tests): Two arrays, empty arrays, mixed
- **LISP Reverse Node Tests** (3 tests): Arrays, empty, single element
- **Type Check Node Tests** (9 tests): Atom?, List?, Number?, String? on various types
- **String Operation Tests** (7 tests): Append, length, upcase, downcase, special characters
- **Math Helper Tests** (13 tests): Abs, Max, Min, Expt, Mod with various inputs
- **Integration Tests** (3 tests): Complex pipelines combining multiple nodes

**Total: 95 tests, all passing** ✓

Each test validates:
- Correct functionality of individual nodes
- Proper error handling and edge cases
- Integration between nodes in realistic pipelines

## Future Extensions

Potential enhancements for future development:

1. **Map/Filter/Reduce** - Higher-order functions for list processing
2. **Tail Recursion** - Implement TCO (Tail Call Optimization)
3. **Macro System** - Allow user-defined syntax extensions
4. **Debugger** - Step through evaluation with breakpoints
5. **Module System** - Load and reuse LISP libraries
6. **Additional Predicates** - Type predicates like `zero?`, `even?`, `odd?`
7. **More String Functions** - Substring, split, regex support
8. **File I/O** - Read/write LISP source files

### Recently Added (v2.0)
✓ Extended arithmetic (mod, abs, max, min, expt)  
✓ Type checking predicates (atom?, list?, number?, string?)  
✓ List utilities (length, null?, append, reverse)  
✓ String operations (string-append, string-length, upcase, downcase)  
✓ Let bindings for local variables  
✓ Comprehensive test suite (49 new tests)

## See Also

- [copilot-instructions.md](../../.github/copilot-instructions.md) - LISP nodes section
- [esoteric_nodes.py](../nodes/esoteric_nodes.py) - Brainfuck interpreter (similar pattern)
- [lambda_calculus_nodes.py](../nodes/lambda_calculus_nodes.py) - Related functional programming nodes
