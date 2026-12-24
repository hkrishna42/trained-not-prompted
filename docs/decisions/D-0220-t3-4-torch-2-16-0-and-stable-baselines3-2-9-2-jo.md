# D-0220: T3.4: torch 2.16.0 and stable-baselines3 2.9.2 join the dependencies (with cloudpickle 3.1.3 and torch's transitive packages); sim-engineer pins them in uv.lock before the cited runs

- Date: 2026-12-24T20:13:20Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.3: Stable-Baselines3 is the cross-check's library and T3.4 adds and pins it. Neither torch nor SB3 is in uv.lock, which is sim-engineer's. On 2026-12-24, PyPI's latest were stable-baselines3 2.9.2 (requires torch >= 2.8, gymnasium < 2.0, numpy < 3.0) and torch 2.16.0 (Python >= 3.11). The lab pins gymnasium 1.4.0, numpy 2.5.5, scipy 1.18.1, Python 3.12.

## Options considered

(a) the latest of both, pinned exactly; (b) an older torch; (c) SB3 as a dev-only dependency group

## Decision

(a). Direct dependencies stable-baselines3==2.9.2 and torch==2.16.0. A scratch venv (uv sync --no-editable --frozen, then uv pip install of the two) resolved exactly these new packages: cloudpickle 3.1.3, filelock 4.7.0, fsspec 2026.9.0, jinja2 3.1.6, markupsafe 3.0.4, mpmath 1.3.0, networkx 3.7, setuptools 84.2.1, sympy 1.14.0, torch 2.16.0, stable-baselines3 2.9.2, with gymnasium 1.4.0, numpy 2.5.5 and scipy 1.18.1 unchanged. Every T3.4 test and run so far used that venv. sim-engineer adds both to pyproject.toml and uv.lock; the cited runs record the versions (crosscheck's result.json does).

## Why

Both versions accept the lab's existing pins, so nothing else moves. The PPO arm itself needs torch at train and evaluation time, so torch is a runtime dependency; SB3 is needed only by the cross-check and its tests but is small, and one environment is simpler to reproduce than a group the runner must remember.

## How we would know it was wrong

uv lock resolves different transitive versions from those listed, or the locked environment changes any T3.4 test outcome or the cross-check's numbers relative to the scratch venv's.
