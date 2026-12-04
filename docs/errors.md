# Compiler diagnostics

The CLI prints one line per diagnostic to standard error with the source path and 1-based line and column numbers. [CLI usage](cli.md)

```text
myfile.src:7:13: error[SEM003]: undefined node 'b'
```

The web editor displays diagnostics without a filename.

```text
7:13: error[SEM003]: undefined node 'b'
```

Diagnostics without a source position omit the line and column. The step APIs return the diagnostic `code` alongside `kind`, `message`, `line`, and `column`.

Example inputs link to a test case's `input.txt`; the first ones listed are cases that report only that code. See [test cases](test-cases/README.md) for all cases.

| Code | When it is reported | Example inputs |
|---|---|---|
| `IO001` | The CLI cannot read the source file. | None (not tested) |
| `IO002` | The source file is not valid UTF-8 (only UTF-8 is accepted; a leading UTF-8 BOM is dropped). | [`cp949-non-ascii`](test-cases/00-global/cases/cp949-non-ascii/input.txt), [`undecodable-bytes`](test-cases/00-global/cases/undecodable-bytes/input.txt), [`utf16be-bom`](test-cases/00-global/cases/utf16be-bom/input.txt) and 1 more |
| `IO003` | The CLI cannot write the output file. | None (not tested) |
| `IO004` | The source is empty or contains only whitespace. The CLI and `web-be` check this before lexing. | [`empty-source`](test-cases/00-global/cases/empty-source/input.txt), [`newline-only-source`](test-cases/00-global/cases/newline-only-source/input.txt), [`whitespace-only-source`](test-cases/00-global/cases/whitespace-only-source/input.txt) |
| `LEX001` | The lexer receives a value other than source text. | None (not tested) |
| `LEX002` | A numeric literal is malformed. | [`invalid-number-two-dots`](test-cases/01-lexer/cases/invalid-number-two-dots/input.txt), [`mixed-lexical-errors`](test-cases/01-lexer/cases/mixed-lexical-errors/input.txt) |
| `LEX003` | A backslash is followed by no valid name. | [`backslash-digit`](test-cases/01-lexer/cases/backslash-digit/input.txt), [`missing-command-name`](test-cases/01-lexer/cases/missing-command-name/input.txt) |
| `LEX004` | The source contains an invalid control character. | [`control-char-escape`](test-cases/01-lexer/cases/control-char-escape/input.txt), [`control-char-nul`](test-cases/01-lexer/cases/control-char-nul/input.txt) |
| `LEX005` | The lexer encounters an unrecognized character. | [`emoji`](test-cases/01-lexer/cases/emoji/input.txt), [`multiple-lexical-errors`](test-cases/01-lexer/cases/multiple-lexical-errors/input.txt), [`non-ascii-letter`](test-cases/01-lexer/cases/non-ascii-letter/input.txt) and 5 more |
| `SYN001` | A statement, expression, block, or picture wrapper has an unexpected or missing token. The message identifies what the parser expected. | [`adjacent-operands`](test-cases/02-parser/cases/adjacent-operands/input.txt), [`capitalized-command`](test-cases/02-parser/cases/capitalized-command/input.txt), [`content-after-end`](test-cases/02-parser/cases/content-after-end/input.txt) and 50 more |
| `SYN002` | The parser receives a malformed token list. | None (not tested) |
| `SYN003` | The token list contains tokens after its end-of-input marker. | None (not tested) |
| `SYN004` | The syntax is nested too deeply to parse. | None (not tested) |
| `AST001` | The AST builder receives a malformed parse tree or an unexpected child or token. | None (not tested) |
| `AST002` | A parse rule has no AST mapping. | None (not tested) |
| `AST003` | A numeric token cannot be converted to a number. | None (not tested) |
| `AST004` | A numeric literal is outside the finite range. | None (not tested) |
| `AST005` | The parse tree is nested too deeply to convert. | None (not tested) |
| `SEM001` | A node name is declared twice in the same scope. | [`duplicate-node`](test-cases/04-semantic/cases/duplicate-node/input.txt) |
| `SEM002` | A loop variable has no visible declaration. | [`inner-variable-in-outer-loop`](test-cases/04-semantic/cases/inner-variable-in-outer-loop/input.txt), [`loop-variable-after-loop`](test-cases/04-semantic/cases/loop-variable-after-loop/input.txt), [`undefined-loop-variable`](test-cases/04-semantic/cases/undefined-loop-variable/input.txt) and 2 more |
| `SEM003` | A node reference has no visible declaration. | [`node-declared-in-foreach`](test-cases/04-semantic/cases/node-declared-in-foreach/input.txt), [`node-name-case`](test-cases/04-semantic/cases/node-name-case/input.txt), [`node-used-before-declaration`](test-cases/04-semantic/cases/node-used-before-declaration/input.txt) and 4 more |
| `SEM004` | A denominator evaluates to zero at compile time. | [`divide-by-decimal-zero`](test-cases/04-semantic/cases/divide-by-decimal-zero/input.txt), [`divide-by-function-zero`](test-cases/04-semantic/cases/divide-by-function-zero/input.txt), [`divide-by-literal-zero`](test-cases/04-semantic/cases/divide-by-literal-zero/input.txt) and 5 more |
| `SEM005` | A square-root argument evaluates to a negative number at compile time. | [`sqrt-negative-expression`](test-cases/04-semantic/cases/sqrt-negative-expression/input.txt), [`sqrt-negative-literal`](test-cases/04-semantic/cases/sqrt-negative-literal/input.txt) |
| `SEM006` | A constant expression evaluates to a non-finite value. | [`constant-overflow`](test-cases/04-semantic/cases/constant-overflow/input.txt) |
| `SEM007` | The AST contains an unsupported function. | None (not tested) |
| `SEM008` | Semantic analysis receives a malformed or unsupported AST structure. | None (not tested) |
| `SEM009` | The AST is nested too deeply to analyze. | None (not tested) |
| `GEN001` | Code generation receives an invalid analyzed AST or malformed draw path. | None (not tested) |
| `GEN002` | Code generation encounters a missing or duplicate binding. | None (not tested) |
| `GEN003` | An AST node, operator, or function has no WebAssembly translation. | None (not tested) |
| `GEN004` | The AST is nested too deeply to generate WebAssembly. | None (not tested) |

## Other error messages

| Where | Condition | How it is reported |
|---|---|---|
| CLI | Invalid arguments or an unknown step passed to `--test`. | A usage or unknown-step message on stderr, with exit code `2`. |
| CLI | A compiler step is unimplemented or raises an unexpected exception. | In `--phase` mode, an `internal error: ...` message on stderr, with exit code `1`. In `--test` mode, the affected case reports `FAIL` and the run continues. |
| Step API | A compiler step is unimplemented. | HTTP 501 with an `error` message. |
| Web editor | A step request fails or its response cannot be read as JSON. | The editor shows the HTTP status or the error message from the server or browser. |
| Web editor | The browser cannot instantiate the generated Wasm or an exception occurs during `draw()`. | The editor shows the browser exception message in the error panel. |

## Planned codes

These proposed codes are for invalid values detected during browser execution.

| Code | When it is reported | Cases | Status |
|---|---|---|---|
| `RUN001` | A denominator becomes zero while the Wasm runs in the browser. | None (not tested) | A runtime error. How the generated code reports it is not designed yet. |
| `RUN002` | A `sqrt` argument becomes negative while the Wasm runs in the browser. | None (not tested) | A runtime error. How the generated code reports it is not designed yet. |
