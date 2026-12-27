<!-- task:T1.11 | reviewer: prof-or | verdict: revise | 2026-12-25T13:59:45Z | S-0445 -->
## Evidence checked

**Read in full:** the package; `docs/review_responses/T1.11-amendment-1-draft.md`; `docs/plans/amendment-1-items.md`; D-0187, D-0188, D-0271, D-0273, D-0287; my T2.3a r1 and r2 and T3.1 r2; events 1072, 1230, 1997, 2213, 2425, 2426, 2427; B1's source, `git show 67c5a79:docs/review_responses/T3.1-4.10-amendment.md`; the arm it describes, `git show 67c5a79:experiments/arms/heuristic.py`.

**Read in the documents** (`git diff --stat be73a69` on both is empty): env_spec 6, 7, 7.1, 8, 11, 12, 15.2, 15.3, 16 items 2 to 6, 17 L10 to L26; protocol H4, 4.10, 5.1 (part), 5.2 to 5.6, 7.5 S8 to S13, 8.1, 8.4 to 8.6, 8.9, 10.1, 13.1's table of ranges, 13.5.

**Read in the code, for D3:** `env.py` step, `refmip.py` (all), the capacity lines of `refdp.py`, `pto.py` (`reorder`, `simulate`, `plan`), `bruteforce.py`, `naive_exact.py`, `train.py` (`decode`).

**Recomputed with jq from R-20261225-113544-67ea15 (scratch, constructed world, seed 0):**
- D = 9,533, 18,294, 20,955, 19,403 at +0, +2, +4, +6; D_h/D = 1.49, 1.31, 1.37, 1.51; ceiling 34, 24, 32, 48%. All match the draft.
- The ceiling's set is not the same at each level: 21, 29, 32 and 38 SKUs.
- The SKUs on which naive lost money give 64% of D at nominal, matching A4. One SKU (21) has J_oracle 863 and J_naive -4,113.

A6's three ratios match R-20261225-111700-f8a817. `./h check`: 16 PASS, no FAIL.

**The brief** does not hint at a verdict. I have not looked for another reviewer's report.

**Read lightly:** A1's error-rate and power argument (prof-stats' to judge), A5's edits to 4.3, D1 (not compared with `text.py` rule by rule), B5 (T5.1's design read by search only). C items and B4 are not mine and I give no view.

## Findings

### Verdict by item

| Item | Answer |
|---|---|
| A1 | accept, one minor addition |
| A2 | accept with a named change |
| A3 | **not accepted as written:** one statement is wrong for one of its two cases |
| A4 | accept (a), with a named addition |
| A5 | accept with a named change |
| A6 | accept |
| A7 | accept |
| B1 | class and content accepted; **not accepted for merge** until sections 1 to 5 are exact text |
| B3 | accept |
| B5 | accept with a named change |
| D1 | accept (read lightly) |
| D2 | L27 accept; L28 accept with a named change |
| D3 | **option (e) accepted,** with the named changes below |
| D4 | accept |

### Blocking

- [blocking] **A3.1: the little-headroom trigger moves the other way when naive is the cause.** The new bullet says that if D is larger, "13.5's little-headroom trigger" is harder to meet, and it is written for "a stronger reference planner" and "a weaker naive rule" alike. NS = 1 - (J_oracle - J_arm)/D.
  - A stronger oracle raises J_oracle and D together, so NS(heuristic) falls and 0.9 is harder to reach. Right.
  - A weaker naive raises D with J_oracle fixed, so NS(heuristic) **rises** and 0.9 is **easier** to reach. The pricing share (J_oracle - J_oracle-list)/D falls, so 13.5's `PS_dev <= 0.1` is easier too.
  - Size, by arithmetic on the filed rows: SKU 21's naive loss is 4,113 of D = 9,533. Set that loss alone to zero and D is 5,420. An arm at NS 0.90 would then read 0.82, and a pricing share of 0.10 would read 0.18. One item can decide the abstract's first sentence.
  - **Change:** take the trigger out of the first sub-bullet and add: "13.5's two pilot triggers depend on what made `D` larger. A stronger reference planner makes `NS_dev(heuristic) >= 0.9` harder to meet. A weaker naive rule makes it easier, and makes `PS_dev <= 0.1` easier as well." The case of a stronger planner's effect on PS is not signed; do not sign it.

- [blocking] **B1: sections 1 to 5 of the source are not exact replacement text,** which the acceptance asks for and "merged text equals reviewed text" needs. They tell a merger what to do: "`EOQ_i` as now"; Order "as now, for a SKU that..."; Price "as now, with..."; section 2's "replace ... by"; section 3's changed words in the rows for `b` and `w`; section 4's "with 'list plus `b`' read as"; section 5's "the first two stay". This is our main baseline. Whoever merges by hand would be writing its Order and Price rows.
  - **Change:** put 4.10's changed parts into old/new blocks like every other item, with every row written out, so that the script covers them. The content does not change.
  - **Two wordings to fix while doing it,** where the text is looser than the code. Second look: "some allowed index" becomes "some allowed index at or below `5 + b`" (`best_case(LOOK * rate, top, obs)`). B1.9: "perishables that sell under 1 a day" becomes "perishables whose mean daily sales over the prehistory are under 1", since the figure may use no true parameter.
  - Everything event 2213 asked for (1a, 1b, 2, 3, 4a, 4b) is in the text, and I accept that wording. The formula rows otherwise agree with the code at 67c5a79. The parameter count of 15 and "Seven limits" are right.

- [blocking] **D3: the text lets a SKU open above its capacity, and two pieces of code assume that cannot happen.** The draft's own wrong-if ("an arm's code assumes that stock never exceeds `capacity`") is already met.
  - `experiments/refmip.py`, the capacity rows of `_stock_line` and `_stock_cohorts`: on day 0 they require stock + pipeline + pack x m <= cap with m >= 0. With opening position above cap that has no solution. By reading, `bound()` then falls through to "trivial": the bound becomes margin times demand on every day, there is no incumbent, and hindsight plays list price and orders nothing for 180 days. Nothing fails. D_h and `NS_h` are silently wrong, on the fastest SKUs. The exact and `_line` routes are not affected.
  - `experiments/arms/pto.py`, `reorder`: with position even one unit above cap, `ceil((cap - pack + 1 - position)/pack)` is -1, so a simulated plan can place a negative order when the counted units are under the level. The order sent is clipped to 0 or more. Rare, but it is in our second baseline.
  - `env.py`, `refdp.py`, `bruteforce.py`, `naive_exact.py` and `train.py`'s decoder clip the room at 0 and look right.
  - **When it happens:** opening stock is about 3 + L days of receipts, each rounded up to a case. That passes 64 cases at about 15 cases a day at L = 1, and at about 6 a day at L = 7. So it falls on the outermost lead-time levels, where S5 leans on `NS_h`.
  - **Change:** add to "What follows for tasks": baseline-engineer makes `refmip`'s capacity rows bind only on a day with an order, and floors `pto.reorder` at 0, each with a failing test first on a SKU that opens one case above capacity, at L = 1 and L = 7, before T2.3e is merged. T3.3's brute-force comparison gains that case. The run I want is that test plus one `bounds_check` instance that reports the bound's method.

- [blocking] **D3.2 leaves a sentence that D3 makes false.** The line just above the quoted text says "**Q_max is only the size of the action space.**" Under (e) it also sets the shelf of every item above about 3 cases a day. **Change:** extend the block to that line: "**Q_max is the size of the action space, and it bounds capacity.**" Add to protocol 13.1's row for P01 to P08: "P07 also sets the capacity of items that sell more than about `Q_max / D_cap` cases a day (env_spec 8, step 6)".

### Major

- [major] **D3.4: the 5% count can miss the case that matters.**
  - It counts triples, on unshifted worlds. The few SKUs that hit the bound are the biggest sellers, so 5% of triples can be far more of the money. The case grid stops at 24 units (P33), so any SKU above 73 units a day hits it (64 x 24 / 21).
  - At the outermost demand level (`s_D` = +1), SKUs above about 1.5 cases a day at nominal reach it.
  - What matters to a replenisher is days of cover. At the bound, cover is 64 / (cases a day). At lead time 7 with daily review the protection interval is 8 days.
  - **Change to D3.4:** "T2.6b counts, for train and dev worlds, unshifted and at `s_D` = +1, the share of (world, seed, SKU) whose capacity this bound sets, their share of expected sales value at list, the smallest cover in days, and how many SKUs open above capacity at L = 1 and at the outermost lead time. If either share is above 5% unshifted, or any SKU's cover is under 10 days unshifted, the value is revisited by decision before G2." The 5% on value and the 10 days are my judgement, set before any calibrated world exists.

- [major] **D3, "Effect": two omissions.** (i) Lead time is touched as well as demand level, for the reasons above. (ii) The bound is the same for every arm, but its effect is not. The trained arm orders up to j/20 **of capacity** (`train.py`, `decode`), so its stock moves with the bound and with the seed's capacity. H* and `pto` build their targets from demand and meet capacity only as a clip. **Change:** say both in "Effect". In L28 (D2.1), replace "It is the same for every arm on a pair, and adds noise between seeds" by "The capacity is the same for every arm on a pair, but not its effect: the trained arm's order is a share of capacity, while the heuristic and `pto` meet it only as a limit. T2.6b reports the spread over seeds of `cap_i / (D_cap x true mean demand at list)`".

- [major] **A4: the statement must reach the two pilot triggers.** "What (a) makes easier" lists condition 3 and "practically equivalent" and leaves out both triggers of 13.5 (see A3). **Change:** add to A4.1: "Beside each of 13.5's two pilot triggers the paper prints the same quantity over the SKU-pairs with `J_i(naive) >= 0`. It selects nothing." The triggers stay as signed.

- [major] **A5: "built into the design" is now a claim nobody can support, and it excuses a bad result for our arm.** With the decoder, both arms count stock on order and both aim at a one-day lead time. At a true lead time of 7 days, a target of about 2 to 3 days of demand must cover 8. So both run **short**; neither re-orders what is on its way. H*'s perishables cannot raise their target. The network sees empty shelves and may. The sign is open. A5.7 keeps 8.6's last sentence, "Part of any decline here is therefore built into the design", as fact. **Change, for lead time only:** in 8.6, "Part of any decline here may be built into the design: both arms set their order targets for a lead time of one day, and how much each loses by it was not measured." In H4, "leans towards support by design" becomes "may lean towards support by design", and "So part of any decline along lead time is built into the design" becomes "may be". Make the same change to the last sentence on lead time in L20. This keeps the disclosure and drops the certainty.

- [major] **A2.2: say which SKUs, and flag a bound that failed.** The ceiling is over SKUs "not planned exactly at that level", a set that grows from 21 to 38 on the constructed world, so the levels are not like for like. **Change:** print the size of the set at each level, and also the ceiling over the SKUs not planned exactly at any level (43, 28, 34 and 48% by my jq). Print the count of SKUs by bound method, with "lp" and "trivial" named. A trivial bound is what the D3 fault would produce.

### Minor

- [minor] **A1.10:** print the largest `D_{p,j} / D_{p,0}` beside the mean. A pair with a small `D_{p,0}` weighs heavily on the nominal scale, and 5.4's small-gap list is the only other sign of it.
- [minor] **B5.2:** the tail has no length. Add D-0241's rule: "its length is the longest shelf life plus lead time among the instance's SKUs, plus 1 day". Without it, leftover perishables valued at cost would reward overstocking a short slice.
- [minor] **D3.1:** "until its IP has fallen below cap_i" should read "until its IP is at least one case below cap_i".
- [minor] **D3, tasks:** T2.3e's and T2.6b's recorded acceptances still ask for a refusal and a count of refused pairs. Record the new texts by decision before dispatch, or test-engineer and I will review against the old ones.
- [minor] **A4.1's fixed sentence** ends "is therefore partly a measure of not doing that" whatever the figures are. If `s_loss` is near 0 that overstates it. "to that extent" in place of "therefore partly" is true at any figure.
- [minor] **B1, source section 5:** "(prof-or, 1b)" and "(prof-or's note, 3)" mean nothing to a reader of the protocol. Cite event 2213.

## Questions

**Answers to the draft's questions to me**

- **Q3 (D3).** Yes: cap capacity at `Q_max` cases. I withdraw my preference for a seed-free capacity from expected demand. I missed that `capacity` is observed, so it would hand every arm the true mean, against env_spec 11. I do not want (a'): a store that sells three times the chain's rate would get no more room, which is a worse planogram than a noisy one. My second point, that shelves differ between seeds, may stay a stated limitation, because D_cap = 21 days is far above what daily delivery needs, so for most SKUs the noise seldom changes an order. That is an argument, not a measurement, hence the spread asked for in L28. On realism, 64 cases for an item selling over 3 cases a day is not a small shelf. **T2.3e and T2.6 may plan on (e).** T2.3e must not merge before the `refmip` and `pto` fixes.
- **Q4 (A4).** The statement with figures is enough. I do not want another naive rule: this is its second version, any milder one enlarges our own differences, and the evidence for a change comes from assumed values. The two additions above are the condition.
- **Q7 (B1).** Keep the paragraph as it is and delete the instruction. The words "list plus `b`" stand in the old fourth limit ("H* keeps list plus `b`"), which section 5 already rewrites as "keeps the base index". Baseline-engineer should confirm that this was meant.

**My questions, each to be answered in writing**

1. D3: what does `refmip.bound` return today for a SKU that opens one case above capacity, at L = 1 and at L = 7, and what does it return after the fix?
2. D3: does any other code outside the files I list assume position <= capacity, T3.3's checks and the text wrapper's instructions to the models included?
3. A3 and A4: do you agree with the direction of both triggers under a weaker naive? If not, show the arithmetic.
4. B1: once sections 1 to 5 are in blocks, does the script still find every old text exactly once?

## Verdict

revise. The design choices are right, and I accept twelve of my fourteen items, some with named wording. Option (e) for capacity is better than what I asked for in T2.3a, and the class H* text carries every condition I set. Four things stop a pass. A3 states the wrong direction for the headroom trigger when the naive rule is what enlarges D, and that trigger writes the abstract's first sentence. B1 leaves the Order and Price rows of our main baseline to be composed at the merge. D3 allows an opening stock above capacity that the hindsight programme cannot represent, and the failure would be silent. D3 also leaves a sentence it makes false. All four are small edits, plus two code fixes with tests that other tasks own. My verdict becomes pass when the blocks carry the named changes, B1's five sections are exact text, D3's task list names the two fixes, and questions 1 to 4 are answered. The code fixes need not be finished for T1.11 to pass, but they must be before T2.3e merges.
