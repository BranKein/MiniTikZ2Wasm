# 4. Semantic analysis

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/04-semantic.md](../../compiler-steps/04-semantic.md).

- Status: Draft
- Previous step: AST conversion
- Next step: Wasm code generation

## 1. What it covers

The error cases semantic analysis reports. Every source here passes the lexer and the parser: undefined node names and loop variables, division by a constant zero, a negative constant `sqrt` argument, duplicate names, values that overflow `f64`, function arity, `\foreach` bounds, and the conditional checks on unknown functions and descending ranges.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are provisional. "Conditional" marks a case whose expected result depends on a rule that is not decided yet.

### Names and scopes

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`undefined-node`](cases/undefined-node/) | `\draw (A) -- (0,1);` with no node `A` | `UNDEFINED_NODE` | A reference to an undeclared node. |
| [`undefined-node-in-foreach`](cases/undefined-node-in-foreach/) | `\draw (B) -- (\i,1);` in a loop, no node `B` | `UNDEFINED_NODE` | An undeclared node inside a loop body. |
| [`node-name-case`](cases/node-name-case/) | `\node (a) ...` then `\draw (A) -- (0,1);` | `UNDEFINED_NODE` | Node names are case sensitive. |
| [`node-used-before-declaration`](cases/node-used-before-declaration/) | `\draw (A) -- (0,1);` then `\node (A) ...` | `UNDEFINED_NODE` | A forward reference. A node must be declared before use. |
| [`node-declared-in-foreach`](cases/node-declared-in-foreach/) | `\node (P) ...` inside a loop, `(P)` used after it | `UNDEFINED_NODE` | A node declared in a loop body is not visible outside. A loop body is a scope. |
| [`undefined-loop-variable`](cases/undefined-loop-variable/) | `\draw (\i,0) -- (1,0);` outside any loop | `UNDEFINED_VARIABLE` | A loop variable with no `\foreach`. |
| [`loop-variable-after-loop`](cases/loop-variable-after-loop/) | `\draw (\i,0) -- (1,0);` after the loop that declares `\i` | `UNDEFINED_VARIABLE` | A loop variable used outside its scope. |
| [`wrong-loop-variable`](cases/wrong-loop-variable/) | `\foreach \i ...` with `\draw (\j,0) -- (\j,1);` | `UNDEFINED_VARIABLE` | A variable name that does not match the loop. |
| [`inner-variable-in-outer-loop`](cases/inner-variable-in-outer-loop/) | Nested loops, `\j` used in the outer body after the inner loop | `UNDEFINED_VARIABLE` | The inner loop's variable is not visible in the outer body. |
| [`undefined-variable-in-range`](cases/undefined-variable-in-range/) | `\foreach \i in {1,...,\n}` | `UNDEFINED_VARIABLE` | An undeclared variable in a range bound. |
| [`duplicate-node`](cases/duplicate-node/) | `\node (A) ...` twice | `DUPLICATE_NODE` | A second declaration of the same name. Duplicates are not allowed. |
| [`shadowed-loop-variable`](cases/shadowed-loop-variable/) | `\foreach \i` inside `\foreach \i` | `DUPLICATE_VARIABLE` | Reusing a loop variable name in a nested loop. Shadowing is not allowed. |

### Constant values

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`divide-by-zero`](cases/divide-by-zero/) | `{1/(2-2)}` | `DIVISION_BY_ZERO` | Division by a constant expression that is zero. |
| [`divide-by-literal-zero`](cases/divide-by-literal-zero/) | `{1/0}` | `DIVISION_BY_ZERO` | Division by the literal `0`. |
| [`divide-by-decimal-zero`](cases/divide-by-decimal-zero/) | `{1/(0.5-0.5)}` | `DIVISION_BY_ZERO` | A decimal expression that is zero. |
| [`divide-by-function-zero`](cases/divide-by-function-zero/) | `{1/sin(0)}` | `DIVISION_BY_ZERO` | A function call that is zero. |
| [`divide-by-zero-in-foreach`](cases/divide-by-zero-in-foreach/) | `{1/(3-3)}` inside a loop body | `DIVISION_BY_ZERO` | A constant zero denominator inside a loop body. |
| [`divide-by-zero-in-range`](cases/divide-by-zero-in-range/) | `\foreach \i in {1,...,{4/(1-1)}}` | `DIVISION_BY_ZERO` | A constant zero denominator in a range bound. |
| [`divide-by-zero-in-node`](cases/divide-by-zero-in-node/) | `\node (A) at ({1/0}, 0) {};` | `DIVISION_BY_ZERO` | A constant zero denominator in a node position. |
| [`sqrt-negative-literal`](cases/sqrt-negative-literal/) | `{sqrt(-1)}` | `NEGATIVE_SQRT` | A negative literal argument. |
| [`sqrt-negative-expression`](cases/sqrt-negative-expression/) | `{sqrt(1-2)}` | `NEGATIVE_SQRT` | A negative constant expression argument. |
| `huge-literal` | A literal with 400 digits | `NON_FINITE_VALUE` | A literal larger than the `f64` maximum (about `1.8e308`). |
| [`constant-overflow`](cases/constant-overflow/) | `{N*10}` where `N` is a 308-digit literal | `NON_FINITE_VALUE` | A constant expression whose result overflows `f64`. |

### Functions and ranges

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| `unknown-function` (conditional) | `{tan(30)}` | `UNKNOWN_FUNCTION` | An unsupported function, if the grammar accepts any name as a call. Otherwise it is a parser case. |
| `function-arity` (conditional) | `{sqrt(1,2)}` | `ARGUMENT_COUNT` | Every function takes exactly one argument. Reported here if the grammar accepts an argument list. Otherwise the parser reports it (`function-extra-argument` in [02-parser](../02-parser/README.md)). |
| [`foreach-decimal-bound`](cases/foreach-decimal-bound/) | `\foreach \i in {0.5,...,3}` | `NON_INTEGER_BOUND` | A non-integer bound. Bounds must be integers. |
| `foreach-descending` (conditional) | `\foreach \i in {3,...,1}` | `DESCENDING_RANGE` | A descending range, if only ascending ranges are allowed. |

### Recovery

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`multiple-semantic-errors`](cases/multiple-semantic-errors/) | An undefined node and `{1/0}` in different statements | `UNDEFINED_NODE`, `DIVISION_BY_ZERO` | Analysis continues after the first error. |
| [`repeated-undefined-node`](cases/repeated-undefined-node/) | `(A)` used in two statements, no node `A` | `UNDEFINED_NODE` ×2 | Every reference to an undefined name is reported, not only the first. |

## 3. Undecided

- These are decided after reading the code: unknown function names (`unknown-function`), which step reports a wrong argument count (`function-arity`), and descending ranges (`foreach-descending`).

## 4. Notes

- Decided rules: a node must be declared before use, a loop body is a scope (its nodes are not visible after the loop), duplicate node names and shadowed loop variables are not allowed, every function takes exactly one argument, `\foreach` bounds are integers, every value fits a finite `f64`, and every reference to an undefined name is reported.
- A denominator or `sqrt` argument that depends on a loop variable (such as `{1/(\i-2)}`) is not constant. It belongs to [06-browser-execution](../06-browser-execution/README.md).
- Floating-point results that are close to but not exactly zero, such as `cos(90)`, are not division by zero. Do not use them as zero cases.
