<!-- task:T2.3 | reviewer: test-engineer | verdict: pass | 2026-12-24T03:58:10Z | S-0001 -->
## Evidence checked

All commands were run by me in the main checkout. Everything was read-only except one registered run.

- **The three cited runs.** I ran `./h run show` on each and `shasum -a 256` on each file. Every hash matches its record.
  - R-20261224-033941-8167f5: run-operator, kind smoke, commit 5ec64b9, dirty false, exit 0.
    - Command: `uv run --locked --no-editable pytest -q -p no:cacheprovider tests/sim --ignore=tests/sim/test_text_wrapper.py`.
    - No HYPOTHESIS_PROFILE is set, so it ran the lab profile (tests/sim/conftest.py line 15).
    - stdout.log 8be065ae...: "246 passed in 93.17s". The summary has no skipped, xfailed or xpassed count.
  - R-20261224-034127-0fc0b1: the same command under `env HYPOTHESIS_PROFILE=deep`, commit 5ec64b9, dirty false, exit 0. stdout.log 7999067e...: "246 passed in 138.13s".
  - R-20261224-034831-042822: kind smoke, seed 0, commit ac2d36c, dirty false, exit 0, `uv run --locked --no-editable python -m scripts.bench`.
    - result.json a306d0a5...: store_days 3600, store_days_per_second 2858.433557690476, step_only_store_days_per_second 3069.4076922964655.
    - These match the submission digit for digit.
    - store_days counts env.step calls (scripts/bench.py line 73): 20 episodes of 180 days, one step per store-day.
- **Each recorded commit was HEAD for its whole run.**
  - 5ec64b9 was committed at 03:39:30Z, 11 s before the lab run started.
  - The next commit, c91e845 (03:47:01Z), came after the deep run ended (03:43:46Z).
  - ac2d36c (03:48:13Z) came before the bench started (03:48:31Z).
  - The deep run's log has no Building line, so it used the install the lab run built at the same commit. pyproject's cache-keys include the git commit.
  - Ledger seq 779 to 789 shows no other run between them that could have reinstalled storegym.
- **The code and tests that ran are the ones I reviewed in r1.**
  - `git rev-parse <c>:src` gives 38face44 at 1a78b8f, 5ec64b9 and HEAD.
  - scripts/bench.py, pyproject.toml and uv.lock are also unchanged from 1a78b8f to HEAD: `git diff --stat 1a78b8f HEAD` over them is empty.
  - `git rev-parse <c>:tests/sim` gives 70a6dea5 at all four of cd579dc (T2.2's passed tip), 1a78b8f, 5ec64b9 and HEAD. tests/runner gives 694ea8c2 at all four.
  - Under tests/, the merge adds only tests/data/test_check_m5_shape.py, which is T2.1's.
  - There is no conftest.py at the root or in tests/.
  - So r1's clean-checkout run (R-20261224-032208-9d6324, 246 passed) and its mutation run (R-20261224-032634-3a8e84, 45 of 45 spec breaks killed) apply byte for byte to main. I did not repeat them.
- **My run from main, for r1 major 3.**
  - Before it, `git status --porcelain` showed only docs/TASKS.md, which the harness rebuilds.
  - R-20261224-035336-5dd7cd ran `make test` at commit 9536045, dirty false: "13 failed, 257 passed in 84.63s", exit 2.
  - The 257 are 246 gating tests, 9 text-wrapper tests and 2 tests/data tests. `pytest --collect-only` counts 246 and 11.
  - All 13 failures are in tests/runner, and they gate T2.8 (D-0131):
    - 12 fail with `No module named 'experiments'`;
    - 1 fails on the missing experiments/evaluate.py.
  - Nothing failed or was skipped anywhere else.
  - The log shows uv building and installing the package, after which every tests/sim test imports storegym. So the Makefile's `export UV_NO_EDITABLE := 1` (72ee94f) takes effect under uv 0.11.12.
- **The submission's other claims.** Both commits descend from 72ee94f (the log is linear). The diff over src, the bench, pyproject and uv.lock is empty, and so is the test diff. All true.
- **The spec since the build.** `git diff 5ec64b9 HEAD -- docs/env_spec.md`: version 1.3.4 (c91e845) adds D-0157's two rules to sections 0 and 5.1, and item 25 to section 16.
  - storegym does not implement them yet:
    - world.py line 138 still accepts dispersion >= 1e-12;
    - env.py line 61 still clips q to [0, 1], so q = 1.0 and infinite demand remain reachable.
  - 1.3.4's other edits (14.3 static_profit, L20) concern the runner and wording, not the dynamics.
- **Where r1 majors 1 and 2 went.** I read lead notes seq 778 and 785 and D-0157.
  - `./h task show T2.3a`: its acceptance text names only section 16 item 19's breaks.
  - No ledger event since seq 778 adds a task for this work.
- **The dirty flag's scope.**
  - tools/harness.py lines 653 to 656 run `git status --porcelain` over policy.json's code_paths (line 30): src, experiments, analysis, configs, scripts, pyproject.toml and uv.lock.
  - tests/ and the Makefile are not on that list.
- `./h check`: no FAIL; C1 to C15 PASS before my run.

## Findings

- [major] **R1 majors 1 and 2 are routed only by ledger notes; no task's acceptance text holds them.**
  - T2.3a's acceptance names section 16 item 19's breaks only. It does not name:
    - the six D-0148 readings that survive the gating suite;
    - env_spec 1.3.4's section 16 item 25;
    - the change storegym needs to meet 1.3.4: the loader refusing k below k_min, and the q guard.
  - D-0157 says "T2.2 adds the regression test", but T2.2 is done.
  - So T2.3a could close on its own text with all of this still open. And no task owns sim-engineer's change to world.py and env.py.
  - This does not block T2.3, for three reasons:
    - T2.3's acceptance is test-based and met;
    - the gaps are in T2.2's tests, which I wrote, and in a spec version newer than the build;
    - nothing is frozen before G2.
  - What resolves it: a new task, since Q-024 says acceptance cannot be amended. Its acceptance would say, all before the G2 freeze:
    - the six readings' tests and the item 25 tests are written first and shown red: the readings' tests against r1's surviving mutants, the item 25 tests against HEAD's storegym;
    - sim-engineer then changes storegym;
    - the full gating suite then passes in a registered run from main.
  - Or the G2 package lists these as entry conditions that the G2 board checks.
- [major] **A run record's dirty flag does not cover tests/ or the Makefile.**
  - So `dirty: false` on a cited test run does not show that the committed tests ran. An uncommitted test edit, or an untracked conftest.py under tests/, would run unflagged.
  - For T2.3 I settled this by other means:
    - the tests/sim tree is byte-identical from cd579dc to HEAD;
    - nothing under tests/ was changed or untracked when I looked;
    - r1's clean-archive run gave the same 246.
  - Every later task that cites a test run has the same gap: T2.3a, T2.7, T2.8 and G2's suite.
  - What resolves it: a question to Hari, since the harness is his. Either add tests and the Makefile to code_paths, or record why they stay out and what a reviewer checks instead.
- [minor] **R1 major 3 is resolved, but the condition I gave for it was wrong.**
  - I wrote that `make test` from main should be shown passing. It cannot pass before T2.8, because the target includes tests/runner.
  - The right condition: storegym imports under `make test`, and the only failures are in tests/runner. R-20261224-035336-5dd7cd shows exactly that.
  - Until T2.8, `make check` fails on every commit. That is an honest red, not a defect.
- [minor] **The bench figure is not a speed claim.**
  - 2858 store-days per second was measured under high load, which the submission says. The scratch run gave 3449.
  - Neither number should reach the paper as the simulator's speed without a run on a quiet machine.
  - If the bench wrote os.getloadavg() to result.json, each record would say how loaded the machine was.
- [minor] **Carried from r1: D-0147's correction is not yet recorded.** The cause is the repository's location on this machine, not dot-directories in general. Lead note seq 778 item 3 asks sim-engineer to record it, and no such note exists since.

## Questions

1. Which new task takes the D-0148 tests, the item 25 tests and storegym's 1.3.4 change? Is sim-engineer named as the owner of the code change, with test-engineer writing the tests first?
2. Will the lead put the dirty-flag scope to Hari with `./h question add`?

## Verdict

**pass.** The acceptance text is met, now on runs from main that can be cited.
- storegym passes every T2.2 test that gates T2.3 (D-0131): 246 of 246, with no skip, at both profiles.
  - Lab: R-20261224-033941-8167f5. Deep: R-20261224-034127-0fc0b1.
  - Both ran at commit 5ec64b9, whose src and tests/sim trees are the ones I reviewed and mutation-tested in r1.
- A registered smoke run records steps per second: R-20261224-034831-042822, result.json store_days_per_second.
- No test was weakened: tests/sim and tests/runner are byte-identical from T2.2's passed tip cd579dc to HEAD.
- R1 major 3 is resolved by R-20261224-035336-5dd7cd.
- R1 majors 1 and 2 do not block closing T2.3, but they do block the G2 freeze. My first major above asks for a task acceptance text that says so.

What "T2.3 done" means: storegym at src tree 38face44 passes T2.2's gating tests, which were written against env_spec 1.3.2; 1.3.3 changed no dynamics. It does not yet meet 1.3.4's D-0157 rules.
