<!-- task:T2.9b | reviewer: prof-stats | verdict: pass | 2026-12-28T01:47:11Z | S-0445 -->
## Evidence checked
- Text judged: docs/review_responses/T2.9b-amendment-draft.md, third version, at 2a9a245 (merged at 1978eca). I read item X7, "For the second look", "Round 2's words that I changed or added to" and "If an item is refused".
- The full `diff -r` of the folders t29b-amended-2 and t29b-amended-3, and the changed passages in place in protocol 4.7, 7.1, 7.2, 7.5, 10.3, 10.4 and 10.5, with stop 4 of 7.1.
- docs/review_responses/T2.9b-round2.md, D-0310, D-0327, and m1 and m2 in docs/reviews/task-T3.7b__prof-stats__r1.md (event 3088), where X7's words come from.
- Code, read and not run: `settled`, `p_values`, `slopes`, `scored` and `lowest` in analysis/confirm.py; the stock-up in tests/redteam/scripts/p3_endgame.py and N1 in p14_endvalue.py.
- `./h check` before filing: C0 to C15 PASS.
- Limits: I ran no code. I worked out no world key, no hash and no draw of a real store. I read no M5 value and no score of an arm. The changes to X1 (process record, static check, retry) I read and leave to prof-rl and the integrity-auditor.

## Findings
**The questions**
- **"Size" with prof-rl's third case: yes, it says what I want.** If the changed end value also lets an end-game above 0.025 through, the same doubt hangs over H1 and H2 as with today's value, so the same condition belongs there. S15 works in that case without new words, because the end value enters only on the last day. The condition can only take a claim away, so no `α` changes. "That decision" covers all three cases, and X5.3's clause points to 4.7 and so covers them too.
- **prof-or's clause in N4: it does not change my sentence.** The stock-up and N1 work out the mean sales in the same way, over the days that did not sell out. The clause adds what mine left open: the days left are counted to the end day, today included.
- **X7.1: right in substance.** Its words are a little narrower than the code, see the first minor finding.
- **X7.2: right.** It agrees with 10.4 (leaving out a retry needs a decision), with stop 4 of 7.1, and with 10.3's `<cause>+D-<number>`. An episode that failed by a programming error is not touched, since it has no retry to leave out and stop 4 already excuses it.
- **X7.3: right, and right where it stands.** Directly after the two reruns, "these two" can only mean them. At the end of the passage, where event 3088 put it, it could be misread. It also agrees with 7.1's condition on an arm's own errors (no claim is made without a completed episode) and with 8.5 (no pair, no category).

**Minor**
- [minor] **X7.1 does not say all that the code does.** The code also sets to zero what is left of a difference less the shift, for instance when every difference equals `δ`. And it measures a slope's remainder against the differences and their weights, not against the scores. Words in place of X7.1's new sentence: "What rounding leaves of zero counts as zero, in a difference, in a difference less the shift and in a slope. A value is such a remainder if it is at most 1e-12 times the sum of the absolute values it comes from: the two scores, the difference and the shift, or each level's difference times its weight in the slope." This describes the code as it is and changes no result.
- [minor] **"If an item is refused", X5.** "Size" now has three cases and not only a store that stays. Words: ""Size" in X3.7 then needs another condition for its three cases, and D-0310 with it."
- [minor] **D-0310 asks for S15 only if the store keeps today's end value.** The text now goes further, in the strict direction. Please record that in a ledger note or decision, so that text and record agree.

## Questions
None that has to be answered before the pass.

## Verdict
pass. The two changes in X3.7 are right, and X7's three sentences state rules that I would want before any arm has a score. None of them can create a claim. This pass covers the version at 2a9a245, with or without the minor words if they go in as given. Any other change to X3.7, X4, X5, X6 or X7 should come back to me.
