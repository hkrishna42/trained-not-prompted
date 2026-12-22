#!/usr/bin/env bash
# Lab harness entry point. Works from the main checkout and from any git worktree.
exec uv run --no-project --python 3.12.13 python "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/tools/harness.py" "$@"
