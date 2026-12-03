# utf16le-bom

- Kind: error before lexing
- What it checks: Only UTF-8 is accepted. A UTF-16 file (the Windows Notepad "Unicode" format) is rejected.
- Expected error code: `IO002`
- Use as a demo example button: no

The file starts with the BOM bytes `FF FE`, followed by the reference program in UTF-16 LE.
