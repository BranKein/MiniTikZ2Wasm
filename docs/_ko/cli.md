# 커맨드라인 (`run.sh`)

웹 백엔드 외에, 쉘에서도 컴파일러를 실행할 수 있다. 수업 데모에서 요구하는 인터페이스로, 모든 팀이 같은 명령을 쓰고 현장에서 받은 테스트 파일을 돌린다.

```sh
./run.sh --phase lex   myfile.src
./run.sh --phase parse myfile.src
./run.sh --phase sema  myfile.src
./run.sh --phase ir    myfile.src --output out.wasm
```

[docs/test-cases/](test-cases/README.md)의 예제 케이스를 돌리려면 [테스트 케이스 실행](#테스트-케이스-실행)을 본다.

## Phase

phase는 마지막 step까지 모든 step을 순서대로 실행한다. 각 step은 이전 step의 `output`(첫 step은 소스 텍스트)을 입력으로 받고, 마지막 step의 결과를 보여 준다.

| `--phase` | 실행하는 step (`STEPS`) | 보여 주는 것 |
|---|---|---|
| `lex` | `lex` | 토큰 (JSON) |
| `parse` | `lex`, `parse` | 파스 트리 (JSON) |
| `sema` | `lex`, `parse`, `semantic` | 분석된 AST와 심볼 (JSON) |
| `ir` | `codegen`까지 전부 | Wasm 바이너리 |

별도의 `ast` phase는 없다. `semantic` 단계가 AST를 만든 뒤 분석한다.

## 출력

- `--output`(`-o`)이 없으면 결과를 stdout에 낸다. `lex`, `parse`, `sema`는 JSON, `ir`은 Wasm 바이너리를 base64 한 줄로 낸다.
- `--output PATH`를 주면 stdout 대신 그 파일에 쓴다(JSON 텍스트, `ir`은 원본 `.wasm` 바이트). stdout에는 아무것도 찍지 않는다.
- 그 외에는 아무것도 출력하지 않는다(진행·시간 메시지 없음).

## 오류와 종료 코드

| 종료 코드 | 의미 | 출력 |
|---|---|---|
| `0` | 프로그램이 올바름 | 결과 |
| `2` | 단계에서 오류가 발생했거나, 소스 파일을 읽을 수 없거나, 명령 인수가 잘못되었다. | 컴파일 오류와 입력 파일 오류는 표준 오류에 출력한다. 인수가 잘못되면 사용법을 표시한다. |
| `1` | 컴파일러 내부 오류가 발생했거나 출력 파일을 쓸 수 없다. | 내부 오류 또는 파일 오류를 표준 오류에 출력한다. |

오류를 보고한 첫 단계에서 실행을 멈춘다. CLI는 진단마다 `myfile.src:7:13: error[SEM003]: undefined node 'b'` 형식으로 한 줄을 출력한다. 파일 오류는 소스 위치를 생략한다. [컴파일러 진단](errors.md)

## 테스트 케이스 실행

```sh
./run.sh --test            # 모든 단계 폴더
./run.sh --test global     # 한 단계 폴더: 00-global
./run.sh --test 04-semantic
```

`--test`는 [docs/test-cases/](test-cases/README.md) 아래의 케이스를 실행한다. 단계 폴더 이름을 번호와 함께 또는 번호 없이 받는다(`global` 또는 `00-global`, `lexer`, `semantic`, ...). 이름이 없으면 모든 단계 폴더를 실행한다. 이름이 `_`로 시작하는 폴더와 케이스(`_template` 등)는 건너뛴다.

케이스마다 `input.txt`를 `--phase`와 같은 방식으로 읽고, `codegen`까지 모든 step을 실행한 뒤(오류가 난 첫 step에서 멈춤) 결과를 `expected.json`과 비교한다. `ok`가 같아야 하고, 오류 코드 목록이 같아야 한다(순서 무관). 메시지와 위치는 비교하지 않고, Wasm은 실행하지 않는다.

케이스마다 `PASS` 또는 `FAIL`을 출력하고, 실패하면 기대한 코드와 실제 코드, 진단을 함께 출력한 뒤 마지막에 요약 한 줄을 낸다. 종료 코드: 모든 케이스가 통과하면 `0`, 하나라도 실패하면 `1`, 모르는 단계 이름이면 `2`.

## 실행 방식

`run.sh`는 `uv run --package mini-tikz-2-wasm`으로 `cli/main.py`를 호출한다. CLI는 패키지의 컴파일러 단계를 실행하고 진단 형식을 맞춰 출력한다. CLI 테스트는 `uv run --package mini-tikz-2-wasm pytest cli/tests`로 실행한다.
