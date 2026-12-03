# 6. Browser execution

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/06-browser-execution.md](../../compiler-steps/06-browser-execution.md).

- Status: Draft
- Previous step: Wasm code generation
- Next step: None (final)

## 1. What it covers

The errors the browser reports while running the module. They are all internal (decode, link, missing export), so a source cannot cause them, and this step has no case.

## 2. Cases

None.

## 3. Notes

- A division by zero or a negative `sqrt` argument that depends on a loop variable is not a runtime error. `\foreach` bounds are integer constants, so semantic analysis checks every iteration at compile time and reports `SEM004` or `SEM005`. Those cases (`loop-divide-by-zero`, `loop-sqrt-negative`, `loop-divide-by-zero-in-range`) are in [04-semantic](../04-semantic/README.md).
- Valid programs, which must run without errors, are in [00-global](../00-global/README.md).
