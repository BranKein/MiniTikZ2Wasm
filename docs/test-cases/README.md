# Test Cases (common)

This folder holds the example and test cases of the compiler steps. The step documents are in [../compiler-steps/](../compiler-steps/README.md). This README contains only what is common to all cases.

## Folder structure

One folder per step, named like the step document: `docs/test-cases/<number>-<name>/`. Example: `01-lexer/` for [01-lexer.md](../compiler-steps/01-lexer.md).

```
docs/test-cases/
├── README.md                 # this document (case structure, rules)
├── 00-global/                # not a step: valid cases and errors before lexing
│   ├── README.md
│   └── cases/
│       └── reference/
├── _template/                # source for new step folders. Copy it
│   └── cases/
│       └── _example/         # format of one case
│           ├── input.txt
│           ├── expected.json
│           └── case.md
└── 01-lexer/                 # a step folder (example)
    └── cases/
        ├── basic/            # one case = one folder
        │   ├── input.txt
        │   ├── expected.json
        │   └── case.md
        └── unknown-char/
            └── ...
```

## Case structure

A case is both an example and a test case. One case is a folder `cases/<case name>/` holding these files.

| File | Required | Content |
|---|---|---|
| `input.txt` | yes | The raw MiniTikZ source. Every step uses the raw source as its input, never the previous step's output |
| `expected.json` | yes | Expected result of this step. A valid case is `{ "ok": true, "errors": [] }` (the whole pipeline passes). An error case is `{ "ok": false, "errors": [{ "code": "..." }] }` (the step reports these error codes) |
| `case.md` | no | Kind of case (valid, syntax error, semantic error, ...), what it checks, whether to use it as a demo example button |

The Korean copy under `docs/_ko/test-cases/` holds only the Korean `case.md` files. `input.txt` and `expected.json` do not depend on the language, so they live only in `docs/test-cases/`.

Rules:

- Case names are lowercase with `-`. E.g. `basic`, `missing-brace`, `divide-by-zero`.
- Where cases live: the `cases/` of a step folder holds only the error cases that step reports. Valid cases (the whole pipeline passes and the Wasm runs), and errors caught before the lexer runs (such as an empty source), live in [00-global/](00-global/README.md). A step without a source-triggerable error has no case.
- A case does not compare the step's actual output (tokens, trees, Wasm bytes). A valid case only checks that the whole pipeline passes and the Wasm runs. An error case only checks that the step reports the expected error codes, not the messages or positions.
- A test runs the earlier steps on the raw source first, then checks this step. An error case belongs to the step that reports the error, so the source must pass the earlier steps.
- Error codes are the codes in [docs/errors.md](../errors.md), such as `SEM003`. An error the implementation does not cover yet gets a new code there, marked *planned*, in the same format (prefix of the step plus a number).
- Keep cases readable as data, so the demo's example input buttons can be built from them.

## Running

`./run.sh --test` runs every case; `./run.sh --test <step>` (e.g. `global`, `lexer`) runs one step folder. Details: [CLI](../cli.md#running-the-test-cases).

## Doc rules

- Start a new step's cases by copying the whole [_template/](_template/) folder.
- When a step is added, removed or renamed, rename its folder here too.
