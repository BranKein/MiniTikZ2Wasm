# utf16be-bom

- Kind: error before lexing
- What it checks: Only UTF-8 is accepted. A UTF-16 BE file is rejected.
- Expected error code: `IO002`
- Use as a demo example button: no

The file starts with the BOM bytes `FE FF`, followed by the reference program in UTF-16 BE.
