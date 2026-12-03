"""Command line front end: `./run.sh --phase {lex,parse,sema,ir} FILE [--output PATH]`.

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

# CLI phase -> last STEPS entry to run. `sema` therefore runs lex, parse, ast and analyze.
PHASES = {"lex": "lex", "parse": "parse", "sema": "analyze", "ir": "codegen"}

EXIT_OK, EXIT_INTERNAL, EXIT_INVALID = 0, 1, 2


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
    parser.add_argument("--phase", required=True, choices=list(PHASES), help="last phase to run")
    parser.add_argument("file", help="MiniTikZ source file")
    parser.add_argument("-o", "--output", help="write the result to this file instead of stdout")
    args = parser.parse_args(argv)  # bad usage exits with 2 (argparse)

    try:
        source = Path(args.file).read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        error = Diagnostic("io", "source file must be UTF-8", code="IO002")
        print(error.format(args.file), file=sys.stderr)
        return EXIT_INVALID
    except (OSError, ValueError) as exc:
        reason = exc.strerror if isinstance(exc, OSError) else str(exc)
        error = Diagnostic("io", f"cannot read source file: {reason or 'input error'}", code="IO001")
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
