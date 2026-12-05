# MiniTikZ2Wasm

컴파일러 수업 프로젝트. TikZ의 작은 부분집합이자 변형인 **MiniTikZ**를 **WebAssembly** 바이너리로 컴파일해서, HTML Canvas에 그림을 그린다.

English: [README.md](README.md)

> 상태: 컴파일러 4단계(lex → parse → semantic → codegen)와 웹 데모, CLI가 동작한다.

## 예제

```
\begin{tikzpicture}
  \node (A) at (0,0) {};
  \node (B) at (0,2) {};
  \draw (A) -- (B);
  \foreach \i in {1,...,3} {
    \draw (\i, 0) -- (\i, {1 + cos(60)});
  }
\end{tikzpicture}
```

기대 렌더: x = 0, 1, 2, 3 위치의 세로선 네 개, 그리고 x = 0 선의 양 끝점에 검은 점.

![예제를 실행한 화면: 왼쪽에 소스, 오른쪽에 캔버스 렌더](docs/images/example-render.png)

**라이브 데모:** <http://minitikz.yeonhyuk.me>

## 동작 방식

1. 사용자가 웹 페이지에 MiniTikZ 코드를 입력한다.
2. Python 백엔드가 컴파일러 각 단계(Lexer, Parser, Semantic analysis, Wasm 코드 생성)를 실행하고, 페이지가 단계별 결과를 보여 준다.
3. 생성된 `.wasm`이 브라우저에서 실행되어 캔버스에 그린다. 에러는 line, column 위치와 함께 보여 준다.

## 저장소 구조

| 폴더 | 설명 |
|---|---|
| [`mini-tikz-2-wasm/`](mini-tikz-2-wasm/README.ko.md) | 순수 Python 패키지로 만든 컴파일러 |
| [`web-be/`](web-be/README.ko.md) | FastAPI 백엔드: 컴파일러 단계마다 API 하나, 프런트도 같이 서빙 |
| [`web-fe/`](web-fe/README.ko.md) | 순수 HTML/CSS/JS 프런트엔드 (프레임워크·번들러 없음) |
| [`cli/`](docs/_ko/cli.md) | `./run.sh` 커맨드라인: 쉘에서 컴파일러 실행 (`--phase lex/parse/sema/ir`), 테스트 케이스 실행 (`--test`) |
| [`docs/`](docs/_ko/) | 제안서, 노트, 데모 설계, 컴파일러 단계 문서, 테스트 케이스 ([`docs/test-cases/`](docs/_ko/test-cases/README.md)) |

자세한 내용과 열린 질문: [docs/_ko/folder-structure.md](docs/_ko/folder-structure.md).

## 시작하기

[uv](https://docs.astral.sh/uv/)(Python 3.11 이상) 또는 Docker가 필요하다.

```sh
# uv 사용, 레포 루트에서
uv sync --all-packages
uv run --package web-be uvicorn app.main:app --reload --port 8000 --app-dir web-be
# http://localhost:8000 을 연다

# 또는 Docker
docker compose up --build
```

## 커맨드라인 (`run.sh`)

`./run.sh`는 쉘에서 uv를 통해 컴파일러를 실행한다. 레포 루트(또는 그 안의 폴더)에서 실행한다. 자세한 내용: [docs/_ko/cli.md](docs/_ko/cli.md).

```sh
./run.sh --phase lex   myfile.src                  # 토큰 (JSON)
./run.sh --phase parse myfile.src                  # 파스 트리 (JSON)
./run.sh --phase sema  myfile.src                  # 분석된 AST와 심볼 (JSON)
./run.sh --phase ir    myfile.src                  # Wasm 바이너리를 base64 한 줄로
./run.sh --phase ir    myfile.src --output out.wasm
```

- phase는 그 단계까지 모든 단계를 돌리고, 마지막 단계의 결과를 stdout에, 또는 `--output`(`-o`)으로 준 파일에 쓴다.
- 에러는 stderr에 한 줄씩 나온다: `myfile.src:7:13: error[SEM003]: undefined node 'b'`. 에러를 낸 첫 단계에서 멈춘다. 코드 목록: [docs/_ko/errors.md](docs/_ko/errors.md).
- 종료 코드: `0` 정상 프로그램, `2` 프로그램에 에러가 있거나 입력·인자가 잘못됨, `1` 컴파일러 내부 실패 또는 출력 파일을 쓸 수 없음.

## 테스트 케이스

예제이자 테스트 케이스는 [docs/test-cases/](docs/_ko/test-cases/README.md)에 단계별 폴더로 있다(`00-global`, `01-lexer`, `02-parser`, `03-semantic` 등). 케이스 하나는 `input.txt`(MiniTikZ 원본 소스), `expected.json`(`ok`와 기대 에러 코드), `case.md`(확인하려는 것)를 담은 폴더다. 정상 케이스와 렉싱 전 에러는 `00-global`에 있고, 단계 폴더에는 그 단계가 내는 에러만 있다. 한국어 `case.md`는 `docs/_ko/test-cases/`에 있다.

테스트 케이스 러너로 돌린다:

```sh
./run.sh --test               # 모든 단계 폴더
./run.sh --test global        # 단계 폴더 하나: 00-global
./run.sh --test 03-semantic   # 번호는 생략 가능: `semantic`도 된다
```

- 케이스마다 전체 파이프라인을 `codegen`까지 돌리고(에러를 낸 첫 단계에서 멈춤), `ok`와 에러 코드를 `expected.json`과 순서 무시하고 비교한다. 메시지, 위치, Wasm 출력은 비교하지 않는다.
- 케이스마다 `PASS` 또는 `FAIL`을 출력하고(실패하면 기대 코드와 실제 코드, 진단 메시지도), 마지막에 요약을 출력한다.
- 종료 코드: `0` 모두 통과, `1` 실패한 케이스가 있음, `2` 알 수 없는 단계 이름.
- `_`로 시작하는 폴더(`_template` 등)는 건너뛴다. 새 케이스는 `docs/test-cases/_template/`을 복사해서 시작한다.

### 단위 테스트

```sh
uv run --package mini-tikz-2-wasm pytest
uv run --package mini-tikz-2-wasm pytest cli/tests
uv run --package web-be pytest
```

## 문서

- [프로젝트 제안서](docs/_ko/project-proposal.md)
- [프로젝트 노트 (수업 제약)](docs/_ko/project-notes.md)
- [데모 웹 구상](docs/_ko/demo-web-design.md)
- [폴더 구조](docs/_ko/folder-structure.md)
- [커맨드라인](docs/_ko/cli.md)
- [컴파일러 진단](docs/_ko/errors.md)
- [테스트 케이스](docs/_ko/test-cases/README.md)
- [컴파일러 단계](docs/_ko/compiler-steps/README.md), [단계 제안](docs/_ko/compiler-steps/proposal.md)

## 기여

- 컴파일러 로직: [@6QB6](https://github.com/6QB6). 웹, 백엔드, 테스트: [@BranKein](https://github.com/BranKein).
- 푸시 전에 테스트를 꼭 돌린다.
- 기여자·에이전트 규칙: [AGENTS.md](AGENTS.md).
