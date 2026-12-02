# 컴파일러 단계 문서 (공통)

각 컴파일러 단계(step)가 무엇을 하고, 무엇을 입력으로 받아 무엇을 출력하는지를 단계별 문서로 남기는 폴더다. 이 README는 모든 단계에 공통인 내용만 담는다.

아래 표에 현재 단계 구성의 초안을 정리했다. 단계는 나중에 추가·변경할 수 있어야 한다([../demo-web-design.md](../demo-web-design.md)의 확장성 요구사항 참고).

## 폴더 구조

단계마다 문서 하나를 `docs/compiler-steps/<번호>-<이름>.md` 형태로 만든다. 예: `01-lexer.md`. 번호는 실행 순서이며, 단계를 끼워 넣으면 번호를 다시 매긴다. 각 단계의 예제와 테스트 케이스는 같은 이름의 폴더로 [../test-cases/](../test-cases/README.md)에 둔다.

```
docs/compiler-steps/
├── README.md                 # 이 문서 (공통 규칙, 단계 목록)
├── _template.md              # 단계 설명 문서의 format. 복사해서 쓴다
├── 01-lexer.md               # 단계 문서: 하는 일, 입력, 출력, 에러, API
└── ...
```

## 문서 규칙

- 새 단계는 [_template.md](_template.md)를 복사해서 시작한다. 케이스도 [../test-cases/_template/](../test-cases/_template/)에서 복사한다.
- 단계 문서가 추가·삭제·이름 변경되면 아래 "단계 목록" 표도 같이 고치고, [../test-cases/](../test-cases/README.md)의 폴더 이름도 바꾼다.

## 공통 원칙

- 컴파일러 5개 단계에 각각 백엔드 API를 두고 데이터를 JSON으로 주고받는다. 브라우저 실행 단계는 생성된 Wasm을 브라우저에서 실행한다.
- 각 단계의 출력은 화면의 단계별 결과 박스에 그대로 보여줄 수 있어야 한다.
- 문법 에러가 있어도 해당 부분만 건너뛰고(에러 기록) 뒤를 계속 처리한다. 에러는 단계마다 line/column과 함께 모아서 반환한다.
- 에러가 있으면 에러 로그를 보여주고, 없으면 그래프를 그린다.
- API 응답은 각 컴파일러 진단에 `code`를 포함한다. [컴파일러 진단](../errors.md)
- 최소 2종류 이상의 에러(syntax, semantic)를 보여줘야 한다. 자세한 수업 요구사항은 [../project-notes.md](../project-notes.md)를 본다.

## 단계 목록

| 번호 | 단계 | 문서 | 케이스 | 상태 |
|---|---|---|---|---|
| 1 | 렉서 | [`01-lexer.md`](01-lexer.md) | [`01-lexer/`](../test-cases/01-lexer/cases/) | 초안 |
| 2 | 파서 | [`02-parser.md`](02-parser.md) | [`02-parser/`](../test-cases/02-parser/cases/) | 초안 |
| 3 | AST 변환 | [`03-ast.md`](03-ast.md) | [`03-ast/`](../test-cases/03-ast/cases/) | 초안 |
| 4 | 의미 분석 | [`04-semantic.md`](04-semantic.md) | [`04-semantic/`](../test-cases/04-semantic/cases/) | 초안 |
| 5 | Wasm 코드 생성 | [`05-codegen.md`](05-codegen.md) | [`05-codegen/`](../test-cases/05-codegen/cases/) | 초안 |
| 6 | 브라우저 실행 | [`06-browser-execution.md`](06-browser-execution.md) | [`06-browser-execution/`](../test-cases/06-browser-execution/cases/) | 초안 |
