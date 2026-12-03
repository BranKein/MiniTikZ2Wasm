# 0. Global

> For common rules see [../README.md](../README.md).

- Status: Draft
- Previous step: None
- Next step: Lexer

This folder is not a compiler step. It has no API of its own. It holds the cases that do not belong to a single step.

## 1. What it covers

- **Valid cases.** Programs that pass the whole pipeline and draw on the Canvas. `ok: true` here means every step passes and the Wasm runs. The cases of a step folder (`01-lexer/` to `06-browser-execution/`) are error cases only.
- **Errors before lexing.** Problems with the source as a whole that are caught before the lexer runs, such as an empty source.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md): `input.txt` is the raw source, and `expected.json` is `ok` plus the expected error codes.

A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are the ones in [docs/errors.md](../../errors.md); codes marked *planned* there are not reported by the implementation yet.

### Valid cases

Each valid case expects `{ "ok": true, "errors": [] }`.

| Case | Key input | What it checks |
|---|---|---|
| [`reference`](cases/reference/) | The reference program | Nodes, a node-to-node line, and `\foreach` with `cos` work together. |
| [`single-line`](cases/single-line/) | `\draw (0,0) -- (1,1);` | The smallest drawing: one straight line. |
| [`polyline`](cases/polyline/) | `\draw (0,0) -- (1,0) -- (1,1) -- (0,0);` | A path with more than two points. |
| [`nodes-only`](cases/nodes-only/) | Two `\node` declarations, no `\draw` | Nodes alone draw their dots. |
| [`node-and-coordinate`](cases/node-and-coordinate/) | `\draw (A) -- (2,1);` | A path that mixes a node name and a coordinate. |
| [`negative-coordinates`](cases/negative-coordinates/) | `\draw (-1,-2) -- (-3,0);` | Unary minus in coordinates. |
| [`decimal-numbers`](cases/decimal-numbers/) | `\draw (0.5,1.25) -- (2.75,0);` | Decimal number literals. |
| [`number-trailing-dot`](cases/number-trailing-dot/) | `\draw (1., 0) -- (2,0);` | A number may end in `.` (`1.`). |
| [`number-leading-dot`](cases/number-leading-dot/) | `\draw (.5, 0) -- (1,0);` | A number may start with `.` (`.5`). |
| [`operator-precedence`](cases/operator-precedence/) | `({1+2*3}, {(4-1)/2})` | `*` and `/` bind tighter than `+` and `-`; parentheses change grouping. |
| [`functions`](cases/functions/) | `({sin(30)}, {cos(60)})`, `{sqrt(2)}` | All three functions in coordinates. |
| [`nested-function-calls`](cases/nested-function-calls/) | `{sqrt(1 + sin(30))}` | A function call inside another function's argument. |
| [`nonzero-division`](cases/nonzero-division/) | `({1/2}, {3/(2-1)})` | Division by a nonzero constant is not reported as division by zero. |
| [`sqrt-zero`](cases/sqrt-zero/) | `{sqrt(0)}` | The boundary value 0 for `sqrt` is accepted. |
| [`foreach-expressions`](cases/foreach-expressions/) | `\draw (\i, 0) -- ({\i*2}, {sin(\i*30)});` | The loop variable inside arithmetic and function arguments. |
| [`foreach-single-iteration`](cases/foreach-single-iteration/) | `\foreach \i in {2,...,2}` | A range with equal endpoints runs once. |
| [`foreach-empty-body`](cases/foreach-empty-body/) | `\foreach \i in {1,...,3} { }` | A loop body with no statements is valid and draws nothing. |
| [`foreach-negative-range`](cases/foreach-negative-range/) | `\foreach \i in {-2,...,2}` | A range with a negative start. |
| [`foreach-descending`](cases/foreach-descending/) | `\foreach \i in {3,...,1}` | A descending range is valid. |
| [`nested-foreach`](cases/nested-foreach/) | `\foreach \i` with `\foreach \j` inside | Two loop variables in nested scopes. |
| [`shadowed-loop-variable`](cases/shadowed-loop-variable/) | `\foreach \i` inside `\foreach \i`, `\i` used again after the inner loop | Shadowing is allowed, as in TikZ. The inner value hides the outer one until the inner loop ends. |
| [`foreach-decimal-bound`](cases/foreach-decimal-bound/) | `\foreach \i in {0.5,...,3}` | Decimal bounds are allowed, as in TikZ. The step is 1: 0.5, 1.5, 2.5. |
| [`foreach-with-node`](cases/foreach-with-node/) | `\draw (A) -- (\i, 1);` in a loop | A node declared outside the loop is visible inside it. |
| [`one-line-program`](cases/one-line-program/) | The reference program on one line | Line breaks are not needed between statements. |
| [`extra-whitespace`](cases/extra-whitespace/) | Tabs, blank lines, and spaces around every token | Whitespace between tokens is ignored. |
| [`percent-comment`](cases/percent-comment/) | `%` comments on their own line, after a statement, and before the picture | `%` starts a comment that runs to the end of the line. |
| [`crlf-line-endings`](cases/crlf-line-endings/) | The reference program with `\r\n` line endings | Windows line endings lex like `\n`. |
| [`cr-line-endings`](cases/cr-line-endings/) | The reference program with `\r` line endings only | Old Mac line endings lex like `\n`, and line numbers still count up. |
| [`mixed-line-endings`](cases/mixed-line-endings/) | `\n`, `\r\n` and `\r` in one source | Each kind of line ending counts as one line. |
| [`cr-inside-statement`](cases/cr-inside-statement/) | `\draw (0,0)\r-- (1,1);` | A `\r` between tokens is whitespace. |
| [`no-trailing-newline`](cases/no-trailing-newline/) | The last line ends without a line ending | The end of input does not need a line ending. |
| [`utf8-bom`](cases/utf8-bom/) | The reference program in UTF-8 with a BOM (`EF BB BF`) | The BOM is dropped and is not lexed as a character. |
| [`empty-picture`](cases/empty-picture/) | `\begin{tikzpicture}\end{tikzpicture}` | A picture with no statements is valid and draws nothing. |
| [`empty-picture-multiline`](cases/empty-picture-multiline/) | `\begin{tikzpicture}`, a blank line, `\end{tikzpicture}` | Whitespace inside an empty picture is also valid. |

### Errors before lexing

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`empty-source`](cases/empty-source/) | An empty file | `IO004` | An empty source is rejected before lexing. |
| [`whitespace-only-source`](cases/whitespace-only-source/) | Spaces, tabs, and newlines only | `IO004` | Whitespace only is treated as empty. |
| [`newline-only-source`](cases/newline-only-source/) | A single `\n` | `IO004` | A single line break is treated as empty. |
| [`undecodable-bytes`](cases/undecodable-bytes/) | The reference program with a `FF` byte in a statement | `IO002` | Bytes that are not valid UTF-8. |
| [`utf16le-bom`](cases/utf16le-bom/) | The reference program in UTF-16 LE with a BOM (`FF FE`) | `IO002` | Only UTF-8 is accepted; UTF-16 (the Windows Notepad "Unicode" format) is rejected. |
| [`utf16be-bom`](cases/utf16be-bom/) | The reference program in UTF-16 BE with a BOM (`FE FF`) | `IO002` | UTF-16 BE is rejected too. |
| [`cp949-non-ascii`](cases/cp949-non-ascii/) | `\node (가) at (0,0) {};` saved as CP949 | `IO002` | A CP949 file with Korean text is not valid UTF-8. |

## 3. Undecided / notes

- The checks before lexing run in front of the Python package, separately in two places: in `web-be` when it handles a request, and in the CLI. The package itself does not run them. Their codes (`IO002`, `IO004`) are in [docs/errors.md](../../errors.md).
- An empty picture (the wrapper with nothing inside) is valid.
- The `\begin{tikzpicture}` ... `\end{tikzpicture}` wrapper is required. A source without it is a parser case (`missing-begin` in [02-parser](../02-parser/README.md)).
- There is no limit on the source size.
- Source files must be UTF-8. A UTF-8 BOM at the start is dropped (`utf8-bom`). Any other encoding, such as UTF-16 or CP949, is an error before lexing (`IO002`). A UTF-8 file with non-ASCII characters outside comments is a lexer case (`non-ascii-letter` in [01-lexer](../01-lexer/README.md)).
- The CLI checks the encoding when it reads the file. The web page always sends a UTF-8 JSON string, so `web-be` only checks for an empty source. Because these checks are outside the package, the errors before lexing and the encoding cases are tested through the CLI (or `web-be`), not by calling the package directly.
- UTF-16 without a BOM can still be valid UTF-8 (ASCII text with NUL bytes between the letters). The lexer then reports the NUL bytes as `LEX004`.
