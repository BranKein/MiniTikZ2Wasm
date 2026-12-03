# cp949-non-ascii

- Kind: syntax error
- What it checks: A CP949 file decodes, and the lexer reports the Korean letter at the right column.
- Expected error code: `UNEXPECTED_CHARACTER`
- Use as a demo example button: no

(The error code is provisional. The final error codes are not decided yet.)

The input uses CP949. The letter 가 is stored as the bytes `B0 A1`.
