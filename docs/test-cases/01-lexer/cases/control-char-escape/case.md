# control-char-escape

- Kind: syntax error
- What it checks: Another control character. Tab, `\n` and `\r` stay valid.
- Expected error code: `LEX004`
- Use as a demo example button: no

The input contains a literal `1B `byte before the semicolon.
