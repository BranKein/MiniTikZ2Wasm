# control-char-escape

- Kind: syntax error
- What it checks: Another control character. Tab, `\n` and `\r` stay valid.
- Expected error code: `INVALID_CONTROL_CHARACTER`
- Use as a demo example button: no

(The error code is provisional. The final error codes are not decided yet.)

The input contains a literal `1B `byte before the semicolon.
