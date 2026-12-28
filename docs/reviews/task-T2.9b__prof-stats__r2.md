<!-- task:T2.9b | reviewer: prof-stats | verdict: pass | 2026-12-28T01:18:02Z | S-0445 -->
## Evidence checked
- Text judged: docs/review_responses/T2.9b-amendment-draft.md, second version, at 44ddd34 (merged at 98976f3). I read its items X3, X5 and X6 in part, "Open points for round 2", "What is mine", "If an item is refused" and "The merge".
- The full `diff -r` of the folders t29b-amended-1 and t29b-amended-2, and the new passages in place in protocol 4.2, 4.7, 7.1, 7.5, 7.6, 7.7, 8.6 and 13.1.
- docs/review_responses/T2.9b-round1.md, the joins in event 3052, and the round 2 section of docs/review_packages/T2.9b.md. The package hints at no verdict.
- The gate as signed: `git show prereg-v1:docs/RESEARCH_PROTOCOL.md`, 4.7. Its rule is the formula that X3.7 now has T2.9 report.
- Code, read and not run: tests/redteam/scripts/p3_endgame.py, p14_endvalue.py and p14c_mild.py; the day's step in src/storegym/env.py.
- `./h check` before filing: C0 to C15 PASS.
- Limits: I ran no code. I worked out no world key, no hash and no draw of a real store. I read no M5 value and no score of an arm. I did not open the other reviewers' round 2 reports. I read X1 and X2 only for their effect on a number, and leave the names of the static check to prof-rl and the integrity-auditor.

## Findings
My 13 findings of round 1 are settled. Twelve are in as I meant them. The thirteenth had a mistake of mine: I wrote that share 1.0 of N1's level "is N1 itself". It is not. N1 replaces the policy's order, and the milder stock-up takes the larger of the two orders. The author's sentence is right, and each counts for itself.

- [minor] **S15 under the fallback of 5.4, for an episode lost to an arm's own errors** (the package's question). The rule needs a score on the pair's own scale, and the pair's whole `D` still exists there. Add at the end of X5.1's last sub-bullet: "Under the fallback of 5.4 such an episode has the profit before the tail `J' + r · D`. `J'` is `naive`'s profit before the tail on that pair, and `D` is the pair's whole gap. `r` is the lowest value, over the same completed episodes, of the arm's profit before the tail less `naive`'s, divided by the whole `D` of its pair."
  - Why not the lowest raw profit: stores differ in size, so the lowest profit of a small store would say little on a large one.
  - I do not hold the pass for it. The case needs the fallback and a lost episode together, and 4.5 already sends any use of the fallback to prof-stats for review.
- [minor] **N4, "its own mean daily sales"** can be taken over all days or over the days that did not sell out. The red team's code does the second. X3.7, after "its own mean daily sales": " (over the days of the visible history that did not sell out, as in N1's code)".

**The joins**
- **J1: right.** "Holds the same yes" has one reading. It can only take a claim away, so no `α` changes. Under the fallback a yes of practical equivalence has no S15, because raw profit is tested against zero only. By these words it is then not confirmed. That is strict, and I accept it.
- **J4: right.** On one pair the advantage at a level, on the scale of the gap without shift, is the advantage without shift less `s_c` times the difference in costs over `D_0`. `s_c` rises with the shift size in one direction and falls in the other, so the two slopes have opposite signs on every pair that both directions keep.
- **J5: right.** It is a mean of ratios, pair by pair, over the pairs of the curve. H4a's sentence in 8.6 already uses the same symbol in that sense.
- **J8: right, with my limit of 0.000001.** An edit that begins inside the tail leaves every earlier day as it was, on the same draws, so the gain there is exactly 0. For an earlier edit the check matters only if its `u` is above 0.01. If the tail grows, 4.2, 5.1 and S15 follow, because each points to 4.7.

**Also checked**
- X6.1: a SKU-day opens with nothing to sell exactly when `sales`, `spoiled` and `on_hand_end` are all 0, since the three add up to the stock after the morning's delivery (env.py, steps 6 and 8).
- X6.1's new sentences are true: lower costs help where the books understate the cost, and at `s_c` = 3/7 a unit with a margin below 30% costs more than its list price.
- X4.2 and X4.7: `m_i` and the mean of the `e_e` for each refused attempt show the lean better than a count alone.
- X3.16 and R5: the paper gives the signed gate's verdict beside the new one, and says that the gate was changed after it was seen to fire. That is the disclosure this change needs.
- The question on 7.1 and 7.6 is answered. Line 3069 is the only other rule on a lost episode's profit, and X5.1 replaces it for S15.

## Questions
None that has to be answered before the pass.

## Verdict
pass. Two people would now compute the same `u`, the same second condition, the same S15 and the same figures of X6. The one case left open for S15 is the fallback with a lost episode, and the words for it are above. The primary tests, their pairs and their `α` are unchanged. The change of the gate after it was seen to fire is stated in the text and will be stated in the paper. This pass covers the version at 44ddd34, with or without the two minor sentences if they go in as given. Any other change to X3.7, X4, X5 or X6 should come back to me.
