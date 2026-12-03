# 4. 의미 분석

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/04-semantic.md](../../compiler-steps/04-semantic.md)에 있다.

- 상태: 초안
- 이전 단계: AST 변환
- 다음 단계: Wasm 코드 생성

## 1. 다루는 것

의미 분석이 내는 에러 케이스. 여기의 소스는 모두 렉서와 파서를 통과한다: 정의되지 않은 노드 이름과 루프 변수, 상수 0으로 나누기, 음수 상수 `sqrt` 인자, 중복 이름, `f64`를 넘치는 값, 함수 인자 수, `\foreach` 경계, 그리고 모르는 함수, 내림차순 범위에 대한 조건부 검사.

## 2. 케이스

케이스는 [../README.md](../README.md)의 "케이스 구조"를 따른다. 링크가 있는 케이스 이름은 폴더가 있다. 링크가 없는 케이스 이름은 계획만 있고 아직 폴더가 없다. 에러 코드는 임시다. "조건부"는 아직 정하지 않은 규칙에 따라 기대 결과가 달라지는 케이스다.

### 이름과 스코프

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`undefined-node`](cases/undefined-node/) | 노드 `A` 없이 `\draw (A) -- (0,1);` | `UNDEFINED_NODE` | 선언하지 않은 노드 참조. |
| [`undefined-node-in-foreach`](cases/undefined-node-in-foreach/) | 노드 `B` 없이 루프 안의 `\draw (B) -- (\i,1);` | `UNDEFINED_NODE` | 루프 본문 안의 선언하지 않은 노드. |
| [`node-name-case`](cases/node-name-case/) | `\node (a) ...` 다음 `\draw (A) -- (0,1);` | `UNDEFINED_NODE` | 노드 이름은 대소문자를 구분한다. |
| [`node-used-before-declaration`](cases/node-used-before-declaration/) | `\draw (A) -- (0,1);` 다음 `\node (A) ...` | `UNDEFINED_NODE` | 전방 참조. 노드는 쓰기 전에 선언해야 한다. |
| [`node-declared-in-foreach`](cases/node-declared-in-foreach/) | 루프 안의 `\node (P) ...`, 루프 뒤에서 `(P)` 사용 | `UNDEFINED_NODE` | 루프 본문에서 선언한 노드는 밖에서 안 보인다. 루프 본문은 스코프다. |
| [`undefined-loop-variable`](cases/undefined-loop-variable/) | 루프 밖의 `\draw (\i,0) -- (1,0);` | `UNDEFINED_VARIABLE` | `\foreach` 없는 루프 변수. |
| [`loop-variable-after-loop`](cases/loop-variable-after-loop/) | `\i`를 선언한 루프 뒤의 `\draw (\i,0) -- (1,0);` | `UNDEFINED_VARIABLE` | 스코프 밖에서 쓴 루프 변수. |
| [`wrong-loop-variable`](cases/wrong-loop-variable/) | `\foreach \i ...` 안의 `\draw (\j,0) -- (\j,1);` | `UNDEFINED_VARIABLE` | 루프와 맞지 않는 변수 이름. |
| [`inner-variable-in-outer-loop`](cases/inner-variable-in-outer-loop/) | 중첩 루프, 안쪽 루프 뒤 바깥 본문에서 `\j` 사용 | `UNDEFINED_VARIABLE` | 안쪽 루프 변수는 바깥 본문에서 안 보인다. |
| [`undefined-variable-in-range`](cases/undefined-variable-in-range/) | `\foreach \i in {1,...,\n}` | `UNDEFINED_VARIABLE` | 범위 경계의 선언하지 않은 변수. |
| [`duplicate-node`](cases/duplicate-node/) | `\node (A) ...` 두 번 | `DUPLICATE_NODE` | 같은 이름의 두 번째 선언. 중복은 금지한다. |
| [`shadowed-loop-variable`](cases/shadowed-loop-variable/) | `\foreach \i` 안의 `\foreach \i` | `DUPLICATE_VARIABLE` | 중첩 루프에서 같은 루프 변수 이름 재사용. 가리기는 금지한다. |

### 상수 값

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`divide-by-zero`](cases/divide-by-zero/) | `{1/(2-2)}` | `DIVISION_BY_ZERO` | 0이 되는 상수식으로 나누기. |
| [`divide-by-literal-zero`](cases/divide-by-literal-zero/) | `{1/0}` | `DIVISION_BY_ZERO` | 리터럴 `0`으로 나누기. |
| [`divide-by-decimal-zero`](cases/divide-by-decimal-zero/) | `{1/(0.5-0.5)}` | `DIVISION_BY_ZERO` | 0이 되는 소수 식. |
| [`divide-by-function-zero`](cases/divide-by-function-zero/) | `{1/sin(0)}` | `DIVISION_BY_ZERO` | 0이 되는 함수 호출. |
| [`divide-by-zero-in-foreach`](cases/divide-by-zero-in-foreach/) | 루프 본문 안의 `{1/(3-3)}` | `DIVISION_BY_ZERO` | 루프 본문 안의 상수 0 분모. |
| [`divide-by-zero-in-range`](cases/divide-by-zero-in-range/) | `\foreach \i in {1,...,{4/(1-1)}}` | `DIVISION_BY_ZERO` | 범위 경계의 상수 0 분모. |
| [`divide-by-zero-in-node`](cases/divide-by-zero-in-node/) | `\node (A) at ({1/0}, 0) {};` | `DIVISION_BY_ZERO` | 노드 위치의 상수 0 분모. |
| [`sqrt-negative-literal`](cases/sqrt-negative-literal/) | `{sqrt(-1)}` | `NEGATIVE_SQRT` | 음수 리터럴 인자. |
| [`sqrt-negative-expression`](cases/sqrt-negative-expression/) | `{sqrt(1-2)}` | `NEGATIVE_SQRT` | 음수 상수식 인자. |
| `huge-literal` | 400자리 리터럴 | `NON_FINITE_VALUE` | `f64` 최댓값(약 `1.8e308`)보다 큰 리터럴. |
| [`constant-overflow`](cases/constant-overflow/) | `N`이 308자리 리터럴일 때 `{N*10}` | `NON_FINITE_VALUE` | 결과가 `f64`를 넘치는 상수식. |

### 함수와 범위

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| `unknown-function` (조건부) | `{tan(30)}` | `UNKNOWN_FUNCTION` | 지원하지 않는 함수. 문법이 아무 이름이나 호출로 받는다면. 아니면 파서 케이스다. |
| `function-arity` (조건부) | `{sqrt(1,2)}` | `ARGUMENT_COUNT` | 모든 함수는 인자를 정확히 하나 받는다. 문법이 인자 목록을 받으면 여기서 보고한다. 아니면 파서가 보고한다([02-parser](../02-parser/README.md)의 `function-extra-argument`). |
| [`foreach-decimal-bound`](cases/foreach-decimal-bound/) | `\foreach \i in {0.5,...,3}` | `NON_INTEGER_BOUND` | 정수가 아닌 경계. 경계는 정수여야 한다. |
| `foreach-descending` (조건부) | `\foreach \i in {3,...,1}` | `DESCENDING_RANGE` | 내림차순 범위. 오름차순만 허용한다면. |

### 복구

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`multiple-semantic-errors`](cases/multiple-semantic-errors/) | 서로 다른 문장의 정의되지 않은 노드와 `{1/0}` | `UNDEFINED_NODE`, `DIVISION_BY_ZERO` | 첫 에러 뒤에도 분석을 계속한다. |
| [`repeated-undefined-node`](cases/repeated-undefined-node/) | 노드 `A` 없이 두 문장에서 `(A)` 사용 | `UNDEFINED_NODE` ×2 | 정의되지 않은 이름은 첫 참조만이 아니라 참조마다 보고한다. |

## 3. 미정

- 다음은 코드를 보고 정한다: 모르는 함수 이름(`unknown-function`), 잘못된 인자 수를 어느 단계가 보고하는지(`function-arity`), 내림차순 범위(`foreach-descending`).

## 4. 메모

- 정해진 규칙: 노드는 쓰기 전에 선언해야 한다. 루프 본문은 스코프다(본문에서 선언한 노드는 루프 뒤에서 안 보인다). 노드 이름 중복과 루프 변수 가리기는 금지한다. 모든 함수는 인자를 정확히 하나 받는다. `\foreach` 경계는 정수다. 모든 값은 유한한 `f64` 안에 들어야 한다. 정의되지 않은 이름은 참조마다 보고한다.
- 루프 변수에 따라 달라지는 분모나 `sqrt` 인자(`{1/(\i-2)}` 등)는 상수가 아니다. [06-browser-execution](../06-browser-execution/README.md)에 둔다.
- `cos(90)`처럼 0에 가깝지만 정확히 0이 아닌 부동소수점 결과는 0 나누기가 아니다. 0 케이스로 쓰지 않는다.
