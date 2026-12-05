# MiniTikZ2Wasm

A compiler-course project. It compiles **MiniTikZ** (a small subset and modified version of TikZ) into a **WebAssembly** binary that draws the figure on an HTML Canvas.

Korean version: [README.ko.md](README.ko.md)

> Status: the four compiler steps (lex → parse → semantic → codegen), the web demo and the CLI work.

## Example

```
\begin{tikzpicture}
  \node (A) at (0,0) {};
  \node (B) at (0,2) {};
  \draw (A) -- (B);
  \foreach \i in {1,...,3} {
    \draw (\i, 0) -- (\i, {1 + cos(60)});
  }
\end{tikzpicture}
```

Expected render: four vertical lines at x = 0, 1, 2, 3, with black dots at both endpoints of the line at x = 0.

![The example running in the demo: source on the left, canvas render on the right](docs/images/example-render.png)

**Live demo:** <http://minitikz.yeonhyuk.me>

## How it works

1. The user types MiniTikZ code on a web page.
2. A Python backend runs each compiler stage (lexer, parser, semantic analysis, Wasm code generation) and the page shows every stage's result.
3. The generated `.wasm` runs in the browser and draws on the canvas. Errors are reported with line and column positions.

## Repository layout

| Folder | What it is |
|---|---|
| [`mini-tikz-2-wasm/`](mini-tikz-2-wasm/README.md) | The compiler as a pure-Python package |
| [`web-be/`](web-be/README.md) | FastAPI backend: one API per compiler step; also serves the front end |
| [`web-fe/`](web-fe/README.md) | Plain HTML/CSS/JS front end (no framework, no bundler) |
| [`cli/`](docs/cli.md) | `./run.sh` command line: run the compiler from a shell (`--phase lex/parse/sema/ir`) and run the test cases (`--test`) |
| [`docs/`](docs/) | Proposal, notes, demo design, compiler step docs, test cases ([`docs/test-cases/`](docs/test-cases/README.md)) |

Details and open questions: [docs/folder-structure.md](docs/folder-structure.md).

## Getting started

Requires [uv](https://docs.astral.sh/uv/) (Python 3.11+) or Docker.

```sh
# with uv, from the repository root
uv sync --all-packages
uv run --package web-be uvicorn app.main:app --reload --port 8000 --app-dir web-be
# open http://localhost:8000

# or with Docker
docker compose up --build
```

## Command line (`run.sh`)

`./run.sh` runs the compiler from a shell through uv. Run it from the repository root (or a folder inside it). Details: [docs/cli.md](docs/cli.md).

```sh
./run.sh --phase lex   myfile.src                  # tokens (JSON)
./run.sh --phase parse myfile.src                  # parse tree (JSON)
./run.sh --phase sema  myfile.src                  # analyzed AST and symbols (JSON)
./run.sh --phase ir    myfile.src                  # Wasm binary as one base64 line
./run.sh --phase ir    myfile.src --output out.wasm
```

- A phase runs every step up to it and prints the last step's result to stdout, or to the file given with `--output` (`-o`).
- Errors go to stderr, one line each: `myfile.src:7:13: error[SEM003]: undefined node 'b'`. The run stops at the first step that reports errors. Codes: [docs/errors.md](docs/errors.md).
- Exit codes: `0` valid program, `2` the program has errors or the input or arguments are bad, `1` internal compiler failure or the output file could not be written.

## Test cases

Example and test cases live in [docs/test-cases/](docs/test-cases/README.md), one folder per step (`00-global`, `01-lexer`, `02-parser`, `03-semantic`, ...). A case is a folder with `input.txt` (raw MiniTikZ source), `expected.json` (`ok` plus the expected error codes) and `case.md` (what it checks). Valid cases and errors before lexing are in `00-global`; each step folder holds only the errors that step reports.

Run them with the test case runner:

```sh
./run.sh --test               # every step folder
./run.sh --test global        # one step folder: 00-global
./run.sh --test 03-semantic   # the number is optional: `semantic` works too
```

- Each case runs the whole pipeline up to `codegen` (stopping at the first step with errors) and compares `ok` and the error codes with `expected.json`, ignoring order. Messages, positions and the Wasm output are not compared.
- It prints `PASS` or `FAIL` per case (a failure shows expected and actual codes plus the diagnostics), then a summary.
- Exit code: `0` all pass, `1` some case fails, `2` unknown step name.
- Folders starting with `_` (such as `_template`) are skipped. New cases start from a copy of `docs/test-cases/_template/`.

### Unit tests

```sh
uv run --package mini-tikz-2-wasm pytest
uv run --package mini-tikz-2-wasm pytest cli/tests
uv run --package web-be pytest
```

## Docs

- [Project proposal](docs/project-proposal.md)
- [Project notes (course constraints)](docs/project-notes.md)
- [Demo web design](docs/demo-web-design.md)
- [Folder structure](docs/folder-structure.md)
- [Command line](docs/cli.md)
- [Compiler diagnostics](docs/errors.md)
- [Test cases](docs/test-cases/README.md)
- [Compiler steps](docs/compiler-steps/README.md) and [step proposal](docs/compiler-steps/proposal.md)

## Contributing

- Compiler logic: [@6QB6](https://github.com/6QB6). Web, backend and tests: [@BranKein](https://github.com/BranKein).
- Run the tests before every push.
- Contributor and agent rules: [AGENTS.md](AGENTS.md).
