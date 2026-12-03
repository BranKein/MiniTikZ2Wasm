# 6. 브라우저 실행

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/06-browser-execution.md](../../compiler-steps/06-browser-execution.md)에 있다.

- 상태: 초안
- 이전 단계: Wasm 코드 생성
- 다음 단계: 없음 (최종)

## 1. 다루는 것

브라우저가 모듈을 실행하면서 내는 에러. 대부분(디코딩, 링크, export 누락)은 내부 에러라 소스로 일으킬 수 없다. 아래 케이스는 런타임 가드를 추가할 때만 소스로 일으킬 수 있는 런타임 에러라서 모두 조건부다.

## 2. 케이스

케이스는 [../README.md](../README.md)의 "케이스 구조"를 따른다. 링크가 없는 케이스 이름은 계획만 있고 아직 폴더가 없다. 에러 코드는 임시다.

| 케이스 | 핵심 입력 | 기대 코드 | 확인하는 것 |
|---|---|---|---|
| `loop-divide-by-zero` (조건부) | `\foreach \i in {1,...,3}` 안의 `{1/(\i-2)}` | `RUNTIME_DIVISION_BY_ZERO` | `\i = 2`일 때만 0이 되는 분모. |
| `loop-sqrt-negative` (조건부) | `\foreach \i in {1,...,3}` 안의 `{sqrt(\i-2)}` | `RUNTIME_NEGATIVE_SQRT` | `\i = 1`일 때만 음수가 되는 `sqrt` 인자. |
| `loop-divide-by-zero-in-range` (조건부) | 중첩 루프의 `\foreach \j in {1,...,{6/(\i-1)}}` | `RUNTIME_DIVISION_BY_ZERO` | 안쪽 범위 경계의 0 분모. |

## 3. 미정

- 런타임 가드를 둘지. 없으면 Wasm `f64` 0 나누기는 무한대나 NaN이 되어 보이는 것이 그려지지 않고, 이 케이스들은 정상 프로그램이 되거나 빠진다.
- 이 단계는 백엔드 API가 없으므로 런타임 에러를 테스트에서 어떻게 확인할지(`web-fe`의 node 테스트 또는 브라우저 실행).

## 4. 메모

- 이 단계의 다른 에러(디코딩, 링크, export 누락)는 내부 에러라 케이스가 없다.
