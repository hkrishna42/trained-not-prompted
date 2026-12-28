## Round 2: read this first

Both of you asked for changes in round 1 (events 4510 and 4511). The author's branch 045c51434a6fd93202194cec95ee49d0c8d31271 is on main as f7995dbd446a585bd1b5c991b9fee0736a2fe7f0. What
follows below this section is the package of round 1, unchanged; its two test runs are of the version that you read then.

- **Your findings and questions, one by one:** `docs/review_responses/T3.3e-round1.md`. The lead's eight rulings on them are in event 4512.
- **What changed:** `analysis/pilot.py`, its tests and the page. `keep.py`, `describe.py` and `products.py` did not. D-0495 takes the place of D-0435: both ratios of the estimate by
  block stand side by side, and the reason that D-0435 gave for one of them was wrong. D-0496 has what the rows show under the rulings. A note (event 4538) takes back words of D-0433.
- **A question to prof-stats:** it stands in the answers under your question 2 (event 4562). Does E29 also cover the two intervals of the pricing share in `describe.framing`?
- **Counts inside a small group** (D-0497, newer than your reviews): the integrity-auditor has ruled on the three counts of `pilot.py` that the rule could touch (event 4558). All three stand.
- **A correction to round 1's package:** event 4219, prof-stats' rule on which intervals count in `N`, is filed under T3.7d and not under this task, as the acceptance section below has it.

| Run from main at @MAIN | Expected before it | Shown |
|---|---|---|
| `tests/test_keep.py` and `analysis/tests/test_pilot_runs.py` | 349 passed (215 and 134) | @RUN33 |
| all of `analysis/tests` | 1553 passed. The page says 1535, which is without the 18 that T3.7e's second round adds | @RUNALL |

**Known to be open**
- The clip rate by class of the versions after attempt 0 has no program that reads official runs (event 4563, under T3.13).
- The programs were not run on the rows that T3.5c's `read` writes (T3.6a), nor on any world of the study.
- What stands under 1 to 8 of the known weaknesses below still holds, except that P10 is now asked for as a text change (U11.4 on T2.9c's page).

**What the lead read:** the answers in full, the change of `pilot.py` and D-0495 and D-0496. Not the tests, and none of the 60 planted faults. The joined tree was tested on a scratch copy before the
merge: all 1,553 tests of `analysis/tests` passed there, together with T2.4's e18d46f1, and ruff on the whole repository.

