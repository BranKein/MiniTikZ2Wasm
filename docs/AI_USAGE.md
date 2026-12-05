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

- By hand: the test cases in [`docs/test-cases/`](test-cases/README.md) (`input.txt`, `expected.json`, `case.md`) and manual checks of every step in the web page. `TODO`: say which cases you wrote yourself and which the AI drafted.
- Generated: `web-fe/js/cases.js` is generated from the test-case folders by `web-fe/scripts/build_cases.py`. `TODO`: list any AI-generated tests.
- Runners: `./run.sh --test` runs every case through the pipeline and compares `ok` and the error codes. `pytest` covers the compiler package, the CLI and the backend API.

### 5. Files I can explain line by line

`TODO`: pick two. Candidates from my area:

- `web-fe/js/visualizers.js`
- `web-be/app/main.py`
- `cli/main.py`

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
