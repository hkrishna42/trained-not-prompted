<!-- task:T2.3d | reviewer: prof-or | verdict: pass | 2026-12-24T05:52:18Z | S-0001 -->
## Evidence checked
- Acceptance: `./h task show T2.3d` (status review, owner test-engineer, reviewer prof-or, gate G2).
- Package docs/review_packages/T2.3d.md. It lists four weaknesses and does not push a verdict. The dispatch brief only pointed to the package. Neither summarises the work in place of the evidence.
- Code read: tests/sim/test_s8_regime.py (3 cases), tests/sim/breaks_t23d.py (8 breaks), tests/sim/simkit.py (`make_world`, `official_size_world`, `worlds`, `policies`), tests/sim/conftest.py (profile "lab": 40 examples, derandomize, no database).
- Simulator path read: src/storegym/env.py (`book_fields` line 86, `observe` copies `fixed` into every o_t, `reset` rebuilds `self._fixed` from the loaded book at line 179), src/storegym/world.py line 198 (`regime=w["pricing_regime"]`), src/storegym/access.py (ArmView passes reset and step through unchanged, reward withheld when train=False), src/storegym/text.py lines 83-84 and 120-123 (render and parse of the regime).
- Expected outcome fixed before the runs: docs/review_responses/T2.3d-fail-first.md (commit 493a636, before the merge at c4ea725).
- `./h run show R-20261224-054238-88be96`: commit c4ea725, not dirty, exit 0. stdout.log says "3 passed in 2.21s".
- `./h run show R-20261224-054245-c43a76`: commit ec247da, not dirty, exit 0, 311.7 s. Its metrics:
  - breaks 8, caught 8; not_caught [], named_not_red {}.
  - new_cases_failing_on_base [], new_cases_shown_by_no_break [].
  - base_summary "21 failed, 308 passed". base_failed is the 21 listed cases (4 loader, 2 shock_tail, 15 text_wrapper summary).
  - caught_by_no_older_test is [regime-kept-from-the-first-world, view-hides-regime].
  - Every metric matches the fail-first file.
- breaks.json, read with jq:
  - Each break's `imported_from` is its own temp copy.
  - Each named case fails with the predicted message and days: [1, 8, ..., 176] of 0..180 for the Saturday break, [180] for o_T, and episode 0 "built free" showing [1.0] for always-constrained.
- Tree identity: `git rev-parse` gives src 38face44 at both c4ea725 and ec247da. tests/sim (9edd9b46) and uv.lock (27a29b46) are also identical at both. `git diff --stat c4ea725 ec247da` touches only ledger, docs and results files. So run 2 tested the same code as run 1.
- Main has moved since the runs. HEAD:src is now 35fb7b19, after the T2.3c merge at 3d2c44f.
  - `git diff 38face44 35fb7b19`: only the `quantile` clip in env.py and K_MIN in world.py. Nothing on the regime path.
  - Every text the break driver replaces still occurs exactly once on HEAD (grep -c = 1 for all five anchors).
  - `uv run pytest -q tests/sim/test_s8_regime.py` on current main gives 3 passed in 2.00s. This is a scratch check by a reviewer and is not citable.
- `./h check`: C0 to C15 all PASS.
- Context read: D-0181, D-0176, RESEARCH_PROTOCOL.md 4.3 (the S8 check, lines 1097-1111) and the S8 definition (lines 1990-2000). Also tests/sim/test_api.py `test_reset_options_world_switches_world` and tests/sim/test_text_wrapper.py round-trip tests (lines 62-71).

## Findings
- [minor] The arm name in run 1 differs from the command fixed in advance. The fail-first file fixes `--arm sim-tests-t23d`, but R-20261224-054238-88be96 is recorded as arm `s8-regime-t23d`. The command, commit and outcome all match, so nothing depends on the name. Still, a pre-fixed command should be run as written, or the change noted. One `./h note` would close it.
- [minor] The registered evidence is for src 38face44, but main is now at 35fb7b19. I checked that the intervening diff does not touch the regime path, and that the test still passes and the break anchors still hold. The G2 freeze-tree suite run should still include tests/sim/test_s8_regime.py, so that the frozen simulator itself is shown to pass it. This is a G2 matter, not a defect of T2.3d.
- [minor] The test checks the label, not that the label and the store's rule agree in the same episode.
  - The S8 claim a practitioner reads is "the arm was told the store is constrained, and the store enforced it". T2.3d shows the first half.
  - The second half is covered elsewhere: test_bounds' two constrained-regime cases on fresh envs (red under regime-not-loaded), and test_api's world-switch digest test, which is regime-agnostic.
  - No single test runs one view from a free world to a constrained world by options and asserts both that the field is 1 and that non-perishable price moves are held to Saturdays and capped at list.
  - Today both read `b.regime` from the same book, so they cannot disagree. A cheap assertion in the reset case would keep it that way after the freeze. Author's discretion.
- [minor] Known weakness 1 is answered. Six of the eight breaks were already red under test_api's section-10 comparison. The acceptance asks for a test shown to catch the fault, not for new coverage. The two breaks only this test catches (a regime kept across a world switch, and a view that drops the field) are the S8-specific paths. The free-episode control stops a constant 1 from passing.
- [minor] Known weakness 2 has a residue that belongs to T2.7, not here.
  - pac-A and pac-B run in S8 and read text.
  - The text round-trip test ties render to parse. Together with T2.3d, it means the text says what the field says.
  - A symmetric fault would survive both tests: render prints "free" for 1, and parse reads "free" back as 1. The LLM would then be told the wrong regime.
  - T2.7's owner should confirm that some test pins the word against the world's regime, not only against the parser.
- [minor] Outside this task, but S8 includes `oracle` and `hindsight`. For the S8 bound to mean anything, their solvers must plan under the constrained rule, not plan free and get clipped. Nothing in T2.3d bears on this. I note it so that the T3 oracle task's review asks it.
- Scope note: my usual checks (lost sales, lead times, packs, FIFO spoilage, costs and their ranges, baseline tuning, oracle bound, censoring, plausibility) are not engaged by a test of one observation flag. I have not invented findings under them.

## Questions
None open for T2.3d. Each question I had I answered from the artefacts above:
- Does run 2 test the same code as run 1? Yes, by tree hashes.
- Do the breaks import from their copies? Yes, by `imported_from`.
- Does the evidence survive the T2.3c merge? Yes, by diff, anchors and the scratch pass.

The forward-looking items for T2.7 and the T3 oracle are recorded as minors for those tasks' reviewers and are not conditions here.

## Verdict
pass. The acceptance asks for a test on a constrained-regime small configuration, shown by deliberate breaks, in a registered run from main. All three parts are met.
- The test asserts exactly [1.0], with the free control, on o_0 to o_T of every episode, through the ArmView an evaluated arm receives. It covers random small worlds, official shapes and world switches.
- The breaks run R-20261224-054245-c43a76 catches 8 of 8 breaks, on a base whose failures are exactly the 21 T2.3b-pending cases declared before the run.
- Every metric and failure message matches the outcome fixed in advance.
- Both runs are clean, from main, and test the code that was merged.

The minors are a record-keeping slip on the arm name and pointers for G2, T2.7 and the oracle task. None weakens what this test shows. I would put my name to it.
