<!-- task:T2.9b | reviewer: prof-stats | verdict: revise | 2026-12-28T00:29:15Z | S-0445 -->
## Evidence checked
- Text judged: docs/review_responses/T2.9b-amendment-draft.md at b667b55 (merged at 11c7f8b; `git log` shows no later version), all 61 blocks. docs/review_packages/T2.9b.md in full. The package gives no hint of a wanted verdict and names its own weak points.
- Both documents after all five texts (scratchpad folder t29b-amended-1). Protocol 4.2, 4.7, 4.8, 5.1 to 5.4, 7.1, 7.2, 7.4 to 7.7, 8.1, 8.4 to 8.6, 9.5, 10.10, 13.2 to 13.4. env_spec 6, 7, 12 and 14.3, and its whole diff against the base.
- Sources of the words: docs/review_responses/T2.9a-words.md, X3 to X6; D-0310; ledger events 2922, 2936, 2939, 2942, 2971, 2974, 2975.
- By hand: the pretended ends; the 44% of X4 (1/4 + asin(0.92)/2 pi = 0.436); the identity of X6.1 against env_spec 7. Goods sold, spoilage, disposal and holding are all proportional to the true cost. Revenue and the order fee are not. The lost-sale penalty and the end adjustment are 0 at the defaults. So the identity holds.
- `./h check` before filing: C0 to C15 PASS.
- My part in this: other prof-stats contexts ruled on X1 to X6 (2929, 2939, 2975). I ruled on 7.6's rules for reruns, which S15 joins.
- Limits: I ran no code. I worked out no world key, no hash and no draw of a real store. I read no M5 value and no score of an arm. I did not open the other reviewers' reports. I judged X1 and X2 only as far as they touch a number, and found nothing there.

## Findings
- [blocking] **S15 has two rules for an episode that an arm lost to its own errors.** X5.1 scores it with the arm's lowest NS before the tail. X5.2 makes S15 a rerun "in every point of this section", and 7.6 there gives such an episode the profit `J_naive + NS · D`. That is a profit of the whole episode and has no value before the tail. Two people would compute different S15 results.
  - X5.1, last sub-bullet, becomes: "An episode that an arm lost to its own errors is scored here by 7.1's rule with that arm's lowest NS before the tail: the lowest of any completed episode of that arm on the comparison's planned pairs, over all its training seeds. This takes the place of 7.6's rule on the profit of a lost episode, because that is a profit of the whole episode."
  - X5.2 becomes: "S15 counts as a rerun of S5 in every point of this section, with its own sentence and its own score for a lost episode (7.5)."
- [major] **S15's pairs are open.** A pair can have `D` at or below 0 over the whole episode and above 0 before the tail. The text does not say whether it is in. If it is, S15 can differ from the main result because of the pairs and not because of the last weeks. In X5.1, in place of "5.4's rule for a pair with `D <= 0` applies to this denominator too, and the number of such pairs is printed.": "The pairs are those of the main comparison. A pair whose `D` before the tail is at or below 0 is left out as well, and the number of such pairs is printed."
- [major] **"A result that S15 does not confirm" is not defined (X3.7, Size).** S15 can agree, disagree, or be unable to reject. In that case S15 also decides what is called established, so its tests belong in the count, as those of 7.1's condition do. It can only take a yes away, so no `α` changes.
  - X3.7, after "is not called established.": "S15 confirms a result if its own classification, by 7.6, holds the same yes. If its test could not have rejected, or no pair is left, it does not confirm it."
  - X5.3, after "S5's reruns and S15's are not": " (S15's are, if 4.7 makes a result depend on them)".
- [major] **S15 cannot be worked out under the fallback of 5.4.** `hindsight_bound` is one number for the whole episode and cannot be cut at a day. Add to X5.1: "Under the fallback of 5.4, whose bound cannot be cut at a day, S15 is worked out on raw profit before the tail, for the tests against zero only."
- [minor] **"Four weeks" is typed into S15's sentence, but X3.5 and X3.7 can lengthen the tail.** 7.6's sentence "could not be checked with `<rerun>`" also needs a name for S15. X5.1: "This depends on the last `<four>` weeks of the episode: without them, the result is `<other classification>`." Then: "`<four>` is the length of the tail in weeks (4.7). Where 7.6 names the rerun, S15 is "the profit before the last `<four>` weeks"."
- [minor] **X4.2 does not say over which pairs the `e_e` are averaged.** After "divided by the same pair's `D`": ", on the same pairs as the `d_e`".
- [minor] **X6 defines its figures at zero shift only.** X6.2 also needs them at the outermost level, and the share above list at each level. X6.1, after "(5.1)" in the bullet on the figures: "The mean prices and shares that the elasticity text gives at a level are worked out in the same way from that level's episodes, on the same pairs."
- [minor] **X6.1's check, time limit.** The limit can be met in either episode of the pair. "A pair on which a policy-as-code arm met its time limit in either of the two episodes is listed and left out."
- [minor] **"With opposite signs" holds only on the same pairs.** Each direction leaves out its own undefined pairs. X6.1, last bullet: "both slopes come from the same difference in costs between the two arms, with opposite signs where both directions have the same pairs."
- [minor] **X3.7, "stays as it is".** After the change of D-0310 has failed, this can be read as today's store or the changed one. D-0310 means today's. "Hari then decides, on the board's advice, whether the store keeps the end value it has today. If it does, or if he declines the change, S15 (7.5) is printed ..."
- [minor] **X3.7, what is played.** Share 1.0 of N1's level is N1 itself, and the number tried is reported. After "in steps of 0.1 (ledger event 2971)": ", where 1.0 is N1 itself and counts once". The first set also needs a pointer: "none of the red team's first set (ledger event 2942) is dropped".
- [minor] **The lean of the change of the store is missing from the draft.** D-0310 and the page for Hari state it. Add to the draft's "Effect" for X3: "If the gate fires, the change tried first leans towards H2, because the heuristic overstocks (D-0310)."
- [minor] **No task is told to write S15 or X6's check.** 7.7's list of what the code implements names neither. Add one item to it: "7.5's S15, and 8.6's check that no arm's play changed along the unit-cost directions, each with a test on constructed inputs."

**The draft's open points**
1. X5.1 to X5.3. S15 is rightly a rerun, equivalence included. It is rightly outside the count while it can only qualify a sentence. The exception is the case in the third finding.
2. X3.7. `sd` with `n - 1`: agreed, as in 4.2. The end days 68, 96 and 124 are T - 112, T - 84 and T - 56: agreed. The train-world gains of the other probe policies decide nothing: agreed. `u` is unique as written. Taking the largest `u` over many edits makes the gate stricter, never looser.
3. X6.1. Means over the curve's pairs, `ppo` over its training seeds first: agreed. Naming the two arms for S2 and S4: agreed.

**On changing the gate after figures were seen.** The draft and D-0310 say so openly, the limits did not move, and the control cannot raise a figure. I accept it on those terms. X4's lean towards us is stated and its refusals are counted, which is enough. The tests and `α` of H1, H2 and H4 do not change.

## Questions
1. Do you take the words above as given? If you change any of them, which, and why?
2. For the blocking finding: after the change, is there any other place in 7.1 or 7.6 that gives a lost episode a whole-episode profit in S15? Please name the lines you searched.

## Verdict
revise. The gate's `u` and X6's main figures can be computed in one way only, and X4's second condition needs only its pairs named. S15 cannot: two rules contradict each other on a lost episode, its pairs are open, it has no value under the fallback, and "confirm" is undefined in the one case where it decides a claim. All of this is wording, and none of it changes a primary test. If the words go in as given, I need only a comparison of the changed lines to pass.
