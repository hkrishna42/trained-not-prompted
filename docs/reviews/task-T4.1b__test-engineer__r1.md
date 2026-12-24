<!-- task:T4.1b | reviewer: test-engineer | verdict: pass | 2026-12-24T22:40:44Z | S-0445 -->
## Evidence checked

Scratch: /private/tmp/claude-501/s/266707906230/scratchpad/test-engineer-T4.1b/. It is a `git archive` of 6a3c602 (the runs' commit) with its own .venv (`uv sync --locked --no-editable --offline`). Every command ran under `sandbox-exec` with outbound IP denied, one test process at a time. Nothing ran in the main checkout but `./h`, `git` and read-only Python.

**The change.** `git diff de55b07 b8c2232 -- pyproject.toml uv.lock Makefile` touches only:
- pyproject.toml's `testpaths` (now `["tests", "experiments/tests"]`) and its comment;
- the Makefile's test recipe (now `@uv run --locked pytest -q`) and its help comment.

`addopts = "--ignore=tests/harness"` and every other pyproject setting are unchanged, and uv.lock does not appear. The Makefile still exports `UV_NO_EDITABLE := 1`, so the recipe keeps to D-0182 without `--no-editable`. D-0224 read in full.

**What is left out.** `git ls-files` at b8c2232 shows no test_*.py, *_test.py or conftest.py outside tests/ and experiments/tests, and the same scan over every local branch finds none. tests/harness holds 2 files, and none is collected. Between 6a3c602 and b8c2232 only experiments/sft/ changed, which pytest does not collect.

**Collection in my copy.** Four collect-only runs:
- `PYTEST_ADDOPTS="--collect-only -p no:cacheprovider" make test`: 550 ids, exit 0;
- `uv run --locked --no-editable pytest --collect-only -q`: 550 ids, the same ids in the same order;
- tests/ alone: 397; experiments/tests alone: 153;
- the 550 are exactly their union, with no overlap and no tests/harness id.

Run 1's log (R-20261224-211611-4dc198) holds two lists of 550, equal to each other and to my `make test` list.

**Suite runs in my copy, in sequence, with junit XML:**

| | Command | Result | Exit |
|---|---|---|---|
| i | `make test` | 13 failed, 525 passed, 12 xfailed | 2 |
| ii | tests/ alone | 13 failed, 372 passed, 12 xfailed | — |
| iii | experiments/tests alone | 153 passed | — |
| iv | `make test` with `--ignore=tests/runner` | 525 passed, 12 xfailed | 0 |
| v | iv, plus a scratch-only `experiments/tests/test_zz_t41b_review_deliberate.py` asserting False | 1 failed, 525 passed, 12 xfailed; `FAILED experiments/tests/test_zz_t41b_review_deliberate.py::test_t41b_review_deliberate_failure`; `make: *** [test] Error 1` | 2 |

After v the file was removed.

**Per-test outcomes.** Between run i and runs ii + iii, all 550 ids are the same, and none has a different outcome. The 13 failures are all tests.runner.test_runner, and the 12 xfails are all tests.sim.test_qmax.

**The registered runs from main (6a3c602, dirty false):**
- R-20261224-211611-4dc198: exit 0, stdout.log sha256 914d4a84, matching the record.
- R-20261224-211631-5bf0a6: `make test`, exit 2, stdout.log b5bd9c79, matching the record. "13 failed, 525 passed, 12 xfailed". The 13 FAILED ids are the runner ids above.

Both agree with docs/review_responses/T4.1b-expected.md and with docs/review_responses/T4.1b-runs.md. The one difference is 550 against 517 ids, which is T4.1a's 33 cases, as the expected file foresaw.

**`./h check`:** 16 PASS, no FAIL.

## Findings

- [minor] A test file outside the two folders is still silently not collected, which is the fault class this task fixed. D-0224 relies on a comment and a reviewer's --collect-only. No such file exists today on main or any branch (checked). A test of a few lines in tests/ would make the omission loud instead: `git ls-files` for test_*.py or *_test.py outside testpaths and tests/harness, failing if any is found. It would catch D-0224's own wrong-if (T3.4's agents/ tests) when the file lands, not at review.
- [minor] The 13 runner failures and the 12 xfails are not named in either cited log in a way that separates them from a new failure. The xfails are not named at all, and the 13 FAILED lines are, but the exit code is 2 either way. My junit run confirms the 12 are all tests/sim/test_qmax.py, as the author's scratch said.

## Questions

1. `make test`, and so `make check` ("everything that must pass before a commit is called done"), stays red on main until T2.8 merges. That predates this task: the old recipe also ran tests/runner. Until then its exit code cannot separate a new failure from the 13 failing-first runner tests. Should those 13 carry a strict xfail naming T2.8, as test_qmax.py's carry T2.3e's, so that `make test` is green on main and still fails on an unexpected pass? That is T2.2's or T2.8's owners' call, not this task's.

## Verdict

pass. Each part of the acceptance holds, checked by running:
- `make test` and a bare `uv run pytest` from the root both collect tests/ and experiments/tests, and leave out tests/harness;
- `--collect-only` gives the same 550 ids from both, in the same order;
- in a scratch copy, a deliberate failure in experiments/tests turns `make test` from exit 0 to exit 2, with its FAILED line;
- pyproject.toml changes only `testpaths` and its comment, and uv.lock is unchanged;
- R-20261224-211631-5bf0a6 runs the full suite of 550 from main.

That run's exit 2 comes from the 13 failing-first runner tests waiting for T2.8, which the expected file named before the run. "Shows the full suite" asks for the suite, not a green one. Per test, nothing collected together behaves differently from its folder alone.
