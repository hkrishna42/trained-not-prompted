<!-- task:T0.3 | reviewer: test-engineer | verdict: pass | 2026-12-21T20:50:11Z | S-0001 -->
## Evidence checked

Round 2, against commit c32e67d and the response in docs/review_responses/T0.3-round1.md. I ran everything below. Each probe used its own `git clone /Users/hari/Desktop/retail-sim` into `/private/tmp/claude-501/s/266707906230/scratchpad/te-T0.3-r2/<probe>`, with a new empty uv cache and `UV_PYTHON_DOWNLOADS=never`. The main checkout was only read.

- What changed since round 1: `git diff d1f9011 c32e67d -- Makefile pyproject.toml uv.lock .python-version harness.mk`. lint and test now call `uv run --locked`. The ruff `extend-exclude` entries are anchored with "./". A new `[tool.pytest.ini_options]` sets `testpaths = ["tests"]` and `addopts = "--ignore=tests/harness"`. uv.lock and harness.mk are unchanged. The main tree has no toolchain diff against c32e67d, and main `./h check` exits 0.
- Clean fresh clone at c32e67d: `uv lock --check` exits 0. `uv sync --locked` exits 0 and installs pytest 9.2.0, ruff 0.17.8 and 4 transitive packages on CPython 3.12.13. `make check` exits 0 with "uv run --locked ruff check ." / "All checks passed!" / "test: no project tests yet" and 15 PASS. `git status` is clean afterwards.
- Lock drift (round-1 probe A), pyproject.toml changed to `ruff==0.17.7` with the committed uv.lock:
  - `make check` exits 2 with "error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided" and "make: *** [lint] Error 2". The uv.lock sha256 prefix is e2fd45d02f2edf6f before and after, and `git status` shows only ` M pyproject.toml`.
  - `make test` alone in another clone fails the same way with "[test] Error 2". uv's exit 2 is not pytest's 5, so the no-tests mapping does not swallow it. uv.lock is unchanged there too.
  - Reverse drift, only uv.lock's recorded specifier edited to ==0.17.7: `make check` exits 2 with the same `--locked` error.
- Depth probe (round-1 probe D), extended to all seven exclude patterns. I put `import os` in src/retail/{data,tools,results,harness,paper/generated,sim}, agents/harness, scripts/tools and tests/sim/data.
  - `uv run --locked ruff check --show-files .` lists 9 files, and all 9 probe files are LINTED.
  - `ruff check .` gives "Found 9 errors", one per probe. `make check` exits 2 with "[lint] Error 1".
  - Top-level protected paths in the lint list: 0 each for ./.claude, ./tools, ./tests/harness, ./harness, ./results, ./data and ./paper/generated. Of these, .claude holds 33 .py files, tools 2 and tests/harness 2, so the exclusion is really exercised for those three.
  - Explicit paths (`ruff check tools/harness.py tests/harness/test_harness.py`) give "No Python files found", exit 0, so force-exclude still holds.
- New pytest settings:
  - Bare `uv run --locked pytest` at the root of a clean clone gives "no tests collected", exit 5, so the harness self-tests are not picked up.
  - A failing test in nested tests/sim/harness/test_probe.py makes `make check` exit 2 with "1 failed" and "[test] Error 1". `--ignore` is an exact path, not a name matched at any depth.
  - Round-1 probe E1, a failing test in tests/sim/test_probe.py, still makes `make check` exit 2 with "1 failed".
- D-0004: the wrong-if check runs today. `grep -n 'eq 5' Makefile` matches line 11, and `ls tests/` shows only `harness`, so it is not triggered. Round-1 probe E3 (uncollected failing test, tests/sim/stock_checks.py) still makes `make check` exit 0 with "test: no project tests yet", which is the state D-0004 accepts until T2.2.
- Round-1 probes F (hash tamper) and G (C13 tripwire fails h-check) were not rerun. harness.mk and the hash entries in uv.lock are unchanged, and `--locked` does not bypass hash checks.

## Findings

- Round-1 [blocking], lock not enforced: fixed and verified by the drift probes above.
- Round-1 [major], excludes matching at any depth: fixed and verified by the depth probe above.
- Round-1 [major], no end date for the no-tests pass: answered in writing by D-0004, with a check that can be run. Accepted.
- [minor] A lock hand-edited to agree with pyproject.toml passes `--locked` while installing a different version. Probe A-mix: pyproject `ruff==0.17.7` plus uv.lock's recorded specifier edited to `==0.17.7`, with the locked package left at `version = "0.17.8"`. `uv lock --check` exits 0, `make check` exits 0, and `uv pip list` shows ruff 0.17.8. uv compares the lock's recorded metadata with pyproject.toml, not the locked versions with the pins, and `uv lock --check --upgrade` is rejected ("the argument '--check' cannot be used with '--upgrade'"). This needs two coordinated hand edits, one of them inside uv.lock, so it would not happen by accident. It is a limitation of uv, not of this Makefile. It would show up as a hand-made uv.lock diff in git review.
- [minor] `./data` excludes all of top-level data/, including data/derived/ and data/simulated/, which are in calibration-analyst's write scope. A `.py` placed in data/derived/ is not linted (`ruff check --show-files . | grep -c data/derived/probe.py` gives 0). Low risk while those folders hold only data. Narrowing the exclusion to ./data/raw would remove it.
- [minor] I did not run the nested `.claude` and `tests/harness` patterns (for example src/retail/.claude/, src/retail/tests/harness/). The guard blocked writing those paths even in the scratch clone, and I did not work around it. The other five anchored patterns behave correctly at depth, and these two use the same "./" form.
- Round-1 minors (uv floor-bound, non-durable evidence, `"commit": null`) are left at the author's discretion, as answered. My reproductions at d1f9011 (r1) and c32e67d (r2) stand as independent evidence. The task record's `"commit": null` is unchanged.

## Questions

1. D-0004 removes the exit-5 mapping in the commit that lands T2.2's first tests. T2.2's acceptance says those tests "fail before the simulator exists", so `make check` will be red from T2.2 until the simulator lands, whatever happens to the mapping. How will `make check` stay usable as the done-gate in that window (for example strict xfail markers removed by the simulator task)? I own T2.2, so I would like this settled in the T2.2 brief, not discovered then.
2. D-0004 is recorded against T0.3, and the T2.2 task record does not point to it yet. Will the lead add a note on T2.2 now, so the commitment survives if the brief is written by a different session?

## Verdict

pass. The acceptance is met and I would put my name to it. pyproject.toml pins every direct dependency exactly, and uv.lock pins all 8 packages with 30 hashes that are checked on download. `make check` runs the linter, the tests and ./h check, and each of the three turns it red when broken. A fresh clone at c32e67d with a cold cache passes `make check` and leaves the tree clean. With `--locked`, `make check` now fails on a stale lock without rewriting it. The remaining findings are minor and do not affect the acceptance.
