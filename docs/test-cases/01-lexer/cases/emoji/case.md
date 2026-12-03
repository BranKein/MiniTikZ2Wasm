# emoji

- Kind: syntax error
- What it checks: A multi-byte character; checks that its column is counted in characters.
- Expected error code: `UNEXPECTED_CHARACTER`
- Use as a demo example button: no

(The error code is provisional. The final error codes are not decided yet.)

The input uses UTF-8. The emoji 🙂 is stored as the bytes `F0 9F 99 82`.
