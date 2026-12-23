<!-- task:T1.6 | reviewer: prof-or | verdict: revise | 2026-12-23T02:33:00Z | S-0001 -->
## Evidence checked
- `./h task show T1.6`: acceptance text and evidence. Status review, `commit: null`, so the spec is uncommitted. The guard blocked `shasum`, so I could not confirm the sha256 given in the evidence. I reviewed `docs/env_spec.md` as it stands on disk, 625 lines (which matches the evidence), and read all of it, sections 0 to 19.
- Decisions D-0031 to D-0036 in `docs/decisions/`, read in full.
- `docs/review_packages/T1.6.md`. The brief I was given is neutral: it points to the artefact and does not hint at a verdict. The package's list of known weaknesses is honest. It does not list the protocol contradictions in B1 below.
- `docs/RESEARCH_PROTOCOL.md`, read in its current draft: sections 2, 3.4 and 3.5 (Foods only, the same 50 items in every world), 4.1 to 4.5 (arms, parity, naive, bounds), 5.1 to 5.5 (episode record, normaliser), 8.1 to 8.3 (shift families and levels, what the arms see), 9.2 to 9.4 (brief, fallback, validator) and 16 (R1 to R12). `./h task show T1.5`: in progress, owner protocol-author.
- `docs/REVIEW_BOARD.md`, the prof-or question bank, and `.claude/skills/lab-calibration/SKILL.md`.
- `./h check`: 15 PASS and no FAIL (C1 has 320 events with the chain intact; C6 shows 0 freezes in force).
- Not possible: no simulator, baseline or bound code exists yet. So there is no brute-force comparison, no run and no tuned base-stock to inspect. The arithmetic below is my own, done by hand from the spec's formulas and defaults. It is a reviewer's check, not a result.

## Findings
- [blocking] B1. The spec and the protocol contradict each other on R4, R7 and section 8.1. Protocol section 2 says such conflicts are resolved before the freeze.
  - (a) Protocol 8.3 says: "A parameter that the observation shows (R7) is shown at its shifted value to every arm." The spec section 12 and D-0032 say the observation always carries book values, which shifts never move. Lead time, shelf life and unit cost are observation fields, so under one document the shift is a field at day 0 and under the other it never is. This changes what H4 measures.
  - (b) Protocol 9.4 treats a price outside the allowed set, or an order outside bounds, as invalid. It applies the per-SKU fallback and says the same validator applies to every arm, PPO included. The spec (sections 6 and 14.2, D-0034) clips such values instead, and says that a parsed order above Q_max is set to Q_max.
  - (c) Spec section 15.4 is headed "Protocol levels today", but its levels do not match the protocol's. The spec lists elasticity x0.5 to x2.0, demand ±20% and ±40%, lead time +1 and +2, a shelf-life divisor of 1.5 and 2.0, and cost +10% and +20%. Protocol 8.1 has elasticity x0.25 to x4, demand x0.5 to x2, lead time -1 and +1 to +4, spoilage in both directions, and cost x0.7 to x1.43, plus an extension rule (8.2) that can widen the grid.
  - (d) Spec section 12 defines only a shorter shelf life. The protocol's "spoilage down" levels lengthen it.
  - What would close B1: one reconciled text in both documents, and a decision record wherever either document changes.
- [blocking] B2. Margins and elasticities are not checked against each other, so pricing gains can be built into the simulator.
  - With constant elasticity and c = (1-g) p_ref, profit (p-c) p^beta rises with price for every beta >= -1. For beta < -1, the profit-maximising multiplier is m* = (1-g)|beta| / (|beta|-1). At the default g = 0.25 and M[hi] = 1.2, m* stays on the grid only if |beta| >= 2.67 (3.14 if m_hi is 1.1). The list price is optimal only at |beta| = 1/g = 4.
  - The ceiling beta_max (P23) has a default of -0.2 and a range of -0.5 to -0.05. That is the corner region throughout. So every SKU that is clipped at the ceiling, and every SKU whose fitted |beta| is below about 2.7, has "price at the top allowed index every day" as its pricing optimum whenever stock is not limiting.
  - The naive arm prices at list. The gap D = J_oracle - J_naive, and any learned pricing gain, would then partly measure the inconsistency between an assumed margin and an observational elasticity. It would not measure skill.
  - The spec must say:
    - how this is detected (for example, implied m* per SKU at nominal values, reported by T2.4 and T2.5);
    - what happens to corner SKUs;
    - which heuristic rule captures the corner, so that the heuristic arm is not sandbagged on it;
    - what the paper may then claim about pricing.
  - P23's range is frozen at G1 under D-0036, so this cannot wait for G2.
- [blocking] B3. Some cost parameters are fixed at zero or one without a label or a range, which the acceptance text does not allow ("every parameter is marked ...").
  - Goodwill or lost-sales penalty: 0. It appears in section 7 and in L2, but not in section 15.
  - Disposal cost per spoiled unit: 0, stated as "No separate disposal fee".
  - Value of leftover stock as a fraction of cost: 1.0. D-0031 rejected salvage below cost; fine as a choice, but it is still a parameter.
  - Each needs a label and a range, or an argument that it is structural rather than a parameter. The count of 40 is otherwise incomplete.
- [major] M1. The holding cost is too small to matter, so the non-perishable SKUs carry almost no inventory signal.
  - With lost sales, the per-day overage cost is h = r (1-g) p_ref / 365, about 0.0005 p_ref at the defaults. The underage cost is g p_ref. The critical ratio is about 0.998 at the defaults and about 0.994 at the most adverse end of the ranges (r = 0.40, g = 0.15).
  - For the 40% of Foods SKUs that are non-perishable (P37), every sensible policy therefore orders to a near-zero-stockout level, or up to capacity for slow movers. The inventory side of the ranking then rests on about 30 perishable SKUs.
  - That may be acceptable, but it must be stated. Please answer with a table of critical ratios by shelf-life class at the defaults and at the ends of each range. Include the share of SKU-days on which capacity (P39) would bind under a base-stock policy tuned to that ratio.
- [major] M2. The case-pack rule (P34) removes the hardest real perishable case.
  - The rule gives pack = 2 days of chain-wide mean sales. The slowest stratum then gets packs of 1, and no pack depends on the shelf-life class.
  - In real grocery, the hard SKUs are slow-moving perishables whose case covers more days than their shelf life. That is where base-stock policies spoil and markdowns pay.
  - Justify the rule, or make the range include packs that exceed shelf-life demand for perishables. Then show whether the ranking of the heuristic against PPO depends on it.
- [major] M3. One price per SKU per day, combined with FIFO picking (L7), understates both spoilage and the value of markdowns.
  - Real stores sticker the near-dated units, while customers pick the freshest. Here a markdown discounts fresh units too, and customers already take the oldest.
  - Both shortcuts move the ranking between order-only policies and price-and-order policies. L7 should say this, and the answer should state whether a sensitivity run with mixed or LIFO picking is planned.
- [major] M4. Would any store be allowed to price like this?
  - Prices change daily and for free on all 50 SKUs, including above list, with no menu cost and no reference-price memory. The data source is an everyday-low-price retailer whose weekly prices barely move.
  - Reporting price changes per SKU-week is necessary but not enough. Name in advance the threshold above which a price path counts as implausible, and what the paper then says. Or add a constrained-pricing variant (markdown-only for perishables, weekly changes for the rest) as a labelled robustness check.
- [major] M5. Items are identifiable across worlds in effect, despite "no item identifier" (section 11.5).
  - The protocol (3.4, R11) uses the same 50 items in every world. Pack, shelf life (from a hash of `item_id`, P37), lead-time class and department are fixed per item, and the list price nearly so. That tuple identifies the item.
  - A learner can therefore carry item-level demand traits from the train stores into the test stores. That may be legitimate chain knowledge, but the spec must say so plainly, and the classical arms must be allowed the same item-level memory for parity.
- [major] M6. The elasticity clip (P23, P24) is not reconciled with the protocol's shift levels.
  - At x4, beta_min becomes -20. Demand at the 0.50 multiplier is then about 2^20 times list demand, not the 32 times that P24's rationale promises.
  - At x0.25, beta_max becomes -0.05.
  - State the bounds that hold after the shift. Also state what `demand_units` and the fill rate mean when markdown demand is that large.
- [major] M7. The state's fixed shapes do not cover the spec's own ranges.
  - There are 22 age bins (shelf life up to 21), but P36's range reaches 30, and the protocol's spoilage-down shift doubles shelf life to 42.
  - The 10 pipeline bins are justified by lead-time shift +2. They hold for +4 only by coincidence, and fail if the extension rule (protocol 8.2) widens lead time further.
  - P05 has a range of 7 to 28, while its rationale requires F to be at least the longest true lead time.
  - Size the arrays from the maxima of the ranges and the shift grid, or narrow the ranges.
- [major] M8. Protocol 5.1 records `purchase_cost` and asserts that profit equals revenue minus all costs.
  - Under the spec's accounting reward, that holds only if `purchase_cost` is the cost of goods sold plus the cost of spoiled units, not purchases on receipt. With purchases on receipt, the two differ by c x (I_T - I_0).
  - Define each field of the record in the spec's terms. Otherwise the binding assertion fails, or the field is silently redefined.
- [major] M9. The demand form has no annual seasonality.
  - Section 5 has a linear trend, weekday, events and SNAP, and T2.4 must stay "within this form". A 180-day window crosses seasons, and the protocol's 28-day gaps are justified by season.
  - Seasonality would favour arms that adapt over stationary base-stock. Justify leaving it out, or let T2.4 add a seasonal term.
- [major] M10. The bounds are under-specified for an upper-bound argument.
  - Section 14.4 does not say whether either privileged arm gets the day index and T. Hindsight with T gains the L12 end-game, which keeps it a bound but loosens it.
  - The model-oracle is an upper bound only if it solves the full-information problem optimally. A per-SKU state of 22 age bins by 10 pipeline bins makes that infeasible at full size, so on full-size worlds it is a policy, not a bound. The spec and protocol should not call it one.
  - The hindsight problem is a per-SKU integer program over 180 days. It is a bound only if it is solved to proven optimality, or as a relaxation of exactly the same constraints (case packs, the capacity on inventory position, the grid and its clip rule).
  - The environment must also accept tiny configurations (N = 1 or 2, T of 5 to 10, small packs and capacity) so that T3.3 can run its brute-force check. Section 10 fixes N = 50 shapes.
- [minor] m1. Margins vary by `cat_id`, but the protocol uses Foods only. So P30's Household and Hobbies values and P37's non-Foods shares are dead parameters, and they inflate the count. Margin should vary with perishability class instead: fresh items usually carry higher margins than shelf-stable ones, and the margin sets the perishable critical ratio. This is an assumption to source in T2.5, not a citation from me.
- [minor] m2. The initial state does not match the prehistory flows: sales equal demand, yet on-hand equals J days of receipts. This matters only in the first days.
- [minor] m3. Every SKU can be ordered every day. Real stores have delivery days per supplier or DC. Add this to section 17.
- [minor] m4. The cost-shift family, as built, models books that understate cost and can never be seen through, not a market change. A manager sees invoices. Name it as that in the paper.
- [minor] m5. The sold-out flag is 1 when demand exactly equals stock. That is realistic, but say so in the brief.
- [minor] m6. Section 19 was not re-checked against the sources. This is outside my lane; the author has disclosed it.
- [minor] m7. The reviewed file is uncommitted (`commit: null`). Pin the commit in the response, so that the version reviewed is the version frozen.

## Questions
1. Which document changes for R7, R4 and 8.1 (B1)? Show the reconciled text and the decision records.
2. For the nominal worlds, what share of the 50 SKUs has a pricing optimum at the top of its allowed range (B2)? How will T2.4 and T2.5 report this before G2, and what does the heuristic arm's price rule do with those SKUs?
3. What are the labels and ranges for the goodwill penalty, the disposal cost and the value of leftover stock (B3)?
4. What is the critical-ratio table by shelf-life class at the defaults and the ends of the ranges? On what share of SKU-days does capacity bind for a tuned base-stock policy (M1)?
5. What happens to the case-pack rule for slow perishables, and is there a sensitivity check for packs that exceed shelf-life demand (M2)?
6. Is a picking-rule or cohort-markdown sensitivity check planned, and in which task (M3)?
7. What is the pre-registered plausibility criterion for price paths (M4)?
8. Is item-level memory across worlds intended? How do the classical arms get the same memory (M5)?
9. During their parameter fitting on train worlds (protocol 4.3), may `heuristic` and `pto` read `episode_record()` and its true demand? PPO's reward is built from sales, so it is censored, while the episode record is not. How is "arms never read it" (section 14.3) enforced in code? Does `pto`'s estimator use the sold-out flag?
10. Do the oracle and hindsight see t and T? Is hindsight solved to proven optimality or as a relaxation? Will the environment accept N = 1 and a short T for the brute-force check (M10)?
11. How are the array sizes set when the shift grid is extended under protocol 8.2 (M7)?

## Verdict
revise. The spec is careful where it is strongest:
- the order of events is unambiguous;
- the accounting reward and the cash identity agree (I checked the telescoping);
- the paired inverse-CDF shocks and the inventory-position capacity are sound;
- the list of what the agent cannot see is explicit;
- the labelling discipline in D-0036 is right.

It cannot pass yet, for three reasons. It contradicts the protocol it freezes with on what the observation shows under shift, on what counts as an invalid action, and on the shift grid itself (B1). Its assumed margins and its elasticity ceiling put many SKUs' pricing optimum at the edge of the price grid, so a pricing advantage can come from the simulator's assumptions rather than from policy skill (B2). And some cost parameters are fixed without a label or a range, which the acceptance text forbids (B3).

The major findings are about whether a replenishment manager would recognise the store:
- a holding cost too small to matter;
- case packs pegged to two days of sales;
- uniform-price FIFO markdowns;
- free daily repricing;
- items identifiable across worlds;
- missing seasonality.

Each needs a written answer with numbers. For the bounds, the brute-force check that I would need to see does not exist yet. I would pass once B1 to B3 are fixed, and M1 to M10 are answered in a response file with the critical-ratio and corner-price tables.
