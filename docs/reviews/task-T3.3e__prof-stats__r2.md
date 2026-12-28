<!-- task:T3.3e | reviewer: prof-stats | verdict: revise | 2026-12-28T21:21:22Z | S-0445 -->
## Evidence checked

Round 2, main at 8c00f3d4, against protocol v1.11.0 (a27e5867). By reading, hand arithmetic and the registered runs. I ran no test and made no scratch copy. Every input is constructed or simulated, and I read no score of any arm.

- READ WHOLE: the package's round 2 section; docs/review_responses/T3.3e-round1.md; the diff de1094e0..HEAD of analysis/pilot.py, analysis/tests/test_pilot_runs.py and docs/review_responses/T3.3e-expected.md; protocol 4.2 and 8.9 as now in force; D-0484, D-0495, D-0496, D-0509, D-0524; events 4512, 4558 (cut at the end), 4562, 4563, 4767; the acceptance of T3.6a.
- READ AGAIN IN PART: analysis/keep.py from its head through hold(); the lines of tests/test_keep.py on the fitting term; describe.attempts_of; row E29 of docs/review_responses/T3.7e-expected.md.
- RUNS, logs and ledger: R-20261228-210138-aa1a45 at 69eef1d0, 349 passed; R-20261228-210429-a0bc08 at b470e2e8, 1553 passed. Both clean, exit 0, as announced. No file under analysis, experiments, src or tests differs between either commit and HEAD. ./h check shows no line that is not PASS.
- ORDER: page 6f0dd267, red tests 083c8166, code 10ebfb81, cases for planted faults 647ccdf8.
- BY HAND, equal to the page: the ratios of the means 1.000, 0.98/1.80 = 0.544444 and 12.68/13.50 = 0.939259; 1.25 against 0.80; m 1/28 and c 0.010102 on 7 pairs; 32/35, 1/18 and 4/18 for the empty shelves; the weights 406/840 and 16212/840 squared = 0.023; the intervals 5 (4 + v), 5 v + 13 and 36.

MY ROUND 1 FINDINGS

- Blocking, P7: REPAIRED. Both ratios with their intervals, my example as a hand case, a warning in each row, D-0495 in D-0435's place. On the simulated stores the two lie on different sides of 1 for medium life, so the point was real. P7 is signed. P9's lean is now written down, and signed.
- Major, a verdict on fewer than 30 pairs: repaired as I had asked, but the text has moved since. See the blocking point below.
- Major, N: ANSWERED by section 14, signed. Major, no finished run from main: ANSWERED by the two runs, which contain section 13's cases.
- The five minors: DONE. P5 is signed with its new last column, and P13 with both means and the share beside them. "Did not change" stays with 8.9's own two means over all SKU-days, as the text has it.

THE QUESTION PUT TO ME (event 4562): YES. E29 covers the two intervals of the pricing share in describe.framing, the mean's and the IQM's. The share is a difference of two arms over D, whichever module prints it, and its null value is zero. They are two statistics, so they count as two, once each. describe.count's part of N is therefore two too small, and T3.7a changes it before the freeze, with a test. The other rows of framing (NS_dev of the heuristic, the margin, the write-offs) describe one arm and stay outside N.

## Findings

- [blocking] `versions` withholds a verdict that the protocol in force asks for. Hari signed U1 in event 4767, and 4.2 of v1.11.0 now says that pairs with D at or below 0 are listed and left out, and that 30 becomes the number of pairs left. The program still has the line `unsigned = bool(kept and v["undefined"])`. With one such pair it calls every attempt after attempt 0 "not judged", hides m, c and the mean of the e, keeps attempt 0 as the version kept, and tells the reader that U1 is not in force. In the pilot all five attempts would then be spent without a verdict, and the baseline that H2 is tested against would stay at attempt 0. The page (section 6), D-0496 and the code's own comment say that the line goes when U1 is in force. It is, and the package does not name it. What settles it: the line, its words in SAYS and P16 go; test_no_verdict_while_a_pair_has_no_gap turns into a case with the verdict on 7 pairs (m 0.035714, c 0.010102, kept); the column with the number of pairs stays. A decision takes the place of (1c) of D-0496.
- [major] `analysis/keep.py` still accepts, for `heuristic` and `pto`, a threshold with the noise term from three scores (FORMS, and ROWS in tests/test_keep.py). 4.2 now says that a classical arm whose fitting is random "has no further term" (D-0484, D-0509). So the package's sentence that keep.py does this already is not right. No program here passes that form, and T3.6a asks for the paired one. But the check of the form exists because a wrong form would show nowhere (event 3972, B), and this one raises the bar for the arms that ppo is compared with, which leans towards our claim. It should be refused: the table in the tests first, by a test-engineer, then the one line, and the words on three fits at the top of the test file. It belongs in the same change as the blocking point.
- [minor] Attempt 0 as a crash. 4.2 now says that the first attempt that is scored then becomes the kept version and takes attempt 0's place, for every arm. `versions` needs a run of attempt 0 that ended ok among its inputs and stops without one. It stops loudly and gives nothing wrong, and T3.6a can carry the case for the later loops. The page should say that the pilot's program does not cover it.
- [minor] An attempt that was broken off. By 4.2 it keeps its number and is no crash. `versions` counts every `tune` run that did not end ok as a crash with a number of its own, until the configuration names it under `no_attempt` with a decision. 4.2 asks for that decision only before the freeze. If it comes late, the numbers of the later attempts shift, and the true fifth one falls outside the loop and is refused as an input. Step 4 of section 10 should say that the decision is on file, and the run named, before the next `versions`.
- [minor] The page still names the protocol at 35b515b as its text, P10 still says that the protocol defines "mean order quantity" nowhere, and P16 waits for a signature that is there.

The other known weaknesses stand as I accepted them in round 1. That keep.py knows neither a hindsight that cannot be repaired nor 5.4's fallback is said at its head, and each comes with a reviewed decision. That is enough. Neither the package nor the message that asked for this review hinted at a verdict.

NOT CHECKED: the 60 planted faults are the author's report. I did not read the change of experiments/evaluate.py by T3.5b, on which `count` leans; I rest there on the simulated-store tests, which passed after that merge.

## Questions

None beyond the findings. For a pass I need the diff of keep.py, pilot.py, the two test files and the page, and one finished run from main of tests/test_keep.py and analysis/tests/test_pilot_runs.py. The rest of the task need not come back to me.

## Verdict

revise. Everything that I asked for in round 1 was done, and done well. What stands in the way comes from the text that came into force afterwards: one line that suspends the keep rule on a condition that has been met, and one form of the threshold that the text has taken out. Both are small. They have to go before the pilot, because each of them would touch how the baseline of H2 is tuned.
