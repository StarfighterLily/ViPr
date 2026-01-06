# Lambda Calculus Nodes - Quick Reference

## What is Lambda Calculus?

Lambda calculus (λ-calculus) is a formal system in mathematical logic for expressing computation based on function abstraction and application. It's the theoretical foundation of functional programming languages like Haskell, Lisp, and parts of Python, JavaScript, etc.

## The Three Core Concepts

### 1. **Variables**
Simple identifiers: `x`, `y`, `foo`, `_result`
- Use the **Lambda Variable** node to create variables
- Must start with letter or underscore
- Can contain letters, numbers, underscores

### 2. **Lambda Abstraction** (Function Definition)
Syntax: `λx.body`
- The "λ" introduces a function
- `x` is the parameter (bound variable)
- `body` is the function body (can reference x)
- Example: `λx.x` is the identity function (returns its input)
- Example: `λx.λy.x` is a function that takes two arguments and returns the first

### 3. **Application** (Function Call)
Syntax: `(function argument)`
- Applies a function to an argument
- Example: `(λx.x hello)` applies identity to "hello"
- Can be nested: `((λx.λy.x first) second)` returns "first"

## Beta Reduction (Evaluation)

**Beta reduction** is how lambda calculus "runs" - it substitutes the argument for the parameter in the function body.

**Rule**: `(λx.body arg)` → `body[x := arg]`

**Examples**:
- `(λx.x hello)` → `hello`  (identity returns hello)
- `(λx.x x y)` → `y y`  (substitute y for x)
- `((λx.λy.x first) second)` → `λy.first` then → `first`

Use the **Beta Reduce** node to perform one reduction step, or **Normal Form** to reduce completely.

## Church Encodings

Lambda calculus has no built-in numbers or booleans! Everything is a function. Church encodings represent data as functions:

### Church Numerals (Natural Numbers)

Church numerals represent numbers by how many times they apply a function:

```
0 = λf.λx.x          (apply f zero times)
1 = λf.λx.f x        (apply f once)
2 = λf.λx.f (f x)    (apply f twice)
3 = λf.λx.f (f (f x))(apply f three times)
```

**Use**: Church Numeral node with integer input

### Church Booleans

```
true  = λx.λy.x      (returns first argument)
false = λx.λy.y      (returns second argument)
```

**Use as conditional**: `((true then_value) else_value)` → `then_value`

**Use**: Church Boolean node with boolean input

### Church Arithmetic

The **Church Arithmetic** node provides operations on Church numerals:

- **SUCC** (successor/+1): `λn.λf.λx.f (n f x)`
- **ADD** (addition): `λm.λn.λf.λx.m f (n f x)`
- **MULT** (multiplication): `λm.λn.λf.m (n f)`
- **PRED** (predecessor/-1): `λn.λf.λx.n (λg.λh.h (g f)) (λu.x) (λu.u)`
- **SUB** (subtraction): `λm.λn.n PRED m`

## Example Workflows in ViPr

### Example 1: Identity Function

1. **Lambda Variable** → output: "x"
2. **Lambda Abstraction** 
   - variable input: "x"
   - body input: "x"
   - output: "λx.x"
3. **String** → "hello"
4. **Lambda Application**
   - function: "λx.x"
   - argument: "hello"
   - output: "(λx.x hello)"
5. **Beta Reduce**
   - input: "(λx.x hello)"
   - output: "hello"

### Example 2: Church Numeral Successor

1. **Church Numeral** → input: 2 → output: "λf.λx.f f x"
2. **Church Arithmetic** → input: "SUCC" → output: "λn.λf.λx.f (n f x)"
3. **Lambda Application**
   - function: SUCC
   - argument: 2 (Church encoding)
   - output: "(λn.λf.λx.f (n f x) λf.λx.f f x)"
4. **Normal Form**
   - input: application from step 3
   - max_steps: 100
   - output: "λf.λx.f f f x" (Church 3!)

### Example 3: Church Boolean Conditional

1. **Church Boolean** → input: true → output: "λx.λy.x"
2. **String** → "first_value"
3. **String** → "second_value"
4. **Lambda Application** (true first_value)
5. **Lambda Application** ((true first_value) second_value)
6. **Normal Form** → output: "first_value"

## Node Reference

### Lambda Abstraction Node
**Inputs**: variable (String), body (String)
**Output**: lambda (String)
**Creates**: λvariable.body

### Application Node
**Inputs**: function (String), argument (String)
**Output**: application (String)
**Creates**: (function argument)

### Beta Reduce Node
**Input**: expression (String)
**Outputs**: reduced (String), changed (Bool)
**Does**: One step of beta reduction

### Normal Form Node
**Inputs**: expression (String), max_steps (Int)
**Outputs**: normal_form (String), steps (Int)
**Does**: Reduces until no more reductions possible (or max_steps reached)

### Church Numeral Node
**Input**: n (Int, 0-100)
**Output**: church (String)
**Creates**: Church encoding of number n

### Church Boolean Node
**Input**: bool (Bool)
**Output**: church (String)
**Creates**: Church encoding of true/false

### Church Arithmetic Node
**Input**: operation (String: "SUCC", "ADD", "MULT", "PRED", "SUB")
**Output**: function (String)
**Creates**: Church arithmetic operation

### Lambda Variable Node
**Input**: name (String)
**Output**: variable (String)
**Creates**: Validated variable name

## Common Patterns

### Creating Functions with Multiple Parameters

Lambda calculus only allows one parameter per lambda! Multiple parameters use **currying**:

```
λx.λy.x + y    (NOT λx,y.x + y)
```

In ViPr:
1. Create inner lambda: `λy.x + y`
2. Create outer lambda: `λx.(inner lambda)`

### Testing Lambda Expressions

Connect expressions to **Display** or **Preview** nodes to see the string representation. Use **Beta Reduce** or **Normal Form** to evaluate.

### Debugging Reductions

Use **Beta Reduce** (single step) to see each reduction step. Check the `changed` output to know if reduction occurred.

Use **Normal Form** to jump to final result. Check `steps` output to see how many reductions were performed.

## Educational Use Cases

1. **Learn functional programming**: Visualize how functions work without state
2. **Understand Church encodings**: See how data can be represented as functions
3. **Explore reduction strategies**: Watch step-by-step evaluation
4. **Build complex functions**: Combine simple lambdas into complex operations
5. **Experiment with recursion**: Use Y-combinator (requires careful construction)

## Limitations

- **No alpha conversion**: Variable capture not handled automatically
- **Simple regex-based reduction**: May not handle all complex nested cases
- **String-based representation**: Not a full lambda calculus interpreter
- **Max iteration limit**: Prevents infinite loops in Normal Form

## Tips

- Start simple: Identity, constant functions
- Use Display nodes to inspect intermediate results
- Church encodings are mind-bending but powerful
- Beta reduction is substitution: think "find and replace"
- Normal Form may not terminate for some expressions (e.g., `(λx.x x) (λx.x x)`)

## Resources for Learning More

- Lambda calculus is Turing complete!
- Look up "Y-combinator" for recursion without names
- Church-Turing thesis connects lambda calculus to Turing machines
- Modern functional languages (Haskell, ML) are based on lambda calculus
