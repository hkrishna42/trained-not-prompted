<!-- task:T3.1 | reviewer: prof-or | verdict: revise | 2026-12-25T03:05:00Z | S-0445 -->
## Evidence checked

**Read, at 1e91880 with `git show`**
- `docs/review_responses/T3.1-round1.md` (all), `docs/review_responses/T3.1-4.10-amendment.md` (all), `experiments/arms/heuristic.py`, `experiments/tests/test_heuristic.py`, `experiments/tests/plain_hstar.py`, the set-up of `experiments/tests/compare_t31.py`.
- The package, D-0259, D-0261, D-0268, D-0270. Protocol 8.1 and 13.5's spoilage sentences.

**Order of work.** From `git log` and the manifests, each set of expectations was committed before its run: 6d9773b at 02:10 UTC, run at 02:24; bb7c804 at 02:29, run at 02:37; a19dec0 at 02:54, run at 02:56. bb7c804 also precedes the code of D-0268 (74e111f, 02:31). `heuristic.py` has not changed since 74e111f.

**Provenance.** The second and third runs' result.json both carry sha256 53b56218... for the arm and a clean worktree. `./h check`: 16 PASS, no FAIL. The test run's log says "142 passed", the breakage run 90 of 91.

**Recomputed by me with `jq` from `rows.jsonl` of R-20261225-023730-287b11,** per SKU, variants (a), (e), (g) at attempt 0:
- My per-SKU profits for (g) add to the response's class totals: 5108 short, 8556 medium.
- (g) earns more than (a) on every one of the 30 perishables, on the mean of 10 seeds.
- The shares of dropped days by SKU reproduce rule 2's 10.4% and 10.8%.

**Recomputed by hand.** A Poisson count breaks even at x = 0.564 (expected sales 3.33 of 4 at 0.80 of list, revenue 10.65 against cost 10.65). The surviving breakage cannot matter, since k is already limited to min(L + 1, life).

**Code against the amendment's text, row by row.** I found no difference that changes an action. `plain_hstar.py` shares no code with the arm and agrees with it in the tests and in the second run.

**Could not check.** I did not rerun any test or script, or compute the hash (Q-030). I could not run `git status` in the author's worktree. The test run's manifest names main's commit, so the run itself does not prove which branch commit it tested.

**Brief and package.** Neither hints at a verdict.

## Findings

**Conditions I set in round 1**

| Condition | State |
|---|---|
| Class fixed for B1, B2, B3 | Met in design, code and draft text |
| M1, M2, M3 answered | Met |
| M4, performance | Part met: versions of H* are compared, the exact solver is still to come before G3 |
| Question 1's run on file | Met as development. Made from a worktree, so to be repeated from main |
| 4.10 amended, new hash recorded | Not met, and cannot be before the G1 signature |

- [blocking] **B1. The record still holds the old class.** Main has the arm I refused, D-0254 fixes its hash, protocol 4.10 describes it, and T3.1's evidence cites it. A pass now would attach to that. This is a matter of sequence, not a fault in the author's work. **It closes when,** after Hari signs G1:
  1. the amendment is in 4.10 and the sections its part 7 lists;
  2. the branch is merged, with `estimation_fallbacks` removed from the runner and `unstocked_sku_days_by_class` added;
  3. the new hash is recorded, superseding D-0254, before any dev run;
  4. the tests and the second and third comparisons are repeated from main, since the amendment quotes their figures.

- [major] **M1. The amendment does not say what the sales correction does under the elasticity shift, and that shift feeds a confirmatory curve.**
  - The third run draws true over book elasticity between 0.69 and 1.44. Protocol 8.1 moves it by a further factor of 1/3 to 3.
  - By hand at margin 0.35: at three times book, a day at 0.90 of list reads 1.83 times its demand at list, and a day at 0.80 reads 3.58 times. At a third of book they read 0.82 and 0.65.
  - The upper case can feed itself: a high estimate fills the shelf, stock ages, it is marked down, and the marked-down days raise the estimate. The old class had no correction and would read higher still there. At a third of book the new class reads low where the old one read high.
  - Part of any H4 elasticity curve could therefore be this fixed assumption in H*, and not a trained policy adapting well.
  - **What closes it:** one registered development run of (a) and (g) on the same configuration at 8.1's six elasticity levels, reporting the estimate over the true mean by day of episode, write-offs, lost demand and dropped SKUs. Then a sentence in the amendment's second limit, repeated beside H4. Nothing is tuned on it. Only a coding fault may change the class.

- [major] **M2. The Poisson count's main risk has dropped out of the record.**
  - D-0261 named it as a way to be wrong: if fitted dispersion sizes are well under 1, Poisson's break-even is too low for short lives. D-0268 supersedes D-0261 and does not carry that condition.
  - The author's own arithmetic run shows the size of it. At size 0.5 the true break-even is x = 1.06 at a 3-day life and 0.86 at 5 days, against Poisson's 0.564. SKUs in between would be bought at a loss, which is the fault B2 set out to remove. Sold-out days would also be read lower than now.
  - Every run so far assumes size 2. Real daily grocery counts can be more erratic.
  - **What closes it:** restore the condition in the decision that records the new hash, with a fixed check. After T2.4 and before attempt 0 plays a dev world, report the share of perishable SKUs whose x lies between Poisson's break-even and the one at their fitted size. State now the share above which the count is revisited by decision.

- [minor] m1. Filling a sold-out day with its expected demand also understates the spread, because the filled days carry no variation of their own. The effect on orders is small at short lives, where the safety factor is small. Add it to the third limit.
- [minor] m2. Draft for 13.5: "mostly items whose smallest case is not expected to sell enough before it expires" asserts something no one will have counted. Say "items on which its rule expected no case to pay", which is true by construction for H*, and do not attach it to `naive` or `oracle`.
- [minor] m3. "The last `w` days of the episode so far ... on which the SKU had stock" can be read as a calendar window. Write "the last `w` of those days on which the SKU had stock to sell".
- [minor] m4. The base index can now move from day to day with the estimate. Report price changes per SKU-week for (a) and (g). A slow item that flips between two prices is not something a store would do.
- [minor] m5. m6 of round 1, a textbook source for the two formulas, stays open for literature-scout and does not hold up this task.

**A correction to my own reviews.**
- Round 1 said four of the ten failing SKUs would pay at a lower price. I used average demand for a case of 4, which overstates what sells. The author is right that three lose money at every price and the fourth roughly breaks even.
- The same error is in my T3.2 round 1, finding B1, whose examples at x = 0.42 and 0.48 do not pay either. The gap I described there is confined to a narrow band near break-even, by the arithmetic here. Its reading of protocol 4.9 is a separate point. The lead should tell T3.2's author now. I will rule on that finding's severity in T3.2's next round, and its case list needs added cases at x of about 0.75 and 0.90.

## Questions

**The author's seven, ruled on**

1. **The arithmetic: accepted in all four places.** Expected sales of a count, the best allowed index every time, the disposal cost, and 0.57 for the weekday error. Each is better than what I wrote.
2. **Sold-out days as lower bounds: accepted.** My ruling rested on a bias of 0.89, which belonged to an overfilled shelf. At 0.616 it would have starved the comparator in our own favour. What remains is rightly a limit.
3. **Remembering stocked days: acceptable under 4.8 as it stands.** It is what any store system does, it is bounded by `w`, and `pto` uses the whole episode. The table of 4.8 already goes beside H2. Add a clause to its memory row saying that H* and `pto` keep days older than the observation shows and a feed-forward `ppo` cannot.
4. **Redesign after seeing profits: the record is enough.** The triggers were on estimates and dropped days, were committed first, and the replaced variant was then the top earner. Report both versions and the count of versions tried wherever the development history is described. No further rule may be tried on this configuration.
5. **Rule 2 as a limit: enough.** Most of the failure is SKUs 7 and 20, which count as paying but earned less than nothing over the episode in (a), (e) and (g). Without those two the shares are about 2% short and 5% medium. The clearly paying SKUs affected, 11, 14 and 23, earn 11, 29 and 34 an episode in (g), out of a store total near 25,000. On calibrated worlds with more slow sellers this must be read again from the pilot.
6. **The limit on the book elasticity: right for nominal worlds, not enough for shifted ones.** See M1. T2.4's fitted spread must replace the assumed one before the paper quotes a size, as the draft says.
7. **The amendment as a whole: accepted, with M1, M2, m1, m2 and m3 written in.** On section 6, I agree that the bounds of D-0118 must not move and that the unstocked share is printed beside the write-off rate. Medium life may well print the "may be understated" sentence. That is acceptable, because the added clause tells the reader why.

**Mine**

1. What does M1's run show at each elasticity level, and does the estimate settle or grow over the episode?
2. What share of perishable SKUs will trigger M2's check, and why that share?
3. How many price changes per SKU-week does (g) make, by class?
4. (g) loses 15% to 18% of demand on the fast 3-day SKUs. Is that near optimal at their critical ratio of about 0.62, or is the reorder point low? The exact comparison before G3 should include such a SKU, scaled down until it can be solved.

## Verdict

revise, on sequence and two gaps in the text, not on the design. The class is now one a replenishment manager would recognise. It separates base demand from promotional lift, treats a sold-out day as the partial information it is, pools weekday patterns, declines cases that cannot pay and looks at them again later. The author corrected my arithmetic where it was wrong, committed expectations before each run, and reported what failed. I accept the class and the amendment's approach, and I need no further design round. My verdict becomes pass when B1's four steps are done, M1's run and sentence are in, and M2's check is written into the decision. M1 and M2 can be done now, before the signature. I would then only need to check the merge.
