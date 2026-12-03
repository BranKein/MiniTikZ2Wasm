# 6. Browser execution

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/06-browser-execution.md](../../compiler-steps/06-browser-execution.md).

- Status: Draft
- Previous step: Wasm code generation
- Next step: None (final)

## 1. What it covers

The errors the browser reports while running the module. Most of them (decode, link, missing export) are internal and a source cannot cause them. The cases below are runtime errors that a source can cause only if runtime guards are added, so all of them are conditional.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A case name without a link is planned and has no folder yet. Error codes are the ones in [docs/errors.md](../../errors.md); codes marked *planned* there are not reported by the implementation yet.

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| `loop-divide-by-zero` (conditional) | `\foreach \i in {1,...,3}` with `{1/(\i-2)}` | `RUN001` | A denominator that becomes zero only at `\i = 2`. |
| `loop-sqrt-negative` (conditional) | `\foreach \i in {1,...,3}` with `{sqrt(\i-2)}` | `RUN002` | A `sqrt` argument that becomes negative only at `\i = 1`. |
| `loop-divide-by-zero-in-range` (conditional) | Nested loops with `\foreach \j in {1,...,{6/(\i-1)}}` | `RUN001` | A zero denominator in an inner range bound. |

## 3. Undecided

- Whether runtime guards exist at all. Without them, Wasm `f64` division by zero gives infinity or NaN and draws nothing visible, and these cases become valid programs or are dropped.
- How a runtime error is checked in a test (the node test of `web-fe` or a browser run), since this step has no backend API.

## 4. Notes

- The other errors of this step (decode, link, missing export) are internal and have no case.
