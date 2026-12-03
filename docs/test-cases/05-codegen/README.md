# 5. Wasm code generation

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/05-codegen.md](../../compiler-steps/05-codegen.md).

- Status: Draft
- Previous step: Semantic analysis
- Next step: Browser execution

## 1. What it covers

Nothing yet. The errors of this step are internal: a missing Wasm translation, a missing binding, or an encoder failure. A source that passes semantic analysis cannot cause them, so this folder has no case.

## 2. Cases

None. Coverage of this step comes from the valid cases in [00-global](../00-global/README.md): each one must produce a module that the browser runs. These valid cases exercise code generation in particular:

- `operator-precedence`, `functions`, `nested-function-calls`: every operator and function import.
- `nested-foreach`, `foreach-negative-range`, `foreach-single-iteration`: loop control flow and locals.
- `foreach-with-node`, `nodes-only`: node positions and `fillCircle`.

## 3. Undecided

- Whether a size or count limit exists, such as a maximum number of loop iterations or Wasm locals. If one is added, add a case for it here.

## 4. Notes

- This step has no source-triggered error. The valid cases in [00-global](../00-global/README.md) cover it.
