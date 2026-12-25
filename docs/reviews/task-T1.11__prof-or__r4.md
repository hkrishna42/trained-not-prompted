<!-- task:T1.11 | reviewer: prof-or | verdict: pass | 2026-12-25T20:16:56Z | S-0445 -->
## Evidence checked

Round 4: item B2, and the lines it changes in A2.2, B3.1, B3.2 and 8.6 (D6.2). Read-only. No tests, no runs. I opened no round 4 report.

- **Read on main (f14dfd8):** the package; "Round 3" in `docs/review_responses/T1.11-round1.md`; the change to the draft since e6dba95; the
  round 3 reports of prof-rl and prof-stats; ledger events 2530, 2541, 2542, 2543 and 2545.
- **The text itself:** `t111-amended-r4/r3-to-r4.diff` from its second hunk to the end, then 4.5, 5.4, 8.7, 10.1, 10.6, 10.8 and 13.5 in the amended protocol around
  the changes. The env_spec copy is the same as in round 3 (`diff`, empty).
- **My words of event 2541** stand in 4.5 as I gave them, and the final text of events 2543 and 2545 stands as filed. Compared by reading.
- **The planner's code has not moved** since round 3: `git diff --stat 88ac14d main -- experiments/refdp.py` is empty. So my round 3
  comparison of the description with the code holds.
- **The frozen documents** equal be73a69 (`git diff --stat`, empty). `./h check`: no line without PASS.

**Not checked:** I did not run the draft's script. I did not judge whether the harness can carry out the rerun rule, which is
prof-stats' and the integrity-auditor's point. The cited full_size and lead_time runs were not opened.

## Findings

**Each of my round 3 findings is settled, and none was lost where another's words were taken.**

| Round 3 | Now |
|---|---|
| [blocking] a reopening condition that noise can meet | settled: 1e-9 of the gain over naive for the exact value, 4 standard errors for the estimate |
| [blocking] `base-stock` left out of the disclosure | settled in 4.5, 5.4, 15, the items table and the changelog. At lead times above one day the two order-up-to kinds are printed together |
| [blocking] `age-blind` described by the wrong half | settled: the demand taken as certain, the list price and the limit are named |
| [minor] static price, absent markdown, the level of `base-stock`, a kind not measured | all taken |

**The rule for a faulty yardstick (4.5), from the baselines' side: accept.** After an official run exists, a heuristic tuned on faulty scores
stays as it is. That can favour H2. The other course is to tune a baseline again when test results can be known, and that is worse. The
rule is fixed before any score exists, the paper says beside each such comparison that the arm may be weaker than it should be, and Hari is
told so in plain words. Before the first official run the loops restart, so the heuristic gets its full budget where that still can be done cleanly.

**The texts side by side in 4.5, 5.4 and 10.1 do not contradict each other as I read them.** Two places looked as if they might:
- 10.1 says that the first runs' report does not change the normaliser, while 4.5's question of time can. The cost is not part of
  that report, and 10.1 excepts a validity failure, so both hold.
- 5.4 says that no arm's score is read, while "an arm beats the hindsight bound" reads one. It is a test for a bug and not for which arm
  does well, and the normaliser cannot move once an official run exists.

**A2.2, B3.1, B3.2, D6.2: accept.** Holding back the count of plans with no markdown costs the paper nothing, since it is printed after the
freezes. A2.2's two sentences say what an inventory reader would ask of the lead-time curve.

None of the points below holds up the item.

- [minor] **4.5, the price of the age-aware rule reads badly after my own words went in:** "The price is the static price ..., or none, one or
  two grid steps lower on a day when ...". "None" can be read as no price. If the draft is opened again for any reason: "The price is the
  static price that earns most when stock does not limit and nothing spoils. On a day when units close to expiry exceed the demand
  expected before they expire, it is zero, one or two grid steps lower, the same number on every such day." I accept the text with or without this.
- [minor] **The question of time covers the planner's runs only.** If the planner is too slow, the hindsight bound becomes the normaliser, and
  its own time and memory are not projected. 5.4 covers the outcome ("if neither can be delivered"), so no text is needed. The run-operator should project `hindsight`
  at the same time, since D-0295 records a peak of 8.85 GB for one of its episodes at lead time +6. This is for T3.3a's brief.
- [minor] **A planner that is slow is not unsound.** If the fallback is used for time alone, the decision should say whether `oracle` and
  `oracle-list` still run on the unshifted worlds, so that the pricing share is kept. The decision that uses the fallback is the right place.

## Questions

None that holds up the verdict.

## Verdict
pass. B2 now describes the planner as its code plays it, names both rules of the heuristic's kind, and gives a reopening list with one
reading. With my round 2 pass on the other items and round 3 on D5 and D6, every item that needs me is fit to enter the documents after
Hari has signed G1 and approved those reserved for him. This verdict is on the text. It does not pass T3.3: if its round 2 or its
cited runs change the planner, B2 comes back.
