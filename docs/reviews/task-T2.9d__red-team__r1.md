<!-- task:T2.9d | reviewer: red-team | verdict: pass | 2026-12-29T16:33:32Z | S-0445 -->
All figures here are scratch, on made-up stores, and none may reach the paper. No world file was opened, only worlds/index.json.

## Evidence checked
**Read:** the package; docs/review_responses/T2.9d-expected.md; D-0455, D-0456, and D-0457, D-0458, D-0310, D-0555; protocol 4.7; docs/ops/merge_day/brief_T2.9.md; tests/redteam/endgame.py, attack.py, theirs.py, conftest.py and both test files in full, the head of breaks_t29d.py; my own p1, p2, p3, p12, p14, p14c; storegym's step(), seal and data_origin rule; evaluate.summarize; the harness's handling of --inputs.

**The page came first.** 67732ab6 (page), 337f1f3a (tests), 3e48181d (programs). Since 67732ab6 one line above section 11 was replaced (D-0555's correction); the rest is added.

**Runs.** R-20261228-180043-0bdda4 has 139 lines "noticed". R-20261228-162553-5c6dea: 25 passed. R-20261229-160756-b104a3: 143 passed. endgame.py, attack.py, heuristic.py and basestock.py are unchanged between 779e5cf4, 8b2457f4, bda16723 and main; of src/storegym only text.py differs.

**The world folders.** By index.json, open/dev holds 6 unshifted worlds and open/train 36, and no other world of the index. So "every world of a folder has to be given" can be met. The seal lets a run declared dev load both.

**Tried by me,** in /private/tmp/claude-501/s/266707906230/scratchpad/red-team-T2.9d (a clone made before the limits changed to git archive, and an archive of main):
1. beside.py: whole episodes, mine and the first round's code played separately, not on shared mornings as the lab's test does. Two new stores of 50 SKUs with Q_max 64, four policies, the 17 end-games that have a version of mine. Ends 180, 68, 96 and 124 on one store, 180 and 124 on the other. Applied prices, orders asked and placed, and reward: 408 pairs, 0 differ. The edit changed something in 394. No order reached Q_max, so that cut rests on the lab's own tests.
2. The same for the 54 extreme policies and 40 newly drawn search policies, on a new store of 12 SKUs and 150 days: 94, 0 differ.
3. N4 and N5, which have no version of mine, read against 4.7's words and the page's hand cases: right.
4. plant.py, plant2.py: exploits planted in a copy of env.py (first finding). On the unchanged simulator attack finds nothing: 1,694 episodes with its full search on two stores.
5. stale.py: gaps() on a folder marked failed, smoke, mock and with another commit (second finding).
6. 48 of the tests again on the archive: passed.

## Findings
- [major] attack does not see an exploit that changes only how much is demanded or how much an order may bring in, as long as the profit stays below the hindsight bound. Its recount takes `demand` from the record as given, and it never holds an order to the room under capacity. Planted in env.py, on one store of test_t29d_attack.py, with the 54 policies and a search of 60:

  | Planted | What attack found | Episodes that a prototype check named |
  |---|---|---|
  | 10% more demand on the day after a price below list | nothing | 122 of 165 |
  | 10% more demand while stock is above half of capacity | nothing | 163 of 165 |
  | an order is not held to capacity | nothing | 145 of 164 |
  | above list, half the elasticity | profit above the bound, in 22 of 163 | 92 of 163 |
  | goods keep one day longer | stock past its shelf life, in 157 of 165 | not needed |

  - The first is a price exploit in the plain sense. I ran these with the smaller search, so I cannot say that the full one never crosses the bound.
  - The remedy is small. bounds() already works out refmodel.demand_table, which is not the simulator's own code. The record's demand has to equal it at the price index charged, and at lead time 1 an order may not exceed capacity less the morning's stock. My prototype has both in a few lines (plant2.py) and raised no alarm on the unchanged simulator, 165 episodes.
  - Not blocking, for two reasons. Each kind that the acceptance names has a planted fault that is found. And tests/sim/test_demand.py (test_demand_is_the_inverse_cdf_at_the_hindsight_shocks) and test_stock.py (test_inventory_position_and_on_hand_never_exceed_capacity) hold both rules on random made-up worlds. But until it is added, "attack found nothing" must not be read as "no price exploit".
  - Wanted before T2.9's step 4: the two checks with these faults planted, or a written answer that T2.9's report names the limit and those two tests.
- [minor] The probe takes D from any run that has the right rows. gaps() compares arm, world, seed and the world file's hash. It took D from a folder marked failed, smoke, mock and of another commit, and the harness only asks that an input run is in the ledger. This matters if the end value changes in code (D-0310, T2.9e) and not in the world files: runs of naive and oracle from before the change would then pass unnoticed into the repeated probe. On my ten stores the first repair moved the mean D by 0.6% (3,547 to 3,569), so the error would be small, but nobody would see it. Remedy: the program compares src/storegym at the input runs' commits with its own, or the brief has the runs' status, kind and commit checked in a note before step 3.
- [minor] attack writes what it found only at the very end. An episode that dies ends the run with an EOFError, and what was found in the hours before is lost. Printing each new kind when it is first found would do.
- [minor] attack has no part for information that an observation should not give (my p8). The acceptance does not ask for it. T2.9's report should say that this was tried on made-up stores only.

**The package's questions to me**
- My end-games and policies, action by action, at the true and the pretended ends: yes.
- Which exploit would attack miss: the first finding.
- Weakness 1 (means only): the acceptance is met. 4.7 asks for both upper ends and the gain at each end, not for pairs, and one pair's gain gives D away.
- Weakness 2 ("all three" in the set): right. p3 played it, and 4.7 drops nothing of the first set.
- Weakness 3 (orders not counted): right, for D-0456's reason.
- Weakness 4 (attack on dev worlds, three arms left out): fine. It shows no parameter unless a fault is found.
- Weakness 5 (one process): fine here. The policies are the lab's fixed code and see only the arm view.
- Weakness 6 (recount and a new end value): it would raise a false alarm and not hide a fault. T2.9e has to bring the new rule.
- Weakness 7 (splitting attack): agreed. The note on the split and the seeds comes first.

**Not checked:** the statistics beyond the hand cases and the reading (prof-stats has them); the timing; the 139 planted faults one by one; a probe of 30 pairs from start to end with real D.

## Questions
1. Will the two checks of the first finding be in attack before T2.9's step 4, or will the report name the limit?
2. Who confirms before step 3 of the brief that the four input runs come from the simulator that the probe plays?

## Verdict
pass. The probe plays my end-games and my policies exactly, on stores its authors never used, and ends each of them on its day. Its figures follow 4.7 in the hand cases that I read and ran again, and the acceptance is met clause by clause. The major finding limits what a clean result of attack may be taken to mean. It does not touch the gate, and it needs an answer before that program is run on the study's worlds.
