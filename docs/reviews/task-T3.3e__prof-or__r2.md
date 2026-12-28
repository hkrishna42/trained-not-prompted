<!-- task:T3.3e | reviewer: prof-or | verdict: pass | 2026-12-28T23:36:07Z | S-0445 -->
## Evidence checked
Round 3, on main: merge e20408e7; `git diff --stat 1c1c7fc7 HEAD -- analysis experiments tests src` is empty, so the cited run tested the code that stands now.
- **Read:** the package (rounds 1 to 3), `T3.3e-round1.md` in full (it holds prof-stats' round 1 findings; the coordinator pointed me to it), the diff 852e41f5..e20408e7 of `pilot.py`, `keep.py`, `test_pilot_runs.py` and the page `T3.3e-expected.md`; `keep.py` whole; of `pilot.py` lines 1 to 190, `versions`, `put_estimates`, `behaviour`, `shifts`; protocol 4.2 (first part, to the hash of attempt 0) and 8.9 as in force; events 4512, 4538, 4558; D-0496 and D-0525 in full, of D-0484, D-0495 and D-0509 the choice.
- **Runs:** R-20261228-232619-005133: commit 1c1c7fc7, clean, exit 0, 349 passed. R-20261228-210429-a0bc08: commit b470e2e8, clean, exit 0, 1553 passed. The second is older than the merge: `keep.py`, `pilot.py` and the pilot tests changed after it, and the first run covers those. `./h check`: every line that I saw is PASS.
- **By hand, in exact fractions, in a scratch copy of HEAD:** 32/35 = 0.914286 and 13/15 for the case in which only empty days change; 1.25 and 0.80 for the two ratios; 0.825000 and 0.939259 for the estimate over both classes; m = 0.035714 and c = 0.010102 on 7 pairs (0.009449 with the root of 8). All equal the page.
- **`keep.judge` against a formula that I wrote from 4.2:** 3000 random comparisons (heuristic, pto, ppo; 2900 of them with fewer than 30 pairs left). Verdict, threshold, number of pairs left out and the stop on `NS_h` agree in every one. `behaviour()` equals a small case of my own.
- **Eight planted faults in the scratch copy,** with the 346 tests that play no store: seven noticed, one not (first minor finding).
- **Not independent of the other review in one point:** D-0525 says that prof-stats' round 2 had the missing verdict as a blocking finding. I did not open that report or `T3.3e-round2.md`.

**My findings of round 1:**
1. (major, 8.9's mean price on empty shelves) repaired. The mean over SKU-days that open with stock and the two shares without stock stand beside 8.9's figure, and a row says so if the price moved only through empty days.
2. (major, the estimate by block) repaired. Both ratios are printed with intervals, and each row carries the warning. P7 now gives the direction correctly.
3. P9 names its lean. 4. P5 says that it can err both ways, and a person reads after any three crashes. 5. The held-back split goes to the deviations table (T7.1a). 7. Event 4538 corrects D-0433's words. All answered.
6. Settled by U1 (event 4767): the verdict stands on the pairs left, and the row shows their number.

**The text in force:** pairs left, no term for a random fit, and the second condition are in the code. The third stop, profit above the hindsight bound, ends `versions` with a refusal that names the episode, so no attempt is kept on it; that is stricter than 4.2 and right for a validity failure. The two ways out (a hindsight that cannot be repaired, 5.4's fallback) are not in the code, and `keep.py` says so.

## Findings
- [minor] No test holds the batch in "did not change the oracle's behaviour". I changed `MEANS[:3]` to `MEANS[:2]` in `shifts`, so that units an order no longer counts, and all 346 tests passed. The code is right today. But 8.9 now says that a family "changes neither" only if both order quantities are the same, and a shift that leaves the volume and changes the batch (fewer, larger orders) is exactly what a lead time or a fixed cost does. One case with equal units and another number of orders would hold it. Please add it before T3.3a reads the bite check.
- [minor] T6.4's acceptance (D-0526) names "the same two order quantities ... by behaviour()", and not the mean price over days with stock or the shares without. On the test worlds the paper prints the mean price, and there the empty-shelf effect matters most. `behaviour()` returns all five, so T6.4 should print all five. I review T6.4 and will ask for it.
- [minor] One attempt above its bound makes `versions` refuse the whole loop, so earlier verdicts cannot be read off a new run either. Acceptable, since 4.2 stops the loop there; the page's list of what waits (section 6) should have this row, because an operator will look for it there.

## Questions
None that the pass waits for. My answer to the author's open offer (D-0496, 2a or 2b): keep (2b). 8.9 as in force defines "changes neither" by the mean price and both order quantities, and a reader sees from the second sentence and the two columns that no price on a stocked shelf moved. Going by the days with stock would also be wrong in the other direction, since that mean moves when other items are in stock.

## Verdict
pass. Both major findings of round 1 are repaired in the code and on the page, the minor ones are answered, and the keep rule does what 4.2 now says, by my own formula as well as by the lab's tests. What is left are one missing test case, one line on the page and one sentence for a later task. This pass is on programs and constructed inputs only: it says nothing about the pilot's results, which do not exist. It does not cover a loop whose attempt 0 crashed, the two ways out of 4.2, or the clip rate on official runs, which the package names as open. I did not check the page's figures for lead time +4 again beyond round 1, nor the three tests that play simulated stores other than through the cited run.
