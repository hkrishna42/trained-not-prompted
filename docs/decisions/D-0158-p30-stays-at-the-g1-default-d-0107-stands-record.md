# D-0158: P30 stays at the G1 default (D-0107 stands), recorded before T2.4's first M5 read. Consequence stated now: on R-20261224-034930-1bd26a the store margin the band implies at list lies above protocol 13.5's range unless SKUs sit low in their bands or spoilage is near the top of EIB-121's range, so 13.5's 'above' sentence is the likely one, and the paper accepts it (prof-advisor G1 r5 M2)

- Date: 2026-12-24T03:52:10Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-advisor G1 r5 M2 asks whether the margin realism check's likely outcome can be known before the freeze, while P30 can still move without touching data. Run R-20261224-034930-1bd26a (kind dev, task T1.8, stats-analyst, commit febda4b, script analysis/margin_band_estimate.py, identical to the appendix of docs/review_responses/G1-round5-protocol.md, output hashes as recorded) reads only configs/params/operating_t25.json (P30 default, P37 default) and no M5 value. Its result.json, store margin with revenue weighted by P37's SKU shares (perishable 0.6, an assumption), against 13.5's inclusive bounds 0.214 to 0.277. At list: every SKU at g_lo 0.21 (below), at the band midpoint 0.31 (above), at g_hi 0.41 (above). With a perishable write-off rate of 0.04: 0.1913, 0.2937, 0.3962 (below, above, above). At 0.12: 0.1486, 0.2568, 0.365 (below, inside, above). For any revenue weights the at-list store value lies between the class values (0.15 to 0.25, 0.25 to 0.35, 0.35 to 0.45). Markdowns, which H* attempt 0 applies, are not modelled and lower RGM further. Where each SKU sits in its band is set by T2.4's elasticity estimates (env_spec 5.2: margin 1/b_hat, edge-inelastic and wrong-sign SKUs at g_hi, elastic-edge SKUs at g_lo), and spoilage by the pilot, so neither is known now. T2.4 is todo and depends on T1.9. P30 is calibration-analyst's under T2.5 (D-0107: G1 default, mapped to department targets, with lowering towards store-wide margins considered and rejected).

## Options considered

(a) keep P30 and state the likely sentence and its consequence now; (b) lower both class bands so the midpoint case lands inside 13.5's range, by calibration-analyst's decision under T2.5 before T2.4's first M5 read; (c) narrow the bands towards their lower edges; (d) change 13.5's comparison set or bounds; (e) defer until T2.4's fits show where the SKUs sit

## Decision

(a). P30 stays at perishable 0.25 to 0.45 and non-perishable 0.15 to 0.35, and D-0107 stands. The stated consequence: 13.5's margin check will most likely select its 'above' sentence ('the pricing results may overstate what they would earn at a US grocer's margins'). It would select 'inside' or 'below' only if T2.4's estimates place many SKUs low in their bands, or if spoilage and markdowns take several points. The paper's sentence follows the pilot's point estimate as 13.5 fixes it, and no value changes because of it. Nothing in the protocol, env_spec, the T2.5 parameter file or 13.1's range table changes.

## Why

P30 is an item-level margin at list, and it sets each SKU's elasticity through the Lerner rule (b_hat = 1/g). The comparison is a store-wide realised margin, after markdowns and shrink, over departments this store does not stock. D-0107's sources (fresh department targets 25 to 55 percent, grocery 24 to 30) support the band as it is, and none supports lowering it; D-0107 weighed and rejected exactly that. (b) and (c) would raise every edge SKU's elasticity to make an aggregate margin fit. That makes active pricing worth more, which favours the arms that price most (ppo and pto against H* in H2): the direction the 'above' sentence already warns about. It would also tune an assumption to a realism check that was meant to test it. Nor would it secure 'inside', because the outcome still turns on the elasticity estimates and on spoilage. (d) chooses the comparison after estimating its result, which is a forking path. (e) is forbidden: the band is fixed before T2.4 reads any M5 sales (env_spec 5.2 step 0). Keeping the band and writing the consequence now is what prof-advisor accepts if the reason is recorded.

## How we would know it was wrong

A verified source gives US grocery item-level gross margins at list, by department or by perishability, outside P30's class bands (D-0107's test); or the pilot's RGM is 'above' and a reviewer shows the cause is a band that misdescribes the items rather than the store-wide comparison; or P30 is changed after T2.4's first run that reads M5 sales other than as a deviation (protocol 12).
