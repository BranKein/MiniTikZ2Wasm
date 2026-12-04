# 3. AST conversion and semantic analysis

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/03-semantic.md](../../compiler-steps/03-semantic.md).

- Status: Draft
- Previous step: Parser
- Next step: Wasm code generation

## 1. What it covers

The error cases the `semantic` step reports. That step builds the AST from the parse tree and then analyzes it, so this one folder covers both (there is no separate AST folder). Every source here passes the lexer and the parser: undefined node names and loop variables, division by a constant zero, a negative constant `sqrt` argument, duplicate node names, and values that overflow `f64`.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are the ones in [docs/errors.md](../../errors.md); codes marked *planned* there are not reported by the implementation yet.

### Names and scopes

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`undefined-node`](cases/undefined-node/) | `\draw (A) -- (0,1);` with no node `A` | `SEM003` | A reference to an undeclared node. |
| [`undefined-node-in-foreach`](cases/undefined-node-in-foreach/) | `\draw (B) -- (\i,1);` in a loop, no node `B` | `SEM003` | An undeclared node inside a loop body. |
| [`node-name-case`](cases/node-name-case/) | `\node (a) ...` then `\draw (A) -- (0,1);` | `SEM003` | Node names are case sensitive. |
| [`node-used-before-declaration`](cases/node-used-before-declaration/) | `\draw (A) -- (0,1);` then `\node (A) ...` | `SEM003` | A forward reference. A node must be declared before use. |
| [`node-declared-in-foreach`](cases/node-declared-in-foreach/) | `\node (P) ...` inside a loop, `(P)` used after it | `SEM003` | A node declared in a loop body is not visible outside. A loop body is a scope. |
| [`undefined-loop-variable`](cases/undefined-loop-variable/) | `\draw (\i,0) -- (1,0);` outside any loop | `SEM002` | A loop variable with no `\foreach`. |
| [`loop-variable-after-loop`](cases/loop-variable-after-loop/) | `\draw (\i,0) -- (1,0);` after the loop that declares `\i` | `SEM002` | A loop variable used outside its scope. |
| [`wrong-loop-variable`](cases/wrong-loop-variable/) | `\foreach \i ...` with `\draw (\j,0) -- (\j,1);` | `SEM002` | A variable name that does not match the loop. |
| [`inner-variable-in-outer-loop`](cases/inner-variable-in-outer-loop/) | Nested loops, `\j` used in the outer body after the inner loop | `SEM002` | The inner loop's variable is not visible in the outer body. |
| [`undefined-variable-in-range`](cases/undefined-variable-in-range/) | `\foreach \i in {1,...,\n}` | `SEM002` | An undeclared variable in a range bound. |
| [`duplicate-node`](cases/duplicate-node/) | `\node (A) ...` twice | `SEM001` | A second declaration of the same name. Duplicates are not allowed. |

### Constant values

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`divide-by-zero`](cases/divide-by-zero/) | `{1/(2-2)}` | `SEM004` | Division by a constant expression that is zero. |
| [`divide-by-literal-zero`](cases/divide-by-literal-zero/) | `{1/0}` | `SEM004` | Division by the literal `0`. |
| [`divide-by-decimal-zero`](cases/divide-by-decimal-zero/) | `{1/(0.5-0.5)}` | `SEM004` | A decimal expression that is zero. |
| [`divide-by-function-zero`](cases/divide-by-function-zero/) | `{1/sin(0)}` | `SEM004` | A function call that is zero. |
| [`divide-by-zero-in-foreach`](cases/divide-by-zero-in-foreach/) | `{1/(3-3)}` inside a loop body | `SEM004` | A constant zero denominator inside a loop body. |
| [`divide-by-zero-in-range`](cases/divide-by-zero-in-range/) | `\foreach \i in {1,...,{4/(1-1)}}` | `SEM004` | A constant zero denominator in a range bound. |
| [`divide-by-zero-in-node`](cases/divide-by-zero-in-node/) | `\node (A) at ({1/0}, 0) {};` | `SEM004` | A constant zero denominator in a node position. |
| [`sqrt-negative-literal`](cases/sqrt-negative-literal/) | `{sqrt(-1)}` | `SEM005` | A negative literal argument. |
| [`sqrt-negative-expression`](cases/sqrt-negative-expression/) | `{sqrt(1-2)}` | `SEM005` | A negative constant expression argument. |
| `huge-literal` | A literal with 400 digits | `SEM006` | A literal larger than the `f64` maximum (about `1.8e308`). |
| [`constant-overflow`](cases/constant-overflow/) | `{N*10}` where `N` is a 308-digit literal | `SEM006` | A constant expression whose result overflows `f64`. |

### Recovery

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`multiple-semantic-errors`](cases/multiple-semantic-errors/) | An undefined node and `{1/0}` in different statements | `SEM003`, `SEM004` | Analysis continues after the first error. |
| [`repeated-undefined-node`](cases/repeated-undefined-node/) | `(A)` used in two statements, no node `A` | `SEM003` ×2 | Every reference to an undefined name is reported, not only the first. |

## 3. Decided from the implementation

- Unknown function names and wrong argument counts are parser errors (`unknown-function`, `function-extra-argument` in [02-parser](../02-parser/README.md)), so semantic analysis has no function cases. `SEM007` is not reachable from source.
- A descending range is valid. Its case `foreach-descending` is in [00-global](../00-global/README.md).
- Shadowing a loop variable and decimal range bounds are valid, as in TikZ. Their cases `shadowed-loop-variable` and `foreach-decimal-bound` are in [00-global](../00-global/README.md).

## 4. Notes

- Decided rules: a node must be declared before use, a loop body is a scope (its nodes are not visible after the loop), duplicate node names are not allowed, every value fits a finite `f64`, and every reference to an undefined name is reported.
- A denominator or `sqrt` argument that depends on a loop variable (such as `{1/(\i-2)}`) is not constant, so semantic analysis does not check it. It is a runtime error and is not tested; see [05-browser-execution](../05-browser-execution/README.md).
- Floating-point results that are close to but not exactly zero, such as `cos(90)`, are not division by zero. Do not use them as zero cases.
- AST construction has no case of its own. Its errors are internal (a parse tree with no AST mapping or a malformed node), which a source that passes the parser cannot cause. The valid cases in [00-global](../00-global/README.md) use every AST node kind (`Node`, `Draw`, `Foreach`, `NodeRef`, `Variable`, `Unary`, `Binary`, `Call`), so a missing mapping fails one of them. If the parser accepts a construct that only AST construction can reject, add its case here.
