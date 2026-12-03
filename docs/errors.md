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
| `IO002` | The source file is not valid UTF-8. |
| `IO003` | The CLI cannot write the output file. |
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

## Planned codes

The [test cases](test-cases/README.md) use these codes for errors the implementation does not report yet. They follow the same format (step prefix plus a number). Until a code is implemented, its cases fail in `./run.sh --test`.

| Code | When it is reported | Cases | Status |
|---|---|---|---|
| `IO002` (changed) | The source bytes cannot be decoded. Detection order: UTF-8 BOM, UTF-16 LE/BE BOM, UTF-8, CP949. | `undecodable-bytes` | Today `IO002` means "not valid UTF-8": UTF-16 and CP949 files fail, and a UTF-8 BOM is reported as `LEX005`. |
| `IO004` | The source is empty or contains only whitespace (checked before lexing, in the CLI and `web-be`). | `empty-source`, `whitespace-only-source`, `newline-only-source` | Not reported; an empty source compiles. |
| `SEM010` | A loop variable is declared again in a nested `\foreach` (shadowing). | `shadowed-loop-variable` | Not reported; shadowing is accepted. |
| `SEM011` | A `\foreach` range bound is not an integer. | `foreach-decimal-bound` | Not reported; decimal bounds are accepted. |
| `SEM012` | A function call does not have exactly one argument. | `function-arity` (conditional) | The parser reports `SYN001` today. |
| `SEM013` | A `\foreach` range is descending. | `foreach-descending` (conditional) | Not reported; descending ranges are accepted. |
| `RUN001` | A denominator becomes zero while the Wasm runs in the browser. | `loop-divide-by-zero`, `loop-divide-by-zero-in-range` (conditional) | Runtime errors are not designed yet. |
| `RUN002` | A `sqrt` argument becomes negative while the Wasm runs in the browser. | `loop-sqrt-negative` (conditional) | Runtime errors are not designed yet. |
