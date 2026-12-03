# 2. Parser

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/02-parser.md](../../compiler-steps/02-parser.md).

- Status: Draft
- Previous step: Lexer
- Next step: AST conversion

## 1. What it covers

The error cases the parser reports. Every source here lexes without errors and breaks the grammar: unknown commands, missing punctuation, malformed coordinates, paths, node declarations, `\foreach` headers, expressions, and the picture wrapper.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are the ones in [docs/errors.md](../../errors.md); codes marked *planned* there are not reported by the implementation yet.

### Statements

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`missing-semicolon`](cases/missing-semicolon/) | `\draw (0,0) -- (1,0)` then `\end{tikzpicture}` | `SYN001` | A draw statement without `;`. |
| [`missing-semicolon-node`](cases/missing-semicolon-node/) | `\node (A) at (0,0) {}` then another statement | `SYN001` | A node declaration without `;`. |
| [`missing-semicolon-in-foreach`](cases/missing-semicolon-in-foreach/) | `\draw (\i,0) -- (\i,1)` then `}` | `SYN001` | A missing `;` right before a closing brace. |
| [`unknown-command`](cases/unknown-command/) | `\circle (0,0);` | `SYN001` | A well-formed backslash name that is not a MiniTikZ command. |
| [`misspelled-command`](cases/misspelled-command/) | `\drwa (0,0) -- (1,0);` | `SYN001` | A typo in a command name. |
| [`capitalized-command`](cases/capitalized-command/) | `\Draw (0,0) -- (1,0);` | `SYN001` | Command names are case sensitive. |
| [`statement-starts-with-number`](cases/statement-starts-with-number/) | `5;` | `SYN001` | A token that cannot start a statement. |
| [`stray-semicolon`](cases/stray-semicolon/) | `\draw (0,0) -- (1,0);;` | `SYN001` | An empty statement. Empty statements are not allowed. |

### Coordinates and paths

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`missing-closing-paren`](cases/missing-closing-paren/) | `\draw (0,0 -- (1,0);` | `SYN001` | A coordinate without `)`. |
| [`extra-closing-paren`](cases/extra-closing-paren/) | `\draw (0,0)) -- (1,0);` | `SYN001` | A `)` with no matching `(`. |
| [`missing-comma`](cases/missing-comma/) | `\draw (0 0) -- (1,0);` | `SYN001` | Coordinate components without a comma. |
| [`three-components`](cases/three-components/) | `\draw (0,0,0) -- (1,0,0);` | `SYN001` | A 3D coordinate. |
| [`empty-coordinate`](cases/empty-coordinate/) | `\draw () -- (1,0);` | `SYN001` | A coordinate with no components. |
| [`missing-y-component`](cases/missing-y-component/) | `\draw (1,) -- (1,0);` | `SYN001` | A coordinate with an empty second component. |
| [`path-missing-separator`](cases/path-missing-separator/) | `\draw (0,0) (1,0);` | `SYN001` | Two points without `--`. |
| [`path-trailing-separator`](cases/path-trailing-separator/) | `\draw (0,0) -- ;` | `SYN001` | `--` without a point after it. |
| [`path-single-dash`](cases/path-single-dash/) | `\draw (0,0) - (1,0);` | `SYN001` | `-` lexes as minus, not as a path separator. |
| [`path-triple-dash`](cases/path-triple-dash/) | `\draw (0,0) --- (1,0);` | `SYN001` | `---` lexes as `--` plus `-`. |
| [`draw-without-points`](cases/draw-without-points/) | `\draw ;` | `SYN001` | A draw statement with no path. |
| [`draw-single-point`](cases/draw-single-point/) | `\draw (0,0);` | `SYN001` | A path with only one point. A path needs at least two. |

### Node declarations

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`node-missing-name`](cases/node-missing-name/) | `\node at (0,0) {};` | `SYN001` | A node without `(name)`. |
| [`node-missing-at`](cases/node-missing-at/) | `\node (A) (0,0) {};` | `SYN001` | A node without `at`. |
| [`node-missing-position`](cases/node-missing-position/) | `\node (A) at {};` | `SYN001` | A node without a position. |
| [`node-missing-label`](cases/node-missing-label/) | `\node (A) at (0,0);` | `SYN001` | A node without `{}`. The label braces are required. |
| [`node-numeric-name`](cases/node-numeric-name/) | `\node (1) at (0,0) {};` | `SYN001` | A node name that is a number. Names must be identifiers. |
| [`node-position-is-node`](cases/node-position-is-node/) | `\node (B) at (A) {};` | `SYN001` | A node placed at another node. A node position must be a numeric coordinate. |

### `\foreach`

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`foreach-missing-variable`](cases/foreach-missing-variable/) | `\foreach in {1,...,3} { ... }` | `SYN001` | No loop variable. |
| [`foreach-variable-without-backslash`](cases/foreach-variable-without-backslash/) | `\foreach i in {1,...,3} { ... }` | `SYN001` | A loop variable written without `\`. |
| [`foreach-missing-in`](cases/foreach-missing-in/) | `\foreach \i {1,...,3} { ... }` | `SYN001` | No `in`. |
| [`foreach-missing-range-braces`](cases/foreach-missing-range-braces/) | `\foreach \i in 1,...,3 { ... }` | `SYN001` | A range without `{ }`. |
| [`foreach-missing-start`](cases/foreach-missing-start/) | `\foreach \i in {,...,3} { ... }` | `SYN001` | A range without a start. |
| [`foreach-missing-end`](cases/foreach-missing-end/) | `\foreach \i in {1,...,} { ... }` | `SYN001` | A range without an end. |
| [`foreach-missing-ellipsis`](cases/foreach-missing-ellipsis/) | `\foreach \i in {1,3} { ... }` | `SYN001` | A list without `...`. Only ranges are allowed. |
| [`foreach-missing-body-brace`](cases/foreach-missing-body-brace/) | `\foreach \i in {1,...,3} \draw (\i,0) -- (\i,1);` | `SYN001` | A body without `{`. |
| [`foreach-unclosed-body`](cases/foreach-unclosed-body/) | A body without `}` before `\end{tikzpicture}` | `SYN001` | A body that is never closed. |

### Expressions and function calls

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`operator-missing-operand`](cases/operator-missing-operand/) | `\draw ({1+}, 0) -- (1,0);` | `SYN001` | A binary operator without a right operand. |
| [`adjacent-operands`](cases/adjacent-operands/) | `\draw ({1 2}, 0) -- (1,0);` | `SYN001` | Two operands without an operator. |
| [`double-operator`](cases/double-operator/) | `\draw ({1*/2}, 0) -- (1,0);` | `SYN001` | Two binary operators in a row. |
| [`unbalanced-expression-paren`](cases/unbalanced-expression-paren/) | `\draw ({(1+2}, 0) -- (1,0);` | `SYN001` | An unclosed `(` inside an expression. |
| [`unclosed-expression-brace`](cases/unclosed-expression-brace/) | `\draw ({1+2, 0) -- (1,0);` | `SYN001` | An unclosed `{` around an expression. |
| [`function-missing-parens`](cases/function-missing-parens/) | `\draw ({sin 30}, 0) -- (1,0);` | `SYN001` | A function name without `(`. |
| [`function-missing-argument`](cases/function-missing-argument/) | `\draw ({sin()}, 0) -- (1,0);` | `SYN001` | A call with no argument. |
| [`function-extra-argument`](cases/function-extra-argument/) | `\draw ({sqrt(1,2)}, 0) -- (1,0);` | `SYN001` | Every function takes exactly one argument. The grammar has no argument list, so the parser reports it. |
| [`unknown-function`](cases/unknown-function/) | `\draw ({tan(30)}, 0) -- (1,0);` | `SYN001` | Only `sin`, `cos` and `sqrt` are function names in the grammar, so another name followed by `(` is a syntax error. |

### Picture wrapper

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`missing-begin`](cases/missing-begin/) | Statements and `\end{tikzpicture}` only | `SYN001` | No `\begin{tikzpicture}`. The wrapper is required. |
| [`no-wrapper`](cases/no-wrapper/) | `\draw (0,0) -- (1,0);` with no wrapper at all | `SYN001` | A program without the wrapper. |
| [`missing-end`](cases/missing-end/) | No `\end{tikzpicture}` | `SYN001` | The picture is never closed. |
| [`mismatched-environment`](cases/mismatched-environment/) | `\begin{tikzpicture}` ... `\end{scope}` | `SYN001` | The wrong environment name in `\end`. |
| [`content-after-end`](cases/content-after-end/) | `\draw (0,0) -- (1,0);` after `\end{tikzpicture}` | `SYN001` | Input after the picture. |
| [`content-before-begin`](cases/content-before-begin/) | `\draw (0,0) -- (1,0);` before `\begin{tikzpicture}` | `SYN001` | Input before the picture. |
| [`nested-picture`](cases/nested-picture/) | A second `\begin{tikzpicture}` inside the first | `SYN001` | A picture inside a picture. |

### Recovery

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`multiple-syntax-errors`](cases/multiple-syntax-errors/) | Two broken statements around a valid one | `SYN001`, `SYN001` | The parser recovers and reports both errors. |
| [`error-inside-foreach-recovers`](cases/error-inside-foreach-recovers/) | A broken statement in a `\foreach` body, a valid statement after the loop | `SYN001` | Recovery inside a block does not swallow the rest of the program. |

## 3. Decided from the implementation

- A path needs at least two points (`draw-single-point`), and a `\foreach` range needs `...` (`foreach-missing-ellipsis`).
- Function calls are checked by the grammar: a wrong argument count (`function-extra-argument`) and an unknown function name (`unknown-function`) are `SYN001`, not semantic errors. `SEM007` is not reachable from source.

## 4. Notes

- Decided grammar rules: empty statements are not allowed, a node needs a name that is an identifier and a `{}` label, and a node position is a numeric coordinate only (not another node).
- An empty `\foreach` body (`{ }`) is valid. Its case `foreach-empty-body` is in [00-global](../00-global/README.md).
- The `\begin{tikzpicture}` ... `\end{tikzpicture}` wrapper is required. An empty picture is valid (see [00-global](../00-global/README.md)), so `missing-begin` and `no-wrapper` are always errors.
- The parser may report one error at a different token than written here. Cases check only the codes, so pick codes that do not depend on where recovery stops.
