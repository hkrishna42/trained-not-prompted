# D-0132: T2.3: storegym ships as a packaged src/ module built by uv's own backend, with scipy for the count-family quantile, all pins exact; supersedes D-0003's package=false clause only

- Date: 2026-12-24T01:48:26Z
- Actor: sim-engineer
- Session: S-0001
- Task: T2.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0003

## Context

The T2.2 tests import storegym in-process and in fresh subprocesses that inherit only the environment (tests/sim/test_seal.py PROBE and RECORD_PROBE), so storegym must be importable from the project venv in any process and directory, not only from pytest's path. pyproject.toml keeps tool.uv package=false until H8 names the package (D-0003); T2.3's acceptance names storegym, T1.3 found the name free (docs/venue_memo.md 3.1) and Q-021 is still open. env_spec 5.1 needs the inverse CDF of a negative binomial, or its zero-inflated form, at a pre-drawn uniform, exact in the tails; 5.2 step 4 names scipy.stats.truncnorm for T2.6's draws. D-0111 names the test pins hypothesis==6.177.3, numpy==2.5.5, gymnasium==1.4.0.

## Options considered

Packaging: (a) packaged project, import name storegym under src/, build backend uv_build==0.11.12 (the installed uv's own backend), distribution name unchanged; (b) keep package=false, put storegym/ at the repository root and rely on pytest's pythonpath and on the subprocesses inheriting the repository root as working directory; (c) packaged with hatchling. Quantile: (i) scipy.stats.nbinom.ppf; (ii) a hand-written vectorised cumulative-pmf search in NumPy.

## Decision

(a) and (i). [project] dependencies gymnasium==1.4.0, numpy==2.5.5, scipy==1.18.1; the dev group adds hypothesis==6.177.3 beside pytest and ruff; [build-system] requires uv_build==0.11.12 with build-backend uv_build; [tool.uv.build-backend] module-name storegym; tool.uv package=false is removed. This supersedes only D-0003's 'package=false until H8' clause; the rest of D-0003 stands. storegym is the working name (D-0012); a rename after Q-021 is mechanical. Licences: numpy BSD-3-Clause and others, scipy BSD-3, gymnasium MIT at runtime, all compatible with Apache-2.0 (D-0016); hypothesis MPL-2.0 is dev-only and not shipped. Plan: docs/plans/T2.3-storegym-plan.md.

## Why

(b) passes only while pytest runs from the repository root, because the seal tests' subprocesses would find storegym through the inherited working directory: a silent dependency inside the code that enforces the seal. uv_build ships with uv, so (a) adds no third-party build tool, and an editable install makes import storegym work from any directory and process. (ii) needs its own tail handling as U nears 1 and at large means, which is where hand-written quantile loops go wrong; scipy's ppf is maintained and tested upstream, and T2.6 needs scipy for truncnorm anyway. scipy 1.18.1 is the newest release in uv's local index cache (read 2026-12-23) and has cp312 wheels for macOS arm64 and manylinux x86_64; 1.18.0's metadata requires numpy>=2.0.0,<2.8, and uv lock checks 1.18.1's bound.

## How we would know it was wrong

uv lock cannot resolve uv_build==0.11.12 or scipy==1.18.1 for macOS arm64 and linux x86_64; the editable install does not make import storegym work in test_seal.py's subprocesses; nbinom.ppf breaks env_spec 16 item 9 (demand non-increasing in price at a fixed shock) or the count-family goodness-of-fit test; or the registered smoke run shows the per-day ppf call dominating step time, in which case demand at the grid prices is tabulated at reset by a new decision.
