# 테스트 케이스 (공통)

컴파일러 단계(step)의 예제이자 테스트 케이스를 모아 두는 폴더다. 단계 설명 문서는 [../compiler-steps/](../compiler-steps/README.md)에 있다. 이 README는 모든 케이스에 공통인 내용만 담는다.

## 폴더 구조

단계마다 폴더 하나를 단계 문서와 같은 이름으로 `docs/test-cases/<번호>-<이름>/` 형태로 만든다. 예: [01-lexer.md](../compiler-steps/01-lexer.md)의 케이스는 `01-lexer/`.

```
docs/test-cases/
├── README.md                 # 이 문서 (케이스 구조, 규칙)
├── 00-global/                # 단계가 아님: 정상 케이스와 렉싱 전 에러
│   ├── README.md
│   └── cases/
│       └── reference/
├── _template/                # 새 단계 폴더의 원본. 복사해서 쓴다
│   └── cases/
│       └── _example/         # 케이스 하나의 format
│           ├── input.txt
│           ├── expected.json
│           └── case.md
└── 01-lexer/                 # 단계 폴더 (예시)
    └── cases/
        ├── basic/            # 케이스 하나 = 폴더 하나
        │   ├── input.txt
        │   ├── expected.json
        │   └── case.md
        └── unknown-char/
            └── ...
```

## 케이스 구조

케이스는 예제이자 테스트 케이스다. 케이스 하나는 `cases/<케이스 이름>/` 폴더이고 아래 파일을 둔다.

| 파일 | 필수 | 내용 |
|---|---|---|
| `input.txt` | 필수 | MiniTikZ 원본 소스. 모든 단계의 입력은 이전 단계의 출력이 아니라 원본 소스다 |
| `expected.json` | 필수 | 이 단계의 기대 결과. 정상 케이스는 `{ "ok": true, "errors": [] }`(전체 파이프라인을 통과함), 에러 케이스는 `{ "ok": false, "errors": [{ "code": "..." }] }`(이 단계가 해당 에러 코드를 냄) |
| `case.md` | 선택 | 케이스 종류(정상, syntax error, semantic error 등), 확인하려는 것, 데모 예제 버튼으로 쓸지 |

`docs/_ko/test-cases/` 아래에는 한국어 `case.md`만 둔다. `input.txt`와 `expected.json`은 언어와 상관없으므로 `docs/test-cases/`에만 있다.

규칙:

- 케이스 이름은 소문자와 `-`로 짓는다. 예: `basic`, `missing-brace`, `divide-by-zero`.
- 케이스를 두는 곳: 단계 폴더의 `cases/`에는 그 단계가 내는 에러 케이스만 둔다. 정상 케이스(전체 파이프라인을 통과하고 Wasm이 실행됨)와 렉서가 돌기 전에 잡히는 에러(예: 빈 소스)는 [00-global/](00-global/README.md)에 둔다. 소스로 일으킬 수 있는 에러가 없는 단계는 케이스가 없다.
- 케이스는 그 단계의 실제 출력(토큰, 트리, Wasm 바이트 등)을 비교하지 않는다. 정상 케이스는 전체 파이프라인을 통과하고 Wasm이 실행되는지만, 에러 케이스는 기대한 에러 코드가 나오는지만 본다(메시지와 위치는 보지 않는다).
- 테스트는 원본 소스에 앞 단계를 먼저 돌린 뒤 이 단계를 확인한다. 에러 케이스는 그 에러를 내는 단계에 두므로, 소스는 앞 단계를 통과해야 한다.
- 에러 코드는 [docs/errors.md](../errors.md)의 코드를 쓴다. 예: `SEM003`. 구현이 아직 다루지 않는 에러는 같은 형식(단계 접두어와 번호)으로 거기에 새 코드를 만들고 *계획*으로 표시한다.
- 데모의 예제 입력 버튼은 이 케이스들에서 만들 수 있도록, 케이스를 데이터로 읽을 수 있는 구조를 유지한다.

## 실행

`./run.sh --test`는 모든 케이스를, `./run.sh --test <단계>`(예: `global`, `lexer`)는 한 단계 폴더를 실행한다. 자세한 내용: [CLI](../cli.md#테스트-케이스-실행).

## 문서 규칙

- 새 단계의 케이스는 [_template/](_template/) 폴더를 통째로 복사해서 시작한다.
- 단계가 추가·삭제·이름 변경되면 여기 폴더 이름도 같이 고친다.
