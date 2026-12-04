import mini_tikz_2_wasm
from mini_tikz_2_wasm import Diagnostic, STEPS


def test_package_imports():
    assert mini_tikz_2_wasm


def test_step_names():
    assert [name for name, _ in STEPS] == ["lex", "parse", "ast", "analyze", "codegen"]


REFERENCE = r"""\begin{tikzpicture}
  \node (A) at (0,0) {};
  \node (B) at (0,2) {};
  \draw (A) -- (B);
  \foreach \i in {1,...,3} {
    \draw (\i, 0) -- (\i, {1 + cos(60)});
  }
\end{tikzpicture}"""


def test_steps_chain_on_the_reference_program():
    data = REFERENCE
    for name, step in STEPS:
        result = step(data)
        assert result.errors == [], name
        data = result.output
    assert data.startswith(b"\x00asm")


def test_diagnostic_dict():
    assert Diagnostic("syntax", "msg", 1, 2).to_dict() == {
        "kind": "syntax", "message": "msg", "line": 1, "column": 2,
    }
