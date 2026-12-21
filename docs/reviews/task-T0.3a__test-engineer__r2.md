<!-- task:T0.3a | reviewer: test-engineer | verdict: pass | 2026-12-21T20:49:05Z | S-0001 -->
## Evidence checked

Round 2. The round-1 response is docs/review_responses/T0.3a-round1.md and the fixes are in commit c32e67d. All commands were run by me on 2026-12-21. The main checkout was used read-only. Probes ran in a fresh `git clone` of c32e67d inside my scratchpad.

Diff d1f9011..c32e67d:
- Makefile: `uv run` becomes `uv run --locked` in lint and test.
- pyproject.toml: all 7 `extend-exclude` entries prefixed with `./`, `force-exclude` kept.
- pyproject.toml: new `[tool.pytest.ini_options]` with `testpaths = ["tests"]` and an `--ignore` of the harness test folder in addopts.
- uv.lock unchanged (sha256 e2fd45d0...). The working tree's packaging files equal c32e67d. D-0004 is on record.

Fresh clone:
- Plain `uv sync`: the 6 locked packages installed, exit 0.
- `make lint`: "uv run --locked ruff check . / All checks passed!", exit 0.
- `make test`: "test: no project tests yet", exit 0.

Depth probe, my round-1 probe rerun:
- The same bad file (unused import, mutable default, `np.random.rand`, bare `zip`) went into 18 paths:
  - 10 project folders: src, tests/sim, scripts, scripts/ops, analysis, experiments, configs, prompts, ops, paper.
  - The 6 nested paths that were SKIPPED in round 1: src/sim/data/loader.py, src/sim/tools/registry.py, src/sim/harness/runner.py, src/sim/llm/tools/parse.py, tests/data/conftest.py, tests/sim/data/fixtures.py.
  - 2 new nested paths: scripts/tools/fetch.py, analysis/harness/collect.py.
- Result: `make lint` exit 2. `ruff check --show-files .` lists all 18 as linted, and `ruff check . --output-format=concise` gives 5 errors for each of the 18 files.
- `ruff check src/sim/data/loader.py` (explicit path) now reports I001 F401 B006 NPY002 B905, "Found 5 errors.", exit 1. In round 1 this was "No Python files found ... All checks passed!", exit 0.
- Running ruff from tests/sim still picks up the project config and reports errors.

Protected folders still excluded:
- The same bad file in top-level tools/, harness/, data/derived/, data/simulated/ and .claude/: all five excluded from `--show-files`.
- `ruff check tools/probe.py tools/harness.py` (explicit paths): "warning: No Python files found under the given path(s)", exit 0, so force-exclude holds.
- In the clean clone, `git ls-files '*.py'` lists both harness test files, tools/harness.py, tools/hguard.py and 33 files under .claude. `--show-files .` lists only pyproject.toml, so the two-level harness-test-folder entry still excludes.

Lock-drift probe, my round-1 probe rerun:
- I deleted `"pytest==9.2.0",` from pyproject.toml.
- `make lint` and `make test` each print "error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided." with "make: *** [lint] Error 2" / "make: *** [test] Error 2", exit 2.
- uv.lock sha256 is e2fd45d0... before and after. `git status` shows only "M pyproject.toml".
- uv's exit 2 is not swallowed by the test target's exit-5 mapping.

Pytest settings:
- Bare `uv run --locked pytest -q --co` at the repo root: "no tests collected", exit 5. In round 1 it collected 27 harness tests.
- With two failing tests, one in tests/sim and one in tests/sim/harness: bare `uv run pytest -q` gives "2 failed", exit 1, and `make test` gives "2 failed ... Error 1", exit 2. The `--ignore` is exact and does not hide a nested folder named harness.

Main checkout at c32e67d:
- `uv lock --check`: exit 0.
- `uv sync --locked --dry-run`: "Would make no changes".
- `RUFF_NO_CACHE=true make lint`: "All checks passed!", exit 0.
- `--show-files .` lists pyproject.toml only.
- `./h check`: 15 PASS, no FAIL or WARN lines.

Limit, unchanged from round 1: the guard refuses inline scripts that mention the results folder, the generated-paper folder or the harness test folder, even in my scratch copy. I did not place probe files in those three folders. The first two hold no Python files today. They use the same `./` anchoring that I verified for data, tools, harness and .claude. sim-engineer's own probe also covers a nested results folder.

Round-1 findings, status:
- Nested folders silently excluded from lint (r1 blocking): resolved. Evidence above: 18 of 18 probe files linted, protected top-level folders still excluded, explicit-path behaviour correct on both sides.
- `uv run` without `--locked` (r1 major): resolved. Lock drift now fails `make lint` and `make test` with exit 2 and leaves uv.lock untouched.

## Findings

No blocking or major findings remain open.

- [minor] Started from inside tests/, `uv run pytest --co` still collects the 27 harness tests, because `--ignore` resolves relative to where pytest starts. This is the limit the response admits. It is in my write scope, and I will close it with `collect_ignore` in tests/conftest.py when I land the first project tests (T2.2, the same commit D-0004 names).
- [minor] Accepted as answered:
  - `required-version = ">=0.11"`: an older uv now fails loudly under `--locked`, not silently.
  - BLE001 `noqa` with a stated reason, where a broad catch is the design.
  - Misnamed test files: covered by D-0004's trigger at T2.2.
- [minor] `./h task show T0.3a` still has `"commit": null`. The files are in d1f9011 and c32e67d (verified). Whoever closes the task should record c32e67d.

## Questions

1. D-0004 ties removing the exit-5 pass to T2.2's first tests. Please put that line in the T2.2 brief now, so the trigger does not depend on anyone's memory.
2. Unchanged from round 1: is the guard meant to block scripts that only mention protected folder names outside the repository?

## Verdict

pass.

The acceptance text is met, and both round-1 findings that mattered are fixed and confirmed by rerunning my own probes:
- pyproject.toml and uv.lock pin every dependency, with hashes enforced.
- .python-version pins 3.12.13, and requires-python is ==3.12.*.
- Ruff lints project code at any depth and excludes the protected top-level folders.
- `uv sync` then `make lint` passes on a fresh clone and on main.

I would put my name to it.
