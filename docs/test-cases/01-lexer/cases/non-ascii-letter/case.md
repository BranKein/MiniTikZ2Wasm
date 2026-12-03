# non-ascii-letter

- Kind: syntax error
- What it checks: A non-ASCII letter in a node name.
- Expected error code: `UNEXPECTED_CHARACTER`
- Use as a demo example button: no

(The error code is provisional. The final error codes are not decided yet.)

The input uses UTF-8. The letter 가 is stored as the bytes `EA B0 80`.
