#!/usr/bin/env bash
# Lab harness entry point. Works from the main checkout and from any git worktree.
py=$(uv python find --system 3.12.13) || { echo "h: Python 3.12.13 not found; run: uv python install 3.12.13" >&2; exit 2; }
# -I: the library is searched in Python's own folders alone. Without it a tools/argparse.pyc would play in place of the library's
exec "$py" -I "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/tools/harness.py" "$@"
