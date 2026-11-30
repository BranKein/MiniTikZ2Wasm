# _example

- Kind: valid
- What it checks: the reference program passes this step (`ok: true`, no errors). The case is judged only on whether the source compiles through this step, not on the step's actual output.
- Use as a demo example button: yes

`input.txt` is the raw MiniTikZ source, as for every step. For this step, `ok: true` means the source passes all earlier steps and a Wasm module is generated.

An error case has the same `input.txt` shape and lists the expected error codes in `expected.json`. The code is checked, not the message or position:

```json
{
  "ok": false,
  "errors": [{ "code": "NO_WASM_TRANSLATION" }]
}
```

(`NO_WASM_TRANSLATION` is a provisional example. The final error codes are not decided yet.)
