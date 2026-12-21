#!/usr/bin/env bash
# Lab harness entry point. Works from the main checkout and from any git worktree.
exec python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/tools/harness.py" "$@"
