<!-- task:T3.1 | reviewer: prof-or | verdict: revise | 2026-12-25T02:03:13Z | S-0445 -->
## Evidence checked

**Read in full**
- `docs/review_packages/T3.1.md`, `./h task show T3.1`, D-0253, D-0254, D-0118, the T3.1 ledger notes, `docs/review_responses/T3.1-expected.md`.
- `experiments/arms/heuristic.py`, `experiments/arms/basestock.py`, `experiments/tests/test_heuristic.py`, the merge's diff to `experiments/evaluate.py`, `src/storegym/assign.py`, and the forecast half of `experiments/arms/pto.py` (lines 1 to 140).
- Protocol 3.4, 4.2, 4.8 to 4.10, 5.1, 10.1, 10.10. env_spec 3, 5.1, 6, 7, 7.1, 8, 10, 11, 15.

**Runs opened**
- R-20261225-015124-9dca24: stdout "58 passed", exit 0, commit 0df5569, dirty false.
- R-20261225-015733-393a61: `weak.py`, `result.json`.
- R-20261225-010044-761090: `result.json`, `stdout.log`, and the 500 rows of `rows.jsonl`, filtered by class and `end_mu`.
- `./h check`: 16 PASS, no FAIL.

**Code against 4.10, line by line.** I found no difference. By hand:
- The protection interval of L+1 days, today to today+L, is right for env_spec 3's order of events.
- A unit of age a has SL - a days of sale left, today included. Right for step 8.
- Newsvendor: 50 + 20 z(2/7) = 38.68. EOQ: sqrt(2 x 10,000 x 40 / 5) = 400. 4.10's first worked example: 20 + 2.87 x 6 = 37.2.
- Censoring: sold-out days are never used as demand, and the arm reads observation fields only.

**Not checked by me.** I did not rerun the tests (no uv in the main checkout, Q-030). The guard refused `shasum`, so I rely on the author's ledger note for the two hashes. `git log` shows `heuristic.py` unchanged since 5f18a9f. All arithmetic below is mine, by hand, on assumed values and mostly deterministic demand. It is not a result.

**Brief and package.** Neither hints at a verdict. The package puts the weaknesses first and says which way they lean.

## Findings

**The code is right and the textbook part of the acceptance text is met. What I cannot pass is the class.** Protocol 10.1 lets the pilot start once T3.1's code has passed review, and after attempt 0 a formula change is a deviation. So a pass now would release a baseline with known, cheaply fixed faults that lean towards H2.

- [blocking] **B1. Weakness 2 (markdown sales counted as list demand): change the class.**
  - Any replenishment system separates baseline demand from promotional lift. H* does not.
  - Size: at g = 0.35 the book elasticity is 1/g = 2.86, so a day at 0.90 sells about 1.35 times list demand and a day at 0.80 about 1.89 times. The run shows 1.19 against 0.89 with markdowns off.
  - It feeds back: a higher estimate raises s and S, which leaves more to expire, which triggers more markdowns. `theta` can only offset it on average, not SKU by SKU.
  - The fix needs no hidden information. `price_hist` is observed, and env_spec 11 says b_hat = p / (p - c) can be read off the observation by design. `pto` already uses it as its prior mean.
  - **What closes it:** each estimation day's sales are multiplied by lift(m_base) / lift(m_day), with lift(m) = min(m^(-b_hat), 8), before the mean, the spread and the weekday factors are computed. m_base is the multiplier at index 5 + b after clipping, not list. Normalising to list would break the `b` parameter, since the threshold psi is defined at the base price.
  - Do not drop marked-down days instead. With 55% of short-life SKU-days below list, the 7-day fallback would fire constantly.
  - The fix will expose the censoring bias it now hides (0.89 for short life). That is 4.10's third stated limit. It stays a limit, but the text should then give its measured size.

- [blocking] **B2. Weakness 3 (ordering perishables that cannot pay): change the class.**
  - No category manager reorders an item about 20 times while 61% of it goes in the bin. PPO can learn not to stock an item, and H* has no way to.
  - It also reaches the paper by a second route. D-0118 makes H* attempt 0's write-off rate the store's spoilage realism check, against a band of 4% to 12%. As built, that check would partly measure this fault and report it as a property of the store.
  - **env_spec 7.1's test at list price is not the right gate by itself.** When a case outlasts its shelf life at list, the best fixed price is the one that clears the case, not list. With x = mu SL / n, a case pays at some price if x > (1-g)^(1/g), which is 0.29 at g = 0.35, against 0.65 at list.
  - In the smoke configuration I count 4 of the 10 failing SKUs that pay on the allowed grid after a 0.25 fee: mean rates 0.080, 0.113, 0.322 and 0.513, at x = 0.42, 0.56, 0.48 and 0.64. A list-only gate would drop those four and leave them to PPO, which is a new handicap.
  - **What closes it:** for a perishable, order only if some allowed index j at or below 5 + b gives m_j min(n, mu SL lift(m_j)) > n (1-g) + K / p. If only indices below the base qualify, the most profitable one becomes that SKU's base index. A list-only gate is acceptable only with the excluded middle group counted and stated as a limit.
  - **The gate must not become a new one-way door.** An excluded SKU's shelf empties, so its estimate freezes, and one noisy 28-day window would delist it for good. The rule must say when it is looked at again (for example one case every H days), or a check must show that wrongful exits are rare.

- [blocking] **B3. Weakness 1 (stops stocking a slow SKU for good): change the class, together with B2.** It is smaller than the package suggests, and differently made.
  - In `rows.jsonl`, all 41 perishable stops are at mean rates that fail 7.1's test at list (x at most 0.24 for short, 0.56 for medium). For most of them, stopping is the right decision reached by accident. B2's rule should own that decision.
  - The other 3 are non-perishables, and all 3 are empty for all 180 days. They had no sale in the prehistory and were never stocked at all. A non-perishable whose estimate reaches 0 with stock on the shelf recovers at its next sale (seeds 1 and 3, SKU 2), so the package's "never orders again" is too broad.
  - It will occur on calibrated worlds. Protocol 3.4 admits items with sales on only 10% of store-days. At that rate, and independent days, 28 days without a sale has probability 0.9^28, about 5% per window, and more under a downward demand shift.
  - **What closes it:** a fixed floor on the estimate, such as 1/(2H), half a sale per window. At unit cost 3 it gives s about 0.6 and S about 2.7, so a non-perishable gets one case when its shelf is empty and nothing more. Perishables at the floor fail B2's rule. It is a constant of the class, not a new `theta`.
  - `basestock` may keep its rule. It is a rung of the sanity ladder, not a compared arm, and leaving it alone keeps its hash. Its docstring should say so.

- [major] **M1. Not in the package: weekday factors are estimated per SKU from four observations each.**
  - With 28 days, each factor averages 4 days. At dispersion 2 its sampling error is about 0.61 at 1 unit a day and still about 0.4 at 5 to 15 a day. That is as large as any plausible weekday effect, and it goes straight into the reorder point.
  - `weekday` is one switch for all SKUs, so tuning can only choose between noise and no weekday pattern.
  - A practitioner pools the weekday profile over the department. `category` is observed, env_spec 5.1 says the effect is department-level, and `pto` pools it that way. H* should too, or the author should show it does not matter.

- [major] **M2. Not in the package: the reorder gap ignores spoilage, and one `m_Q` serves both classes.**
  - At unit cost 2.60, fee 0.25 and r = 0.25, the EOQ is about 16.8 sqrt(mu). So min(EOQ, mu SL) is mu SL for a 5-day item below about 11 a day and a 3-day item below about 31.
  - Attempt 0 therefore fills nearly every short-life SKU to its cap, a full lead time plus shelf life of expected demand. Any shortfall in demand then spoils or is marked down. This is a likely cause of the 55% of days below list, though the run does not isolate it.
  - A store orders short-life items daily when the line fee is a quarter. `m_Q` = 0 would do that but also strips the EOQ from non-perishables, where it belongs. `m_cap` = 0.5 gets there for 3-day items but not for 7-day ones.
  - Splitting `m_Q` into perishable and non-perishable resolves it. The 15-value limit allows it: `K` is redundant, because K = 3 with D_3 = 0 is the same policy as K = 2.

- [major] **M3. Protocol 4.10's reason for having no per-SKU price is wrong for case-bound perishables, and it cites me.**
  - 4.10 says the inventory-cost correction to list is "second order, about 0.3%", from my G1 m2. That holds where stock can be matched to demand. It fails where mu SL < n: the clearing price is then x^g, about 0.78 at x = 0.48, two grid steps below list.
  - So a formula from observed fields can set a better day-0 price for these SKUs. The sentence needs that exception, whichever form of B2 is chosen.

- [major] **M4. Weakness 5: nothing shows the class performs well.** Protocol 4.2 allows development on small configurations, profit included, before attempt 0 is fixed. The amended class should be compared with the present one there, paired on the same seeds. See question 1.

- [minor] m1. Weakness 4 (public calendar ignored): **state it as a limit.** 28 days cannot teach a per-SKU rule the effect of a holiday. Print it beside H2, with T2.4's fitted event and SNAP effects as its scale, and note that `pto` does read the calendar.
- [minor] m2. The spread is the raw standard deviation, so with weekday factors on, weekday variation is counted in both the mean and the safety stock. Taking it around the weekday means is cleaner. The offset on z can absorb it.
- [minor] m3. After B1, the reorder point uses base-price demand even on a day H* itself marks down, so it will run slightly short then. State it.
- [minor] m4. Weakness 6: acceptable if the audit at the arm's freeze diffs every attempt and confirms that only `THETA` changed.
- [minor] m5. Weakness 7: put the breakage scripts and `stuck.py` in the repository or drop the claims from the evidence. I gave the 52 breakages no weight.
- [minor] m6. Weakness 8: the two formulas are standard and I checked both answers by hand. A textbook citation is needed before the paper cites them, not before this task passes.

**D-0253's wrong-if (a), my reading.** I agree with items (1) to (8) and (10). Item (9) reads the text correctly, and the text is what must change.

**Rulings in one place.** Weakness 1: change the class. Weakness 2: change the class. Weakness 3: change the class. All three go in one amendment of 4.10 after Hari's G1 signature and before the first dev run, with a new attempt 0 and a new hash that supersedes D-0254.

## Questions

1. What does each change do on the smoke configuration? Please make one registered run, with its script in the run folder, using `weak.py`'s configuration, 10 seeds and `THETA` at attempt 0. Variants: (a) the present class; (b) B1 only; (c) B2 and B3 only; (d) all three; (e) all three plus M1 and M2. For each, report by shelf-life class: estimate over true mean, share of SKU-days below list, write-offs over units received, orders per SKU-episode, SKU-episodes with nothing stocked in the last 30 days split by whether the SKU passes B2's rule at its true rate, and profit paired by seed against (a). Label it development on assumed values. Report every variant, including any that loses.
2. Does B1 work? In that run, the short-life estimate with markdowns on should come close to the markdowns-off ratio on the same seeds (0.89 now). If it does not, what else is inflating it?
3. How often does B2's rule drop a SKU that passes at its true rate, and for how long?
4. How large is the weekday noise? That configuration has no weekday effect, so every true factor is 1. Report the spread of the estimated factors by sales rate, per SKU and pooled by department. It has no departments, so state the grouping used.
5. Will D-0118's spoilage check still read attempt 0 after the amendment, and does its text need to say that H* declines to stock some perishables? How many, by class?
6. How does H* compare with the exact solver on single-SKU cases, once T3.3's lead-time bug is fixed? This can follow T3.1 but should be on file before G3.

## Verdict

revise. The implementation is faithful to protocol 4.10, tested at its boundaries, and honest about what it does not show. If the question were only whether the code matches the text, I would pass it. But this arm is the main comparator for H2, and as specified it counts promotional sales as base demand, keeps buying perishables that cannot pay, and never stocks an item that happened not to sell in the four weeks before day 0. A practitioner would fix all three before calling the policy tuned, each fix uses only observed fields, and each fault leans towards our own hypothesis, so stating them as limits is not enough. I will pass T3.1 when 4.10 is amended for B1 to B3, the code and tests follow it, the new attempt-0 hash is recorded before any dev run, M1 to M4 are answered in writing, and question 1's run is on file. This waits on Hari's G1 signature through no fault of the author.
