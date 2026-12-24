<!-- task:T2.3 | reviewer: test-engineer | verdict: pass | 2026-12-24T03:37:37Z | S-0001 -->
## Evidence checked

All commands run by me. Runs are registered scratch runs (kind smoke). They record main's commit, not 1a78b8f (Q-026), and cannot be cited.

- **No test weakened.**
  - `git diff --stat cfb60dd..1a78b8f -- tests` is empty, and so is `git diff --stat cd579dc 1a78b8f -- tests`, where cd579dc is the T2.2 branch tip that prof-or passed in r3.
  - `git ls-tree -r <c> tests | sha256sum` gives 4b4863bf... at both cd579dc and 1a78b8f.
  - The branch changes 10 files, none under tests/: pyproject.toml, uv.lock, src/storegym/*, scripts/bench.py.
  - pyproject's `[tool.pytest.ini_options]` is unchanged. There is no new conftest, pytest.ini, setup.cfg, sitecustomize or .pth file, and no new pytest plugin: hypothesis is the only added test dependency and conftest uses it.
  - `grep -rnE "pytest|simkit|hypothesis|sys.modules|environ|tests/" src scripts/bench.py` finds no test-context detection. The only environ reads are the seal's HARNESS_RUN_KIND and HARNESS_WORLDS, and the bench's run dir and seed.
- **Gating suite from a clean checkout.** I extracted 1a78b8f with `git archive` into my scratchpad and ran `uv sync --locked --no-editable` (lock consistent). The author's .venv was not used.
  - R-20261224-032208-9d6324 runs `uv run --locked --no-editable pytest -q -ra -p no:cacheprovider tests/sim --ignore=tests/sim/test_text_wrapper.py` at the lab profile: **246 passed**. With -ra, no skip, xfail or xpass is listed.
  - R-20261224-032210-0e7083 runs the deep profile over `tests/sim tests/runner`: **255 passed, 13 failed**. All 13 failures are tests/runner, from `No module named 'experiments'` (12) or the missing experiments/evaluate.py (1). That gates T2.8 (D-0131). 246 + 9 + 13 = 268, the size of T2.2's fail-first run.
- **Test the tests: 52 mutants** (R-20261224-032634-3a8e84; mutants.json lists every one, and mutate.py is copied into the run folder).
  - Each mutant is one exact replacement in a copy of src, run under the unchanged gating suite with -x. A baseline copy passes 246, and every run checks that storegym imports from the mutant's copy.
  - **45 of 45 spec breaks are killed.** They include:
    - stock and spoilage: spoiling a day late; counting units as spoiled but keeping them; LIFO picking; picking share without the half-round; a last age bin that drops units; initial stock older than the shelf life;
    - deliveries: a day early for L >= 2; no prehistory orders; day-0 arrivals unpaid;
    - money: no holding cost; holding or spoilage at book cost; order fee per case; no terminal adjustment; lost-sale penalty at the charged price; cash ignoring purchases or disposal;
    - demand: uncensored sales; demand at the requested price; no lift cap; zero share ignored; wrong NB p; yesterday's shock; the static profit including the prehistory;
    - shocks: dependent on T or on actions; seed or world key ignored;
    - observation: the pipeline off by one; history lagged a day; true lead time or true cost shown;
    - pricing: the constrained regime above list or on the wrong weekday;
    - capacity: ignoring the pipeline, or peeking at the last day's mean;
    - shifts: s_b or s_D not applied;
    - access: two seal holes; the view leaking the reward; the static check missing `privileged`; the record not marked privileged;
    - other: a strict sold-out flag; pack_min ignored.
  - **D-0148 readings: 6 of 7 survive** (only variant-plus-shift is tested). The six are listed under major finding 1.
- **Rebuild claim (weakness 1).** In a scratch copy, `uv run --locked --no-editable` saw a line appended to src/storegym/env.py: uv printed "Building ... Built ... Uninstalled 1 ... Installed 1", and the new attribute was importable. The non-editable install does not run stale code.
- **Probes** (R-20261224-033424-0bead1, result.json; probe.py is in the run folder). Findings below.
- **Bench.** R-20261224-033638-e5cc82 reran `python -m scripts.bench` (seed 0, 20 episodes, N 50, T 180). It writes result.json with store_days_per_second, so the acceptance item works. The machine was loaded, so I quote no speed from it. The author's figure is in R-20261224-031751-530a00.
- **Code read.** All of env.py, world.py, access.py, params.py, assign.py and bench.py, plus the header of text.py. I checked each against env_spec 1.3.2 at the points the mutants touch.
- **Spec drift.** `git diff 2936cd2..69ec3d9 -- docs/env_spec.md`: 1.3.3 adds only the 14.2 summary (T2.7) and the D-0145 wording. No dynamics change.
- `./h check`: no FAIL, before and after my runs. The author's worktree is untouched: `git status` is clean at 1a78b8f.

## Findings

- [major] **Six D-0148 readings have no test, and three of them guard the seal or the reward.**
  - Each of these mutants survives the full gating suite (R-20261224-032634-3a8e84):
    - `d0148-test-world-with-shift-accepted`, which drops the loader's family-consistency rule. D-0148 (4) itself calls this rule a seal hole without it;
    - `d0148-train-view-no-guard-at-step`;
    - `d0148-no-nfkc`;
    - `d0148-float-action-accepted`;
    - `d0148-step-after-truncation-no-check`, which then raises IndexError, not RuntimeError;
    - `d0148-H-gt-W-accepted`.
  - The implementation does what D-0148 says, so this is not a T2.3 defect. It is a gap in T2.2's tests, which I wrote.
  - My judgement for G2:
    - the family-consistency rule, the train view's step guard and NFKC normalisation must have tests before the G2 freeze;
    - float actions, step after truncation and H > W should have tests too, but they cannot let anything through silently.
  - What resolves it: I add these tests under tests/sim, show them red against each mutant, and the lead records which task they sit under.
- [major] **Small dispersion can hang the simulator, and the loader accepts it** (weakness 3, confirmed).
  - R-20261224-033424-0bead1: at the top shock cell `nbinom.ppf` takes 0.0007 s and 0.011 s at k = 1e-3 (lam 1, 160), 0.04 s and 3.8 s at k = 1e-6, and more than 60 s at k = 1e-9.
  - The loader accepts k >= 1e-12 (world.py line 138), so T2.6 can generate a world that does not finish.
  - What resolves it: a decision that sets a floor on k in the loader, with a test, or T2.4's smallest fitted k with a decision on what the generator does below a floor. Either must land before the G2 freeze.
- [major] **Merge condition: `make test` and the cited runs need `--no-editable`.** The Makefile's test target runs `uv run --locked pytest` with no flag. On the repository path the .pth files are flagged hidden (`ls -lO .venv/lib/python3.12/site-packages/*.pth` shows `hidden`), so `make check` fails after merge until the lead sets UV_NO_EDITABLE as planned.
  - What resolves it: the merge commit includes that change, and `make test` from main is shown passing. The run-operator's cited runs also use the package's `--locked --no-editable` command.
- [minor] **Infinite demand from a zero share above zero.** D-0148 (2) says midpoint shocks keep U strictly inside (0, 1) "which the generalised inverse needs". But `(u - pi) / (1 - pi)` can still round to exactly 1.0.
  - R-20261224-033424-0bead1: for 8.3% of 20,001 pi values on (0, 1), the top shock cell gives q = 1.0, and `quantile` returns demand = inf. Example: pi = 0.00635, lam 3, k 2.
  - Only that one cell of 2^52 is affected, so it is about 2e-16 per SKU-day.
  - When it happens, `lost` is inf. With the default pi_L = 0, `lost_sales_penalty` is 0 x inf = NaN, so the day's reward is NaN.
  - Negligible at the paper's scale, but cheap to remove before the freeze. A regression test (pi > 0, top cell, demand finite) belongs with major finding 1.
- [minor] **The package misattributes a run's commit.** It says the scratch runs name 69ec3d9. The bench run R-20261224-031751-530a00 records f70fe04. Neither is 1a78b8f (Q-026), so nothing changes, but the package should say so.
- [minor] **D-0147's stated mechanism is narrower than what I observe.** In a scratch copy under /private/tmp, the editable .pth files carry no hidden flag and an editable install imports. On the repository path they are flagged hidden. So the cause is the location (the Desktop tree), not "dot-directories" in general. The non-editable remedy holds either way. The decision text should say what was observed.

## Questions

1. Under which task do the D-0148 tests go: T2.3a, which holds the deliberate breaks, or a new task before G2? They are mine to write either way.
2. Who owns the k floor: T2.4, which knows the fitted k, or sim-engineer, with a loader refusal under a decision?
3. Should the inf-demand edge be fixed before the G2 freeze? I recommend yes, since any fix after the freeze costs a rerun of every official result.

## Verdict

**pass.** The acceptance text is met.
- storegym passes every T2.2 gating test: 246 of 246 at both profiles, run from a clean checkout of 1a78b8f, with no skips.
- A registered smoke run records steps per second.
- No test was weakened: the test tree is byte-identical to the one prof-or passed for T2.2, nothing outside tests/ changes how pytest runs, and the source does not detect tests.
- The suite catches 45 of 45 deliberate spec breaks.

The three major findings are not defects in T2.3's acceptance. They must be answered in writing before G2: D-0148 tests (mine), a k floor (decision), and the Makefile flag at merge.
