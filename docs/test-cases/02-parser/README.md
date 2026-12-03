# 2. Parser

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/02-parser.md](../../compiler-steps/02-parser.md).

- Status: Draft
- Previous step: Lexer
- Next step: AST conversion

## 1. What it covers

The error cases the parser reports. Every source here lexes without errors and breaks the grammar: unknown commands, missing punctuation, malformed coordinates, paths, node declarations, `\foreach` headers, expressions, and the picture wrapper.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are provisional. "Conditional" marks a case whose expected result depends on a rule that is not decided yet.

### Statements

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`missing-semicolon`](cases/missing-semicolon/) | `\draw (0,0) -- (1,0)` then `\end{tikzpicture}` | `EXPECTED_SEMICOLON` | A draw statement without `;`. |
| [`missing-semicolon-node`](cases/missing-semicolon-node/) | `\node (A) at (0,0) {}` then another statement | `EXPECTED_SEMICOLON` | A node declaration without `;`. |
| [`missing-semicolon-in-foreach`](cases/missing-semicolon-in-foreach/) | `\draw (\i,0) -- (\i,1)` then `}` | `EXPECTED_SEMICOLON` | A missing `;` right before a closing brace. |
| [`unknown-command`](cases/unknown-command/) | `\circle (0,0);` | `EXPECTED_STATEMENT` | A well-formed backslash name that is not a MiniTikZ command. |
| [`misspelled-command`](cases/misspelled-command/) | `\drwa (0,0) -- (1,0);` | `EXPECTED_STATEMENT` | A typo in a command name. |
| [`capitalized-command`](cases/capitalized-command/) | `\Draw (0,0) -- (1,0);` | `EXPECTED_STATEMENT` | Command names are case sensitive. |
| [`statement-starts-with-number`](cases/statement-starts-with-number/) | `5;` | `EXPECTED_STATEMENT` | A token that cannot start a statement. |
| [`stray-semicolon`](cases/stray-semicolon/) | `\draw (0,0) -- (1,0);;` | `EXPECTED_STATEMENT` | An empty statement. Empty statements are not allowed. |

### Coordinates and paths

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`missing-closing-paren`](cases/missing-closing-paren/) | `\draw (0,0 -- (1,0);` | `EXPECTED_RPAREN` | A coordinate without `)`. |
| [`extra-closing-paren`](cases/extra-closing-paren/) | `\draw (0,0)) -- (1,0);` | `UNEXPECTED_TOKEN` | A `)` with no matching `(`. |
| [`missing-comma`](cases/missing-comma/) | `\draw (0 0) -- (1,0);` | `EXPECTED_COMMA` | Coordinate components without a comma. |
| [`three-components`](cases/three-components/) | `\draw (0,0,0) -- (1,0,0);` | `EXPECTED_RPAREN` | A 3D coordinate. |
| [`empty-coordinate`](cases/empty-coordinate/) | `\draw () -- (1,0);` | `EXPECTED_EXPRESSION` | A coordinate with no components. |
| [`missing-y-component`](cases/missing-y-component/) | `\draw (1,) -- (1,0);` | `EXPECTED_EXPRESSION` | A coordinate with an empty second component. |
| [`path-missing-separator`](cases/path-missing-separator/) | `\draw (0,0) (1,0);` | `EXPECTED_SEMICOLON` | Two points without `--`. |
| [`path-trailing-separator`](cases/path-trailing-separator/) | `\draw (0,0) -- ;` | `EXPECTED_PATH_POINT` | `--` without a point after it. |
| [`path-single-dash`](cases/path-single-dash/) | `\draw (0,0) - (1,0);` | `EXPECTED_PATH_POINT` | `-` lexes as minus, not as a path separator. |
| [`path-triple-dash`](cases/path-triple-dash/) | `\draw (0,0) --- (1,0);` | `EXPECTED_PATH_POINT` | `---` lexes as `--` plus `-`. |
| [`draw-without-points`](cases/draw-without-points/) | `\draw ;` | `EXPECTED_PATH_POINT` | A draw statement with no path. |
| `draw-single-point` (conditional) | `\draw (0,0);` | `EXPECTED_PATH_SEPARATOR` | A path with only one point, if a path needs two. |

### Node declarations

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`node-missing-name`](cases/node-missing-name/) | `\node at (0,0) {};` | `EXPECTED_NODE_NAME` | A node without `(name)`. |
| [`node-missing-at`](cases/node-missing-at/) | `\node (A) (0,0) {};` | `EXPECTED_AT` | A node without `at`. |
| [`node-missing-position`](cases/node-missing-position/) | `\node (A) at {};` | `EXPECTED_COORDINATE` | A node without a position. |
| [`node-missing-label`](cases/node-missing-label/) | `\node (A) at (0,0);` | `EXPECTED_LBRACE` | A node without `{}`. The label braces are required. |
| [`node-numeric-name`](cases/node-numeric-name/) | `\node (1) at (0,0) {};` | `EXPECTED_NODE_NAME` | A node name that is a number. Names must be identifiers. |
| [`node-position-is-node`](cases/node-position-is-node/) | `\node (B) at (A) {};` | `EXPECTED_COORDINATE` | A node placed at another node. A node position must be a numeric coordinate. |

### `\foreach`

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`foreach-missing-variable`](cases/foreach-missing-variable/) | `\foreach in {1,...,3} { ... }` | `EXPECTED_LOOP_VARIABLE` | No loop variable. |
| [`foreach-variable-without-backslash`](cases/foreach-variable-without-backslash/) | `\foreach i in {1,...,3} { ... }` | `EXPECTED_LOOP_VARIABLE` | A loop variable written without `\`. |
| [`foreach-missing-in`](cases/foreach-missing-in/) | `\foreach \i {1,...,3} { ... }` | `EXPECTED_IN` | No `in`. |
| [`foreach-missing-range-braces`](cases/foreach-missing-range-braces/) | `\foreach \i in 1,...,3 { ... }` | `EXPECTED_LBRACE` | A range without `{ }`. |
| [`foreach-missing-start`](cases/foreach-missing-start/) | `\foreach \i in {,...,3} { ... }` | `EXPECTED_EXPRESSION` | A range without a start. |
| [`foreach-missing-end`](cases/foreach-missing-end/) | `\foreach \i in {1,...,} { ... }` | `EXPECTED_EXPRESSION` | A range without an end. |
| `foreach-missing-ellipsis` (conditional) | `\foreach \i in {1,3} { ... }` | `EXPECTED_ELLIPSIS` | A list without `...`, if only ranges are allowed. |
| [`foreach-missing-body-brace`](cases/foreach-missing-body-brace/) | `\foreach \i in {1,...,3} \draw (\i,0) -- (\i,1);` | `EXPECTED_LBRACE` | A body without `{`. |
| [`foreach-unclosed-body`](cases/foreach-unclosed-body/) | A body without `}` before `\end{tikzpicture}` | `EXPECTED_RBRACE` | A body that is never closed. |

### Expressions and function calls

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`operator-missing-operand`](cases/operator-missing-operand/) | `\draw ({1+}, 0) -- (1,0);` | `EXPECTED_EXPRESSION` | A binary operator without a right operand. |
| [`adjacent-operands`](cases/adjacent-operands/) | `\draw ({1 2}, 0) -- (1,0);` | `UNEXPECTED_TOKEN` | Two operands without an operator. |
| [`double-operator`](cases/double-operator/) | `\draw ({1*/2}, 0) -- (1,0);` | `EXPECTED_EXPRESSION` | Two binary operators in a row. |
| [`unbalanced-expression-paren`](cases/unbalanced-expression-paren/) | `\draw ({(1+2}, 0) -- (1,0);` | `EXPECTED_RPAREN` | An unclosed `(` inside an expression. |
| [`unclosed-expression-brace`](cases/unclosed-expression-brace/) | `\draw ({1+2, 0) -- (1,0);` | `EXPECTED_RBRACE` | An unclosed `{` around an expression. |
| [`function-missing-parens`](cases/function-missing-parens/) | `\draw ({sin 30}, 0) -- (1,0);` | `EXPECTED_LPAREN` | A function name without `(`. |
| [`function-missing-argument`](cases/function-missing-argument/) | `\draw ({sin()}, 0) -- (1,0);` | `EXPECTED_EXPRESSION` | A call with no argument. |
| `function-extra-argument` (conditional) | `\draw ({sqrt(1,2)}, 0) -- (1,0);` | `EXPECTED_RPAREN` | Every function takes exactly one argument. Reported here if the grammar takes exactly one. Otherwise it is `function-arity` in [04-semantic](../04-semantic/README.md). |

### Picture wrapper

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`missing-begin`](cases/missing-begin/) | Statements and `\end{tikzpicture}` only | `EXPECTED_BEGIN` | No `\begin{tikzpicture}`. The wrapper is required. |
| [`no-wrapper`](cases/no-wrapper/) | `\draw (0,0) -- (1,0);` with no wrapper at all | `EXPECTED_BEGIN` | A program without the wrapper. |
| [`missing-end`](cases/missing-end/) | No `\end{tikzpicture}` | `EXPECTED_END` | The picture is never closed. |
| [`mismatched-environment`](cases/mismatched-environment/) | `\begin{tikzpicture}` ... `\end{scope}` | `EXPECTED_END` | The wrong environment name in `\end`. |
| [`content-after-end`](cases/content-after-end/) | `\draw (0,0) -- (1,0);` after `\end{tikzpicture}` | `UNEXPECTED_AFTER_END` | Input after the picture. |
| [`content-before-begin`](cases/content-before-begin/) | `\draw (0,0) -- (1,0);` before `\begin{tikzpicture}` | `EXPECTED_BEGIN` | Input before the picture. |
| [`nested-picture`](cases/nested-picture/) | A second `\begin{tikzpicture}` inside the first | `EXPECTED_STATEMENT` | A picture inside a picture. |

### Recovery

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`multiple-syntax-errors`](cases/multiple-syntax-errors/) | Two broken statements around a valid one | `EXPECTED_SEMICOLON`, `EXPECTED_STATEMENT` | The parser recovers and reports both errors. |
| [`error-inside-foreach-recovers`](cases/error-inside-foreach-recovers/) | A broken statement in a `\foreach` body, a valid statement after the loop | `EXPECTED_COMMA` | Recovery inside a block does not swallow the rest of the program. |

## 3. Undecided

- These rules are decided after reading the parser code: one-point paths (`draw-single-point`), `\foreach` lists without `...` (`foreach-missing-ellipsis`), and which step reports a wrong argument count (`function-extra-argument`).

## 4. Notes

- Decided grammar rules: empty statements are not allowed, a node needs a name that is an identifier and a `{}` label, and a node position is a numeric coordinate only (not another node).
- An empty `\foreach` body (`{ }`) is valid. Its case `foreach-empty-body` is in [00-global](../00-global/README.md).
- The `\begin{tikzpicture}` ... `\end{tikzpicture}` wrapper is required. An empty picture is valid (see [00-global](../00-global/README.md)), so `missing-begin` and `no-wrapper` are always errors.
- The parser may report one error at a different token than written here. Cases check only the codes, so pick codes that do not depend on where recovery stops.
