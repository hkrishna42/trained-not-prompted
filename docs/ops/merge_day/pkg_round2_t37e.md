## Round 2: read this first

Both of you asked for changes in round 1 (events 4047 and 4054). The author's branch 827b6daf44a4cef108f28c966e1ac29fa4740d24 is on main as 9d65ddad679a73686ca5187e23b4686b572f3dbe. What
follows below this section is the package of round 1, unchanged.

- **Your findings and questions, one by one:** `docs/review_responses/T3.7e-round1.md`. "What a reviewer should look at first" has the author's own points, "Where I was
  wrong" the errors found meanwhile.
- **What was ruled between the rounds.** D-0419 and D-0437 say what a group of fewer than ten items may show in an open file. E47 has another form than prof-stats'
  condition suggested (D-0470): the lead's first form was built, did not hold, and was replaced by a key that only the copy for the first closing note reads.
  prof-stats: does your signature on E47 stand for that form?
- **S14 under shorter lives** (event 4569, D-0501): where the class has one to four items at the outermost level, its number there is held back, in the table and in the
  sentence. The rule is the integrity-auditor's, in another context than the one that reads this. prof-stats has the last word on the sentence's wording; it stands in the
  answers under "A ruling that came after your reports".
- **Which intervals count in `N`:** prof-stats' rule of event 4219, made for T3.7d and used here too.
- **A change of `analysis/confirm.py`** came with this round, and three small points of T3.7d (aff9fec1), which prof-stats has not seen as code.
- **Beside it on main:** T3.3e's programs and their second version (`analysis/describe.py`, `analysis/records.py`, `analysis/pilot.py`).

| Run from main at @MAIN | Expected before it | Shown |
|---|---|---|
| all of `analysis/tests` | 1553 passed: 1522 as on main before, 18 more of this task and 13 of T3.3e | @RUNALL |

**Known to be open**
- **Small changes of one operator:** 426 of the 450 on this round's lines were tried; 149 were missed by the quickest tests at first, of which 95 were noticed by another test
  that was there, 35 got a case and 19 change no output. 714 of the 1371 in the whole file are untried. They are tried before T3.7a freezes it (event 4057).
- **Groups of different tables are not held against each other** (E53). The integrity-auditor is asked for a word on it first.
- **On a curve of three levels that lost a pair** the outermost rows are held back and not the slope's, other than the lead had agreed. No curve of the study is that short.
- **`oracle`'s mean `NS_h`** rests here on the pairs with both gaps above 0, in T3.7d's table on `D_h` alone.
- **The decision named under `above_bound_first_note`** is only looked up in the ledger. That it is really the repair's is for a person to check.
- **Not made yet:** the trial that Q-042 promises, whether the open files of a small source give its elasticity away (event 3459). It is somebody else's.

**What the lead read:** the answers in full, the changes of `confirm.py`, `describe.py`, `records.py` and `products.py`. Not the tests, and none of the small changes. The joined tree was
tested on a scratch copy before the merge: all 1,553 tests of `analysis/tests` passed there, together with T2.4's e18d46f1, and ruff on the whole repository.

