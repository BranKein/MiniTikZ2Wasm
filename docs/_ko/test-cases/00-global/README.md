# 0. 전역

> 공통 규칙은 [../README.md](../README.md)를 본다.

- 상태: 초안
- 이전 단계: 없음
- 다음 단계: 렉서

이 폴더는 컴파일러 단계가 아니다. 자체 API도 없다. 한 단계에 속하지 않는 케이스를 모아 둔다.

## 1. 다루는 것

- **정상 케이스.** 전체 파이프라인을 통과하고 Canvas에 그려지는 프로그램. 여기서 `ok: true`는 모든 단계를 통과하고 Wasm이 실행된다는 뜻이다. 단계 폴더(`01-lexer/`~`06-browser-execution/`)의 케이스는 에러 케이스만 둔다.
- **렉싱 전 에러.** 소스 전체에 대한 문제 중 렉서가 돌기 전에 잡히는 것. 예: 빈 소스.

## 2. 케이스

케이스는 [../README.md](../README.md)의 "케이스 구조"를 따른다. `input.txt`는 원본 소스이고, `expected.json`은 `ok`와 기대 에러 코드다.

링크가 있는 케이스 이름은 폴더가 있다. 링크가 없는 케이스 이름은 계획만 있고 아직 폴더가 없다. 에러 코드는 [docs/errors.md](../../errors.md)의 코드다. 거기서 *계획*으로 표시한 코드는 아직 구현이 내지 않는다.

### 정상 케이스

정상 케이스는 모두 `{ "ok": true, "errors": [] }`를 기대한다.

| 케이스 | 핵심 입력 | 확인하는 것 |
|---|---|---|
| [`reference`](cases/reference/) | 기준 프로그램 | 노드, 노드 사이 선, `cos`를 쓰는 `\foreach`가 함께 동작한다. |
| [`single-line`](cases/single-line/) | `\draw (0,0) -- (1,1);` | 가장 작은 그림: 직선 하나. |
| [`polyline`](cases/polyline/) | `\draw (0,0) -- (1,0) -- (1,1) -- (0,0);` | 점이 둘보다 많은 경로. |
| [`nodes-only`](cases/nodes-only/) | `\node` 선언 둘, `\draw` 없음 | 노드만으로 점이 그려진다. |
| [`node-and-coordinate`](cases/node-and-coordinate/) | `\draw (A) -- (2,1);` | 노드 이름과 좌표를 섞은 경로. |
| [`negative-coordinates`](cases/negative-coordinates/) | `\draw (-1,-2) -- (-3,0);` | 좌표의 단항 마이너스. |
| [`decimal-numbers`](cases/decimal-numbers/) | `\draw (0.5,1.25) -- (2.75,0);` | 소수 리터럴. |
| [`number-trailing-dot`](cases/number-trailing-dot/) | `\draw (1., 0) -- (2,0);` | 숫자는 `.`로 끝나도 된다(`1.`). |
| [`number-leading-dot`](cases/number-leading-dot/) | `\draw (.5, 0) -- (1,0);` | 숫자는 `.`로 시작해도 된다(`.5`). |
| [`operator-precedence`](cases/operator-precedence/) | `({1+2*3}, {(4-1)/2})` | `*`, `/`가 `+`, `-`보다 먼저 묶이고, 괄호가 묶음을 바꾼다. |
| [`functions`](cases/functions/) | `({sin(30)}, {cos(60)})`, `{sqrt(2)}` | 좌표 안의 세 함수 모두. |
| [`nested-function-calls`](cases/nested-function-calls/) | `{sqrt(1 + sin(30))}` | 함수 인자 안의 함수 호출. |
| [`nonzero-division`](cases/nonzero-division/) | `({1/2}, {3/(2-1)})` | 0이 아닌 상수로 나누기는 0 나누기로 보고하지 않는다. |
| [`sqrt-zero`](cases/sqrt-zero/) | `{sqrt(0)}` | `sqrt`의 경계값 0을 받아들인다. |
| [`foreach-expressions`](cases/foreach-expressions/) | `\draw (\i, 0) -- ({\i*2}, {sin(\i*30)});` | 산술식과 함수 인자 안의 루프 변수. |
| [`foreach-single-iteration`](cases/foreach-single-iteration/) | `\foreach \i in {2,...,2}` | 양 끝이 같은 범위는 한 번 돈다. |
| [`foreach-empty-body`](cases/foreach-empty-body/) | `\foreach \i in {1,...,3} { }` | 문장 없는 루프 본문은 정상이고 아무것도 그리지 않는다. |
| [`foreach-negative-range`](cases/foreach-negative-range/) | `\foreach \i in {-2,...,2}` | 음수로 시작하는 범위. |
| [`foreach-descending`](cases/foreach-descending/) | `\foreach \i in {3,...,1}` | 내림차순 범위도 정상이다. |
| [`nested-foreach`](cases/nested-foreach/) | `\foreach \i` 안에 `\foreach \j` | 중첩 스코프의 루프 변수 둘. |
| [`shadowed-loop-variable`](cases/shadowed-loop-variable/) | `\foreach \i` 안의 `\foreach \i`, 안쪽 루프 뒤에서 `\i`를 다시 씀 | TikZ처럼 가리기를 허용한다. 안쪽 루프가 끝날 때까지 안쪽 값이 바깥 값을 가린다. |
| [`foreach-decimal-bound`](cases/foreach-decimal-bound/) | `\foreach \i in {0.5,...,3}` | TikZ처럼 소수 경계를 허용한다. 간격은 1: 0.5, 1.5, 2.5. |
| [`foreach-with-node`](cases/foreach-with-node/) | 루프 안의 `\draw (A) -- (\i, 1);` | 루프 밖에서 선언한 노드가 루프 안에서 보인다. |
| [`one-line-program`](cases/one-line-program/) | 기준 프로그램을 한 줄로 | 문장 사이에 줄바꿈이 없어도 된다. |
| [`extra-whitespace`](cases/extra-whitespace/) | 모든 토큰 주변의 탭, 빈 줄, 공백 | 토큰 사이 공백은 무시한다. |
| [`percent-comment`](cases/percent-comment/) | 한 줄짜리, 문장 뒤, 그림 앞의 `%` 주석 | `%`는 줄 끝까지 가는 주석을 시작한다. |
| [`crlf-line-endings`](cases/crlf-line-endings/) | `\r\n` 줄끝을 쓴 기준 프로그램 | Windows 줄끝을 `\n`처럼 렉싱한다. |
| [`cr-line-endings`](cases/cr-line-endings/) | `\r` 줄끝만 쓴 기준 프로그램 | 옛 Mac 줄끝을 `\n`처럼 렉싱하고, 줄 번호도 늘어난다. |
| [`mixed-line-endings`](cases/mixed-line-endings/) | 한 소스 안의 `\n`, `\r\n`, `\r` | 줄끝 종류마다 한 줄로 센다. |
| [`cr-inside-statement`](cases/cr-inside-statement/) | `\draw (0,0)\r-- (1,1);` | 토큰 사이의 `\r`은 공백이다. |
| [`no-trailing-newline`](cases/no-trailing-newline/) | 마지막 줄이 줄끝 없이 끝남 | 입력 끝에 줄끝이 없어도 된다. |
| [`utf8-bom`](cases/utf8-bom/) | BOM(`EF BB BF`)이 붙은 UTF-8 기준 프로그램 | BOM을 떼고, 문자로 렉싱하지 않는다. |
| [`empty-picture`](cases/empty-picture/) | `\begin{tikzpicture}\end{tikzpicture}` | 문장 없는 그림이 정상이고 아무것도 그리지 않는다. |
| [`empty-picture-multiline`](cases/empty-picture-multiline/) | `\begin{tikzpicture}`, 빈 줄, `\end{tikzpicture}` | 빈 그림 안에 공백이 있어도 정상이다. |

### 렉싱 전 에러

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`empty-source`](cases/empty-source/) | 빈 파일 | `IO004` | 빈 소스를 렉싱 전에 거부한다. |
| [`whitespace-only-source`](cases/whitespace-only-source/) | 공백, 탭, 줄바꿈만 | `IO004` | 공백만 있으면 빈 소스로 본다. |
| [`newline-only-source`](cases/newline-only-source/) | `\n` 하나 | `IO004` | 줄바꿈 하나만 있으면 빈 소스로 본다. |
| [`undecodable-bytes`](cases/undecodable-bytes/) | 문장 안에 `FF` 바이트가 든 기준 프로그램 | `IO002` | 올바른 UTF-8이 아닌 바이트. |
| [`utf16le-bom`](cases/utf16le-bom/) | BOM(`FF FE`)이 붙은 UTF-16 LE 기준 프로그램 | `IO002` | UTF-8만 받는다. UTF-16(Windows 메모장의 "유니코드" 형식)은 거부한다. |
| [`utf16be-bom`](cases/utf16be-bom/) | BOM(`FE FF`)이 붙은 UTF-16 BE 기준 프로그램 | `IO002` | UTF-16 BE도 거부한다. |
| [`cp949-non-ascii`](cases/cp949-non-ascii/) | CP949로 저장한 `\node (가) at (0,0) {};` | `IO002` | 한글이 든 CP949 파일은 올바른 UTF-8이 아니다. |

## 3. 미정 / 메모

- 렉싱 전 검사는 Python 패키지 앞단에서, 두 곳에서 각각 돌린다: 요청을 처리하는 `web-be`와 CLI. 패키지 자체는 이 검사를 하지 않는다. 코드(`IO002`, `IO004`)는 [docs/errors.md](../../errors.md)에 있다.
- 빈 그림(래퍼 안에 아무것도 없는 것)은 정상이다.
- `\begin{tikzpicture}` ... `\end{tikzpicture}` 래퍼는 필수다. 래퍼 없는 소스는 파서 케이스다([02-parser](../02-parser/README.md)의 `missing-begin`).
- 소스 크기 제한은 두지 않는다.
- 소스 파일은 UTF-8이어야 한다. 맨 앞의 UTF-8 BOM은 떼고 읽는다(`utf8-bom`). UTF-16, CP949 같은 다른 인코딩은 렉싱 전 에러다(`IO002`). UTF-8 파일에서 주석 밖에 비ASCII 문자가 있으면 렉서 케이스다([01-lexer](../01-lexer/README.md)의 `non-ascii-letter`).
- 인코딩 검사는 CLI가 파일을 읽을 때 한다. 웹 페이지는 항상 UTF-8 JSON 문자열을 보내므로 `web-be`는 빈 소스만 검사한다. 이 검사들이 패키지 밖에 있으므로, 렉싱 전 에러와 인코딩 케이스는 패키지를 직접 부르지 않고 CLI(또는 `web-be`)를 거쳐 테스트한다.
- BOM 없는 UTF-16은 올바른 UTF-8일 수도 있다(글자 사이에 NUL 바이트가 낀 ASCII). 그러면 렉서가 NUL 바이트를 `LEX004`로 보고한다.
