# 2. Parser

> For common rules see [README.md](README.md).

- Status: Draft
- Previous step: Lexer
- Next step: AST conversion

## 1. What it does

Build a parse tree that shows how the token stream matches the CFG.

### How it works

- Apply the CFG to the token stream. Keep grammar-rule nodes and punctuation in the parse tree so the demo can show how the source matched the grammar.
- Report unexpected tokens and premature end of input.
- Require a `\begin{tikzpicture}` and `\end{tikzpicture}` wrapper around zero or more statements.

## 2. Input

- Source: Lexer
- Format: The ordered token list and token locations produced by the lexer.

The JSON below illustrates the data shape. Token lists and trees may be excerpts, and the tree may be an excerpt.

```json
[
  {
    "kind": "DRAW",
    "text": "\\draw",
    "line": 1,
    "column": 1
  }
]
```

## 3. Output

- Format: A parse tree with grammar-rule nodes, token leaves, and source positions.
- How it is shown on screen: Parse tree.

### Output keys

The stage output is the root of the parse tree. The example shows one rule node from the tree.

| Key | Type | Contents |
|---|---|---|
| `rule` | string | Name of the CFG rule represented by this node, such as `draw`. |
| `children` | array of rule nodes or token objects | Children in source order. A grammar child uses the same rule-node fields recursively. A terminal uses the [lexer token fields](01-lexer.md#3-output). |
| `line` | integer | 1-based source line where the rule begins. |
| `column` | integer | 1-based source column where the rule begins. |

#### API response keys

The API response has the fields `output` and `errors`. The JSON example shows only the value inside `output`.

| Key | Type | Contents |
|---|---|---|
| `output` | stage output or `null` | Stage data with the shape shown in the example. It can contain a recovered result. Use `null` when the stage has no result to return. |
| `errors` | array of diagnostic objects | Diagnostics produced by this stage. An empty array means the stage produced none. |
| `errors[].kind` | string | Diagnostic category. |
| `errors[].message` | string | Diagnostic message shown to the user. |
| `errors[].line`, `errors[].column` | integers or `null` | 1-based source line and column. Both are `null` when the diagnostic has no source location. |

```json
{
  "rule": "draw",
  "children": [
    {
      "kind": "DRAW",
      "text": "\\draw",
      "line": 1,
      "column": 1
    }
  ],
  "line": 1,
  "column": 1
}
```

### Shape of the output

For `\node (A) at (0,0) {};` the tree is (token leaves omitted):

```text
program
 ├ begin_picture
 ├ node
 │  └ coordinate → expression → product → number   (x)
 │                expression → product → number   (y)
 └ end_picture
```

- Punctuation tokens (`(`, `,`, `;`, braces) stay in `children` as token leaves.
- Operator precedence is expressed by rule nesting (`expression` → `product` → `number`, `variable`, `group`, ...), so even a single number is several nodes deep. The next step flattens this into an AST.
- With syntax errors the stage still returns a partial tree of the valid statements, together with `SYN` diagnostics.

## 4. Errors

| Kind | Condition | Example message | Position info |
|---|---|---|---|
| Syntax | An unknown command or a token where a statement should begin. | `expected a MiniTikZ statement` | The unexpected token. |
| Syntax | A statement is missing its terminating semicolon. | `expected ';' after draw statement` | The next token or end of input. |
| Syntax | An opening or closing parenthesis or brace is missing, unmatched, or in the wrong order. | `expected '}' to close foreach body` | The unexpected token or end of input. |
| Syntax | A coordinate is missing a component, a separating comma, or has an extra component. | `expected ',' between coordinate components` | The first unexpected token or end of input. |
| Syntax | A draw path is missing its `--` separator or a point after it. | `expected a path point after '--'` | The next token or end of input. |
| Syntax | A node declaration is missing a name, `at`, or its position. | `expected 'at' after node name` | The next token or end of input. |
| Syntax | A foreach header is missing its variable, `in`, range punctuation, or a range endpoint. | `expected a range endpoint after '...'` | The next token or end of input. |
| Syntax | A foreach header is missing its opening body brace. | `expected '{' to start foreach body` | The next token or end of input. |
| Syntax | An arithmetic operator is missing an operand, or adjacent operands are missing an operator. | `expected an expression after '+'` | The next token or end of input. |
| Syntax | A function call has misplaced punctuation or a missing argument required by the grammar. | `expected a function argument` | The unexpected token or end of input. |
| Syntax | The picture wrapper is missing, mismatched, or followed by extra input. | `expected \begin{tikzpicture}` | The unexpected token or end of input. |

The final CFG determines which constructs are accepted and which tokens terminate recovery.

- Recovery on error: Resume at a statement or block boundary where possible. Respect nesting when looking for a closing delimiter. Stop at end of input.
- Output shape when there are errors: Return a partial parse tree with the valid statements and the syntax diagnostics.

## 5. API

- Endpoint: `POST /api/parse`
- Request body: `{ "input": ... }`, where `input` is the lexer's `output` (the token list).
- Response body: `{ "output": ..., "errors": [...] }`, with `output` and `errors` as described in "API response keys" and "Errors". If the step is not implemented yet, the server answers HTTP 501 with `{ "error": "..." }`.

## 6. Examples and test cases

The cases in [cases/](../test-cases/02-parser/cases/) are error cases of this step: the raw MiniTikZ source as input, and the error codes this step is expected to report. Valid cases and errors before lexing are in [00-global](../test-cases/00-global/README.md). See "Case structure" in [../test-cases/README.md](../test-cases/README.md).

| Case | Kind | Description |
|---|---|---|
| [`cases/_example/`](../test-cases/02-parser/cases/_example/) | Syntax error | A draw statement without its semicolon. |

## 7. Undecided / notes

- The CFG is implemented. The parse-tree schema above matches the implementation.
