# 1. Lexer

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/01-lexer.md](../../compiler-steps/01-lexer.md).

- Status: Draft
- Previous step: None (raw source)
- Next step: Parser

## 1. What it covers

The error cases the lexer reports: characters that are not part of any token, a backslash without a name, malformed numbers, and control characters. Input that lexes fine but breaks the grammar, such as `\circle`, `---` or `- `, is a parser case.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are the ones in [docs/errors.md](../../errors.md); codes marked *planned* there are not reported by the implementation yet.

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`unexpected-character`](cases/unexpected-character/) | `\draw (0,0) -- (1,0) @;` | `LEX005` | An unrecognized ASCII character after a path. |
| [`unexpected-char-in-coordinate`](cases/unexpected-char-in-coordinate/) | `\draw (0,0) -- (1,#);` | `LEX005` | An unrecognized character inside a coordinate. |
| [`unexpected-char-in-foreach`](cases/unexpected-char-in-foreach/) | `@` inside a `\foreach` body | `LEX005` | An unrecognized character in a nested block. |
| [`non-ascii-letter`](cases/non-ascii-letter/) | `\node (가) at (0,0) {};` | `LEX005` | A non-ASCII letter in a node name. |
| [`emoji`](cases/emoji/) | `\draw (0,0) -- (1,1); 🙂` | `LEX005` | A multi-byte character; checks that its column is counted in characters. |
| [`missing-command-name`](cases/missing-command-name/) | `\ draw (0,0) -- (1,0);` | `LEX003` | A backslash followed by a space. |
| [`backslash-digit`](cases/backslash-digit/) | `\draw (\1, 0) -- (1,0);` | `LEX003` | A backslash followed by a digit. |
| `backslash-at-end` | The source ends with `\` | `LEX003` | A backslash at end of input. |
| [`invalid-number-two-dots`](cases/invalid-number-two-dots/) | `\draw (12.3.4, 0) -- (1,0);` | `LEX002` | A number with two decimal points. |
| [`range-two-dots`](cases/range-two-dots/) | `\foreach \i in {1,..,3}` | `LEX005` | `..` is not a token. Only `...` is a range token. |
| [`cp949-non-ascii`](cases/cp949-non-ascii/) | `\node (가) at (0,0) {};` saved as CP949 | `LEX005` | A CP949 file decodes, and the lexer reports the Korean letter at the right column. |
| [`control-char-nul`](cases/control-char-nul/) | A NUL byte (U+0000) in a statement | `LEX004` | The NUL character. |
| [`control-char-escape`](cases/control-char-escape/) | An ESC byte (U+001B) in a statement | `LEX004` | Another control character. Tab, `\n` and `\r` stay valid. |
| [`multiple-lexical-errors`](cases/multiple-lexical-errors/) | `@` on line 2 and `#` on line 4 | `LEX005` ×2 | Recovery: the lexer reports both errors, not only the first. |
| [`mixed-lexical-errors`](cases/mixed-lexical-errors/) | `@` and `12.3.4` in one source | `LEX005`, `LEX002` | Different lexical errors in one source. |

## 3. Decided from the implementation

- `1.` and `.5` are valid numbers, and `%` starts a comment to the end of the line. Their cases (`number-trailing-dot`, `number-leading-dot`, `percent-comment`) are valid cases in [00-global](../00-global/README.md).
- A backslash followed by a digit is `LEX003`, like a backslash followed by a space (`backslash-digit`).

## 4. Notes

- Input that lexes fine but breaks the grammar, such as `\circle`, `---` or `- `, is a [02-parser](../02-parser/README.md) case.
- Non-ASCII characters in a file that decodes (such as `cp949-non-ascii`) are lexer errors. Bytes that no encoding decodes are an error before lexing in [00-global](../00-global/README.md).
