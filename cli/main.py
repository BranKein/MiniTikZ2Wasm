"""Command line front end: `./run.sh --phase {lex,parse,sema,ir} FILE [--output PATH]`,
or `./run.sh --test [STEP]` to run the cases under `docs/test-cases/`.

Runs the compiler steps from `mini_tikz_2_wasm.STEPS` in order up to the chosen phase, each step
taking the previous step's `output` (the source text for the first one). It holds no compiler logic.

Exit codes: 0 = ok, 2 = the program is invalid (diagnostics on stderr), 1 = the compiler itself broke.
"""

import argparse
import base64
import json
import sys
from pathlib import Path

from mini_tikz_2_wasm import Diagnostic, STEPS

# CLI phase -> last STEPS entry to run. `sema` runs lex, parse and semantic (AST construction plus analysis).
PHASES = {"lex": "lex", "parse": "parse", "sema": "semantic", "ir": "codegen"}

EXIT_OK, EXIT_INTERNAL, EXIT_INVALID = 0, 1, 2

CASES_DIR = Path(__file__).resolve().parents[1] / "docs" / "test-cases"


def run_phase(phase, source):
    """Return `(output, errors)` of the phase's last step; stops at the first step with errors."""
    output = source
    for name, step in STEPS:
        result = step(output)
        if result.errors:
            return result.output, result.errors
        output = result.output
        if name == PHASES[phase]:
            break
    return output, []


def read_source(path):
    """Return nonblank source text or an input diagnostic."""
    try:
        source = Path(path).read_bytes().decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, Diagnostic("io", "source file must be UTF-8", code="IO002")
    except (OSError, ValueError) as exc:
        reason = exc.strerror if isinstance(exc, OSError) else str(exc)
        return None, Diagnostic("io", f"cannot read source file: {reason or 'input error'}", code="IO001")
    if not source.strip():
        return None, Diagnostic("io", "source is empty or contains only whitespace", code="IO004")
    return source, None


def step_dirs(step):
    """Step folders under CASES_DIR; `step` matches `00-global` or `global`, empty means all."""
    dirs = sorted(d for d in CASES_DIR.iterdir() if d.is_dir() and not d.name.startswith("_"))
    if step:
        dirs = [d for d in dirs if step in (d.name, d.name.partition("-")[2])]
    return dirs


def check_case(case_dir):
    """Run one case through the whole pipeline; return a list of mismatch lines (empty = pass)."""
    try:
        expected = json.loads((case_dir / "expected.json").read_text(encoding="utf-8"))
        want = (expected["ok"], sorted(e["code"] for e in expected["errors"]))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [f"bad expected.json: {type(exc).__name__}: {exc}"]
    source, error = read_source(case_dir / "input.txt")
    errors = [error] if error else []
    if not errors:
        try:
            _, errors = run_phase("ir", source)
        except Exception as exc:  # report and keep going with the other cases
            return [f"internal error: {type(exc).__name__}: {exc}"]
    got = (not errors, sorted(e.code or "?" for e in errors))
    if got == want:
        return []
    return [f"expected: ok={want[0]}, errors={want[1]}",
            f"actual:   ok={got[0]}, errors={got[1]}",
            *(f"  {e.format('input.txt')}" for e in errors)]


def run_cases(step):
    """`--test [STEP]`: run every case of the step (or of all steps); exit 0 only if all pass."""
    dirs = step_dirs(step)
    if not dirs:
        names = ", ".join(d.name.partition("-")[2] for d in step_dirs(""))
        print(f"unknown step {step!r}; choose one of: {names}", file=sys.stderr)
        return EXIT_INVALID
    passed = failed = 0
    for step_dir in dirs:
        cases = step_dir / "cases"
        for case_dir in sorted(cases.iterdir()) if cases.is_dir() else []:
            if not case_dir.is_dir() or case_dir.name.startswith("_"):
                continue
            problems = check_case(case_dir)
            print(f"{'FAIL' if problems else 'PASS'} {step_dir.name}/{case_dir.name}")
            for line in problems:
                print(f"    {line}")
            failed += bool(problems)
            passed += not problems
    print(f"\n{passed} passed, {failed} failed")
    return EXIT_INTERNAL if failed else EXIT_OK


def render(output):
    """Wasm bytes -> base64 text; everything else -> JSON text."""
    if isinstance(output, bytes):
        return base64.b64encode(output).decode("ascii")
    return json.dumps(output, indent=2, ensure_ascii=False)


def write_output(output, path):
    if path is None:
        print(render(output))
    elif isinstance(output, bytes):
        Path(path).write_bytes(output)
    else:
        Path(path).write_text(render(output) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="run.sh", description="MiniTikZ to Wasm compiler")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--phase", choices=list(PHASES), help="last phase to run")
    mode.add_argument("--test", nargs="?", const="", metavar="STEP",
                      help="run the docs/test-cases cases of STEP (e.g. global, lexer); all steps if omitted")
    parser.add_argument("file", nargs="?", help="MiniTikZ source file")
    parser.add_argument("-o", "--output", help="write the result to this file instead of stdout")
    args = parser.parse_args(argv)  # bad usage exits with 2 (argparse)
    if args.test is not None:
        if args.file or args.output:
            parser.error("--test takes no FILE or --output")
        return run_cases(args.test)
    if args.file is None:
        parser.error("--phase needs a FILE")

    source, error = read_source(args.file)
    if error:
        print(error.format(args.file), file=sys.stderr)
        return EXIT_INVALID

    try:
        output, errors = run_phase(args.phase, source)
        if errors:
            for error in errors:
                print(error.format(args.file), file=sys.stderr)
            return EXIT_INVALID
        write_output(output, args.output)
    except NotImplementedError as exc:
        print(f"internal error: not implemented: {exc}", file=sys.stderr)
        return EXIT_INTERNAL
    except OSError as exc:
        error = Diagnostic("io", f"cannot write output file: {exc.strerror or 'output error'}", code="IO003")
        print(error.format(args.output), file=sys.stderr)
        return EXIT_INTERNAL
    except Exception as exc:  # the compiler broke; keep the output free of tracebacks
        print(f"internal error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_INTERNAL
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
