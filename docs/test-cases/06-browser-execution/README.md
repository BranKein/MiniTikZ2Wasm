# 6. Browser execution

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/06-browser-execution.md](../../compiler-steps/06-browser-execution.md).

- Status: Draft
- Previous step: Wasm code generation
- Next step: None (final)

## 1. What it covers

The errors the browser reports while running the module. Most of them (decode, link, missing export) are internal and a source cannot cause them. The runtime errors below can be caused by a source, but they are **not tested**: this step has no case folders, and `./run.sh --test` checks only up to compilation.

## 2. Runtime errors (not tested)

A division by zero or a negative `sqrt` argument whose value depends on a loop variable is a runtime error. Semantic analysis checks only constant expressions (`SEM004`, `SEM005`), so these sources compile. Their codes are in [docs/errors.md](../../errors.md).

| Example | Key input | Code | What happens |
|---|---|---|---|
| `loop-divide-by-zero` | `\foreach \i in {1,...,3}` with `{1/(\i-2)}` | `RUN001` | A denominator that becomes zero only at `\i = 2`. |
| `loop-sqrt-negative` | `\foreach \i in {1,...,3}` with `{sqrt(\i-2)}` | `RUN002` | A `sqrt` argument that becomes negative only at `\i = 1`. |
| `loop-divide-by-zero-in-range` | Nested loops with `\foreach \j in {1,...,{6/(\i-1)}}` | `RUN001` | A zero denominator in an inner range bound. |

## 3. Undecided

- How the generated code reports a runtime error. Without a guard, Wasm `f64` division by zero gives infinity or NaN, and the Canvas skips that segment.

## 4. Notes

- The other errors of this step (decode, link, missing export) are internal and have no case.
