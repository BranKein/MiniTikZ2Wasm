# 커맨드라인 (`run.sh`)

웹 백엔드 외에, 쉘에서도 컴파일러를 실행할 수 있다. 수업 데모에서 요구하는 인터페이스로, 모든 팀이 같은 명령을 쓰고 현장에서 받은 테스트 파일을 돌린다.

```sh
./run.sh --phase lex   myfile.src
./run.sh --phase parse myfile.src
./run.sh --phase sema  myfile.src
./run.sh --phase ir    myfile.src --output out.wasm
```

## Phase

phase는 마지막 step까지 모든 step을 순서대로 실행한다. 각 step은 이전 step의 `output`(첫 step은 소스 텍스트)을 입력으로 받고, 마지막 step의 결과를 보여 준다.

| `--phase` | 실행하는 step (`STEPS`) | 보여 주는 것 |
|---|---|---|
| `lex` | `lex` | 토큰 (JSON) |
| `parse` | `lex`, `parse` | 파스 트리 (JSON) |
| `sema` | `lex`, `parse`, `ast`, `analyze` | 분석된 AST와 심볼 (JSON) |
| `ir` | `codegen`까지 전부 | Wasm 바이너리 |

별도의 `ast` phase는 없다. AST는 `sema` 안에서 만들어진다.

## 출력

- `--output`(`-o`)이 없으면 결과를 stdout에 낸다. `lex`, `parse`, `sema`는 JSON, `ir`은 Wasm 바이너리를 base64 한 줄로 낸다.
- `--output PATH`를 주면 stdout 대신 그 파일에 쓴다(JSON 텍스트, `ir`은 원본 `.wasm` 바이트). stdout에는 아무것도 찍지 않는다.
- 그 외에는 아무것도 출력하지 않는다(진행·시간 메시지 없음).

## 오류와 종료 코드

| 종료 코드 | 의미 | 출력 |
|---|---|---|
| `0` | 프로그램이 올바름 | 결과 |
| `2` | 프로그램이 잘못됨(step이 `errors`를 보고), 입력 파일을 읽거나 UTF-8로 해석할 수 없음, 또는 잘못된 사용법 | stderr에 오류당 한 줄: `line:column: kind: message` |
| `1` | 컴파일러 자체 실패(예상 못 한 예외, 아직 구현되지 않은 step) | stderr에 `internal error: ...` 한 줄, traceback은 절대 출력하지 않음 |

오류를 보고한 첫 step에서 실행을 멈춘다. 정확한 종료 코드와 오류 형식은 컴파일러 패키지의 응답 형식과 아직 맞춰야 한다.

## 실행 방식

`run.sh`는 `uv run --package mini-tikz-2-wasm`으로 `cli/main.py`를 호출한다. `cli/main.py`는 패키지에서 `STEPS`만 import하며 컴파일러 로직은 없다. 테스트: `uv run --package mini-tikz-2-wasm pytest cli/tests`.
