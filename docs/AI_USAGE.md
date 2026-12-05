# AI usage

Korean version: [_ko/AI_USAGE.md](_ko/AI_USAGE.md)

Each member writes their own part. Items marked `TODO` need the author's input.

## Yeonhyuk Kim (web, backend, tests)

### 1. AI tools and phases

| Tool | Phase |
|---|---|
| Claude Code | Design discussion, docs, web front end and backend, refactors (merging the AST and semantic steps), test-case review |
| Codex (through the Claude Code plugin) | Boilerplate and scaffolding, bulk code writing from detailed briefs |

### 2. Where the AI helped

The AI prepared a wide and careful set of test cases: 122 in total (30 valid, 92 error), one folder per compiler step under [`docs/test-cases/`](test-cases/README.md). It covered cases I would not have thought of, such as a UTF-8 BOM at the start of the file (`utf8-bom`), control characters and NUL, emoji and non-ASCII letters, numbers like `.5` and `5.`, a range written with two dots, division by a constant expression, and a shadowed loop variable. The BOM case, for example, exposed a real bug in the backend lex step, which I then fixed. I reviewed each case and its expected error codes.

### 3. Where the AI was wrong

The backend lex step did not handle a leading UTF-8 BOM, and some tests had gone stale and no longer matched the current behavior. A BOM test case exposed it. I fixed the backend to drop the BOM and updated the stale tests (PR #14).

When renumbering the step docs after the merge, the AI ran one `sed` command that shifted the heading numbers 5→4 and then 4→3 in the same pass, so the codegen headings ended up with the wrong number. I caught it when reviewing the diff and fixed the headings by hand. After that I asked for each rename to be applied and checked separately.

### 4. How I tested

- Choosing cases: the AI listed a long set of candidate cases for each step. I picked which ones really need to be considered and which do not, and made the decisions on the open rules (for example, the `\begin{tikzpicture}` wrapper is required, only UTF-8 is accepted, decimal `\foreach` bounds and loop-variable shadowing are allowed). The cases are in [`docs/test-cases/`](test-cases/README.md) (`input.txt`, `expected.json`, `case.md`).
- Running and filtering: I ran every case myself with `./run.sh --test` and sorted each failure into a true positive (the implementation is wrong, so fix the code) or a false positive (the case assumed a different rule, so fix the case). For example, `foreach-decimal-bound` and `shadowed-loop-variable` expected errors, but TikZ allows both and the implementation already handled them, so I changed the cases. For false negatives (a case that should fail but passes), the runner only compares `ok` and the error codes, so a valid case passes whenever it compiles, even if the drawing is wrong. I plan to render the valid cases and check the pictures by hand (tracked in `TODO.md`).
- Generated: `web-fe/js/cases.js` is generated from the test-case folders by `web-fe/scripts/build_cases.py`.
- Runners: `./run.sh --test` runs every case through the pipeline and compares `ok` and the error codes. `pytest` covers the compiler package, the CLI and the backend API.

### 5. Files I can explain line by line

- `cli/main.py`
- `mini-tikz-2-wasm/src/mini_tikz_2_wasm/errors.py`

## Teammate (compiler logic, error code draft)

### 1. AI tools and phases

`TODO`

### 2. Where the AI helped

`TODO`

### 3. Where the AI was wrong

`TODO`

### 4. How I tested

`TODO`

### 5. Files I can explain line by line

`TODO`: pick two, for example from `mini-tikz-2-wasm/src/mini_tikz_2_wasm/`.
