# Compiler Step Docs (common)

This folder holds one document per compiler step: what the step does, what it takes as input and what it produces. This README contains only what is common to all steps.

The table below lists the current draft pipeline. Steps must be easy to add or change later (see the extensibility requirements in [../demo-web-design.md](../demo-web-design.md)).

## Folder structure

Make one document per step, as `docs/compiler-steps/<number>-<name>.md`. Example: `01-lexer.md`. The number is the execution order; renumber when a step is inserted. The example and test cases of each step are in [../test-cases/](../test-cases/README.md), in a folder with the same name.

```
docs/compiler-steps/
├── README.md                 # this document (common rules, step list)
├── _template.md              # format of a step description doc. Copy it
├── 01-lexer.md               # a step doc: what it does, input, output, errors, API
└── ...
```

## Doc rules

- Start a new step by copying [_template.md](_template.md). Copy its cases from [../test-cases/_template/](../test-cases/_template/) too.
- When a step doc is added, removed or renamed, also update the "Step list" table below and rename its folder in [../test-cases/](../test-cases/README.md).

## Common principles

- The five compiler stages each have a separate backend API and exchange data as JSON. Browser execution runs the generated Wasm locally.
- Each step's output must be showable as is in the per-step result box on the page.
- Even with syntax errors, skip only the offending part (record the error) and keep processing. Each step collects errors with line/column and returns them.
- If there are errors, show the error log; otherwise draw the graph.
- Each compiler diagnostic includes a `code` in the API response. [Compiler diagnostics](../errors.md)
- We must show at least 2 kinds of errors (syntax, semantic). For the course requirements, see [../project-notes.md](../project-notes.md).

## Step list

| No. | Step | Doc | Cases | Status |
|---|---|---|---|---|
| 1 | Lexer | [`01-lexer.md`](01-lexer.md) | [`01-lexer/`](../test-cases/01-lexer/cases/) | Draft |
| 2 | Parser | [`02-parser.md`](02-parser.md) | [`02-parser/`](../test-cases/02-parser/cases/) | Draft |
| 3 | AST conversion | [`03-ast.md`](03-ast.md) | [`03-ast/`](../test-cases/03-ast/cases/) | Draft |
| 4 | Semantic analysis | [`04-semantic.md`](04-semantic.md) | [`04-semantic/`](../test-cases/04-semantic/cases/) | Draft |
| 5 | Wasm code generation | [`05-codegen.md`](05-codegen.md) | [`05-codegen/`](../test-cases/05-codegen/cases/) | Draft |
| 6 | Browser execution | [`06-browser-execution.md`](06-browser-execution.md) | [`06-browser-execution/`](../test-cases/06-browser-execution/cases/) | Draft |
