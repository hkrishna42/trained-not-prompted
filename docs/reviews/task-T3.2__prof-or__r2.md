<!-- task:T3.2 | reviewer: prof-or | verdict: pass | 2026-12-25T13:20:39Z | S-0445 -->
## Evidence checked

**Read in full:** `docs/review_packages/T3.2.md`, `docs/review_responses/T3.2-round1.md` (parts 1 to 5), `docs/review_responses/T3.2-expected.md`, D-0275, D-0276, D-0278, D-0284, D-0285, `experiments/arms/pto.py`, protocol 4.9, 5.1 and 8.1. In `experiments/pto_check.py` I read everything but the end of `sec_cases`, the last lines of `sec_new` and the last lines of `main`. In `test_pto.py` I read the list of tests and four of them: deep markdown, ending search, and the two no-peek tests.

**The registered run on my 20 cases, R-20261225-111700-f8a817** (run-operator, commit 07f3125, not dirty, exit 0, 78 minutes):
- **Order of events.** Final arm committed 0481128 (09:55:37Z), cases set in event 2385 (09:58:37Z), rulings in 2388 (10:27:51Z), predictions 0568dee (11:05:36Z), run start 11:17:00Z. The arm was final before the cases existed.
- **Right arm, right script.** `diff` finds no difference between the arm on main and the run's `pto_after.py`, nor between the two copies of the script. The arm has not changed since 0481128. The run's own record gives sha256 c124b746..., the one D-0285 fixes.
- **Cases and rules.** The 20 cases match event 2385, and the code follows 2385 and 2388: seeds, the 0.10 and 0.01 rules, exact dispersion counting, the solver check, no totals after an error.
- **Recomputed with `jq` from `rows.jsonl`:** mean ratio 0.97058 over 19 cases, lowest 0.7569, total over total 0.98686. The solver and its simulation differ by at most 1.6 standard errors. All 20 differences have the same sign, as expected when every case uses the same random numbers.
- In case 2 the arm's share of stocked days is 0.756 of the optimum's and its profit 0.757, and both earn 1.24 per order. The author's reading of that miss is right as arithmetic.

**Other runs opened (stdout):** R-20261225-111705-569c21 (older cases), R-20261225-111054-78f54a (99.4 and 82.1 CPU s), R-20261225-123546-b3aac4 (its last part), R-20261225-123541-4b2100 (final arm's rows: 14 lost units on non-perishables), R-20261225-123535-f5f2e6 (58 passed). `./h check`: 16 PASS, no FAIL.

**Round 1's findings against the code**
- **B1: fixed.** `plan()` searches the later days' base price over every allowed index, and slow or erratic perishables may also be marked down as they age. The test at x = 0.48 pays only at 0.70 and 0.80 of list, and the arm orders it. At x = 0.25, where no price pays, it does not.
- **M1:** the shipped arm is played through `make()`. **M2:** D-0276. **M3:** a registered timing at official shapes exists. **M4:** answered by the forecast run. **M5:** lead times 2 to 4 played.
- **Hash:** D-0285 supersedes D-0256 before any dev run.

**Not checked.** I reran no test, played no arm and computed no hash myself. I did not compare the repeated runs with the earlier ones row by row; the author and the lead report that they are equal. The cause of the three misses is unknown to me too.

**Brief and package.** Neither hints at a wanted verdict. The package puts the missed bar and its lean towards our hypothesis first.

## Findings

- [major] **M1. The limit needs three additions before it stands beside C2.2.** The proposed text never says that a standard was set beforehand and missed, that the pattern was noticed only after the run, or how much of C2.2 it can touch. Use this, figures from claims:

  > We compared `pto` with the exact optimum on 20 single-product cases that the reviewer set after its code was final, with the true demand parameters given. It missed the standard fixed beforehand, a mean of at least 0.97 and at least 0.95 of the optimum in every case. The mean over the 19 cases worth stocking was `<0.971>`, but three fell short, at `<0.933>`, `<0.757>` and `<0.941>`. They are the only three with both very erratic demand (dispersion 0.5 or less) and a shelf life of five days or less. We noticed this pattern after the run, and we do not know its cause. On such products, part of any lead of `ppo` over `pto` may be the planner's own shortfall and not something that training added. They were `<n>` of the `<N>` products in the test worlds. Without them, C2.2's difference is `<x>` instead of `<Δ̄>`. This weakness leans towards our claim: it can make a lead look larger, and it cannot explain a tie or a loss.

  - **The figure `<x>`** is descriptive and decides nothing. Products are independent, so profit splits by product. Leave this class out of both arms' profit and keep the same denominator `D`. Protocol 5.1's trajectories hold the daily detail for every product, so it should need no new run. Whoever owns the analysis confirms that.
  - It is better than any estimate of the shortfall, because it removes the class whole, forecast errors included.

- [major] **M2. Fix the trigger now, by decision, before anyone reads T2.4's fitted dispersions.** The proposed count is the right one, with these additions:
  - **Class:** true dispersion 0.5 or less and book life 5 days or less. If the zero-inflated family is selected, use the plain size with the same variance, (1 - pi) / (1/k + pi).
  - **Two figures,** averaged over the train and dev nominal worlds: the share of all SKUs, and the share of expected sales value at list. The second matters because the store gives its shortest lives to its fastest perishables. At the defaults 9 of 50 SKUs have a life of 5 days or less, and they are the fastest of their class. If they are erratic, the money is larger than in my cases.
  - **Trigger:** more than 5% of SKUs, or more than 2% of expected sales value. This is a judgement. The three misses lost 12% on average, so 2% of value is about 0.25% of store profit. If the naive-to-oracle gap were a tenth of profit, that would be 0.025 NS, half of `δ`. The real gap is not known.
  - **What it triggers:** the rule against a third round is argued again, by a new decision that I review, before attempt 0's first dev run. It does not order a third round. If one is made, the 20 cases are spent and someone other than the author sets new ones.
  - **Who counts:** calibration-analyst or run-operator, since it reads true parameters. The arm's author gets the two figures only.

- [minor] m1. **The shelf-life shift needs the same sentence as the lead-time shift.** At the outermost level true lives are halved, so every short-life item and some medium ones fall to 5 days or less. `pto`'s curve may then lie too low for erratic items.
- [minor] m2. **CPU time is measured only at nominal shapes.** 99 s of 120 leaves little room, and the horizon grows with lead time and shelf life, which the shifts raise to 7 days and to double. Time one episode at each of those ends before T3.7's compute is planned.
- [minor] m3. **The 5.0% cost of errors where nothing spoils is not all forecasting.** That configuration sets true elasticities 0.75 and 1.3 times the book's. The arm told the truth knows them on day 0, and no real arm can. Say so wherever the figure is quoted.
- [minor] m4. **"Passes the mean" is not worth claiming.** It is 0.0006 over the bar, with a standard error near 0.002. The author says this. Keep it out of the abstract and the captions.
- [minor] m5. Still open by design, and accepted: the dispersion grid's lower end and a zero-inflated family, by decision after T2.4 and before attempt 0's first dev run; the references, before the paper describes the arm.

**Rulings**
- **Do the misses need more than a stated limit now? No.** Case 2 is a large miss. But the misses go two opposite ways, neither has a tested cause, and nobody knows whether the stores hold such goods. A third round now would be a search, not a repair. M2 says when that changes.
- **Error in the neighbours version counting for nothing:** that is what I meant.
- **The solver run on my cases before the registered run:** harmless. No profit was seen, and the arm was final.
- **The lead's handover slip:** harmless. I had not read it when I set the cases.

## Questions

None that must be answered before a pass. M1 and M2 are closed by one decision that records the text and the trigger. I do not need another round for it, but it must be filed before T2.4's fitted dispersions are read.

## Verdict

pass. Protocol 4.9 asks for a stochastic planner, re-solved daily, that plans prices, markdowns included, jointly with orders from a censoring-aware forecast, using only what the store may see. The arm now is that, and the one term it did not meet in round 1 is met. My round 1 said that a miss on the new cases does not fail the task if it is fixed or stated as a limit. The arm missed my bar, the miss was reported as a miss, and the predictions that failed are reported too. On ordinary goods it is within about 1% of the exact optimum when told the true demand, which is a serious comparator. On erratic goods with very short lives it is not good enough, and that leans towards our own claim. So the pass comes with the wording in M1 and the trigger in M2, and it does not say that `pto` is near optimal on every product.
