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

| Code | When it is reported | Example inputs | Raised in |
|---|---|---|---|
| `IO001` | The CLI cannot read the source file. | None (not tested) | [`cli/main.py:47`](../cli/main.py#L47) |
| `IO002` | The source file is not valid UTF-8 (only UTF-8 is accepted; a leading UTF-8 BOM is dropped). | [`cp949-non-ascii`](test-cases/00-global/cases/cp949-non-ascii/input.txt), [`undecodable-bytes`](test-cases/00-global/cases/undecodable-bytes/input.txt), [`utf16be-bom`](test-cases/00-global/cases/utf16be-bom/input.txt) and 1 more | [`cli/main.py:44`](../cli/main.py#L44) |
| `IO003` | The CLI cannot write the output file. | None (not tested) | [`cli/main.py:154`](../cli/main.py#L154) |
| `IO004` | The source is empty or contains only whitespace. The CLI and `web-be` check this before lexing. | [`empty-source`](test-cases/00-global/cases/empty-source/input.txt), [`newline-only-source`](test-cases/00-global/cases/newline-only-source/input.txt), [`whitespace-only-source`](test-cases/00-global/cases/whitespace-only-source/input.txt) | [`cli/main.py:49`](../cli/main.py#L49), [`web-be/main.py:44`](../web-be/app/main.py#L44) |
| `LEX001` | The lexer receives a value other than source text. | None (not tested) | [`lexer.py:36`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L36) |
| `LEX002` | A numeric literal is malformed. | [`invalid-number-two-dots`](test-cases/01-lexer/cases/invalid-number-two-dots/input.txt), [`mixed-lexical-errors`](test-cases/01-lexer/cases/mixed-lexical-errors/input.txt) | [`lexer.py:60`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L60) |
| `LEX003` | A backslash is followed by no valid name. | [`backslash-digit`](test-cases/01-lexer/cases/backslash-digit/input.txt), [`missing-command-name`](test-cases/01-lexer/cases/missing-command-name/input.txt) | [`lexer.py:64`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L64) |
| `LEX004` | The source contains an invalid control character. | [`control-char-escape`](test-cases/01-lexer/cases/control-char-escape/input.txt), [`control-char-nul`](test-cases/01-lexer/cases/control-char-nul/input.txt) | [`lexer.py:66`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L66) |
| `LEX005` | The lexer encounters an unrecognized character. | [`emoji`](test-cases/01-lexer/cases/emoji/input.txt), [`multiple-lexical-errors`](test-cases/01-lexer/cases/multiple-lexical-errors/input.txt), [`non-ascii-letter`](test-cases/01-lexer/cases/non-ascii-letter/input.txt) and 5 more | [`lexer.py:68`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L68) |
| `SYN001` | A statement, expression, block, or picture wrapper has an unexpected or missing token. The message identifies what the parser expected. | [`adjacent-operands`](test-cases/02-parser/cases/adjacent-operands/input.txt), [`capitalized-command`](test-cases/02-parser/cases/capitalized-command/input.txt), [`content-after-end`](test-cases/02-parser/cases/content-after-end/input.txt) and 50 more | [`parser.py:49`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L49), [`parser.py:187`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L187) |
| `SYN002` | The parser receives a malformed token list. | None (not tested) | [`parser.py:254`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L254) |
| `SYN003` | The token list contains tokens after its end-of-input marker. | None (not tested) | [`parser.py:257`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L257) |
| `SYN004` | The syntax is nested too deeply to parse. | None (not tested) | [`parser.py:272`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L272) |
| `AST001` | The AST builder receives a malformed parse tree or an unexpected child or token. | None (not tested) | [`ast_builder.py:142`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L142) |
| `AST002` | A parse rule has no AST mapping. | None (not tested) | [`ast_builder.py:136`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L136) |
| `AST003` | A numeric token cannot be converted to a number. | None (not tested) | [`ast_builder.py:119`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L119) |
| `AST004` | A numeric literal is outside the finite range. | None (not tested) | [`ast_builder.py:121`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L121) |
| `AST005` | The parse tree is nested too deeply to convert. | None (not tested) | [`ast_builder.py:151`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L151) |
| `SEM001` | A node name is declared twice in the same scope. | [`duplicate-node`](test-cases/04-semantic/cases/duplicate-node/input.txt) | [`semantic.py:27`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L27) |
| `SEM002` | A loop variable has no visible declaration. | [`inner-variable-in-outer-loop`](test-cases/04-semantic/cases/inner-variable-in-outer-loop/input.txt), [`loop-variable-after-loop`](test-cases/04-semantic/cases/loop-variable-after-loop/input.txt), [`undefined-loop-variable`](test-cases/04-semantic/cases/undefined-loop-variable/input.txt) and 2 more | [`semantic.py:88`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L88) |
| `SEM003` | A node reference has no visible declaration. | [`node-declared-in-foreach`](test-cases/04-semantic/cases/node-declared-in-foreach/input.txt), [`node-name-case`](test-cases/04-semantic/cases/node-name-case/input.txt), [`node-used-before-declaration`](test-cases/04-semantic/cases/node-used-before-declaration/input.txt) and 4 more | [`semantic.py:60`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L60) |
| `SEM004` | A denominator evaluates to zero at compile time. | [`divide-by-decimal-zero`](test-cases/04-semantic/cases/divide-by-decimal-zero/input.txt), [`divide-by-function-zero`](test-cases/04-semantic/cases/divide-by-function-zero/input.txt), [`divide-by-literal-zero`](test-cases/04-semantic/cases/divide-by-literal-zero/input.txt) and 5 more | [`semantic.py:99`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L99) |
| `SEM005` | A square-root argument evaluates to a negative number at compile time. | [`sqrt-negative-expression`](test-cases/04-semantic/cases/sqrt-negative-expression/input.txt), [`sqrt-negative-literal`](test-cases/04-semantic/cases/sqrt-negative-literal/input.txt) | [`semantic.py:112`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L112) |
| `SEM006` | A constant expression evaluates to a non-finite value. | [`constant-overflow`](test-cases/04-semantic/cases/constant-overflow/input.txt) | [`semantic.py:74`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L74) |
| `SEM007` | The AST contains an unsupported function. | None (not tested) | [`semantic.py:106`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L106) |
| `SEM008` | Semantic analysis receives a malformed or unsupported AST structure. | None (not tested) | [`semantic.py:34`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L34), [`semantic.py:117`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L117) |
| `SEM009` | The AST is nested too deeply to analyze. | None (not tested) | [`semantic.py:134`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L134) |
| `GEN001` | Code generation receives an invalid analyzed AST or malformed draw path. | None (not tested) | [`codegen.py:238`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L238) |
| `GEN002` | Code generation encounters a missing or duplicate binding. | None (not tested) | [`codegen.py:86`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L86) |
| `GEN003` | An AST node, operator, or function has no WebAssembly translation. | None (not tested) | [`codegen.py:103`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L103) |
| `GEN004` | The AST is nested too deeply to generate WebAssembly. | None (not tested) | [`codegen.py:247`](../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L247) |

## Other error messages

| Where | Condition | How it is reported |
|---|---|---|
| CLI | Invalid arguments or an unknown step passed to `--test`. | A usage or unknown-step message on stderr, with exit code `2`. |
| CLI | A compiler step is unimplemented or raises an unexpected exception. | In `--phase` mode, an `internal error: ...` message on stderr, with exit code `1`. In `--test` mode, the affected case reports `FAIL` and the run continues. |
| Step API | A compiler step is unimplemented. | HTTP 501 with an `error` message. |
| Web editor | A step request fails or its response cannot be read as JSON. | The editor shows the HTTP status or the error message from the server or browser. |
| Web editor | The browser cannot instantiate the generated Wasm or an exception occurs during `draw()`. | The editor shows the browser exception message in the error panel. |
