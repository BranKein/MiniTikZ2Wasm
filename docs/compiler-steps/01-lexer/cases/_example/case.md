# _example

- Kind: valid
- What it checks: the reference program passes this step (`ok: true`, no errors). The case is judged only on whether the source compiles through this step, not on the step's actual output.
- Use as a demo example button: yes

`input.txt` is the raw MiniTikZ source, as for every step. For this step, `ok: true` means the whole source is split into tokens with no lexical error.

An error case has the same `input.txt` shape and lists the expected error codes in `expected.json`. The code is checked, not the message or position:

```json
{
  "ok": false,
  "errors": [{ "code": "UNEXPECTED_CHARACTER" }]
}
```

(`UNEXPECTED_CHARACTER` is a provisional example. The final error codes are not decided yet.)
