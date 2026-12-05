"""CLI tests with fake steps, so they do not depend on the compiler being implemented."""

import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import main as cli  # noqa: E402
from mini_tikz_2_wasm import Diagnostic, StepResult  # noqa: E402


def fake_steps(fail_at=None):
    def make(name):
        def step(data):
            if name == fail_at:
                return StepResult(None, [Diagnostic("syntax", "bad", 2, 5)])
            if name == "codegen":
                return StepResult(b"\x00asm")
            return StepResult({"step": name, "input": data})
        return step
    return [(n, make(n)) for n in ("lex", "parse", "semantic", "codegen")]


@pytest.fixture
def src(tmp_path):
    path = tmp_path / "a.src"
    path.write_text("hello", encoding="utf-8")
    return str(path)


def test_sema_runs_through_semantic(monkeypatch, capsys, src):
    monkeypatch.setattr(cli, "STEPS", fake_steps())
    assert cli.main(["--phase", "sema", src]) == 0
    assert json.loads(capsys.readouterr().out)["step"] == "semantic"


def test_ir_prints_base64(monkeypatch, capsys, src):
    monkeypatch.setattr(cli, "STEPS", fake_steps())
    assert cli.main(["--phase", "ir", src]) == 0
    assert base64.b64decode(capsys.readouterr().out) == b"\x00asm"


def test_output_file(monkeypatch, capsys, src, tmp_path):
    monkeypatch.setattr(cli, "STEPS", fake_steps())
    out = tmp_path / "o.wasm"
    assert cli.main(["--phase", "ir", src, "--output", str(out)]) == 0
    assert out.read_bytes() == b"\x00asm"
    assert capsys.readouterr().out == ""


def test_errors_exit_2(monkeypatch, capsys, src):
    monkeypatch.setattr(cli, "STEPS", fake_steps(fail_at="parse"))
    assert cli.main(["--phase", "ir", src]) == 2
    captured = capsys.readouterr()
    assert captured.out == "" and "2:5: error: bad" in captured.err


def test_not_implemented_exit_1(monkeypatch, src, capsys):
    def not_implemented(_data):
        raise NotImplementedError("lex")

    monkeypatch.setattr(cli, "STEPS", [("lex", not_implemented)])
    assert cli.main(["--phase", "lex", src]) == 1
    err = capsys.readouterr().err
    assert "internal error" in err and "Traceback" not in err


def test_unreadable_input_exit_2(tmp_path, capsys):
    bad = tmp_path / "bad.src"
    bad.write_bytes(b"\xff\xfe\x00")
    assert cli.main(["--phase", "lex", str(bad)]) == 2
    assert cli.main(["--phase", "lex", str(tmp_path / "missing")]) == 2


def test_read_failures_exit_2(tmp_path, capsys):
    assert cli.main(["--phase", "lex", str(tmp_path)]) == 2  # a directory
    locked = tmp_path / "locked.src"
    locked.write_text("x")
    locked.chmod(0)
    try:
        assert cli.main(["--phase", "lex", str(locked)]) == 2  # no permission (when not root)
    finally:
        locked.chmod(0o644)
    assert cli.main(["--phase", "lex", "bad\0path"]) == 2
    assert "Traceback" not in capsys.readouterr().err


def make_case(root, step, name, source, expected):
    case = root / step / "cases" / name
    case.mkdir(parents=True)
    (case / "input.txt").write_text(source, encoding="utf-8")
    (case / "expected.json").write_text(json.dumps(expected), encoding="utf-8")


@pytest.fixture
def cases(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "CASES_DIR", tmp_path)
    monkeypatch.setattr(cli, "STEPS", [("lex", lambda s: StepResult(
        errors=[Diagnostic("syntax", "bad", 1, 1, code="SYN001")] if "bad" in s else []))])
    make_case(tmp_path, "00-global", "ok", "fine", {"ok": True, "errors": []})
    make_case(tmp_path, "01-lexer", "bad", "bad", {"ok": False, "errors": [{"code": "SYN001"}]})
    make_case(tmp_path, "_template", "_example", "bad", {"ok": True, "errors": []})
    return tmp_path


def test_test_runs_all_steps(cases, capsys):
    assert cli.main(["--test"]) == 0
    out = capsys.readouterr().out
    assert "PASS 00-global/ok" in out and "PASS 01-lexer/bad" in out and "_template" not in out


def test_test_selects_step_by_short_or_full_name(cases, capsys):
    assert cli.main(["--test", "global"]) == 0
    assert cli.main(["--test", "01-lexer"]) == 0
    out = capsys.readouterr().out
    assert "00-global/ok" in out and "01-lexer/bad" in out


def test_test_mismatch_exit_1(cases, capsys):
    make_case(cases, "01-lexer", "wrong", "bad", {"ok": False, "errors": [{"code": "OTHER"}]})
    assert cli.main(["--test", "lexer"]) == 1
    assert "FAIL 01-lexer/wrong" in capsys.readouterr().out


def test_test_unknown_step_exit_2(cases, capsys):
    assert cli.main(["--test", "nope"]) == 2
    assert "global" in capsys.readouterr().err


def test_unwritable_output_exit_2(src, tmp_path, capsys):
    out = tmp_path / "missing-dir" / "out.json"
    assert cli.main(["--phase", "lex", src, "-o", str(out)]) == 2
    err = capsys.readouterr().err
    assert "error[IO003]" in err and "Traceback" not in err
