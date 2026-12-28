# D-0310: The gate on end-of-episode tricks gets a control in mid-episode, and one fixed change of the end value if it fires

- Date: 2026-12-27T23:07:35Z
- Actor: lead
- Session: S-0445
- Task: T2.9a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0309 (X3 of docs/review_responses/T2.9a-words.md) set a gate for tricks at the end of an episode: above 0.01 NS a reviewed decision is needed, above 0.025 the store changes before G2. prof-or had named the change of the store to try (event 2928): leftover perishable stock counts only as far as it can still be sold before it expires. The red team filed a plan (event 2942) and then tried it on its made-up stores (event 2971; scratch figures). Two results. (1) The change stops stocking up, but it makes running down pay for the heuristic (u = 0.022), because stock beyond the limit is worth nothing. (2) The gate cannot tell a trick at the end from better stock control: a milder stock-up, chosen after the figures, gains the base-stock rule about 0.022 at the true end and more in mid-episode. No M5 value has been read, no world of the study exists, and no arm has a score.

## Options considered

For the gate: (a) leave it as D-0309 has it; (b) judge by the difference between the gain at the end and the gain in mid-episode; (c) judge by the smaller of the two; (d) print the control beside the gain and let the reviewed decision read it. For the store: (a) keep today's end value whatever the gate says; (b) prof-or's first version, with stock beyond the limit worth nothing; (c) stock beyond the limit worth a fixed share of cost; (d) search for the share that passes.

## Decision

The gate: (c), in the words of X3 in the third version of docs/review_responses/T2.9a-words.md. Each edit is also played for three pretended ends in mid-episode, days T-112, T-84 and T-56, on the same pairs; u is the smaller of two upper ends, the gain at the true end and that gain less the mean gain at the pretended ends. The limits stay at 0.01 and 0.025. The red team's N1 to N3 and the milder stock-up at shares 0.3 to 1.0 of N1's level join the set that T2.9 plays. The store: it stays as it is unless the gate finds more than 0.025. For that case only, the change tried first is (c): on the last day, perishable units are taken oldest first; a unit of age a can still be sold on S - 1 - a days; units count at full cost as long as their running total is at most mu times those days, mu being the SKU's true mean daily demand at list averaged over the episode's days; the other units count at v = 0.50 of cost; both are multiplied by v_T. v is an assumption with the range 0 to 1, and every arm is scored again exactly at both ends. The red team repeats the whole set with it. At or below 0.025 it goes to the board and to Hari. Above 0.025 no other end value is tried, and Hari decides on the board's advice whether the store stays as it is; if it stays, S15 stands in the same sentence as each result of H1 and H2, and a result that S15 does not confirm is not called established.

## Why

prof-rl (event 2974) and prof-stats (event 2975) chose the same form and the same days without reading each other. The difference alone would count an edit that hurts in mid-episode for more than any arm can earn from it. The gain at the end alone would have us repair the store because a probe policy orders too little. The control can never raise a figure, and noise in it cannot excuse a gain. prof-or (event 2976) asked for that and leaves the form to the two. The share 0.50 comes from an argument and not from what passes: a shop clears such stock by a price cut, one more unit sold at m times list then brings m times its cost, and 0.50 is the lowest price of the grid. prof-or fixed it before working out what it gives, and says that it may still exceed 0.01. Said openly: the control loosens a gate after figures were seen. On those figures it releases none of the end-games that were named beforehand and have a control, only the milder stock-up that was chosen afterwards. The change of the store would lean towards H2, because the heuristic overstocks. Whether the sentences on S15 need Hari's approval is for the integrity-auditor to say in T2.9b's review.

## How we would know it was wrong

An edit's gain in mid-episode differs so much between the three days that their mean says little (T2.9 prints the three); or T3.9 or T4.8 finds a tuned arm earning from the end of the episode more than the gate let through; or the second version makes another trick pay above 0.025.
