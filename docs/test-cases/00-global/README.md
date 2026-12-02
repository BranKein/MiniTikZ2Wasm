# 0. Global

> For common rules see [../README.md](../README.md).

- Status: Draft
- Previous step: None
- Next step: Lexer

This folder is not a compiler step. It has no API of its own. It holds the cases that do not belong to a single step.

## 1. What it covers

- **Valid cases.** Programs that pass the whole pipeline and draw on the Canvas. `ok: true` here means every step passes and the Wasm runs. The cases of a step folder (`01-lexer/` to `06-browser-execution/`) are error cases only.
- **Errors before lexing.** Problems with the source as a whole that are caught before the lexer runs, such as an empty source.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md): `input.txt` is the raw source, and `expected.json` is `ok` plus the expected error codes.

| Case | Kind | Description |
|---|---|---|
| [`cases/reference/`](cases/reference/) | Valid | The reference program passes the whole pipeline and draws on the Canvas. |
| [`cases/empty-source/`](cases/empty-source/) | Error before lexing | An empty source. |
| [`cases/whitespace-only-source/`](cases/whitespace-only-source/) | Error before lexing | A source with only whitespace. |

## 3. Undecided / notes

- Where the checks before lexing run (backend request handling or the first step), and the final error codes.
- Other possible cases: a source that is too large, bytes that are not valid UTF-8.
- More valid programs (more `\foreach` ranges, node names, functions) can be added here.
