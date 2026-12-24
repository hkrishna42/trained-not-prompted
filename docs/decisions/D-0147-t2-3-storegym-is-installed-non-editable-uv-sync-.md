# D-0147: T2.3: storegym is installed non-editable (uv sync/run --no-editable) with cache-keys on its sources, because the editable .pth is skipped on this machine; supersedes D-0132's install mode only

- Date: 2026-12-24T03:05:52Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0132

## Context

D-0132 chose an editable install so that import storegym works in every process, and named its wrong-if: the editable install does not make import storegym work in test_seal.py's subprocesses. That fired. On this machine every file under a dot-directory (.venv, and the whole worktree under .claude/) gets the macOS UF_HIDDEN flag within about a second of being written, and CPython 3.12.13's site.py skips hidden .pth files (gh-113659). So the editable install's trained_not_prompted.pth is ignored and import storegym fails in pytest and in every subprocess. The main checkout's .venv shows the same flag (its _virtualenv.pth is hidden since 2026-12-21). Seen in the worktree: uv sync --reinstall-package wrote the .pth unhidden, and it was hidden again before the next interpreter start.

## Options considered

(a) install the project non-editable (uv sync --no-editable, uv run --no-editable), and add tool.uv cache-keys on pyproject.toml, uv.lock, src/**/*.py and the git commit so the installed copy is rebuilt whenever a source changes; (b) flat layout with storegym at the repository root and package=false, relying on the working directory being on sys.path (D-0132 rejected this: the seal's subprocess tests would pass only from the root); (c) chflags nohidden after every sync (manual, races the flagging, not reproducible); (d) a non-dot venv path through UV_PROJECT_ENVIRONMENT (no pyproject setting exists, and inside the worktree every path is hidden anyway); (e) PYTHONPATH=src on every command (cwd-dependent, as (b)).

## Decision

(a). Everything else in D-0132 stands: src/ layout, uv_build==0.11.12, module-name storegym, the pins gymnasium==1.4.0, numpy==2.5.5, scipy==1.18.1, hypothesis==6.177.3. Every command that imports storegym carries --no-editable: uv sync --locked --no-editable, uv run --locked --no-editable pytest ..., uv run --locked --no-editable python -m scripts.bench. A command without it makes uv switch back to the editable install, and import storegym then fails loudly (ModuleNotFoundError), never silently on stale code.

## Why

A non-editable install puts storegym/ itself in site-packages, so importing it needs no .pth file and works in every process and directory, which is what the seal tests need. The hidden flag does not stop Python importing .py files (numpy's are hidden too and import). Staleness is the one risk of a non-editable install: checked in the worktree, an edit to src/storegym/assign.py was not seen without cache-keys and was seen with them (uv rebuilt the package on the next uv run). For cited runs it also means the code that runs is a build of the committed tree.

## How we would know it was wrong

A uv run --no-editable executes storegym code that differs from src/ at that moment (a stale build), or import storegym fails in a subprocess under the non-editable install, or the hidden flagging stops and the editable install works again, in which case D-0132's install mode can be restored by a new decision.
