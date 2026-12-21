<!-- task:T0.3a | reviewer: test-engineer | verdict: revise | 2026-12-21T20:41:18Z | S-0001 -->
## Evidence checked

All commands were run by me on 2026-12-21. The main checkout was used read-only. Every probe ran in a fresh `git clone` of HEAD d1f9011 inside my scratchpad, outside the repository.

Main checkout (read-only):
- `uv lock --check`: "Resolved 8 packages", exit 0.
- `uv sync --locked --dry-run`: "Would make no changes", exit 0.
- `RUFF_NO_CACHE=true make lint`: "All checks passed!", exit 0.
- `uv run --no-sync ruff check --show-files .`: lists only `pyproject.toml`. The harness Python files (tools/harness.py, tools/hguard.py, the two harness test files) are tracked but not walked.
- `./h check`: 15 PASS, 0 FAIL.
- `shasum -a 256 pyproject.toml uv.lock`: 5e46740a..., e2fd45d0..., matching the author's evidence. `git diff --quiet HEAD -- pyproject.toml uv.lock .python-version Makefile`: clean.

Fresh clone (scratch):
- Plain `uv sync`: "Using CPython 3.12.13", installed iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0, pytest 9.2.0, ruff 0.17.8, exit 0.
- `make lint`: "All checks passed!", exit 0.
- `rm -rf .venv && uv sync --locked`: same six packages, exit 0.
- Acceptance "uv sync then make lint passes" is met.

Pins:
- Dev group pins are exact (`pytest==9.2.0`, `ruff==0.17.8`). Every third-party package in uv.lock carries sha256 hashes; only the virtual project entry has none.
- Ruff wheels for manylinux x86_64 and macosx arm64 are in the lock.
- Tamper test: I changed pluggy's wheel hash to zeros and ran `uv sync --locked --offline` into an empty venv. Exit 1 with "Expected: sha256:0000... Computed: sha256:7dd7b0d8...", and pluggy was not installed. The hashes are enforced. (`uv lock --check` does not catch this; it checks the resolution only.)
- Interpreter bound: `uv sync --python 3.11 --dry-run` reports "incompatible with the project's Python requirement: `==3.12.*`". `.python-version` contains `3.12.13`.

Lint can fail:
- I put a probe file (unused import, mutable default, `np.random.rand`, bare `zip`) in src/, tests/sim/, scripts/, scripts/ops/, analysis/, experiments/, configs/, prompts/, ops/ and paper/.
- All ten were linted. `make lint` exited 2. Rules hit in src/probe.py: B006 B905 F401 I001 NPY002.

Rule set:
- `ruff check --show-settings`: 421 enabled rules (407 default + 14 from B/NPY), unresolved_target_version 3.12.
- The default set holds no PLR2004, PLR0913, T201, ANN or D1xx.

Noise test (weakness 1):
- The project config run over 55,931 lines of mature code (`_pytest`, pluggy, packaging, iniconfig, copied out of the venv) gave 400 findings, of which 127 are autofixable.
- Top rules: I001 100, BLE001 44, SIM102 36, UP0xx about 110 (version-compat code). B905 2.
- About 7 per 1,000 lines. This set will not breed `noqa` broadly. BLE001 is the one rule that deliberate broad catches will trip.

Makefile `test` target (fresh copy for each case):

| Case | Result | `make test` exit |
|---|---|---|
| No tests | "test: no project tests yet" | 0 |
| One passing test | | 0 |
| One failing test | | 2 |
| Syntax error during collection | | 2 |
| Only a skipped test in tests/agents | | 0 |

Exit 5 is the only code let through, as D-0001 says.

Bare `uv run pytest -q --co` collects 27 harness tests. A full bare run takes 34.5 s and they pass under 3.12.

Limit on my probes: the guard hook refused inline scripts that mention the results folder, the generated-paper folder or the harness test folder, even in my scratch copy. I did not route around it. Probes on those names were not run. The findings below rely on probes of `data`, `tools` and `harness`, which use the same ruff matching rule.

## Findings

- [blocking] The ruff exclusions skip project code silently, so "ruff configured to lint project code" is not met.
  - Why: single-name entries in `extend-exclude` (`data`, `tools`, `harness`, `results`, `.claude`) match a folder of that name at any depth. `force-exclude = true` extends that to paths given explicitly.
  - Probe: the same bad file in each of src/sim/data/loader.py, src/sim/tools/registry.py, src/sim/harness/runner.py, src/sim/llm/tools/parse.py, tests/data/conftest.py and tests/sim/data/fixtures.py. Result: "SKIPPED" for all six in `ruff check --show-files .`.
  - Naming the file explicitly does not help. `ruff check src/sim/data/loader.py` printed "warning: No Python files found under the given path(s)", then "All checks passed!", exit 0, on a file with 5 violations.
  - These are likely layouts: a data loader for calibration, test fixtures under tests/data, an LLM tool-calling module.
  - The same rule applies to `results` (e.g. analysis/results/); I could not run that probe (see above).
  - Fix tested in scratch: changing `"data"` to `"./data"` anchors it at the project root. The three nested `data` probes were then linted, and a bad file in the top-level data/derived/ was still excluded (0 matches in `--show-files`).
  - To change my verdict: anchor every single-name entry (`./.claude`, `./tools`, `./harness`, `./results`, `./data`). Then show evidence that nested folders with those names are linted and the protected top-level folders are still excluded.
- [major] `make lint` and `make test` use `uv run` without `--locked`. A stale lock is rewritten silently and the target still passes.
  - Probe: delete `"pytest==9.2.0",` from pyproject.toml, then `make lint` gives "All checks passed!", exit 0. uv.lock's sha256 changed from e2fd45d0... to 21e335fb..., and `git diff --stat` shows "uv.lock | 67 +-----".
  - With the same drift, `uv run --locked ruff check .` gives "error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided", exit 2.
  - Impact: D-0003 says reproductions use `--locked` and that every upgrade should be "a visible diff and a deliberate act". `make check` followed by `git add -A` turns lock drift into a silent re-resolve that gets committed.
  - Please answer in writing, or add `--locked` to the Makefile's `uv run` calls (the lead's file under D-0001).
- [minor] Nothing in pyproject.toml separates project tests from the harness tests. Bare `uv run pytest` collects all 27 harness tests (34.5 s), so only the Makefile's `--ignore` keeps them apart.
  - Related: a failing test in a file pytest does not collect (`tests/sim/check_stock.py`) gives "test: no project tests yet", exit 0.
  - A `[tool.pytest.ini_options]` block (testpaths, an `--ignore` in addopts) would make both explicit. I will own the test conventions once tests exist. Who owns this block in pyproject.toml is the open question below.
- [minor] `required-version = ">=0.11"` is an untested floor. I did not test an older uv, because that needs a download. An exact `==0.11.*` matches the rest of D-0003's pinning stance; otherwise state that the floor is untested.
- [minor] BLE001 (catch Exception) is the default rule most likely to need `noqa` (44 hits in the corpus). The LLM arms' pre-registered fallback will catch broad exceptions on purpose. This is no reason to change the set now; record it in D-0003's wrong-if when it happens.
- [minor] The task record has `"commit": null`, and the evidence names no commit. The packaging files are in d1f9011 (verified above), and the evidence should say so.

## Questions

1. The guard blocks any script that mentions the protected folder names, even outside the repository. Is that intended? It stopped me from probing exclusions for the results, generated-paper and harness-test folders directly.
2. Who owns test configuration in pyproject.toml? tests/ is test-engineer scope; pyproject.toml is sim-engineer scope.
3. Weakness 7: no write scope covers the Makefile. This is a question for Hari, not for this task. I reviewed only the lint and test targets' behaviour (above); both fail correctly on real failures.
4. Weakness 5: the switch to a packaged project at H8 has no owner. Suggest a placeholder task so it is not lost.

## Verdict

revise.

The lock, pins, hash enforcement, interpreter bound and the Makefile's handling of failures all hold up under probes. One finding blocks a pass: the exclude patterns silently stop ruff from linting project code in any folder named `data`, `tools`, `harness` or `results`. That fails the acceptance clause "lint project code".

The pass conditions:
1. The patterns are anchored, with the probe rerun as evidence.
2. The `--locked` finding is answered in writing or fixed.
