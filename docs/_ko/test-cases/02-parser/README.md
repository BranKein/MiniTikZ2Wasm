# 2. 파서

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/02-parser.md](../../compiler-steps/02-parser.md)에 있다.

- 상태: 초안
- 이전 단계: 렉서
- 다음 단계: AST 변환

## 1. 다루는 것

파서가 내는 에러 케이스. 여기의 소스는 모두 렉싱 에러 없이 문법만 어긴다: 모르는 명령, 빠진 구두점, 잘못된 좌표, 경로, 노드 선언, `\foreach` 헤더, 식, 그림 래퍼.

## 2. 케이스

케이스는 [../README.md](../README.md)의 "케이스 구조"를 따른다. 링크가 있는 케이스 이름은 폴더가 있다. 링크가 없는 케이스 이름은 계획만 있고 아직 폴더가 없다. 에러 코드는 임시다. "조건부"는 아직 정하지 않은 규칙에 따라 기대 결과가 달라지는 케이스다.

### 문장

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`missing-semicolon`](cases/missing-semicolon/) | `\draw (0,0) -- (1,0)` 다음 `\end{tikzpicture}` | `EXPECTED_SEMICOLON` | `;` 없는 draw 문장. |
| [`missing-semicolon-node`](cases/missing-semicolon-node/) | `\node (A) at (0,0) {}` 다음 다른 문장 | `EXPECTED_SEMICOLON` | `;` 없는 노드 선언. |
| [`missing-semicolon-in-foreach`](cases/missing-semicolon-in-foreach/) | `\draw (\i,0) -- (\i,1)` 다음 `}` | `EXPECTED_SEMICOLON` | 닫는 중괄호 바로 앞에서 빠진 `;`. |
| [`unknown-command`](cases/unknown-command/) | `\circle (0,0);` | `EXPECTED_STATEMENT` | 형식은 맞지만 MiniTikZ 명령이 아닌 백슬래시 이름. |
| [`misspelled-command`](cases/misspelled-command/) | `\drwa (0,0) -- (1,0);` | `EXPECTED_STATEMENT` | 명령 이름 오타. |
| [`capitalized-command`](cases/capitalized-command/) | `\Draw (0,0) -- (1,0);` | `EXPECTED_STATEMENT` | 명령 이름은 대소문자를 구분한다. |
| [`statement-starts-with-number`](cases/statement-starts-with-number/) | `5;` | `EXPECTED_STATEMENT` | 문장을 시작할 수 없는 토큰. |
| [`stray-semicolon`](cases/stray-semicolon/) | `\draw (0,0) -- (1,0);;` | `EXPECTED_STATEMENT` | 빈 문장. 빈 문장은 허용하지 않는다. |

### 좌표와 경로

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`missing-closing-paren`](cases/missing-closing-paren/) | `\draw (0,0 -- (1,0);` | `EXPECTED_RPAREN` | `)` 없는 좌표. |
| [`extra-closing-paren`](cases/extra-closing-paren/) | `\draw (0,0)) -- (1,0);` | `UNEXPECTED_TOKEN` | 짝 없는 `)`. |
| [`missing-comma`](cases/missing-comma/) | `\draw (0 0) -- (1,0);` | `EXPECTED_COMMA` | 쉼표 없는 좌표 성분. |
| [`three-components`](cases/three-components/) | `\draw (0,0,0) -- (1,0,0);` | `EXPECTED_RPAREN` | 3차원 좌표. |
| [`empty-coordinate`](cases/empty-coordinate/) | `\draw () -- (1,0);` | `EXPECTED_EXPRESSION` | 성분이 없는 좌표. |
| [`missing-y-component`](cases/missing-y-component/) | `\draw (1,) -- (1,0);` | `EXPECTED_EXPRESSION` | 두 번째 성분이 빈 좌표. |
| [`path-missing-separator`](cases/path-missing-separator/) | `\draw (0,0) (1,0);` | `EXPECTED_SEMICOLON` | `--` 없는 두 점. |
| [`path-trailing-separator`](cases/path-trailing-separator/) | `\draw (0,0) -- ;` | `EXPECTED_PATH_POINT` | 뒤에 점이 없는 `--`. |
| [`path-single-dash`](cases/path-single-dash/) | `\draw (0,0) - (1,0);` | `EXPECTED_PATH_POINT` | `-`는 경로 구분자가 아니라 마이너스로 렉싱된다. |
| [`path-triple-dash`](cases/path-triple-dash/) | `\draw (0,0) --- (1,0);` | `EXPECTED_PATH_POINT` | `---`는 `--`와 `-`로 렉싱된다. |
| [`draw-without-points`](cases/draw-without-points/) | `\draw ;` | `EXPECTED_PATH_POINT` | 경로 없는 draw 문장. |
| `draw-single-point` (조건부) | `\draw (0,0);` | `EXPECTED_PATH_SEPARATOR` | 점이 하나뿐인 경로. 경로에 점이 둘 필요하다면. |

### 노드 선언

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`node-missing-name`](cases/node-missing-name/) | `\node at (0,0) {};` | `EXPECTED_NODE_NAME` | `(이름)` 없는 노드. |
| [`node-missing-at`](cases/node-missing-at/) | `\node (A) (0,0) {};` | `EXPECTED_AT` | `at` 없는 노드. |
| [`node-missing-position`](cases/node-missing-position/) | `\node (A) at {};` | `EXPECTED_COORDINATE` | 위치 없는 노드. |
| [`node-missing-label`](cases/node-missing-label/) | `\node (A) at (0,0);` | `EXPECTED_LBRACE` | `{}` 없는 노드. 레이블 중괄호는 필수다. |
| [`node-numeric-name`](cases/node-numeric-name/) | `\node (1) at (0,0) {};` | `EXPECTED_NODE_NAME` | 숫자인 노드 이름. 이름은 식별자여야 한다. |
| [`node-position-is-node`](cases/node-position-is-node/) | `\node (B) at (A) {};` | `EXPECTED_COORDINATE` | 다른 노드 위치에 둔 노드. 노드 위치는 숫자 좌표만 된다. |

### `\foreach`

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`foreach-missing-variable`](cases/foreach-missing-variable/) | `\foreach in {1,...,3} { ... }` | `EXPECTED_LOOP_VARIABLE` | 루프 변수 없음. |
| [`foreach-variable-without-backslash`](cases/foreach-variable-without-backslash/) | `\foreach i in {1,...,3} { ... }` | `EXPECTED_LOOP_VARIABLE` | `\` 없이 쓴 루프 변수. |
| [`foreach-missing-in`](cases/foreach-missing-in/) | `\foreach \i {1,...,3} { ... }` | `EXPECTED_IN` | `in` 없음. |
| [`foreach-missing-range-braces`](cases/foreach-missing-range-braces/) | `\foreach \i in 1,...,3 { ... }` | `EXPECTED_LBRACE` | `{ }` 없는 범위. |
| [`foreach-missing-start`](cases/foreach-missing-start/) | `\foreach \i in {,...,3} { ... }` | `EXPECTED_EXPRESSION` | 시작값 없는 범위. |
| [`foreach-missing-end`](cases/foreach-missing-end/) | `\foreach \i in {1,...,} { ... }` | `EXPECTED_EXPRESSION` | 끝값 없는 범위. |
| `foreach-missing-ellipsis` (조건부) | `\foreach \i in {1,3} { ... }` | `EXPECTED_ELLIPSIS` | `...` 없는 목록. 범위만 허용한다면. |
| [`foreach-missing-body-brace`](cases/foreach-missing-body-brace/) | `\foreach \i in {1,...,3} \draw (\i,0) -- (\i,1);` | `EXPECTED_LBRACE` | `{` 없는 본문. |
| [`foreach-unclosed-body`](cases/foreach-unclosed-body/) | `\end{tikzpicture}` 전에 `}`가 없는 본문 | `EXPECTED_RBRACE` | 닫히지 않는 본문. |

### 식과 함수 호출

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`operator-missing-operand`](cases/operator-missing-operand/) | `\draw ({1+}, 0) -- (1,0);` | `EXPECTED_EXPRESSION` | 오른쪽 피연산자 없는 이항 연산자. |
| [`adjacent-operands`](cases/adjacent-operands/) | `\draw ({1 2}, 0) -- (1,0);` | `UNEXPECTED_TOKEN` | 연산자 없는 두 피연산자. |
| [`double-operator`](cases/double-operator/) | `\draw ({1*/2}, 0) -- (1,0);` | `EXPECTED_EXPRESSION` | 연속된 이항 연산자 둘. |
| [`unbalanced-expression-paren`](cases/unbalanced-expression-paren/) | `\draw ({(1+2}, 0) -- (1,0);` | `EXPECTED_RPAREN` | 식 안의 닫히지 않은 `(`. |
| [`unclosed-expression-brace`](cases/unclosed-expression-brace/) | `\draw ({1+2, 0) -- (1,0);` | `EXPECTED_RBRACE` | 식을 감싼 닫히지 않은 `{`. |
| [`function-missing-parens`](cases/function-missing-parens/) | `\draw ({sin 30}, 0) -- (1,0);` | `EXPECTED_LPAREN` | `(` 없는 함수 이름. |
| [`function-missing-argument`](cases/function-missing-argument/) | `\draw ({sin()}, 0) -- (1,0);` | `EXPECTED_EXPRESSION` | 인자 없는 호출. |
| `function-extra-argument` (조건부) | `\draw ({sqrt(1,2)}, 0) -- (1,0);` | `EXPECTED_RPAREN` | 모든 함수는 인자를 정확히 하나 받는다. 문법이 인자를 하나만 받으면 여기서 보고한다. 아니면 [04-semantic](../04-semantic/README.md)의 `function-arity`다. |

### 그림 래퍼

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`missing-begin`](cases/missing-begin/) | 문장과 `\end{tikzpicture}`만 | `EXPECTED_BEGIN` | `\begin{tikzpicture}` 없음. 래퍼는 필수다. |
| [`no-wrapper`](cases/no-wrapper/) | 래퍼 없이 `\draw (0,0) -- (1,0);`만 | `EXPECTED_BEGIN` | 래퍼가 전혀 없는 프로그램. |
| [`missing-end`](cases/missing-end/) | `\end{tikzpicture}` 없음 | `EXPECTED_END` | 닫히지 않는 그림. |
| [`mismatched-environment`](cases/mismatched-environment/) | `\begin{tikzpicture}` ... `\end{scope}` | `EXPECTED_END` | `\end`의 환경 이름이 다름. |
| [`content-after-end`](cases/content-after-end/) | `\end{tikzpicture}` 뒤의 `\draw (0,0) -- (1,0);` | `UNEXPECTED_AFTER_END` | 그림 뒤의 입력. |
| [`content-before-begin`](cases/content-before-begin/) | `\begin{tikzpicture}` 앞의 `\draw (0,0) -- (1,0);` | `EXPECTED_BEGIN` | 그림 앞의 입력. |
| [`nested-picture`](cases/nested-picture/) | 첫 그림 안의 두 번째 `\begin{tikzpicture}` | `EXPECTED_STATEMENT` | 그림 안의 그림. |

### 복구

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`multiple-syntax-errors`](cases/multiple-syntax-errors/) | 정상 문장 하나를 사이에 둔 깨진 문장 둘 | `EXPECTED_SEMICOLON`, `EXPECTED_STATEMENT` | 파서가 복구해서 두 에러를 모두 보고한다. |
| [`error-inside-foreach-recovers`](cases/error-inside-foreach-recovers/) | `\foreach` 본문 안의 깨진 문장, 루프 뒤의 정상 문장 | `EXPECTED_COMMA` | 블록 안의 복구가 프로그램 나머지를 삼키지 않는다. |

## 3. 미정

- 다음 규칙은 파서 코드를 보고 정한다: 점 하나짜리 경로(`draw-single-point`), `...` 없는 `\foreach` 목록(`foreach-missing-ellipsis`), 잘못된 인자 수를 어느 단계가 보고하는지(`function-extra-argument`).

## 4. 메모

- 정해진 문법 규칙: 빈 문장은 허용하지 않는다. 노드에는 식별자 이름과 `{}` 레이블이 있어야 한다. 노드 위치는 숫자 좌표만 된다(다른 노드는 안 된다).
- 빈 `\foreach` 본문(`{ }`)은 정상이다. 그 케이스 `foreach-empty-body`는 [00-global](../00-global/README.md)에 있다.
- `\begin{tikzpicture}` ... `\end{tikzpicture}` 래퍼는 필수다. 빈 그림은 정상이므로([00-global](../00-global/README.md)), `missing-begin`과 `no-wrapper`는 항상 에러다.
- 파서가 여기 적은 것과 다른 토큰에서 에러를 낼 수 있다. 케이스는 코드만 확인하므로, 복구가 멈추는 위치에 따라 달라지지 않는 코드를 고른다.
