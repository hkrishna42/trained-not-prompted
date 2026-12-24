<!-- task:T2.3c | reviewer: test-engineer | verdict: pass | 2026-12-24T05:46:01Z | S-0001 -->
## Evidence checked

I ran every command myself. Nothing on the branch or in its worktree was edited: `git -C .claude/worktrees/agent-a1ee5a70bd4adc128 status --short` is empty, and HEAD is d19d7a7. All runs are registered scratch runs (kind smoke) made from `git archive` copies in my scratchpad, each installed with `uv sync --locked --no-editable`; the author's .venv was not used. They record main's commit, not d19d7a7 (Q-026), so none of them can be cited.

- **No test weakened.**
  - `git rev-parse <c>:tests` gives 925b78b3 at c621450 (the main commit whose runs passed T2.3b), at 5bc4ee0 (the branch base) and at d19d7a7. `git ls-tree -r <c> tests | shasum -a 256` gives fec87c2d at both c621450 and d19d7a7.
  - `git diff --stat c621450 d19d7a7` over tests, pyproject.toml, uv.lock and Makefile is empty. Outside docs/, harness/ and results/, the branch changes only src/storegym/env.py and src/storegym/world.py.
  - `grep -rn "skip|xfail|deselect|importorskip|collect_ignore|pytest_collection" tests/sim` finds only test_api.py's `skip_render_check=True`, which predates this change and is explained in its docstring. pyproject's pytest options are `testpaths = ["tests"]` and `addopts = "--ignore=tests/harness"`, both unchanged.
- **The two boundary values are exact,** in the code and in the tests.
  - Code (`git diff 5bc4ee0 d19d7a7`): `K_MIN = 0.01`, and `sku("dispersion", lo=K_MIN)`. sku() tests `a >= lo`, so the floor is inclusive. In quantile, `q = np.clip((u - pi) / (1.0 - pi), 0.0, 1.0 - 2.0**-53)`, and in the installed clean copy `1.0 - 2.0**-53 == np.nextafter(1.0, 0.0)` is True. That is the largest double below 1, as env_spec 5.1 and D-0157 state.
  - Tests: test_loader.py refuses `np.nextafter(0.01, 0)` (0.009999999999999998), 0.0099, 1e-3 and 1e-6, through both load_world and StoreEnv, and accepts 0.01 for every SKU. test_shock_tail.py uses U_TOP = 1 - 2^-53 and checks demand against min(ratio, 1 - 2^-53).
  - Both draw paths, prehistory (env.py line 161) and episode (line 241), call the one guarded quantile(). `grep -rn "nbinom|ppf|dispersion" src` finds no other draw. params.py reads no per-SKU k.
- **Gating tests on d19d7a7** (`uv run --locked --no-editable pytest -q -ra -p no:cacheprovider ...`):
  - R-20261224-053606-731171, the three T2.3b simulator files: **56 passed**, no warnings, exit 0.
  - R-20261224-053630-1edc65, `tests/sim --ignore=tests/sim/test_text_wrapper.py` at the lab profile: **302 passed**, exit 0.
  - R-20261224-053759-013261, the same under `HYPOTHESIS_PROFILE=deep`: **302 passed** in 154 s (lab: 86 s), exit 0.
  - -ra lists no skip, xfail or xpass in any of them. These match the author's scratch counts.
- **Non-gating side check** (D-0131 asks every later reviewer to run the full T2.2 suite). R-20261224-054154-a598b8 ran test_text_wrapper.py and tests/runner: 28 failed, 9 passed. Of the failures, 15 are `module 'storegym.text' has no attribute 'Recorder'` (T2.7). The other 13 are tests/runner's: 12 `No module named 'experiments'` and 1 FileNotFoundError (T2.8). These are the counts expected before T2.7 and T2.8.
- **Test the tests: 11 deliberate breaks of d19d7a7's own source, 11 caught** (R-20261224-053752-58f4c0; mutants.json sha256 213f7e82..., with mutate.py copied into the run folder).
  - Each break makes exact replacements, each of which occurs exactly once, in a fresh copy of src. Every run checks that storegym imports from the copy. The unbroken copy passes 56.
  - Floor:
    - removed (lo 1e-12): all 4 refusals red;
    - one double low (0.009999999999999998): refusal[0.009999999999999998] red;
    - 0.0099: refusals [0.0099] and [0.009999999999999998] red;
    - one double high (0.010000000000000002): accept-at-k_min and the k_min draw red;
    - exclusive (`a > K_MIN`): the same two red.
  - Guard:
    - removed (1.0): both zero-inflated cases red;
    - 1 - 2^-54, which rounds to 1.0: both red;
    - one double tight (1 - 2^-52): guard-leaves-other-cells red. The first difference is at pi = 0 at the top cell, demand 76 against 79;
    - applied to u instead of to the ratio: both zero-inflated cases red;
    - missing in the prehistory draw only: [prehistory] red (OverflowError);
    - missing in the episode draw only: [episode] red, plus [prehistory], which also puts the top cell on day 0.
  - No double lies between 1 - 2^-53 and 1. So the guard is pinned from both sides: 1.0 is caught by the finiteness tests, and 1 - 2^-52 by the other-cells test. The floor is pinned one double either side of 0.01.
  - With `--durations`, the draw at k_min, lambda 1e4 and the top cell took about 1.7 s of its 60 s timeout (scratch, not citable).
- `uv run --locked --no-editable ruff check src tests/sim`: All checks passed.
- `./h check`: every check PASS (C0 to C15).
- **Predicted merge:** `git merge-tree --write-tree main d19d7a7` (main at c4ea725) gives tree 53422582, with src 35fb7b19 (the tree reviewed here) and tests 51dac318. On an archive of that tree, R-20261224-054249-637e18 ran the gating command: **305 passed**, exit 0. See the second major.

## Findings

- [major] **The acceptance clause "Cited runs are made from main after the merge" is not met at filing, and cannot be until the lead merges.** This pass covers the other clauses, for src tree 35fb7b19 with the T2.2 and T2.3b test modules as they are in tests tree 925b78b. Answer with the cited run IDs and send me back for a second round, as T2.3 r2 did. In that round I will check:
  - that each recorded commit has `:src` = 35fb7b19, and that pyproject.toml and uv.lock are unchanged;
  - that every T2.2 and T2.3b test file matches its blob in 925b78b;
  - the counts, and that no skip or xfail is listed.

  If the merged src differs from 35fb7b19, this pass does not carry over. The task should not be marked done before that round is filed.
- [major] **The package's expected count of 302 for the two gating-suite runs is stale.** Since the package was written, main has gained T2.3d's tests/sim/test_s8_regime.py (c4ea725, merged before review under D-0171). It has 3 tests, and the cited command `tests/sim --ignore=tests/sim/test_text_wrapper.py` collects it. On the predicted merge tree that command gives 305 passed (R-20261224-054249-637e18, scratch). The 56 for the three T2.3b files is unaffected. Before run-operator runs, the lead should restate in writing either the expected counts (56, 305, 305 at today's main) or a command that names the T2.2 and T2.3b files. Otherwise a correct run will look like a mismatch, and the difference will be explained after the fact.
- [minor] **The exact-boundary breaks are not reproducible from the repository.** As the package says, tests/sim/breaks_t23b.py cannot run after the merge: its FIX text `sku("dispersion", lo=1e-12)` occurs 0 times in d19d7a7's world.py. Its fixed-base breaks also never tested a floor or guard one double off the exact value, an exclusive floor, or a guard missing from one draw path. The 11 breaks in R-20261224-053752-58f4c0 cover these. When the driver is retargeted (T2.3a, as the package says), they should be added to it, so that the boundary tests' power can be shown from main. The driver is mine (T2.3b), so this is my follow-up, not the author's.
- [minor] **Section 17 has no row for the dispersion floor** (known weakness 4). I agree with routing the row to the next spec amendment and to the paper's limitations. The K_MIN line carries no `# shortcut:` marker. That is consistent with section 17 as it stands, and no test ties markers to rows (`grep -rl shortcut tests` finds nothing). Nothing for T2.3c to do.
- No finding on known weakness 3, the missing steps-per-second run. T2.3c's acceptance does not ask for one, and the change alters two constants and adds no work per step.

## Questions

1. Will the lead send this review back for a second round once the cited runs exist, as with T2.3?
2. Will run-operator's gating-suite command include test_s8_regime.py, giving 305, or exclude it, giving 302? Either is fine if it is written down before the runs.
3. For T2.4, not this task: will the parameter-file writer take k_min from `storegym.world.K_MIN` or restate 0.01? The tests restate it on purpose, so that they stay independent. For the writer, a single source would stop the file and the loader from drifting apart.

## Verdict

pass. storegym at d19d7a7 passes every T2.3b simulator test (56) and every T2.2 gating test (302 at lab and at deep). No test file changed (tests tree 925b78b at c621450, 5bc4ee0 and d19d7a7). The floor (inclusive at 0.01) and the guard (1 - 2^-53) are exact, and the tests pin each one double either side. The acceptance's cited-runs clause stays open under the first major, and I ask to check it in a second round before the task is marked done.
