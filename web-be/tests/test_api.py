import base64

import pytest
from fastapi.testclient import TestClient

from app.main import StepRequest, app, make_step_handler
from mini_tikz_2_wasm import Diagnostic, StepResult

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_steps():
    response = client.get("/api/steps")
    assert response.status_code == 200
    assert response.json() == {"steps": ["lex", "parse", "ast", "analyze", "codegen"]}


REFERENCE = r"""\begin{tikzpicture}
  \node (A) at (0,0) {};
  \node (B) at (0,2) {};
  \draw (A) -- (B);
  \foreach \i in {1,...,3} {
    \draw (\i, 0) -- (\i, {1 + cos(60)});
  }
\end{tikzpicture}"""


def test_every_step_runs_on_the_reference_program():
    data = REFERENCE
    for name in ["lex", "parse", "ast", "analyze", "codegen"]:
        response = client.post(f"/api/{name}", json={"input": data})
        assert response.status_code == 200, name
        body = response.json()
        assert body["errors"] == [], name
        data = body["output"]
    assert base64.b64decode(data["wasmBase64"]).startswith(b"\x00asm")


def test_unimplemented_step_is_501():
    def not_implemented(_value):
        raise NotImplementedError

    handler = make_step_handler("fake", not_implemented)
    response = handler(StepRequest(input="x"))
    assert response.status_code == 501


@pytest.mark.parametrize("source", ["", "   ", "\n\n", "\ufeff", "\ufeff \n"])
def test_empty_source_is_io004(source):
    body = client.post("/api/lex", json={"input": source}).json()
    assert [e["code"] for e in body["errors"]] == ["IO004"]


def test_leading_bom_is_dropped():
    with_bom = client.post("/api/lex", json={"input": "\ufeff" + REFERENCE}).json()
    without = client.post("/api/lex", json={"input": REFERENCE}).json()
    assert with_bom == without and with_bom["errors"] == []


def test_handler_returns_output_and_errors():
    handler = make_step_handler("fake", lambda value: StepResult([value], [Diagnostic("syntax", "m", 1, 2)]))
    assert handler(StepRequest(input="a")) == {
        "output": ["a"],
        "errors": [{"kind": "syntax", "message": "m", "line": 1, "column": 2}],
    }


def test_handler_base64_encodes_bytes():
    handler = make_step_handler("fake", lambda value: StepResult(b"\x00asm"))
    assert handler(StepRequest(input={})) == {"output": {"wasmBase64": "AGFzbQ=="}, "errors": []}


def test_serves_front_end():
    response = client.get("/")
    assert response.status_code == 200
    assert "MiniTikZ2Wasm" in response.text

    response = client.get("/js/main.js")
    assert response.status_code == 200
