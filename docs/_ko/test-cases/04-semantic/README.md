# 4. AST 변환과 의미 분석

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/04-semantic.md](../../compiler-steps/04-semantic.md)에 있다.

- 상태: 초안
- 이전 단계: 파서
- 다음 단계: Wasm 코드 생성

## 1. 다루는 것

`semantic` 단계(파스 트리에서 AST를 만들고 이어서 분석한다)의 에러 케이스를 모은다. 두 가지를 한 폴더에서 다루므로 AST 전용 폴더는 없다.

의미 분석이 내는 에러 케이스. 여기의 소스는 모두 렉서와 파서를 통과한다: 정의되지 않은 노드 이름과 루프 변수, 상수 0으로 나누기, 음수 상수 `sqrt` 인자, 중복 노드 이름, `f64`를 넘치는 값.

## 2. 케이스

케이스는 [../README.md](../README.md)의 "케이스 구조"를 따른다. 링크가 있는 케이스 이름은 폴더가 있다. 링크가 없는 케이스 이름은 계획만 있고 아직 폴더가 없다. 에러 코드는 [docs/errors.md](../../errors.md)의 코드다. 거기서 *계획*으로 표시한 코드는 아직 구현이 내지 않는다.

### 이름과 스코프

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`undefined-node`](cases/undefined-node/) | 노드 `A` 없이 `\draw (A) -- (0,1);` | `SEM003` | 선언하지 않은 노드 참조. |
| [`undefined-node-in-foreach`](cases/undefined-node-in-foreach/) | 노드 `B` 없이 루프 안의 `\draw (B) -- (\i,1);` | `SEM003` | 루프 본문 안의 선언하지 않은 노드. |
| [`node-name-case`](cases/node-name-case/) | `\node (a) ...` 다음 `\draw (A) -- (0,1);` | `SEM003` | 노드 이름은 대소문자를 구분한다. |
| [`node-used-before-declaration`](cases/node-used-before-declaration/) | `\draw (A) -- (0,1);` 다음 `\node (A) ...` | `SEM003` | 전방 참조. 노드는 쓰기 전에 선언해야 한다. |
| [`node-declared-in-foreach`](cases/node-declared-in-foreach/) | 루프 안의 `\node (P) ...`, 루프 뒤에서 `(P)` 사용 | `SEM003` | 루프 본문에서 선언한 노드는 밖에서 안 보인다. 루프 본문은 스코프다. |
| [`undefined-loop-variable`](cases/undefined-loop-variable/) | 루프 밖의 `\draw (\i,0) -- (1,0);` | `SEM002` | `\foreach` 없는 루프 변수. |
| [`loop-variable-after-loop`](cases/loop-variable-after-loop/) | `\i`를 선언한 루프 뒤의 `\draw (\i,0) -- (1,0);` | `SEM002` | 스코프 밖에서 쓴 루프 변수. |
| [`wrong-loop-variable`](cases/wrong-loop-variable/) | `\foreach \i ...` 안의 `\draw (\j,0) -- (\j,1);` | `SEM002` | 루프와 맞지 않는 변수 이름. |
| [`inner-variable-in-outer-loop`](cases/inner-variable-in-outer-loop/) | 중첩 루프, 안쪽 루프 뒤 바깥 본문에서 `\j` 사용 | `SEM002` | 안쪽 루프 변수는 바깥 본문에서 안 보인다. |
| [`undefined-variable-in-range`](cases/undefined-variable-in-range/) | `\foreach \i in {1,...,\n}` | `SEM002` | 범위 경계의 선언하지 않은 변수. |
| [`duplicate-node`](cases/duplicate-node/) | `\node (A) ...` 두 번 | `SEM001` | 같은 이름의 두 번째 선언. 중복은 금지한다. |

### 상수 값

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`divide-by-zero`](cases/divide-by-zero/) | `{1/(2-2)}` | `SEM004` | 0이 되는 상수식으로 나누기. |
| [`divide-by-literal-zero`](cases/divide-by-literal-zero/) | `{1/0}` | `SEM004` | 리터럴 `0`으로 나누기. |
| [`divide-by-decimal-zero`](cases/divide-by-decimal-zero/) | `{1/(0.5-0.5)}` | `SEM004` | 0이 되는 소수 식. |
| [`divide-by-function-zero`](cases/divide-by-function-zero/) | `{1/sin(0)}` | `SEM004` | 0이 되는 함수 호출. |
| [`divide-by-zero-in-foreach`](cases/divide-by-zero-in-foreach/) | 루프 본문 안의 `{1/(3-3)}` | `SEM004` | 루프 본문 안의 상수 0 분모. |
| [`divide-by-zero-in-range`](cases/divide-by-zero-in-range/) | `\foreach \i in {1,...,{4/(1-1)}}` | `SEM004` | 범위 경계의 상수 0 분모. |
| [`divide-by-zero-in-node`](cases/divide-by-zero-in-node/) | `\node (A) at ({1/0}, 0) {};` | `SEM004` | 노드 위치의 상수 0 분모. |
| [`sqrt-negative-literal`](cases/sqrt-negative-literal/) | `{sqrt(-1)}` | `SEM005` | 음수 리터럴 인자. |
| [`sqrt-negative-expression`](cases/sqrt-negative-expression/) | `{sqrt(1-2)}` | `SEM005` | 음수 상수식 인자. |
| `huge-literal` | 400자리 리터럴 | `SEM006` | `f64` 최댓값(약 `1.8e308`)보다 큰 리터럴. |
| [`constant-overflow`](cases/constant-overflow/) | `N`이 308자리 리터럴일 때 `{N*10}` | `SEM006` | 결과가 `f64`를 넘치는 상수식. |

### 복구

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| [`multiple-semantic-errors`](cases/multiple-semantic-errors/) | 서로 다른 문장의 정의되지 않은 노드와 `{1/0}` | `SEM003`, `SEM004` | 첫 에러 뒤에도 분석을 계속한다. |
| [`repeated-undefined-node`](cases/repeated-undefined-node/) | 노드 `A` 없이 두 문장에서 `(A)` 사용 | `SEM003` ×2 | 정의되지 않은 이름은 첫 참조만이 아니라 참조마다 보고한다. |

## 3. 구현을 보고 정한 것

- 모르는 함수 이름과 잘못된 인자 수는 파서 에러다([02-parser](../02-parser/README.md)의 `unknown-function`, `function-extra-argument`). 그래서 의미 분석에는 함수 케이스가 없다. `SEM007`은 소스로 일으킬 수 없다.
- 내림차순 범위는 정상이다. 케이스 `foreach-descending`은 [00-global](../00-global/README.md)에 있다.
- 루프 변수 가리기와 소수 범위 경계는 TikZ처럼 정상이다. 케이스 `shadowed-loop-variable`, `foreach-decimal-bound`는 [00-global](../00-global/README.md)에 있다.

## 4. 메모

- 정해진 규칙: 노드는 쓰기 전에 선언해야 한다. 루프 본문은 스코프다(본문에서 선언한 노드는 루프 뒤에서 안 보인다). 노드 이름 중복은 금지한다. 모든 값은 유한한 `f64` 안에 들어야 한다. 정의되지 않은 이름은 참조마다 보고한다.
- 루프 변수에 따라 달라지는 분모나 `sqrt` 인자(`{1/(\i-2)}` 등)는 상수가 아니므로 의미 분석이 검사하지 않는다. 런타임 에러이고 테스트하지 않는다. [06-browser-execution](../06-browser-execution/README.md)을 본다.
- `cos(90)`처럼 0에 가깝지만 정확히 0이 아닌 부동소수점 결과는 0 나누기가 아니다. 0 케이스로 쓰지 않는다.
- AST 생성에는 자체 케이스가 없다. 이 단계의 에러는 내부 에러(AST 매핑이 없는 파스 트리나 잘못된 노드)라 파서를 통과한 소스로는 일으킬 수 없다. [00-global](../00-global/README.md)의 정상 케이스가 모든 AST 노드 종류(`Node`, `Draw`, `Foreach`, `NodeRef`, `Variable`, `Unary`, `Binary`, `Call`)를 쓰므로 매핑이 빠지면 그중 하나가 실패한다. 파서는 받아들이지만 AST 생성에서만 거부할 수 있는 구문이 생기면 그 케이스를 이 폴더에 더한다.
