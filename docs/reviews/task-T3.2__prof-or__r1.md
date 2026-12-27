<!-- task:T3.2 | reviewer: prof-or | verdict: revise | 2026-12-25T02:06:39Z | S-0445 -->
## Evidence checked

**Read in full**
- `docs/review_packages/T3.2.md`, `./h task show T3.2`, D-0252, D-0255, D-0256, `docs/review_responses/T3.2-expected.md`, the T3.2 ledger notes.
- `experiments/arms/pto.py`, `experiments/tests/test_pto.py`, `experiments/refdp.py` (the exact solver the tests measure against).
- Protocol 4.2, 4.5, 4.8, 4.9, 10.10. env_spec 3, 5.1, 6, 7, 10, 11, 14.5. My own G1 r1 B1, which asked for this arm, and my T3.3 r1.

**Runs opened**
- R-20261225-015129-0e183a: stdout "35 passed"; ledger: commit 0df5569, dirty false, exit 0.
- R-20261225-015932-901d18: `episodes.jsonl`, `result.json`, stdout, and with `jq` the world it played, `results/R-20261225-015449-d1e6f8/world.json`. I used its operating counts only. I did not use its profit.
- `./h check`: 16 PASS, no FAIL.

**Code against 4.9, line by line.** By reading, these are right:
- The simulated day follows env_spec 3 and 7: arrivals, sales, write-off at age S - 1, holding after write-offs, fee per positive order. `test_the_plans_day_is_the_simulators_day` checks it to the cent at lead times 1 to 4.
- The later-day rule uses only realised stock and expected demand, so no scenario sees its own future.
- A sold-out day enters as P(D >= sales), and a day that opened empty says nothing. That is the right treatment of censoring, and it is the same information every arm has.
- Horizon, daily re-solving, calendar cut-off at F days, and estimation error in the scenarios are as 4.9 asks. This is a stochastic planner, not a certainty-equivalent one.
- The lead-time and shelf-life rules in `Records` infer only what env_spec 11 says the records show.

**Not checked by me.** I did not rerun the tests or compute the file hash (Q-030). Figures the package marks scratch are quoted as scratch. My own arithmetic is by hand on assumed values with deterministic demand, and is not a result.

**Brief and package.** Neither hints at a verdict. The package names its weak points plainly. One description in it is wrong (M3).

## Findings

- [blocking] **B1. Weakness 1: the plan does not yet meet 4.9's "jointly with the orders in the plan, markdowns included".**
  - **What I accept.** Later days on a parametric base-stock policy, with today's price and order searched jointly and re-solved daily, is a legitimate rolling-horizon plan. That settles D-0252's wrong-if (5) and D-0255's (2) as far as the policy form goes.
  - **What is missing.** Lead time is at least 1, so an order placed today never meets today's price. It sells only at the base price of the later days, and that is limited to one grid step either side of the static optimum. No order can therefore be justified by a markdown deeper than one step. The markdown the arm would really make next week is invisible when it decides whether to buy.
  - **Where it bites.** Perishables whose case outlasts their shelf life at list, the group in my T3.1 finding B2. Let x = mean x life / case. At margin 0.35, price 4 and fee 0.25, x = 0.42 pays at 0.70 of list and x = 0.48 at 0.80, but neither pays at 0.90. The plan would decline both, and an optimal policy would stock them.
  - **Why the tests miss it.** The three exact-optimum cases have x = 2.5, 3.75 and 1.5. D-0255's evidence that later markdowns do not help is scratch, at known demand and lead time 1, and names no case with x below 1.
  - **What closes it:** the later-day price must be able to go as low as the SKU's allowed range. The smallest change is to let `base` cover every allowed index up to one step above the static optimum. A later-day rule that marks down ageing stock is the alternative. Either way, show it with the registered comparison in question 1. A new attempt-0 hash then supersedes D-0256's before any dev run.

- [major] **M1. The registered quality test does not test the planner that ships, and cannot resolve its own bar.**
  - It calls `plan` with 512 scenarios from shuffled strata. The arm ships with 128 from a Sobol net. D-0255's own scratch figures show the scenario count and sampler matter at the 1% level, which is the size being tested.
  - The profit is summed over 40 days with closing stock valued at cost, even stock about to spoil. Moving the benchmark from 40 to 80 days moved the third case from 0.892 to 0.973 (scratch), so window effects are several times the 3% the bar allows. The case passes by 0.003.

- [major] **M2. Weakness 3: the quality figures are in-sample, and the decision record does not say so.** The outdating rule, the sampler and the scenario count were chosen on the same 12 cases that give the 0.989 mean. D-0252's "plan clearly below the exact optimum" did occur, so the repair needs evidence on cases it was not chosen on. Record the in-sample status in a new decision.

- [major] **M3. The timing run is misdescribed, and it does not settle the time limit.**
  - The package and the lead's ledger note say lead time 1. The world's `lead_time` runs 1, 2, 3, 1, 4 across the SKUs, and its longest shelf life is 8 days.
  - Under the official rules, medium items live up to 21 days. The plan then simulates 1 + 21 + 20 = 42 days for the longest, against at most 4 + 8 + 7 = 19 here. So 16 s is likely an underestimate for an official-shaped world. The author's scratch 25 to 36 s used the right shapes and is under the 60 s aim, so I expect it to hold, but the registered evidence does not show it.
  - Correct both texts and time one episode on `bounds_check.full_size_world`.

- [major] **M4. Weakness 4: nothing grades the forecast at the length of an episode.** The recovery test uses 3,000 days. The arm decides on 28 to 208. An error there costs money every day, and it is the half of "predict-then-optimise" that has no evidence. See question 2.

- [major] **M5. Weakness 5: lead times above 1 are untested for quality.** Every nominal world has lead time 1, so this does not touch C2.2. It does touch the lead-time shift curves for `ppo` against `pto`. D-0255's first wrong-if stays open until question 1's lead-time cases are run. My T3.3 finding on the wrong day index concerns the oracle's age-blind plans, not `refdp.solve`, so the exact solver can be used for this now.

- [minor] m1. Weakness 6: the dispersion grid stops at 0.1 while env_spec allows 0.01, and there is no zero-inflated family. Both can wait for T2.4, but must be closed by decision before attempt 0's first dev run. Not exploring prices is acceptable. State it.
- [minor] m2. Weakness 7: **state it as a limit**, beside every lead-time and shelf-life shift result that sets `pto` next to `heuristic`. The spec allows the inference and a real system would make it.
- [minor] m3. Weakness 8: references for the sampling, rollout and censored-likelihood methods are needed before the paper describes them, not before this task passes.
- [minor] m4. Plausibility. In the timing run the price changed on 2,599 of 9,000 SKU-days (29%), and 2,550 SKU-days (28%) were priced above list. No grocer reprices shelf goods like that. It is one made-up world under the free regime, open to every arm alike, and S8 covers the constrained one. Some of it may be sampling noise flipping between neighbouring prices of nearly equal value. Report how much profit a price move is expected to gain when it is made.
- [minor] m5. The scenario draws are made once per episode and reused every morning, so a SKU's sampling error persists for 180 days instead of averaging out. It is needed for repeatability only if the draws are not indexed by day. Consider indexing them.

**Ruling on weakness 1.** The form of the plan meets 4.9. The later-day price range does not. Not met as built; B1 says what closes it.

**Ruling on weakness 2, the changed tests.**
- **Rolling plan:** the reason for the change is sound, since no arm knows when the episode ends. Adding the harder third case was honest. But the test no longer shows what its name claims. It shows that a planner with 512 scenarios and known demand comes close to a long-horizon policy on three cases with x well above 1, within a window effect larger than its bar.
- **Recovery:** it still shows that the estimator converges and that its errors are in proportion to its stated uncertainty, on one long history. It does not show accuracy at episode length. Its docstring should say so.
- **Shelf life:** the change is right. A SKU that always sells out never reveals a shorter life (env_spec 11), and the test still requires at least one write-off.

## Questions

1. How close is the shipped plan to the exact optimum on cases fixed before the run? Please make one registered run, script in the run folder.
   - **Planner:** `PARAMS` as shipped, scenarios from the arm's own sampler, true demand parameters, both before and after B1's change.
   - **Cases,** price 4, fee 0.25, holding rate 0.25, elasticity -1/margin, prices 0.5 to 1.2 of list:

   | Case | Life | Pack | Mean a day | k | Margin | Lead | Capacity |
   |---|---|---|---|---|---|---|---|
   | 1 to 3 | 7 | 4 | 0.24, 0.28, 0.36 | 1 | 0.35 | 1 | 8 |
   | 4 | 20 | 4 | 0.10 | 1 | 0.35 | 1 | 8 |
   | 5, 6 | 5 | 4 | 0.40, 2.0 | 1 | 0.45 | 1 | 8, 16 |
   | 7, 8 | 3 | 4 | 3.0 | 0.5, 4 | 0.25 | 1 | 20 |
   | 9, 10 | 0 | 12 | 0.2, 2.0 | 1 | 0.25 | 1 | 24, 48 |
   | 11, 12 | 3 | 2 | 2.5 | 2 | 0.35 | 2, 3 | 20 |

   - **Weekday pattern:** none in odd cases; in even cases, log factors 0, 0, 0.05, 0.1, 0.25, 0.3, -0.1.
   - **Score:** each day's profit over days 20 to 79 only, both policies on the same 2,000 demand paths, the exact solver planning to day 140. At v_T = 1 this is the 80-day total minus the 20-day total on the same paths.
   - **Bar:** mean ratio at least 0.97 and every case at least 0.95. Where the optimum earns under 0.10 a day, judge the absolute gap and say so. If a case is too large to solve exactly, reduce its capacity, keep the case, and record it. Report every case, including misses.
   - A miss does not fail the task by itself. It is fixed before attempt 0, or stated as a limit beside C2.2.
2. How good is the forecast at episode length? On `known_world`, with the arm choosing its own actions, 20 seeds, on days 28, 90 and 180: the coverage of the 80% predictive interval for demand over lead time plus 1 days, the bias of the mean, by sales rate, and the same with the sold-out flag ignored.
3. What do forecast errors cost? On the same small configurations, the profit of `pto` with its own forecast against `pto` given the true parameters, paired by seed. This is development before attempt 0, which protocol 4.2 allows on small configurations.
4. In the timing run 17.6% of demand was lost and 24.5% of SKU-days had lost units. How does that split by shelf-life class and lead time? A non-perishable, with a critical ratio above 0.99, should lose almost nothing. If it does lose sales, why?
5. How many SKUs does the plan decline to stock, before and after B1's change, on question 1's cases and on `full_size_world`?
6. What does an official-shaped episode cost in CPU time after B1's change, which can more than double the first search?

## Verdict

revise. This is a real planner, not a strawman: a censored forecast of the right form, estimation error carried into the scenarios, true cohort dynamics, and price and order searched together each morning. It answers what I asked for at G1, and I found no error in its accounting or its use of information. One term of 4.9 is not met. Because later prices stay within one step of the static optimum, no order can count on the markdown that would make it pay, which weakens one of H2's two comparators on slow perishables and leans towards our own hypothesis. The quality evidence is also in-sample, taken at settings the arm does not ship with, and scored over a window too short for its bar. I will pass T3.2 when B1 is fixed, question 1's comparison is registered at the shipped settings, the new hash is recorded before any dev run, and M1 to M5 are answered in writing.
