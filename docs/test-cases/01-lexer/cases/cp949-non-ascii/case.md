# cp949-non-ascii

- Kind: syntax error
- What it checks: A CP949 file decodes, and the lexer reports the Korean letter at the right column.
- Expected error code: `LEX005`
- Use as a demo example button: no

The input uses CP949. The letter 가 is stored as the bytes `B0 A1`.
