# 1. 렉서

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/01-lexer.md](../../compiler-steps/01-lexer.md)에 있다.

- 상태: 초안
- 이전 단계: 없음 (원본 소스)
- 다음 단계: 파서

## 1. 다루는 것

렉서가 내는 에러 케이스: 어떤 토큰에도 속하지 않는 문자, 이름 없는 백슬래시, 잘못된 숫자, 제어 문자. 렉싱은 되지만 문법을 어기는 입력(`\circle`, `---`, `- ` 등)은 파서 케이스다.

## 2. 케이스

케이스는 [../README.md](../README.md)의 "케이스 구조"를 따른다. 링크가 있는 케이스 이름은 폴더가 있다. 링크가 없는 케이스 이름은 계획만 있고 아직 폴더가 없다. 에러 코드는 임시다. "조건부"는 아직 정하지 않은 규칙에 따라 기대 결과가 달라지는 케이스다.

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`unexpected-character`](cases/unexpected-character/) | `\draw (0,0) -- (1,0) @;` | `UNEXPECTED_CHARACTER` | 경로 뒤의 인식할 수 없는 ASCII 문자. |
| [`unexpected-char-in-coordinate`](cases/unexpected-char-in-coordinate/) | `\draw (0,0) -- (1,#);` | `UNEXPECTED_CHARACTER` | 좌표 안의 인식할 수 없는 문자. |
| [`unexpected-char-in-foreach`](cases/unexpected-char-in-foreach/) | `\foreach` 본문 안의 `@` | `UNEXPECTED_CHARACTER` | 중첩 블록 안의 인식할 수 없는 문자. |
| [`non-ascii-letter`](cases/non-ascii-letter/) | `\node (가) at (0,0) {};` | `UNEXPECTED_CHARACTER` | 노드 이름의 비ASCII 문자. |
| [`emoji`](cases/emoji/) | `\draw (0,0) -- (1,1); 🙂` | `UNEXPECTED_CHARACTER` | 멀티바이트 문자. 열 번호를 문자 단위로 세는지 확인한다. |
| [`missing-command-name`](cases/missing-command-name/) | `\ draw (0,0) -- (1,0);` | `MISSING_COMMAND_NAME` | 백슬래시 뒤 공백. |
| `backslash-digit` | `\draw (\1, 0) -- (1,0);` | `MISSING_COMMAND_NAME` | 백슬래시 뒤 숫자. |
| `backslash-at-end` | 소스가 `\`로 끝남 | `MISSING_COMMAND_NAME` | 입력 끝의 백슬래시. |
| [`invalid-number-two-dots`](cases/invalid-number-two-dots/) | `\draw (12.3.4, 0) -- (1,0);` | `INVALID_NUMBER` | 소수점이 둘인 숫자. |
| `number-trailing-dot` (조건부) | `\draw (1., 0) -- (2,0);` | `INVALID_NUMBER` | `.`로 끝나는 숫자. 그 형태를 허용하지 않는다면. |
| `number-leading-dot` (조건부) | `\draw (.5, 0) -- (1,0);` | `INVALID_NUMBER` | `.`로 시작하는 숫자. 그 형태를 허용하지 않는다면. |
| [`range-two-dots`](cases/range-two-dots/) | `\foreach \i in {1,..,3}` | `UNEXPECTED_CHARACTER` | `..`는 토큰이 아니다. 범위 토큰은 `...`뿐이다. |
| `percent-comment` (조건부) | 한 줄짜리 `% comment` | `UNEXPECTED_CHARACTER` | TikZ식 주석. 주석을 지원하지 않는다면. |
| [`cp949-non-ascii`](cases/cp949-non-ascii/) | CP949로 저장한 `\node (가) at (0,0) {};` | `UNEXPECTED_CHARACTER` | CP949 파일이 디코딩되고, 렉서가 한글 문자를 맞는 열에서 보고한다. |
| [`control-char-nul`](cases/control-char-nul/) | 문장 안의 NUL 바이트(U+0000) | `INVALID_CONTROL_CHARACTER` | NUL 문자. |
| [`control-char-escape`](cases/control-char-escape/) | 문장 안의 ESC 바이트(U+001B) | `INVALID_CONTROL_CHARACTER` | 다른 제어 문자. 탭, `\n`, `\r`은 정상이다. |
| [`multiple-lexical-errors`](cases/multiple-lexical-errors/) | 2번째 줄의 `@`, 4번째 줄의 `#` | `UNEXPECTED_CHARACTER` ×2 | 복구: 첫 에러만이 아니라 둘 다 보고한다. |
| [`mixed-lexical-errors`](cases/mixed-lexical-errors/) | 한 소스 안의 `@`와 `12.3.4` | `UNEXPECTED_CHARACTER`, `INVALID_NUMBER` | 한 소스 안의 서로 다른 어휘 에러. |

## 3. 미정

- 숫자 형식: `1.`과 `.5`가 정상 숫자인지(`number-trailing-dot`, `number-leading-dot`).
- `%` 주석을 지원하는지(`percent-comment`).
- 백슬래시 뒤 숫자가 `MISSING_COMMAND_NAME`인지 별도 코드인지(`backslash-digit`).

## 4. 메모

- 렉싱은 되지만 문법을 어기는 입력(`\circle`, `---`, `- ` 등)은 [02-parser](../02-parser/README.md) 케이스다.
- 디코딩은 되는 파일의 비ASCII 문자(`cp949-non-ascii` 등)는 렉서 에러다. 어떤 인코딩으로도 디코딩되지 않는 바이트는 [00-global](../00-global/README.md)의 렉싱 전 에러다.
