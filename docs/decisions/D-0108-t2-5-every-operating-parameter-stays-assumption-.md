# D-0108: T2.5: every operating parameter stays ASSUMPTION at its G1 value (0 CITED); verified evidence is attached, and four spec and protocol changes are proposed rather than made

- Date: 2026-12-24T00:21:43Z
- Actor: calibration-analyst
- Session: S-0001
- Task: T2.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Acceptance: margins, holding cost, spoilage, lead times, order cost and case packs each carry a verified citation, or the label ASSUMPTION with a sensitivity range for the transfer study. env_spec section 0: CITED means taken from a source; each parameter carries exactly one label (only elasticity is per SKU); G1 freezes labels, sources and ranges; docs/env_spec.md is frozen for G1, so changes go in a decision. Verified today: broekmeulen2019quantifying (three European chains, 27 stores, DC-supplied fresh items: lead time and review period 1 day, p. 266; Table 1 medians: store shelf life 7 to 14 days, case pack 4 to 6); vandonselaar2007ordering (one Dutch chain, DC-supplied dry grocery: lead time one sales day, p. 7; review periods 1 to 2 sales days and median case pack cover 1.28 weeks, p. 17 and Table 3); buzby2014eib121 (US retail-level loss rates, Table 1); broekmeulen2010instore (handling cost per backroom replenishment of about 10 percent of a EUR 2.5 unit, an argued upper bound in a simulation study). No verified source was found for the holding rate, the order fee per line, the disposal cost or the class shares. Memo: docs/T2.5_operating_parameters.md; file: configs/params/operating_t25.json.

## Options considered

(a) relabel P38 CITED at 1, 1 and 1 day now: outside the non-perishable range 2 to 7, so it needs a spec change; (b) relabel only the short class: P38 would carry two labels, which section 0 forbids; (c) keep every parameter ASSUMPTION at its G1 value, attach the evidence with locators, and propose changes for the spec author and prof-or; (d) move assumption defaults towards the evidence inside their ranges, e.g. kappa_pack about 9 days or a non-perishable lead time of 2

## Decision

(c). Proposed, not made: P1, P38: widen the non-perishable range to 1 to 7 so the cited 1-day lead time lies inside it. With 1 to 2 day review periods the 2007 stores protect over 2 to 3 sales days, which with daily review is a sim lead time of 1 to 2 days (arithmetic); the non-perishable default of 3 exceeds that. Whether the defaults move, or stay as a stand-in for the delivery calendars the sim omits (L20), is the spec author's call. P2, P34: the only verified case-pack cover, dry grocery, has a median of 1.28 weeks of sales, about 8 to 9 days (arithmetic), against a default of 2.0 days and inside the 0.5 to 14 day range. Revisit the default, or register P34 in protocol S9. P3, P30: T2.4's check before G2 reports the simulated store's book margin per train world beside Census 2011-2016 (grocery stores 26.6 to 27.7 percent; supercenters 21.4 to 24.0). If every SKU sat at its inelastic edge, the SKU-average margin at P37's shares would be 0.41 (arithmetic). P4, spoilage: T2.10 reports simulated write-offs by class beside EIB-121's retail loss rates, which are an upper reference because loss covers all causes. Outstanding: the P42 share check of protocol 10.10 needs each SKU's mean sales from M5 and runs after T2.4.

## Why

A relabel must take the value from the source. Stretching a European DC lead time into a US supercenter's, or a median fresh case pack of 4 into a minimum pack, would be citation in name only. Ranges are fixed at G1 and the spec is frozen for G1, so the changes go to the people who own it. Changing assumption defaults inside their ranges is a spec value change beyond replacing a default with a cited value, and it would move the study's difficulty without review.

## How we would know it was wrong

prof-or or the spec author rules that the 1-day lead time should be the cited default (then a superseding decision relabels P38 CITED with the widened range); or a verified US source gives store lead times, department margins, holding rates or order costs that fall outside the G1 ranges.
