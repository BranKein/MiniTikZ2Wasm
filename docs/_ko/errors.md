# 컴파일러 진단

CLI는 소스 파일 경로와 1부터 세는 줄 및 열 번호를 포함해 진단마다 한 줄을 표준 오류에 출력한다. [CLI 사용법](cli.md)

```text
myfile.src:7:13: error[SEM003]: undefined node 'b'
```

웹 편집기는 파일명 없이 진단을 표시한다.

```text
7:13: error[SEM003]: undefined node 'b'
```

소스 위치를 알 수 없으면 줄과 열을 생략한다. 단계별 API는 `kind`, `message`, `line`, `column`과 함께 진단 코드 `code`를 반환한다.

예시 입력은 테스트 케이스의 `input.txt`로 연결된다. 먼저 나온 것은 해당 코드만 보고하는 케이스다. 전체 케이스는 [테스트 케이스](test-cases/README.md)를 본다.

| 코드 | 발생 조건 | 예시 입력 | 발생 위치 |
|---|---|---|---|
| `IO001` | CLI에서 소스 파일을 읽을 수 없다. | 없음 (테스트하지 않음) | [`cli/main.py:47`](../../cli/main.py#L47) |
| `IO002` | 소스 파일이 올바른 UTF-8로 인코딩되어 있지 않다(UTF-8만 받는다. 맨 앞의 UTF-8 BOM은 떼고 읽는다). | [`cp949-non-ascii`](../test-cases/00-global/cases/cp949-non-ascii/input.txt), [`undecodable-bytes`](../test-cases/00-global/cases/undecodable-bytes/input.txt), [`utf16be-bom`](../test-cases/00-global/cases/utf16be-bom/input.txt) 외 1개 | [`cli/main.py:44`](../../cli/main.py#L44) |
| `IO003` | CLI에서 출력 파일을 쓸 수 없다. | 없음 (테스트하지 않음) | [`cli/main.py:154`](../../cli/main.py#L154) |
| `IO004` | 소스가 비어 있거나 공백뿐이다. CLI와 `web-be`에서 렉싱 전에 검사한다. | [`empty-source`](../test-cases/00-global/cases/empty-source/input.txt), [`newline-only-source`](../test-cases/00-global/cases/newline-only-source/input.txt), [`whitespace-only-source`](../test-cases/00-global/cases/whitespace-only-source/input.txt) | [`cli/main.py:49`](../../cli/main.py#L49), [`web-be/main.py:44`](../../web-be/app/main.py#L44) |
| `LEX001` | 렉서 입력이 소스 문자열이 아니다. | 없음 (테스트하지 않음) | [`lexer.py:36`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L36) |
| `LEX002` | 숫자 리터럴의 형식이 잘못되었다. | [`invalid-number-two-dots`](../test-cases/01-lexer/cases/invalid-number-two-dots/input.txt), [`mixed-lexical-errors`](../test-cases/01-lexer/cases/mixed-lexical-errors/input.txt) | [`lexer.py:60`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L60) |
| `LEX003` | 백슬래시 뒤에 올바른 이름이 없다. | [`backslash-digit`](../test-cases/01-lexer/cases/backslash-digit/input.txt), [`missing-command-name`](../test-cases/01-lexer/cases/missing-command-name/input.txt) | [`lexer.py:64`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L64) |
| `LEX004` | 소스에 잘못된 제어 문자가 있다. | [`control-char-escape`](../test-cases/01-lexer/cases/control-char-escape/input.txt), [`control-char-nul`](../test-cases/01-lexer/cases/control-char-nul/input.txt) | [`lexer.py:66`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L66) |
| `LEX005` | 렉서가 인식할 수 없는 문자가 있다. | [`emoji`](../test-cases/01-lexer/cases/emoji/input.txt), [`multiple-lexical-errors`](../test-cases/01-lexer/cases/multiple-lexical-errors/input.txt), [`non-ascii-letter`](../test-cases/01-lexer/cases/non-ascii-letter/input.txt) 외 5개 | [`lexer.py:68`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/lexer.py#L68) |
| `SYN001` | 문장, 식, 블록 또는 그림 래퍼에 예상치 못한 토큰이 있거나 필요한 토큰이 빠졌다. 메시지는 파서가 예상한 내용을 알려 준다. | [`adjacent-operands`](../test-cases/02-parser/cases/adjacent-operands/input.txt), [`capitalized-command`](../test-cases/02-parser/cases/capitalized-command/input.txt), [`content-after-end`](../test-cases/02-parser/cases/content-after-end/input.txt) 외 50개 | [`parser.py:49`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L49), [`parser.py:187`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L187) |
| `SYN002` | 파서에 잘못된 형식의 토큰 목록이 전달되었다. | 없음 (테스트하지 않음) | [`parser.py:254`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L254) |
| `SYN003` | 입력 끝 토큰 뒤에 다른 토큰이 있다. | 없음 (테스트하지 않음) | [`parser.py:257`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L257) |
| `SYN004` | 구문이 너무 깊게 중첩되어 파싱할 수 없다. | 없음 (테스트하지 않음) | [`parser.py:272`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/parser.py#L272) |
| `AST001` | 파스 트리의 형식이 잘못되었거나 예상하지 않은 자식 또는 토큰이 있다. | 없음 (테스트하지 않음) | [`ast_builder.py:142`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L142) |
| `AST002` | 파스 규칙에 해당하는 AST 변환 규칙이 없다. | 없음 (테스트하지 않음) | [`ast_builder.py:136`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L136) |
| `AST003` | 숫자 토큰을 수로 변환할 수 없다. | 없음 (테스트하지 않음) | [`ast_builder.py:119`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L119) |
| `AST004` | 숫자 리터럴이 유한한 수의 표현 범위를 벗어난다. | 없음 (테스트하지 않음) | [`ast_builder.py:121`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L121) |
| `AST005` | 파스 트리가 너무 깊게 중첩되어 AST로 변환할 수 없다. | 없음 (테스트하지 않음) | [`ast_builder.py:151`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/ast_builder.py#L151) |
| `SEM001` | 같은 스코프에서 노드 이름을 두 번 선언했다. | [`duplicate-node`](../test-cases/03-semantic/cases/duplicate-node/input.txt) | [`semantic.py:27`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L27) |
| `SEM002` | 현재 스코프에서 접근할 수 있는 반복 변수 선언이 없다. | [`inner-variable-in-outer-loop`](../test-cases/03-semantic/cases/inner-variable-in-outer-loop/input.txt), [`loop-variable-after-loop`](../test-cases/03-semantic/cases/loop-variable-after-loop/input.txt), [`undefined-loop-variable`](../test-cases/03-semantic/cases/undefined-loop-variable/input.txt) 외 2개 | [`semantic.py:88`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L88) |
| `SEM003` | 현재 스코프에서 접근할 수 있는 노드 선언이 없다. | [`node-declared-in-foreach`](../test-cases/03-semantic/cases/node-declared-in-foreach/input.txt), [`node-name-case`](../test-cases/03-semantic/cases/node-name-case/input.txt), [`node-used-before-declaration`](../test-cases/03-semantic/cases/node-used-before-declaration/input.txt) 외 4개 | [`semantic.py:60`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L60) |
| `SEM004` | 컴파일 시 분모를 계산한 결과가 0이다. | [`divide-by-decimal-zero`](../test-cases/03-semantic/cases/divide-by-decimal-zero/input.txt), [`divide-by-function-zero`](../test-cases/03-semantic/cases/divide-by-function-zero/input.txt), [`divide-by-literal-zero`](../test-cases/03-semantic/cases/divide-by-literal-zero/input.txt) 외 5개 | [`semantic.py:99`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L99) |
| `SEM005` | 컴파일 시 제곱근의 인자를 계산한 결과가 음수다. | [`sqrt-negative-expression`](../test-cases/03-semantic/cases/sqrt-negative-expression/input.txt), [`sqrt-negative-literal`](../test-cases/03-semantic/cases/sqrt-negative-literal/input.txt) | [`semantic.py:112`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L112) |
| `SEM006` | 상수식의 계산 결과가 유한하지 않다. | [`constant-overflow`](../test-cases/03-semantic/cases/constant-overflow/input.txt) | [`semantic.py:74`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L74) |
| `SEM007` | AST에 지원하지 않는 함수가 있다. | 없음 (테스트하지 않음) | [`semantic.py:106`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L106) |
| `SEM008` | 의미 분석에 잘못되었거나 지원하지 않는 AST 구조가 전달되었다. | 없음 (테스트하지 않음) | [`semantic.py:34`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L34), [`semantic.py:117`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L117) |
| `SEM009` | AST가 너무 깊게 중첩되어 분석할 수 없다. | 없음 (테스트하지 않음) | [`semantic.py:134`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/semantic.py#L134) |
| `GEN001` | 코드 생성에 잘못된 분석 AST 또는 그리기 경로가 전달되었다. | 없음 (테스트하지 않음) | [`codegen.py:238`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L238) |
| `GEN002` | 코드 생성에 필요한 바인딩이 없거나 중복되었다. | 없음 (테스트하지 않음) | [`codegen.py:86`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L86) |
| `GEN003` | AST 노드, 연산자 또는 함수에 해당하는 WebAssembly 변환 규칙이 없다. | 없음 (테스트하지 않음) | [`codegen.py:103`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L103) |
| `GEN004` | AST가 너무 깊게 중첩되어 WebAssembly를 생성할 수 없다. | 없음 (테스트하지 않음) | [`codegen.py:247`](../../mini-tikz-2-wasm/src/mini_tikz_2_wasm/codegen.py#L247) |

## 그 밖의 오류 메시지

| 위치 | 발생 조건 | 표시 방식 |
|---|---|---|
| CLI | 명령 인수가 잘못되었거나 `--test`에 알 수 없는 단계 이름을 지정했다. | 표준 오류에 사용법 또는 알 수 없는 단계라는 메시지를 출력하고 종료 코드 `2`를 반환한다. |
| CLI | 컴파일러 단계가 구현되지 않았거나 예상치 못한 예외가 발생했다. | `--phase` 모드는 표준 오류에 `internal error: ...`를 출력하고 종료 코드 `1`을 반환한다. `--test` 모드는 해당 케이스를 `FAIL`로 표시하고 실행을 계속한다. |
| 단계별 API | 컴파일러 단계가 구현되지 않았다. | HTTP 501과 `error` 메시지를 반환한다. |
| 웹 편집기 | 단계 요청이 실패했거나 응답을 JSON으로 읽을 수 없다. | HTTP 상태 또는 서버나 브라우저의 오류 메시지를 표시한다. |
| 웹 편집기 | 생성된 Wasm 인스턴스를 만들 수 없거나 `draw()` 실행 중에 예외가 발생했다. | 오류 패널에 브라우저 예외 메시지를 표시한다. |
