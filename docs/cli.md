# Command line (`run.sh`)

Besides the web backend, the compiler can be run from a shell. This is the interface the course demo requires: the same command for every team, on a test file handed over on the spot.

```sh
./run.sh --phase lex   myfile.src
./run.sh --phase parse myfile.src
./run.sh --phase sema  myfile.src
./run.sh --phase ir    myfile.src --output out.wasm
```

## Phases

A phase runs every step up to its last step, each step taking the previous step's `output` (the source text for the first), and shows the last step's result.

| `--phase` | Steps run (`STEPS`) | Shown |
|---|---|---|
| `lex` | `lex` | tokens (JSON) |
| `parse` | `lex`, `parse` | parse tree (JSON) |
| `sema` | `lex`, `parse`, `ast`, `analyze` | analyzed AST and symbols (JSON) |
| `ir` | all, up to `codegen` | the Wasm binary |

There is no separate `ast` phase; the AST is built inside `sema`.

## Output

- Without `--output` (`-o`), the result goes to stdout: JSON for `lex`, `parse` and `sema`; the Wasm binary as one base64 line for `ir`.
- With `--output PATH`, the result is written to that file instead (JSON text, or the raw `.wasm` bytes for `ir`) and nothing is printed to stdout.
- Nothing else is printed (no progress or timing messages).

## Errors and exit codes

| Exit code | Meaning | Output |
|---|---|---|
| `0` | The program is valid | the result |
| `2` | The program is invalid (a step reported `errors`), or the input file cannot be read or decoded as UTF-8, or bad usage | one line per error on stderr: `line:column: kind: message` |
| `1` | The compiler itself failed (unexpected exception, or a step not implemented yet) | one `internal error: ...` line on stderr, never a traceback |

The first step that reports errors stops the run. The exact exit codes and the error format are still to be aligned with the compiler package's response format.

## How it runs

`run.sh` calls `cli/main.py` through `uv run --package mini-tikz-2-wasm`. `cli/main.py` only imports `STEPS` from the package and holds no compiler logic. Tests: `uv run --package mini-tikz-2-wasm pytest cli/tests`.
