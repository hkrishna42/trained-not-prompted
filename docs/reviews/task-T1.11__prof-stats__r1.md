<!-- task:T1.11 | reviewer: prof-stats | verdict: revise | 2026-12-25T13:59:05Z | S-0445 -->
## Evidence checked

Read from the main checkout; no file edited, no Python run.

- Package, draft (854e3ef), item list, protocol v1.6.5: sections 0, 1, 4.10, 5, 6, 7, 8.3 to 8.10, 9.1 to 9.4, 10 to 12, 13.1 to 13.4, part of 13.5 and of 15; env_spec 14.3 and 14.5. `git diff --stat be73a69 HEAD` on both documents is empty. `./h check`: no FAIL.
- Ledger events 1072, 1230, 1997, 2072, 2213, 2425, 2426, 2427. Decisions D-0258, D-0260, D-0264, D-0271, D-0272, D-0287. B1's source at 67c5a79. The start of T3.4-round1.md (not its drafts 1 to 5).
- Code: `experiments/evaluate.py` (docstring, `summarize`, `play`, `main`), `experiments/ppo/train.py` (`decode`, feature list), the lead-time lines of `experiments/arms/heuristic.py`.
- Recomputed with jq from filed rows (scratch runs, one constructed world, assumed values, not results):
  - R-20261225-113544-67ea15: `D` = 9,533 / 18,294 / 20,955 / 19,403; `D_h/D` = 1.492 / 1.308 / 1.367 / 1.507; ceiling on SKUs not exact at that level = 0.343 / 0.243 / 0.323 / 0.479. All match the draft.
  - The SKU set behind that ceiling grows with lead time: 21, 29, 32, 38 SKUs. On the 38 SKUs that are not exact at some level the ceiling is 0.435 / 0.278 / 0.341 / 0.479. On the 21 that are never exact it is 0.343 / 0.223 / 0.285 / 0.415.
  - R-20261225-033722-91530c, seeds 0 to 3: share of `D` on SKUs where naive lost money 0.643 / 0.353 / 0.539 / 0.416; top three SKUs 0.682 / 0.482 / 0.567 / 0.511; largest SKU 0.522 / 0.176 / 0.193 / 0.221. All match A4.
  - R-20261225-111700-f8a817: cases 1, 2 and 18 at 0.933, 0.757 and 0.941; mean over 19 cases 0.9706. They match A6.
- I did not run the quote script; the lead reports 99 of 99.

## Findings

- [blocking] **1. A1.2, A1.16 to A1.18: "the two scales disagree" is wrong when only one test rejects.** A rejection beside a non-rejection is not evidence that the scales differ. By the draft's own power bounds, if both changes are real and each test has 80% power, exactly one rejects up to 40% of the time, and the paper would then print a disagreement that does not exist. Change:
  - A1.2, last sentence: "In every other case one scale alone established a change, or the two established opposite changes, and 8.6 fixes the sentence."
  - A1.16, replace "The two disagree, so we do not say that the advantage declined or rose" by two versions. One scale only: "A change was established on one scale only. That does not show that the two scales differ, and we do not say that the advantage declined or rose." Opposite: "The two scales established opposite changes, so we do not say that the advantage declined or rose."
  - A1.17 and A1.18: "in `<n_one>` one scale alone established a change, and in `<n_opp>` the two established opposite changes".
  - The same words in A1.8, A1.16's lead-in, A1.19 and the wrong-if.
- [blocking] **2. A3.1: "a test against zero is unchanged" is false in the case the item is about.** It holds only if `D` grows by the same factor on every pair. A stronger oracle or another naive rule raises `D` unevenly; the mean of `d_p` then weights the pairs differently, and a test against zero, the slope tests included, can move either way. Change the opening to "If `D` is larger by the same factor on every pair and at every level, every NS difference shrinks by that factor", and the third sub-bullet to "a test against zero, the slope tests included, is unchanged. If the factor differs between pairs, the pairs are weighted differently and such a test can move in either direction. S5 is the check."
- [blocking] **3. C4 and C5 contradict each other, and C5's count cannot be made for arms that call no model.**
  - *Contradiction.* Run 1 stops on a programming error in one episode, run 2 replays the others and the machine is lost, and C4 orders run 3. Every episode finished in run 1 is then on its third attempt, and C5 item 3 stops the analysis. If "played once more" is read strictly instead, a second failure loses finished episodes by grouping, which C4 exists to prevent.
  - *Not observable.* C5 defines an attempt partly by what `result.json` names as being played. For arms that call no model `evaluate.py` writes `result.json` "at the end only, so a run that failed part-way has none".
  - *Change to C4.2:* the limits apply to an episode, not to a run. An episode is not completed if it was the one being played in one programming error, or in two infrastructure failures. Every other episode of a failed run is played in a new run, with its note first, however often that is needed.
  - *Change to C5.1 item 3:* "more than two attempts for one key that did not end in a budget stop. For an arm that calls no model, a finished record from a run that failed in another episode does not count towards the two."
  - *Add C5.1 item 8:* "for an arm that calls no model, a finished record of a failed run that differs from its replay beyond 10.8's tolerance". C4 requires identity, but nothing in the analysis checks it.
  - *Add to 5.1 or 10.4:* the runner writes the episode being played and those not started before each episode, for every arm. That is a change to `evaluate.py`, with a test, before the first official run.
- [major] **4. A2.1 and A3.2: raw profit has no `δ`.** H4's conditions 1 and 3 and the equivalence tests cannot be repeated in currency. Change A2.1's second bullet to: "in raw profit `J`, in currency: the tests against zero and H4's slope tests only, since `δ` is defined in NS units". A3.2: "S5 repeats H4 with `NS_h`, whose gap is larger, and H4's slope tests in raw profit."
- [major] **5. A2.1: "a conclusion that differs" needs a defined comparison.** 7.5 gives secondary analyses unadjusted 95% intervals, while H4 is decided at 0.025/9. Comparing the two would produce differences from the threshold alone. Add: "The same test at the same `α` and on the same pairs is rerun; a conclusion differs if the classification differs. The rerun is secondary." The pair set carries over, because the bound is never below the oracle's profit, so `D_h >= D`.
- [major] **6. A4 and A2: raw profit does not isolate naive.** It differs from NS in two ways: no naive in the denominator, and large stores dominate the mean. A4's wrong-if makes the paper lead with a disagreement that could be store size alone. Add to S5: "each paired profit difference divided by the pair's `J_oracle` without shift; pairs with `J_oracle <= 0` are listed and left out". It has no naive in it and weights pairs much as NS does. 5.6 already reports `D / J_oracle`. Point A4's wrong-if at this scale, with raw profit beside it.
- [major] **7. A4.1 and B3.2 ask for profit by SKU on dev pairs, which no dev run writes.** `episodes.jsonl` holds store totals, trajectories are written only by official runs (`if kind == "official"`), and `reference_report` holds the oracle's stated values, not what was earned, and nothing for naive. Three of B3.2's four reports and A4.1's dev figures cannot be made. Change B3.1 or 5.1 so that the pilot's first run also writes trajectories, or a profit-by-SKU field for `naive`, `oracle` and `hindsight` only, and name the task that changes the runner. The test-pair and shift-level figures can be computed from official trajectories.
- [major] **8. A1.10: three gaps in the pair rule.** Add:
  - "8.5's tests at `J` and the bootstrap of `s*` use the same set."
  - "S5's imputations for missing episodes are applied before this rule, at the level's own scale, and carried to the nominal scale by `D_{p,j} / D_{p,0}`."
  - "`NS̄(ppo)` may rest on fewer than 10 training seeds at some level. Such pairs are listed, and S5's repeat takes only pairs with all 10 at every level." Otherwise a change of seeds along the curve can look like a slope.
- [major] **9. A5.5, 8.6 and H4: the text no longer supports the lean it states (Q2).** `decode` counts the true pipeline, and H* sets its target from the observed book lead time, which stays 1 day. So "the lean comes from a target fitted at lead time 1" describes both arms and gives no reason for one side to lose more. Keep the disclosure, the confirmatory status and the counts given twice; drop the certainty. Text under question 2.
- [major] **10. A2.2 and B3.2: the ceiling needs a fixed SKU set and "in expectation".** The set "not planned exactly at that level" grew from 21 to 38 SKUs, so part of any change along the curve is membership. Event 2427 asked for a fixed set. Print the number of SKUs at each level, and beside the ceiling the same figure on the SKUs not planned exactly at any one or more levels of that family-direction. Say "a ceiling in expectation": on one realised pair the oracle can fall short by chance.
- [major] **11. A6.1: `<x>` needs an interval, and `<n>` of `<N>` a unit.** 7.6 requires an interval with every number. Add: "`<x>` is printed with its unadjusted 95% interval from 7.2 and counted among the secondary intervals." The class is defined by world, so say "`<n>` of the `<N>` product-and-world combinations in the test worlds".
- [minor] 12. A4.1's fixed sentence is printed "whatever the figures are", but its "therefore partly" fails if `s_loss` is near zero. End it: "To that extent, a score between 0 and 1 is a measure of not doing that." Print the mean over pairs of each pair's share beside the pooled share, since NS weights pairs equally.
- [minor] 13. A1.10 and A1.16: beside the mean of `D_{p,j} / D_{p,0}` print the ratio of the summed gaps. One pair with a small `D_{p,0}` can dominate the mean, and it can dominate `A°_j` too. List 5.4's small-gap pairs at level 0 beside the nominal curve.
- [minor] 14. A1.8: build the known-answer curves with symmetric noise. An exactly constant difference leaves slopes of rounding size, which may share a sign and reject. Add the opposite case: a `D` that falls faster than the difference must print "rose" on one scale and "declined" on the other.
- [minor] 15. C2.1 clashes with two unchanged lines: 9.4's timeout row ("never counts towards an infrastructure failure") and 10.4's "What does not count: timeouts". Add to both "except a timeout of the retry after a transport error (D-0209)".
- [minor] 16. C6.1 and C6.3: "can only favour H1" and "That favours H1" are unmeasured. Write "is expected to favour H1, if anything, by an amount that was not measured" and "That leans towards H1".
- [minor] 17. A7.1: give the 735 its uncertainty as B1's source does: "(se 127, 10 seeds)".
- [minor] 18. C4 changes which episodes H2 rests on. I would put it on Hari's approval list with C5, not only show it to him.
- [minor] 19. A pass on this draft will cover 22 items. B2 and D5 have reasons but no text, and each needs its own review by me before it is merged.

**Item by item**

| Item | Position |
|---|---|
| A1 | accept with changes 1, 8, 13, 14 |
| A2 | accept with changes 4, 5, 6, 10 |
| A3 | accept with changes 2, 4 |
| A4 | accept option (a), with changes 6, 7, 12 |
| A5 | accept with change 9; prof-rl's reading of the mechanism governs if we differ |
| A6 | accept with change 11 |
| A7 | accept with change 17 |
| B3 | accept with changes 7, 10 |
| C4, C5 | do not accept as written; accept with change 3 |
| C2 | accept with change 15 |
| C6 | accept with change 16 |
| C1, C3, C7, D4, D2 (L27) | accept |
| B1 | no statistical objection to the blocks or to the H4 and 8.6 text; the class itself is prof-or's |
| D3, L28, B4, B5, D1 | read lightly; no statistical objection; I rely on prof-or and prof-rl |
| B2, D5 | not reviewable yet |

**Read lightly:** B1's sections 1 to 6, B4, B5, D1, D2, D3, C1, C3, C7.

## Questions

**Answers to the draft's questions to me**

1. **Q1. Yes to both scales, for both words and for conditions 2 and 3.** The intersection-union argument is right: `k` and `α` stay, and the caveat about 7.2's sharp null is correctly carried. The categories stay on the level's own scale. The reason is stronger than the draft's: multiplying a pair's difference by a positive number keeps its sign, so the sharp null of symmetry about zero is the same on both scales. Rescaling matters for a slope and for `δ`, not for a test against zero. Print the other category beside it, as drafted.
2. **Q2. The stated reason no longer shows a lean; a possible one remains.** Use:
   - A5.5, from "so the lean comes from" to "(4.10)": "and both arms' order targets are set for a lead time of one day: H*'s by formula from the book lead time, which stays 1 day (4.10), the policies' by training. What stays one-sided is that the policies' target is the output of a network, which at a longer lead time reads shelf states that in training never went with stock on order. H*'s target is a formula. This may cost the trained policies more than H*. Neither its direction nor its size has been measured (D-0271)."
   - H4's bullet title: "may lean towards support by design". Its line "So part of any decline along lead time is built into the design, before any data": "So part of any decline along lead time may be built into the design. This is said before any data."
   - For lead time only, 8.6's last sentence: "Part of any decline here may therefore be built into the design." The summary's "whose decline is partly built into the design": "whose decline may partly be built into the design". A5.8: "may build in". The register row on H4's lead-time direction: "possible lean".
3. **Q4. The statement with figures is enough; I do not want another naive rule.** Naive cancels from the numerator of every paired difference and enters only through `D`, so the honest check is a scale without naive (finding 6). A rule changed now, on figures from assumed values, would enlarge our own differences.
4. **Q6. Yes, for arms that call no model, on finding 3's conditions.** A deterministic replay that must match cannot be a second look, provided the analysis checks the match and every attempt can be seen.

**Questions that need a written answer**

1. Which task changes `evaluate.py` so that every arm records the episode being played, and by when?
2. Where will the pilot's profit by SKU come from, and who may open it?
3. If S5's `J_oracle` scale is declined, how will the paper tell a disagreement caused by naive from one caused by store size?

## Verdict

revise. The direction is right on every item, and I accept the central change, both scales for "declines", "rises" and "below δ", with its error-rate argument. The figures I recomputed match the draft. Three texts cannot enter as written: a fixed sentence that would report a disagreement the tests do not show, a false statement about tests against zero, and replay rules that contradict each other and rest on a record the runner does not write. The majors are places where a rule cannot be carried out, or would be left to interpretation after the results. All are changes of wording or small additions, given above. I will pass the 22 drafted items when findings 1 to 3 are fixed and 4 to 11 are fixed or answered.
