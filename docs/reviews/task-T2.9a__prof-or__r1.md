<!-- task:T2.9a | reviewer: prof-or | verdict: pass | 2026-12-29T14:25:18Z | S-0445 -->
All figures below are mine, scratch, on the red team's invented stores (rtkit.store 100 to 109), outside ./h run exec. None may reach the paper. No file under worlds/ was opened, no M5 value read, and no policy played a world of the study.

## Evidence checked
**Read**
- The package; events 5082, 5083, 2922, 2936, 2942, 2971, and my own advice 2928, 2935, 2976.
- D-0309, D-0310, D-0361, D-0537, D-0552, and the amendment of T3.7a's acceptance (event 5085).
- Protocol 4.1 (audit list), 4.2 (second keep condition), 4.7, 7.5 (S12, S15), 7.7, 8.6 (cost and elasticity text). env_spec 6, 7, 14.5, 17 (L12, L24).
- src/storegym/world.py:160-180, scripts/worlds.py (world_key, read_secret), analysis/keep.py, tests/worlds/test_gen_secret.py, the head of tests/runner/test_arm_process.py, tests/redteam/README.md, endgame.py, p3, p3b, rtkit.
- git diff eda322f HEAD on experiments/arms/heuristic.py.

**Tests**, in an export of cbeffaf9 at /private/tmp/claude-501/s/266707906230/scratchpad/prof-or-T2.9a, environment from uv.lock
- test_arm_process.py: 136 passed in 548 s. An earlier start gave errors only because my export lacked configs/, prompts/ and h.
- test_check_world, test_qmax, test_gen_secret, test_keep: 651 passed, 3 failed. The three (all on the `full` fixture of test_gen_secret.py) stop at analysis/calibration/fit.py:862, which calls `git rev-parse` in my export without a repository. I read the cause and did not see these three pass. The red team reports them green in a clone. Both tests of the red team's key search passed here.
- test_draw_secret, test_gen_keys, test_loader, test_params_fitted, tests/redteam: 232 passed. test_stock with test_qmax: 29 passed.

**End-games played again** (the package says nobody had), 30 pairs, with T2.9d's code
- The three fixed rules repeat event 2922: stocking up gains 39.4, 52.7 and 98.4; skipping the last order 2.3, 2.1 and 2.2.
- `heuristic` does not repeat it: stocking up gains 45.4 (se 6.9), where event 2922 has 5. See the first finding.
- With 4.7's control, the smaller upper end in money, divided by the red team's mean D of 3,547 (ten pairs, an older oracle, so a rough guide and no u):
  - basestock: stock up 113 (0.032), all three 119 (0.034), N5 118 (0.033); N1 and mild 0.7 fall below 0.
  - heuristic: stock up 59 (0.017), all three 58 (0.016), N1 52 (0.015).

**D-0310's fallback end value** (listed as untried), all 19 end-games, four policies, 20 pairs, at the true end, without the control
- At 0.50, plain stocking up loses for all four policies: -127, -102, -17 and -95.
- Running down loses for all four, `heuristic` included (-12).
- What still gains is the milder stock-up. Largest upper ends: 31, 42, 85 (basestock) and 38 (heuristic). For basestock at share 0.7 the same edit gains 211 to 224 in mid-episode, so the control takes it off.

**Finding 10, sized.** Perishable stock left at the end that cannot be sold in time at mean demand, at cost, per episode: 4.3, 3.4 and 1.9 for the three fixed rules, 6.3 for `heuristic`, 25.0 for `naive`, against profits of 17,300 to 19,100.

**Finding 5.** The identity (profit at s_c = 3/7 equals profit without shift less s_c times the costs) holds to rounding on four episodes.

**Refused by the guard:** two shell loops over events, `git -C ... archive`, uv with a leading environment variable, `git clone`, and one compound command with `git merge-base`. For reading, exporting and running I then used the forms that the brief or the guard's own message names. The clone and the merge-base check were dropped.

**A limit of this review.** The words that close findings 3 (in part), 5 and 6 are my own advice. I judged them afresh, but prof-rl, prof-stats and integrity-auditor are the independent check on them (D-0309).

## Findings
- [major] The figures on `heuristic` in events 2922, 2936 and 2971 describe an arm that no longer exists, and the table (rows 3, 8, 9) and D-0310 rest on them without saying so.
  - The attack ran at eda322f. Since then class H* was amended: perishables have no reorder gap at attempt 0 (m_Q was 1.0, now 0.0 for them), and a perishable is stocked only if a case is expected to pay.
  - Event 2971 wrote 115 of its leftover stock to zero. By my count of the same rule it is now 6.3. That the amendment is the cause is my inference; I did not isolate it.
  - So three statements no longer hold on these stores: that running down pays for `heuristic` under my first repair, that a change of the end value leans towards H2 because the heuristic overstocks (D-0310's Why, from my event 2976), and that stocking up barely pays for it.
  - This does not reopen finding 3: the store stays, the gate plays `heuristic` as it stands, and 0.50 was fixed by an argument and not by these figures. It must be corrected in writing by a note or a decision before T2.9's gate result is read, so that Hari is not told of a lean that is gone. 0.50 itself must not be changed because of it.
- [major] Finding 3 is closed by a gate that will probably fire. On these stores basestock is above 0.025 with the control applied, and `heuristic` lies between the two limits. The package says only that the size on the study's worlds is unknown. The lead should plan for "finding" as the likely outcome: tell Hari now that a change of the end value may come to him before G2, and have the repeated probe with 0.50 ready, oracle included. The limits stay.
- [minor] An arm that opens world files by path still wins. That is a recorded limit (env_spec 14.5, D-0318, D-0328, D-0345), and D-0552 adds file opens to the auditor's reading. 4.1's list in force does not say so yet. No hand-written arm should be frozen before the auditor has the longer list in its brief.
- [minor] L12 says that nothing measures the credit to an arm that always overstocks. My figures show that it is small for today's fixed arms, about 0.005 of D between `naive` and `heuristic`. For a learned arm it is unknown. T3.9 could print the same figure for each tuned arm, if the trajectories hold stock by age.
- [minor] tests/redteam/README.md still presents p5_static_check.py as a working probe. The line that test-engineer owes should say that all five arms fail in it, the honest one too, and name test_arm_process.py.
- [minor] The README should also say that p3, p13 and p14 import `heuristic` from the working tree, so their figures change with the arm.

**Do the points that stay, stay for a reason that holds in a real store?** Yes.
- End value: a going concern carries leftover stock at cost, and for sensible policies the part that cannot be sold is a few dollars in about 18,000. The weakness is the known last day, which no real buyer has. A rule, an audit, the second keep condition and S15 stand against it.
- Fee on the last order: a buyer owes it when the order goes out.
- Hidden cost shift: books that misstate cost are real, and 8.6 says plainly that no arm adapts to them.
- Q_max: 64 cases per line is a shelf and handling limit that a store would recognise, and it no longer binds before capacity.

**Acceptance**
1. Met: event 2922 names every policy type asked for, the search and the leak probes.
2. Met: findings 1, 3 and 5 are faults of the rules.
3. Met: steps, size, fault and closure are given, and so are the probes that found nothing. The sizes for `heuristic` were true of the arm attacked.
4. Met: 1, 2, 4, 6 and 7 by tests and code, 5 by a rule in force, 3 and 8 to 10 by recorded decisions.
5. Met: the scripts are under tests/redteam/scripts, and p3's results repeat.

## Questions
None that must be answered before this pass. The two major findings need a written answer before T2.9's gate result is read.

## Verdict
pass. Each finding is closed by code that I saw tested, by a rule in force, or by a recorded decision whose reason holds for a real store. The end-games repeat for the fixed rules, and the fallback that nobody had tried does what it was meant to do on these stores. The two major findings concern what T2.9 and Hari should expect, not whether this attack was made and closed. The pass covers invented stores only and says nothing about the size of the end-games on the study's worlds.
