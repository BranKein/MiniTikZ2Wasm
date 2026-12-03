#!/usr/bin/env sh
# MiniTikZ2Wasm command line: ./run.sh --phase {lex,parse,sema,ir} FILE [--output PATH]
#                              ./run.sh --test [STEP]   (runs docs/test-cases)
# Runs through uv from the repository root; relative file paths resolve from the caller's directory.
ROOT="$(cd "$(dirname "$0")" && pwd)"
exec uv run --quiet --package mini-tikz-2-wasm python "$ROOT/cli/main.py" "$@"
