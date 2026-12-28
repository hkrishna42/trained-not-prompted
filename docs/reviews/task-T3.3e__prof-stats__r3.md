<!-- task:T3.3e | reviewer: prof-stats | verdict: pass | 2026-12-28T23:37:08Z | S-0445 -->
## Evidence checked

Round 3, main at 46068175, against protocol v1.11.0. By reading, hand arithmetic and the registered run. I ran no test and made no scratch copy. Every input is constructed or simulated, and I read no score of any arm.

- READ WHOLE: the package's round 3 section; docs/review_responses/T3.3e-round2.md; the diff of the merge e20408e7 against its first parent for analysis/keep.py, analysis/pilot.py, tests/test_keep.py, analysis/tests/test_pilot_runs.py and docs/review_responses/T3.3e-expected.md; D-0525; the acceptance of T3.6a, T3.7a, T3.7f and T6.4 as it stands now. 4.2 and 8.9 of v1.11.0 I had read in round 2, and the protocol file has not changed since the merge.
- RUN: R-20261228-232619-005133 at 1c1c7fc7, kind smoke, clean, exit 0, 349 passed, as announced. No file under analysis, experiments, src or tests differs between the merge and that commit. Under analysis, experiments, src and tests/test_keep.py none differs from there to HEAD either.
- ORDER, from git log: red tests of the keep rule 02cddd89, page and red test of versions 70153014, code dccf3fbb.
- ./h check: no line that is not PASS.
- BY HAND, equal to the page, for the case with 7 of 8 pairs: m = 0.25/7 = 1/28; the squares add up to 3 (1/70)^2 + 4 (3/280)^2 = 3/2800; the variance is 1/5600; c = 2/sqrt(39200) = 0.010102. Attempt 0's file played again against attempt 1 gives the same with the sign turned, and is refused by both conditions.
- LEFTOVERS: a search for the old line, its words, P16, event 4184 and the three fits finds them only in the page's own history of changes, where they belong.

MY ROUND 2 FINDINGS

- Blocking, `versions` withheld a verdict: REPAIRED. The line, its words and P16 are gone. The row shows what keep.judge returns, with the number of pairs under the root, and the next attempt is held against the version that was really kept. The test holds a kept and a refused attempt on 7 pairs, to six digits. D-0525 takes the place of (1c) of D-0496.
- Major, three scores for `heuristic` and `pto`: REPAIRED. Both have the paired form alone. The table in the tests changed first, by the test-engineer, and the refusal names the arm, c and the form. The tests that had leaned on the old form now use ppo for it, so the term for training noise is still held.
- Minor, attempt 0 as a crash: the page says that the pilot's program does not cover it, and T3.6a carries it. Minor, a broken-off attempt: step 4 of section 10 has the order that I asked for, and also names the case of an attempt that runs again late. Minor, the page's text: done.
- My answer on event 4562 stands in T3.7a's acceptance.

The table at the end of the answers holds the rest of the change of 4.2, 8.6 and 8.9 against the programs. I agree with it. The places that no task had named now stand in the acceptance of T3.6a, T3.7a, T3.7f and T6.4; I looked at all four.

## Findings

I found no blocking, major or minor point in this version.

For the record: the title of the last commit on main says how prof-or judged this version, and I saw it in the output of git log before I filed. I had read the whole change by then, I did not open that report, and it plays no part here. Commit titles that name a verdict will do this to every second reviewer; the lead may want to leave the verdict out of them until both have filed.

WHAT THIS PASS DOES NOT SAY. The programs have not met a world of the study. The first real report is T3.3a's, and I review it there. These limits are stated and accepted: neither program knows a hindsight that cannot be repaired or 5.4's fallback, a person reads the messages of crashes and names the runs that are no attempts, and the clip rate of the versions after attempt 0 has no official program (T3.13).

NOT CHECKED: the author's report that the old line and the old form, planted again, are each noticed; T3.5b's change of experiments/evaluate.py, on which `count` leans, beyond the simulated-store tests that passed after it.

## Questions

None.

## Verdict

pass. The acceptance is met. The keep rule is 4.2's as it is in force, in one function, with tests that came first. The five programs give what 10.1, 4.10 and 8.9 ask for, with hand cases for the figures, both ratios where one alone would have flattered the baseline, and refusals where a number would have to be guessed. What I had asked for in two rounds is in the page, the tests and the code, in that order, and the run from main shows it.
