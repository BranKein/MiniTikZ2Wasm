# Command line (`run.sh`)

Besides the web backend, the compiler can be run from a shell. This is the interface the course demo requires: the same command for every team, on a test file handed over on the spot.

```sh
./run.sh --phase lex   myfile.src
./run.sh --phase parse myfile.src
./run.sh --phase sema  myfile.src
./run.sh --phase ir    myfile.src --output out.wasm
```

To run the example cases under [docs/test-cases/](test-cases/README.md) instead, see [Running the test cases](#running-the-test-cases).

## Phases

A phase runs every step up to its last step, each step taking the previous step's `output` (the source text for the first), and shows the last step's result.

| `--phase` | Steps run (`STEPS`) | Shown |
|---|---|---|
| `lex` | `lex` | tokens (JSON) |
| `parse` | `lex`, `parse` | parse tree (JSON) |
| `sema` | `lex`, `parse`, `semantic` | analyzed AST and symbols (JSON) |
| `ir` | all, up to `codegen` | the Wasm binary |

There is no separate `ast` phase; the `semantic` step builds the AST and then analyzes it.

## Output

- Without `--output` (`-o`), the result goes to stdout: JSON for `lex`, `parse` and `sema`; the Wasm binary as one base64 line for `ir`.
- With `--output PATH`, the result is written to that file instead (JSON text, or the raw `.wasm` bytes for `ir`) and nothing is printed to stdout.
- Nothing else is printed (no progress or timing messages).

## Errors and exit codes

| Exit code | Meaning | Output |
|---|---|---|
| `0` | The program is valid | the result |
| `2` | A step reported errors, the source file could not be read, or the command was used incorrectly. | Compiler and input-file errors go to stderr. Invalid arguments show usage. |
| `1` | The compiler failed internally or the output file could not be written. | An internal or file error goes to stderr. |

The first step that reports errors stops the run. The CLI prints one line per diagnostic in the form `myfile.src:7:13: error[SEM003]: undefined node 'b'`. File errors omit the source position. [Compiler diagnostics](errors.md)

## Running the test cases

```sh
./run.sh --test            # every step folder
./run.sh --test global     # one step folder: 00-global
./run.sh --test 03-semantic
```

`--test` runs the cases under [docs/test-cases/](test-cases/README.md). It takes a step folder name, with or without its number (`global` or `00-global`, `lexer`, `semantic`, ...); without a name it runs every step folder. Folders and cases whose name starts with `_` (such as `_template`) are skipped.

For each case it reads `input.txt` the same way as `--phase`, runs every step up to `codegen` (stopping at the first step with errors), and compares the result with `expected.json`: `ok` must match, and the error codes must match as a list (order ignored). Messages and positions are not compared, and the Wasm is not run.

It prints `PASS` or `FAIL` per case, with the expected and actual codes and the diagnostics for a failure, then a summary line. Exit code: `0` if every case passes, `1` if any case fails, `2` for an unknown step name.

## How it runs

`run.sh` calls `cli/main.py` through `uv run --package mini-tikz-2-wasm`. The CLI runs the package's compiler stages and formats their diagnostics. Run the CLI tests with `uv run --package mini-tikz-2-wasm pytest cli/tests`.
