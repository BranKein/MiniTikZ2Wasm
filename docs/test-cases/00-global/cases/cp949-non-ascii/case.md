# cp949-non-ascii

- Kind: error before lexing
- What it checks: Only UTF-8 is accepted. A CP949 file with Korean text is not valid UTF-8 and is rejected.
- Expected error code: `IO002`
- Use as a demo example button: no

The input is `\node (가) at (0,0) {};` saved as CP949. The letter 가 is stored as the bytes `B0 A1`, which are not valid UTF-8.
