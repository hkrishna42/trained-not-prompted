<!-- task:T1.11 | reviewer: prof-rl | verdict: revise | 2026-12-25T14:02:08Z | S-0445 -->
## Evidence checked
**Read in full:** the package (`docs/review_packages/T1.11.md`), the draft (`docs/review_responses/T1.11-amendment-1-draft.md`), the item list (`docs/plans/amendment-1-items.md`), B1's source text (`git show 67c5a79:docs/review_responses/T3.1-4.10-amendment.md`) and its `heuristic.py` as far as the order and price code, `experiments/evaluate.py`, `experiments/arms/llm.py`.

**Read in part:** protocol v1.6.5 sections 0, 1, 4 to 7, 8.3 to 8.10, 9.3 to 9.8, 10 to 12, 13.1, 13.5; env_spec 6, 8, 11, 14.2 to 14.7, 15, 16, L20; `src/storegym/text.py`; `experiments/ppo/train.py` (`decode`); `experiments/arms/pto.py`; `experiments/refmip.py`; `experiments/refdp.py`; `prompts/llm.md`; `docs/T5.1_finetune_design.md` sections 4.1, 5, 11 and appendix A; the drafts in `docs/review_responses/T3.4-round1.md`; about 25 of the decisions the draft cites; events 1072, 1230, 1997, 2072, 2213, 2425 to 2427.

**Commands**
- `./h check`: no FAIL. `./h run list --kind official`: prints no run. `git diff --stat be73a69 HEAD` on the two frozen documents: empty, so neither has changed.
- `jq` on `results/R-20261225-113544-67ea15/result.json`: `D_h/D` 1.492, 1.308, 1.367, 1.507 and the ceiling 34.3, 24.3, 32.3, 47.9% at lead time +0, +2, +4, +6. These match A2 and B3.
- `jq` on the same run's `checks.jsonl`: the ceiling's SKU set has 21, 29, 32 and 38 SKUs at the four levels. On the one set of 38 SKUs that are not planned exactly at some level, the ceiling is 43.5, 27.8, 34.1 and 47.9%.

I ran no simulation and no test, and I did not run the draft's quote script. Statements below about what code does come from reading it, unless a command is named.

**Independence.** The package and the dispatch did not hint at a verdict. The session brief showed me that prof-stats and prof-or had filed `revise`. I did not open their reports.

**Items read closely:** A1 to A5, B3, B5, C4, C6, D1, D3. **Read more lightly:** B1, B4, C1, C2, C3, C7. **Not mine:** A6, A7, B2, D2, D5; I read C5 and D4 only because C4 and B3 depend on them.

## Findings

- [blocking] **C4 with C5: the replay rule cannot be carried out as written.** Four separate faults.
  1. *A second failure has no rule, or an impossible one.* Take a run of e1 to e10 in which e4 raises. The replay leaves out e4, and then e7 raises. The finished episodes now need a third attempt. C5's stop 3 ("more than two attempts for one key") stops the analysis, so their fate is settled by a decision made with their scores on file. After an infrastructure failure the run is played "once more"; if that replay is lost too, every episode of the group is lost. That is the dependence on grouping for which C4 rejects option (b). **Change:** say that the run is played again after each such failure, each time without the episodes that raised; and that an attempt which finished inside a run that failed through another episode, or through infrastructure, does not count towards stop 3's two. State a limit for the infrastructure case and what is reported when it is reached. Option (d), one episode in each run, would also remove the fault.
  2. *The runner does not record what C5 reads.* C5 counts "an episode that a run's `result.json` names as the one it was playing". `evaluate.py` writes `playing` and `not_started` only under `if client:` (lines 471 to 472). For every other arm `result.json` is written at the end only (its docstring, line 72, and line 488). So for exactly the arms C4 is about, the attempt that failed is invisible. **Change:** 5.1 or 10.4 requires `playing` and `not_started` from every arm, with the training seed for `ppo`, and names the task that makes the runner do it before it is frozen.
  3. *"Identical in every field" cannot hold.* `summarize` writes `run_id` into every record, and a replay has another run ID. Read literally, every replay stops the campaign. **Change:** "in every field except `run_id`". 10.8's "every field of every episode record must match exactly" has the same fault and should be corrected in the same amendment.
  4. *"These arms are deterministic" is not true of all of them.* `pac-A` and `pac-B` have a daily time limit by the clock (9.4), and `hindsight`'s solver has a 600 s wall-clock limit (`refmip.SAFETY_SECONDS`). **Change:** name these three as exceptions, and say what a difference caused by a time limit means and which record is used.

- [blocking] **A3.1 says something false about a weaker naive rule.** The text says that when `D` is larger, "13.5's little-headroom trigger" is harder to meet, and then names both causes, "a stronger reference planner" and "a weaker naive rule". The trigger reads a level, `NS_dev(heuristic) = 1 - (J_oracle - J_heuristic)/D`, and not a difference between arms. If `D` grows because naive is weaker, `J_oracle - J_heuristic` is unchanged, so NS rises and the trigger is **easier** to meet. Only a stronger reference planner makes it harder. The same split applies to 13.5's `PS_dev <= 0.1`: a weaker naive lowers `PS_dev` and makes that trigger easier to meet. This sentence is in the item whose purpose is to state directions correctly. **Change:** take the trigger out of the first bullet and add: "13.5's triggers read levels, not differences. A weaker naive rule makes both easier to meet. A stronger reference planner makes the little-headroom trigger harder to meet; its effect on `PS_dev` is not signed."

- [major] **A3's list leaves out a rule that favours the learner.** 4.3 calls a training curve flat if `|Δ_flat| < δ/2`, in NS. A larger `D` therefore makes "flat", and so "converged", easier to claim. **Change:** add it to the list of what a larger `D` makes easier.

- [major] **A4 and B3, with 5.1: the pilot's figures by SKU cannot be computed from what the runner writes.** `D_i = J_i(oracle) - J_i(naive)`, `s_loss`, `s_3` and "every SKU on which `naive` earned more" need realised profit by SKU for `naive` and for the oracle, on dev pairs. `evaluate.py`'s records hold totals only, and trajectories are written for official runs only. `reference_report` has the oracle's planned value by SKU, which is not its realised profit, and has nothing for `naive`. **Change:** 5.1 gains realised profit by SKU for `naive`, `oracle` and `hindsight` in every kind of run, written to its own file (see Q5); a task makes the runner write it before T3.3a. A2's "No new field is needed" is right for A2 only, and should say so.

- [major] **A5: the text keeps a direction that its own new facts no longer support.** The argument for the lean was that the trained policies re-order stock already on its way and H* does not. The decoder ends that. What the draft puts in its place, "a target fitted at lead time 1", holds for H* as well, whose targets use the book lead time of 1 day. Nor is the difference between the two signed: the trained target is a share of a capacity of 21 days' sales, so for non-perishables it can hold more cover than H*'s target, and the advantage could rise with lead time. See my answer to Q2 for the wording. **Places the draft leaves unchanged that must change with it:** H4's bullet title ("leans towards support by design") and its line "So part of any decline along lead time is built into the design, before any data"; the closing sentence of 8.6's fixed text ("Part of any decline here is therefore built into the design") for lead time; 8.6's summary clause ("whose decline is partly built into the design"); L20's sentence "Part of the lead-time decline in protocol H4 is therefore built in by the nominal design"; 11.2's row in A5.8; and the row for H4's lead-time direction in the protocol's table of changes.

- [major] **A5: against `pto` the lean does remain, and the text does not say it.** `pto` learns the true lead time from `pipeline` during the episode (`Records` raises `self.L` from it). The trained arm's target cannot adapt. S4 applies the H4 analysis to `ppo` against `pto`. **Change:** one sentence beside S4's lead-time curve: "`pto` re-plans with the lead time it observes, and the trained arm's order target does not, so a decline here is partly built into the design."

- [major] **C6: "three things" is not the full list.** The prompt says only that "There is a limit to how far a price cut can lift demand" (`prompts/llm.md`, lines 14 to 15). The value, 8 (P25), is coded in `pto` (`LOG_CAP = math.log(8.0)`) and, under B1, in H* (`LIFT_CAP = 8.0`). `pto` also starts from prior spreads for level, trend, weekday, SNAP, events and season. All of these favour H1 in the same direction. **Change:** add the lift cap as an item of its own, and the other prior spreads as one item; replace "three" by the new count in C6.1 and in the T4.4 record; and replace "The first can only favour H1" by a sentence that covers every withheld item another arm uses.

- [major] **D3: two planners assume that inventory never exceeds `capacity`.** The new rule lets a store open above it.
  - `experiments/refmip.py` has rows "stock + pipeline + order <= cap" (lines 153 to 163 and 214 to 216). With an opening position above cap, the first day's row cannot be met even with no order. By reading, the solve then ends in the "trivial" bound (lines 243 to 244). The bound stays valid but is very loose, which damages `NS_h` for that SKU.
  - `experiments/arms/pto.py`, `reorder`: when the position is above cap, `lack` can be negative, so the planning simulation can place a negative order. The order actually played is clipped at 0.
  - `refdp`'s order limit, PPO's `decode` and H*'s order rule look safe.
  **Change:** "What follows for tasks" names both files, with a test of an opening stock above capacity for each, before T2.6. The *wrong if* line already foresees this case; it has occurred.

- [minor] **A1:** a base pair with a very small `D` at level 0 can dominate the mean on the nominal scale. List such pairs beside the result, and say how S5's imputed missing episodes enter that scale.
- [minor] **A2 and B3, the ceiling by level:** its SKU set grows from 21 to 38 on the constructed world, so the printed series mixes two effects. On a fixed set the figure at +0 is 43.5% and not 34.3%. Print the count at each level, and the ceiling on the fixed set of SKUs not planned exactly at some level. A2's reason, "The planner's possible shortfall grows with lead time", should be "is largest at +6"; neither series rises steadily.
- [minor] **A3.1:** "larger on every pair and at every level alike" should be "larger by the same factor on every pair and at every level".
- [minor] **B3.1:** the runner takes one arm for each run, so "in a run of their own" should be "in registered runs of their own, one or more for each arm". The same wording is in B3.2 and B3.5 ("the first run").
- [minor] **B3.2:** add `oracle-list` to the reports that tuning authors do not open. Say who opens them if a validity failure must be traced, since T3.3's author also tunes `heuristic`.
- [minor] **B5.2:** "from train worlds only" should be "from unshifted, unvaried train worlds only", because the shifted train worlds of `ppo-ref` (8.8) are train worlds too. In the item's Effect, "gets what `ppo` already has" should add that the reward is measured against naive's profit, divided by naive's revenue, with a penalty for unusable fields (T5.1 section 5).
- [minor] **C2:** "That can only help the prompted arms" should be "helps them in expectation"; a retried episode can also score lower.
- [minor] **D1.1:** two cases where text and parser differ. The parser strips blank space around a numeral held in a string (`_decimal`), which the text does not allow. A bare `NaN` or `Infinity` makes only its field unusable in the parser, while by the text the reply is not a JSON object and fails as a whole. State both as the parser has them.
- [minor] **D3:** PPO's order levels are shares of `capacity`, so the new bound changes the size of its order steps for fast items, while H* is only clipped. Say so under Effect.

**By item**

| Item | Ruling |
|---|---|
| A1 | accept; minor change |
| A2 | accept with the named changes |
| A3 | **do not accept as written**; accept once the blocking and major findings are met |
| A4 | accept that `naive` stays; needs the output by SKU |
| A5 | accept the description of the decoder; the lean must be reworded |
| B1 | accept for my part, read lightly |
| B3 | accept with the named changes |
| B4 | accept |
| B5 | accept with the named change |
| C1, C3, C7 | accept |
| C2 | accept; minor change |
| C4 (with C5) | **do not accept as written**; the four changes above would settle it |
| C6 | accept with the named change |
| D1 | accept with the named change |
| D3 | accept option (e) with the named changes; the choice between (e) and (a') is prof-or's |

**Q2 (A5).** No, not against H*. By argument the lead-time direction is no longer signed, and nobody has measured it. The author's worry is fair, that dropping a disclosure would favour us, so the disclosure stays and only the claimed direction goes. Proposed bullet:
- Title: "**The lead-time direction is shaped by the training design; its sign is not known before data, and it stays confirmatory**".
- In place of "so the lean comes from a target fitted at lead time 1, not from re-ordering stock already on its way": "so neither arm re-orders stock already on its way. Both arms' order targets are for a lead time of 1 day: H*'s from the book value (4.10), the trained arm's from training. Which target loses more at a longer lead time is not known."
- In place of "So part of any decline along lead time is built into the design, before any data": "A change of the advantage along lead time, in either direction, therefore partly reflects how the two targets were set, and the paper says so beside the result."
- Keep the counts with and without lead time up, the confirmatory status, and the mark on visibility at day 0. If the frozen arm's decoder does not read `pipeline`, the old bullet returns.

**Q5 (B3, D4).** Yes, keep the rule, for `oracle`, `oracle-list` and `hindsight`, until the arm is frozen. A tuning author who sees which SKUs the reference wins on is being shown where to tune, and no prompted arm gets that. But a rule of conduct is weak when the figures sit in the same `episodes.jsonl` the author must open for `J_oracle`. Have the runner write `reference_report` and the profit by SKU to a separate file, and have integrity-auditor ask at each arm's freeze who opened it.

## Questions
1. C4: after a second failure in the same group, which episodes are played again, how often, and what does stop 3 count?
2. C4: for `pac-A`, `pac-B` and `hindsight`, which record is used when a time limit makes the replay differ?
3. A4, B3: which task adds realised profit by SKU to the runner, and is it done before T3.3a starts?
4. D3: which tasks fix `refmip.py` and `pto.py` for an opening stock above capacity, and do both land before T2.6?
5. A5: does the author accept the Q2 wording? If not, by what mechanism does the design favour a decline against H* once both arms count stock on order?

## Verdict
revise. Most items are right and close to ready, and the filed figures I recomputed match. Two points must be fixed before this text can enter the protocol. The replay rule of C4 and C5 cannot be followed: it has no workable rule for a second failure, relies on a field the runner does not write for these arms, and requires an equality that can never hold. A3.1 states the wrong direction for a weaker naive rule. The major findings are changes of wording, one new output by SKU, and two code fixes that D3 makes necessary. None needs a result or a new experiment.

**Not checked:** the quote script and whether all 99 old texts stand once; B1's run figures; the figures of A1 and A4 beyond those above; protocol 8.1 and 8.2 in full; decision D-0178; the behaviour of `refmip.py` and `pto.py` above capacity by running them. The run I would want for that last point is a single-SKU test of each with an opening stock above capacity.
