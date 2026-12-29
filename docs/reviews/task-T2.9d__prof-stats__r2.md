<!-- task:T2.9d | reviewer: prof-stats | verdict: pass | 2026-12-29T18:09:02Z | S-0445 -->
Round 2. I did not write these programs. I kept the task's tracker entry and red-team's report of this round closed until filing.

## Evidence checked
- Read: `docs/review_packages/T2.9d.md`, `docs/review_responses/T2.9d-round1.md`, section 12 of `docs/review_responses/T2.9d-expected.md`, D-0584, `docs/ops/merge_day/brief_T2.9.md`, and my report of round 1.
- Read: `git diff ccb5a93a^ 0441c05e` for `endgame.py`, `attack.py` and `test_t29d_endgame.py`. I did not read the diffs of `test_t29d_attack.py` and `time_t29d.py`; of `breaks_t29d.py` I read the lines on pairs, D, figures and worlds.
- Code state: `git diff --stat 784bfe71 HEAD` over `tests/redteam`, `src`, `experiments/arms`, `evaluate.py`, `refdp.py`, `refmodel.py`, `refmip.py` is empty. So the author's runs speak for the code on main.
- Order: ccb5a93a changes the two test files only and comes before df3b0edd, which changes the programs.
- Runs: the log of R-20261229-170130-6977a2 ends with 187 passed. The log of R-20261229-171502-d7c6c0 has 179 lines with "noticed" and none with "survived". R-20261229-175304-8180e9 has 0.0005 of 0.0996 CPU seconds, as quoted. All three are on record as ok, smoke, not mock, not dirty.
- Own check, in a scratch copy of HEAD (`git archive`), unregistered, made-up numbers only: 9,826 random cases of `judge` with 2 to 30 pairs left in 1 to 7 worlds, against my own formulas for both upper ends, `u`, both ends by world and the signed gate. Largest relative difference 6.7e-16. In 3,517 cases fewer than three worlds were left and no figure by world was given. The signed gate agreed in every case; in 1,015 of them a gate asked of `c` would have said something else. With fewer than two pairs left `judge` raised each time.
- Single tests in that copy: 45 passed (few pairs, no number, hand cases with K, ends by world, source of D, files compared, nothing shown, figures of the red team's code). The simulator they import is the one installed in the scratch environment and not the copy's `src`; `judge` does not use it.
- `./h run show` on real records has the five fields that `unfit` asks (status, mock, kind, dirty, commit), and refuses an unknown run, which `unfit` then reports as not ok.

## Findings
Round 1:
- The major is closed. A family with fewer than two pairs with D above 0, or a D that is no number, stops the program before it plays. Any later figure that is no number stops it at its row, so no verdict can rest on a nan. Test and five planted faults are there.
- The four minors are closed: case K and its planted fault; the ends by world; the source of D (D-0584); the sentences on 6 stores and on the first seed in the brief. The formulas of 4.7 are unchanged.

New, none of which holds up the runs:
- [minor] With exactly two pairs left the program plays, and then the printed mean and upper end give both pairs' gains away: they are the mean plus and minus half the distance to the upper end. The author uses this very argument to withhold the figure by world for two worlds. The brief says "never a value of one pair". It is improbable that 28 of 30 pairs drop out, so a sentence in the brief is enough: if a family has two pairs left, the row is not reported before the board has been asked.
- [minor] How narrow 4.7's ends can be on the dev pairs should be known before the figures are. In my scratch simulation (normal values, 6 worlds at 5 seeds, 20,000 draws a line, unregistered, not to be quoted in the paper) the end by pair fell below the truth in 3, 10, 16 and 21 percent of draws when 0, 30, 60 and 90 percent of the variance lay between worlds. The end by world did so in about 5 percent each time. The gate stays 4.7's. But section 6 of the brief should list the ends by world among what is reported, and ask for one plain sentence if the largest `u` is at or below a limit while the smaller of the two ends by world of any row that decides is above it.
- [minor] On train rows the end by world equals 4.7's by construction, since each world has one pair. That equality is no sign that the pairs are independent: they are 30 worlds of 6 stores, and `heuristic` is decided there. The report should say so next to the figure.
- [minor] `unfit` uses `git diff`, which does not see a new file that is not yet tracked, for example under `src/storegym`. Step 3 runs from main; a clean `git status` for the five paths in the same note as red-team's comparison of `evaluate.py` closes it.

## Questions
None that must be answered before the pass. The four minors are for the lead, in the brief, before step 1 of T2.9.

Answers to the package's questions to me:
1. Are `d_e`, `c_e`, both upper ends, `u`, the pairs left and the three sizes those of 4.7 in every case? Yes, now with few pairs and with figures that are no number too.
2. Is the naming of the 30 train pairs (D-0455) sound? Yes. The rule is fixed before any world exists. The pairs are not 30 independent stores, and the brief says so.

## Verdict
pass. The one major of round 1 is repaired where it arose, tested first and with planted faults. The figures that decide are still those of 4.7 and agree with my own formulas. Not checked: the demand and capacity checks of `attack.py` beyond reading them (red-team's part), a whole program run of my own, the full 187 tests, the time estimate, and anything on a world of the study.
