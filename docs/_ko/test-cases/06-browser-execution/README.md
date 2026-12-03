# 6. 브라우저 실행

> 공통 규칙은 [../README.md](../README.md)를 본다. 단계 설명은 [../../compiler-steps/06-browser-execution.md](../../compiler-steps/06-browser-execution.md)에 있다.

- 상태: 초안
- 이전 단계: Wasm 코드 생성
- 다음 단계: 없음 (최종)

## 1. 다루는 것

브라우저가 모듈을 실행하면서 내는 에러. 모두 내부 에러(디코딩, 링크, export 누락)라 소스로 일으킬 수 없으므로 이 단계에는 케이스가 없다.

## 2. 케이스

없음.

## 3. 메모

- 루프 변수 때문에 생기는 0 나누기나 음수 `sqrt` 인자는 런타임 에러가 아니다. `\foreach` 경계는 정수 상수라서 의미 분석이 컴파일 시점에 모든 반복을 확인하고 `SEM004`나 `SEM005`를 보고한다. 해당 케이스(`loop-divide-by-zero`, `loop-sqrt-negative`, `loop-divide-by-zero-in-range`)는 [04-semantic](../04-semantic/README.md)에 있다.
- 오류 없이 실행되어야 하는 정상 프로그램은 [00-global](../00-global/README.md)에 있다.
