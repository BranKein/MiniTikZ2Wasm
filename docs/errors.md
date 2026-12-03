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

| Code | When it is reported |
|---|---|
| `IO001` | The CLI cannot read the source file. |
| `IO002` | The source file is not valid UTF-8 (only UTF-8 is accepted; a leading UTF-8 BOM is dropped). |
| `IO003` | The CLI cannot write the output file. |
| `IO004` | The source is empty or contains only whitespace. The CLI and `web-be` check this before lexing. |
| `LEX001` | The lexer receives a value other than source text. |
| `LEX002` | A numeric literal is malformed. |
| `LEX003` | A backslash is followed by no valid name. |
| `LEX004` | The source contains an invalid control character. |
| `LEX005` | The lexer encounters an unrecognized character. |
| `SYN001` | A statement, expression, block, or picture wrapper has an unexpected or missing token. The message identifies what the parser expected. |
| `SYN002` | The parser receives a malformed token list. |
| `SYN003` | The token list contains tokens after its end-of-input marker. |
| `SYN004` | The syntax is nested too deeply to parse. |
| `AST001` | The AST builder receives a malformed parse tree or an unexpected child or token. |
| `AST002` | A parse rule has no AST mapping. |
| `AST003` | A numeric token cannot be converted to a number. |
| `AST004` | A numeric literal is outside the finite range. |
| `AST005` | The parse tree is nested too deeply to convert. |
| `SEM001` | A node name is declared twice in the same scope. |
| `SEM002` | A loop variable has no visible declaration. |
| `SEM003` | A node reference has no visible declaration. |
| `SEM004` | A denominator evaluates to zero at compile time. |
| `SEM005` | A square-root argument evaluates to a negative number at compile time. |
| `SEM006` | A constant expression evaluates to a non-finite value. |
| `SEM007` | The AST contains an unsupported function. |
| `SEM008` | Semantic analysis receives a malformed or unsupported AST structure. |
| `SEM009` | The AST is nested too deeply to analyze. |
| `GEN001` | Code generation receives an invalid analyzed AST or malformed draw path. |
| `GEN002` | Code generation encounters a missing or duplicate binding. |
| `GEN003` | An AST node, operator, or function has no WebAssembly translation. |
| `GEN004` | The AST is nested too deeply to generate WebAssembly. |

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
