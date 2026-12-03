# undecodable-bytes

- Kind: other
- What it checks: Bytes that no supported encoding (UTF-8, UTF-16 with BOM, CP949) can decode.
- Expected error code: `INVALID_ENCODING`
- Use as a demo example button: no

The file contains one byte `FF` just before `A` in the first `\draw` endpoint.

(The error code is provisional. The final error codes are not decided yet.)
