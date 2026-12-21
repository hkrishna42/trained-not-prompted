# D-0003: Python 3.12 and exact pins for the project toolchain

- Date: 2026-12-21T20:34:04Z
- Actor: sim-engineer
- Session: S-0001
- Task: T0.3a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T0.3a sets up packaging before any research code exists. Owners will later add torch, stable-baselines3, gymnasium, numpy, statsmodels (and vLLM on vast.ai, linux x86_64). Project code needs Python 3.10 or later; the system python3 3.9.10 runs ./h (stdlib only) and stays untouched. uv 0.11.12 is installed with CPython 3.11.15, 3.12.13 and 3.13.13. The simulator's name is undecided (H8), so there is no package directory. Ruff 0.17.8's default rule set (407 rules) already covers most of bugbear but not NPY002.

## Options considered

Interpreter: (a) 3.11, (b) 3.12, (c) 3.13. requires-python: open floor '>=3.12' vs one minor '==3.12.*'. Direct dependencies: version ranges with uv.lock doing the pinning vs exact '==' pins plus uv.lock. Packaging: packaged project with a placeholder package vs non-packaged (tool.uv package=false). Lint rules: ruff defaults vs defaults plus all of B and NPY.

## Decision

requires-python '==3.12.*'; .python-version should read 3.12.13, the interpreter the lock and venv were built with (the guard refused sim-engineer that file, so the lead routes it). Every direct dependency pinned exactly with '==' in pyproject.toml (now ruff==0.17.8, pytest==9.2.0 in the dev group); uv.lock pins every transitive dependency with hashes; reproductions use 'uv sync --locked'. tool.uv package=false until H8 names the package, required-version '>=0.11'. Ruff lints with its defaults plus extend-select B and NPY (adds 14 rules, including NPY002 and B905).

## Why

3.12 is the newest minor with long, broad wheel coverage for the whole planned stack on macOS arm64 and linux x86_64; 3.13 has thinner GPU-stack coverage and 3.11 gains nothing. Bounding requires-python to one minor makes uv resolve for 3.12 only, so the lock has no forks for interpreters nobody runs. Exact pins make every upgrade a visible diff and a deliberate act: a numpy or torch bump can change random streams and numerics, and a ruff bump changes lint verdicts. Non-packaged lets uv lock without inventing a package name. NPY002 flags the legacy global np.random state, which would break the seeded, per-stream determinism the simulator needs; B905 flags zip without strict, a silent truncation risk in array code.

## How we would know it was wrong

A dependency a later task needs has no 3.12 wheel for macOS arm64 or linux x86_64, or requires 3.13; 'uv sync --locked' on a fresh clone (T0.3 check, vast.ai) fails or installs different versions; exact pins block a needed security or bug fix for long stretches; or the B/NPY rules mostly yield false positives that agents silence with noqa.
