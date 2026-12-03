# 5. Wasm 코드 생성

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/05-codegen.md](../../compiler-steps/05-codegen.md)에 있다.

- 상태: 초안
- 이전 단계: 의미 분석
- 다음 단계: 브라우저 실행

## 1. 다루는 것

아직 없다. 이 단계의 에러는 내부 에러다: Wasm 변환 누락, 바인딩 누락, 인코더 실패. 의미 분석을 통과한 소스로는 일으킬 수 없으므로 이 폴더에는 케이스가 없다.

## 2. 케이스

없음. 이 단계는 [00-global](../00-global/README.md)의 정상 케이스로 확인한다: 각 케이스가 브라우저에서 실행되는 모듈을 만들어야 한다. 특히 코드 생성을 시험하는 정상 케이스:

- `operator-precedence`, `functions`, `nested-function-calls`: 모든 연산자와 함수 import.
- `nested-foreach`, `foreach-negative-range`, `foreach-single-iteration`: 루프 제어 흐름과 로컬 변수.
- `foreach-with-node`, `nodes-only`: 노드 위치와 `fillCircle`.

## 3. 미정

- 크기나 개수 제한(루프 반복 최대 횟수, Wasm 로컬 수 등)을 둘지. 생기면 그 케이스를 여기에 더한다.

## 4. 메모

- 이 단계는 소스로 일으키는 에러가 없다. [00-global](../00-global/README.md)의 정상 케이스로 확인한다.
