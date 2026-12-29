<!-- task:T3.7e | reviewer: prof-stats | verdict: pass | 2026-12-29T05:18:21Z | S-0445 -->
## Evidence checked
- Round 2 of docs/review_packages/T3.7e.md, docs/review_responses/T3.7e-round1.md, D-0419, D-0437, D-0470, D-0501, D-0549, event 4569, and my own event 4219. I did not open the other reviewer's report or the tracker's entry of the task.
- Code at HEAD (`git diff --stat 81a017e5 HEAD -- analysis src` is empty): analysis/products.py from line 40 to its end but for some forty lines that I had read in round 1, the diff of confirm.py and records.py since a7664eb, and `defined`, `lowest`, `scored`, `again`, `hold_to_bound` in confirm.py.
- The tests named for my findings, read, and run on my own copy (git archive of HEAD in my scratch folder): 19 passed, 309 deselected.
- `./h run show R-20261229-045828-79dae1`: commit 81a017e5, not dirty; log: 1555 passed. `./h check`: every line PASS. Commit order: page and red tests stand before the code for this round (e09ecc63 before 76dc5ed2, 0aa05b89 before b10c9a87, 63877bce before b9a699a7).
- MY OWN SECOND IMPLEMENTATION, on constructed inputs only. 12 random campaigns: whole-number changes on every SKU of naive, oracle, ppo, heuristic and pto on all 8 pairs, random lost and left units, in half of them one pair with 230 or 460 taken off the planner (its D is about 200 or 400), in a third 45 taken off one source's gap of about 50 on one pair. The 95% and 97.5% intervals came from the sorted means of all non-empty subsets of pairs, not from the lab's code. Compared: S10 of C2.1 and C2.2 by source (estimate, interval, share of the gap, pairs, and the word on zero), S12's two comparisons at both scores (estimate, both intervals, pairs), the NS' and J' of heuristic and pto, and S14's row. 180 of 180 checks equal to 1e-8. S14's class itself was taken from the code's `in_class`, so that rule is not checked independently here.
- By hand, the fallback's second estimate: r = (169 - 6)/460 = 0.354348; the lost episode gets 6 + 0.354348 x 260 = 98.13; the pair's mean over ten seeds moves from 131 to 127.713; over 8 pairs the estimate moves by -0.41087, which is the test's 43.4375 to 43.02663.
- worlds/index.json: the 12 test worlds and the 12 base worlds of the shelf-life curve are the same, so `n`, `n_J` and `N` in S14 have one denominator.
- NOT CHECKED: the 714 untried small changes, the leak rules as such (the integrity-auditor's), describe.py's changes since round 1 beyond what products.py calls, the pilot's tables, S11 and S13 by a second implementation in this round.
- REFUSALS by the guard: my first command that joined the copy and the environment, and two forms of the test command (with `nice` and a thread limit in front; with `--group figures`). I then used exactly the form that the guard's message gives. So my two computations ran without `nice`, one process at a time. My first filing of this report was refused too, because its line on round 1's repaired first finding began with that finding's severity; I reworded that line, and two descriptions of my random campaigns that were too definite.

## Findings
My findings of event 4047, against the code. None is open:
- S12's pairs (the one that kept round 1 from a pass): REPAIRED. `gathered_again` takes a pair without a recorded gap out of the comparisons, the lowest NS', the second estimates and the arms' rows. My case gives 0.130781 on seven pairs.
- Slopes not counted: REPAIRED. `COUNTED` leaves out only what another table counts, and an interval without bounds does not count. The rule is the one of event 4219.
- S14 and zero: REPAIRED. The word comes from the full interval, not from the cut digits.
- S12 under the fallback: REPAIRED (hand check above).
- E46: REPAIRED as D-0419 (5) has it. E46 SIGNED.
- E47: my ground was wrong. I wrote that the code of that time could make the second run with `above_bound` naming the episode. It could not, as the author found by trying it.
- The minors: repaired in the code that I read.

New:
- [minor] S14 beside the shorter-life curve prints a sentence that its own figures contradict when no product joins the class. Constructed cases "five items, as without a shift" and "no item" give in the open file: "Shorter lives bring more products into the class on which pto missed its standard: 6 of the 12 ... against 6 without shift", and the same with 0 against 0, followed by "For them pto's curve may lie too low". The test pins both. The text is 7.5's own, so the code follows the protocol. It does not lean towards us, and it can only occur if no erratic item has a true life that falls to five days or less. It has to be settled by a decision before T3.7a freezes the file, not after the number is seen. My words for n_J = n above zero: "Shorter lives bring no further product into the class on which pto missed its standard: it has <n_J> of the <N> product-and-world combinations at the outermost level by their true life, and <n> without shift. For them pto's curve may lie too low, which leans towards the trained policy." For zero: the first sentence alone. This tells nothing new, since both numbers are printed there; the case with one to four items keeps D-0501's words whatever the numbers are.
- [minor] 714 of 1371 small changes are untried. The author says so and event 4057 puts them before T3.7a's freeze. My pass does not replace that.

Rulings on the three points:
- D-0470 (E47's other form): SIGNED. My signature on E47 stands for `above_bound_first_note`. The key is read where the copy's names are put together and by the check on idle names, and not by `hold_to_bound` for the run itself. The test compares every file outside the copy. The condition stays word for word, and so does the comparison of the two runs' claims and tables in the note on the second run.
- D-0501 (S14's sentence with one to four items): SIGNED as it stands. "For them" reads as the products in the class at the outermost level, which is what is meant, and "can bring" claims no rise.
- D-0549 (S10's `data` group): SIGNED. "Comes from the data" says where the number is from. It does not say that the elasticity is identified or calibrated, and no text may use it as if it did.
- E49, E50, E51, E52, E58, E61 and E62: SIGNED as statistics. What the other new rows close or open is the integrity-auditor's to rule. One consequence I accept: a held-back row can be one against us. The file then gives its pairs, says that it is held back and makes no claim about pricing from that result.

## Questions
None that has to be answered before the pass. The first minor needs a decision before T3.7a's freeze, with the test's two cases changed to match.

## Verdict
pass. The acceptance is met on the statistical side: each repaired figure rests on the pairs that 5.4 allows, the intervals of S10, S12 and S14 agree with a second route, the count of secondary intervals follows one rule, and where digits are held back the reader still learns on which side of zero the interval lies. The two minors are for T3.7a, before the freeze.
