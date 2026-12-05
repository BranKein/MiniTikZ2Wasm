# AI 사용 내역

English: [../AI_USAGE.md](../AI_USAGE.md)

각자 자기 부분을 쓴다. `TODO`로 표시한 항목은 작성자가 채워야 한다.

## 김연혁 (웹, 백엔드, 테스트)

### 1. 사용한 AI 도구와 단계

| 도구 | 단계 |
|---|---|
| Claude Code | 설계 논의, 문서, 웹 프런트엔드와 백엔드, 리팩터링(AST와 semantic 단계 합치기), 테스트 케이스 검토 |
| Codex (Claude Code 플러그인 경유) | 보일러플레이트와 스캐폴딩, 상세한 브리프에 따른 코드 작성 |

### 2. AI가 도움이 된 예

AI가 테스트 케이스를 다양하고 꼼꼼하게 준비해 줬다. [`docs/test-cases/`](test-cases/README.md)에 컴파일러 단계별 폴더로 총 122개(정상 30, 에러 92)가 있다. 내가 떠올리지 못했을 케이스도 있었다. 파일 맨 앞의 UTF-8 BOM(`utf8-bom`), 제어 문자와 NUL, 이모지와 비ASCII 문자, `.5`나 `5.` 같은 숫자, 점 두 개로 쓴 범위, 상수식으로 나누기, 가려진 루프 변수 등이다. 예를 들어 BOM 케이스는 백엔드 lex 단계의 실제 버그를 드러냈고, 그 버그를 고쳤다. 각 케이스와 기대 에러 코드는 내가 검토했다.

### 3. AI가 틀린 예

백엔드 lex 단계가 맨 앞의 UTF-8 BOM을 처리하지 못했고, 일부 테스트는 낡아서 현재 동작과 맞지 않았다. BOM 테스트 케이스가 이를 드러냈다. 백엔드가 BOM을 제거하도록 고치고 낡은 테스트를 갱신했다(PR #14).

합친 뒤 단계 문서 번호를 다시 매길 때, AI가 제목 번호를 5→4로 바꾸고 이어서 4→3으로 바꾸는 `sed` 명령을 한 번에 실행해서 codegen 제목 번호가 잘못 나왔다. diff를 리뷰하다 발견해서 제목을 직접 고쳤다. 그 뒤로는 이름 변경을 하나씩 적용하고 확인하도록 했다.

### 4. 테스트 방법

- 케이스 선별: AI가 단계마다 후보 케이스를 길게 나열했다. 그중 실제로 고려해야 하는 케이스와 아닌 케이스를 내가 골랐고, 정해지지 않은 규칙(`\begin{tikzpicture}` 래퍼 필수, UTF-8만 허용, 소수 `\foreach` 경계와 루프 변수 섀도잉 허용 등)도 내가 결정했다. 케이스는 [`docs/test-cases/`](test-cases/README.md)에 있다(`input.txt`, `expected.json`, `case.md`).
- 직접 실행과 걸러내기: `./run.sh --test`로 모든 케이스를 직접 돌려서 실패를 true positive(구현이 틀렸으니 코드를 고친다)와 false positive(케이스가 다른 규칙을 가정했으니 케이스를 고친다)로 나눴다. 예를 들어 `foreach-decimal-bound`와 `shadowed-loop-variable`은 에러를 기대했지만 TikZ도 둘 다 허용하고 구현도 이미 처리하고 있어서 케이스를 고쳤다.- 생성: `web-fe/js/cases.js`는 `web-fe/scripts/build_cases.py`가 테스트 케이스 폴더에서 생성한다.
- 러너: `./run.sh --test`는 모든 케이스를 파이프라인에 돌려 `ok`와 에러 코드를 비교한다. `pytest`는 컴파일러 패키지, CLI, 백엔드 API를 검사한다.

### 5. 한 줄씩 설명할 수 있는 파일

- `cli/main.py`
- `mini-tikz-2-wasm/src/mini_tikz_2_wasm/errors.py`

## 팀원 (컴파일러 로직, 에러코드 초안)

### 1. 사용한 AI 도구와 단계

`TODO`

### 2. AI가 도움이 된 예

`TODO`

### 3. AI가 틀린 예

`TODO`

### 4. 테스트 방법

`TODO`

### 5. 한 줄씩 설명할 수 있는 파일

`TODO`: 두 개를 고른다. 예: `mini-tikz-2-wasm/src/mini_tikz_2_wasm/`에서.
