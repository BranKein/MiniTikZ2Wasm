# 1. Lexer

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/01-lexer.md](../../compiler-steps/01-lexer.md).

- Status: Draft
- Previous step: None (raw source)
- Next step: Parser

## 1. What it covers

The error cases the lexer reports: characters that are not part of any token, a backslash without a name, malformed numbers, and control characters. Input that lexes fine but breaks the grammar, such as `\circle`, `---` or `- `, is a parser case.

## 2. Cases

Cases follow "Case structure" in [../README.md](../README.md). A linked case name has a folder. A case name without a link is planned and has no folder yet. Error codes are provisional. "Conditional" marks a case whose expected result depends on a rule that is not decided yet.

| Case | Key input | Expected code | What it checks |
|---|---|---|---|
| [`unexpected-character`](cases/unexpected-character/) | `\draw (0,0) -- (1,0) @;` | `UNEXPECTED_CHARACTER` | An unrecognized ASCII character after a path. |
| [`unexpected-char-in-coordinate`](cases/unexpected-char-in-coordinate/) | `\draw (0,0) -- (1,#);` | `UNEXPECTED_CHARACTER` | An unrecognized character inside a coordinate. |
| [`unexpected-char-in-foreach`](cases/unexpected-char-in-foreach/) | `@` inside a `\foreach` body | `UNEXPECTED_CHARACTER` | An unrecognized character in a nested block. |
| [`non-ascii-letter`](cases/non-ascii-letter/) | `\node (가) at (0,0) {};` | `UNEXPECTED_CHARACTER` | A non-ASCII letter in a node name. |
| [`emoji`](cases/emoji/) | `\draw (0,0) -- (1,1); 🙂` | `UNEXPECTED_CHARACTER` | A multi-byte character; checks that its column is counted in characters. |
| [`missing-command-name`](cases/missing-command-name/) | `\ draw (0,0) -- (1,0);` | `MISSING_COMMAND_NAME` | A backslash followed by a space. |
| `backslash-digit` | `\draw (\1, 0) -- (1,0);` | `MISSING_COMMAND_NAME` | A backslash followed by a digit. |
| `backslash-at-end` | The source ends with `\` | `MISSING_COMMAND_NAME` | A backslash at end of input. |
| [`invalid-number-two-dots`](cases/invalid-number-two-dots/) | `\draw (12.3.4, 0) -- (1,0);` | `INVALID_NUMBER` | A number with two decimal points. |
| `number-trailing-dot` (conditional) | `\draw (1., 0) -- (2,0);` | `INVALID_NUMBER` | A number ending in `.`, if that form is not allowed. |
| `number-leading-dot` (conditional) | `\draw (.5, 0) -- (1,0);` | `INVALID_NUMBER` | A number starting with `.`, if that form is not allowed. |
| [`range-two-dots`](cases/range-two-dots/) | `\foreach \i in {1,..,3}` | `UNEXPECTED_CHARACTER` | `..` is not a token. Only `...` is a range token. |
| `percent-comment` (conditional) | `% comment` on its own line | `UNEXPECTED_CHARACTER` | A TikZ-style comment, if comments are not supported. |
| [`cp949-non-ascii`](cases/cp949-non-ascii/) | `\node (가) at (0,0) {};` saved as CP949 | `UNEXPECTED_CHARACTER` | A CP949 file decodes, and the lexer reports the Korean letter at the right column. |
| [`control-char-nul`](cases/control-char-nul/) | A NUL byte (U+0000) in a statement | `INVALID_CONTROL_CHARACTER` | The NUL character. |
| [`control-char-escape`](cases/control-char-escape/) | An ESC byte (U+001B) in a statement | `INVALID_CONTROL_CHARACTER` | Another control character. Tab, `\n` and `\r` stay valid. |
| [`multiple-lexical-errors`](cases/multiple-lexical-errors/) | `@` on line 2 and `#` on line 4 | `UNEXPECTED_CHARACTER` ×2 | Recovery: the lexer reports both errors, not only the first. |
| [`mixed-lexical-errors`](cases/mixed-lexical-errors/) | `@` and `12.3.4` in one source | `UNEXPECTED_CHARACTER`, `INVALID_NUMBER` | Different lexical errors in one source. |

## 3. Undecided

- The number format: whether `1.` and `.5` are valid numbers (`number-trailing-dot`, `number-leading-dot`).
- Whether `%` comments are supported (`percent-comment`).
- Whether a backslash followed by a digit is `MISSING_COMMAND_NAME` or a separate code (`backslash-digit`).

## 4. Notes

- Input that lexes fine but breaks the grammar, such as `\circle`, `---` or `- `, is a [02-parser](../02-parser/README.md) case.
- Non-ASCII characters in a file that decodes (such as `cp949-non-ascii`) are lexer errors. Bytes that no encoding decodes are an error before lexing in [00-global](../00-global/README.md).
