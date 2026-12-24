# D-0114: T1.10: non-perishables get a smallest case of 12 units (P42 by class); the perishable pack rule is unchanged; one kappa_pack of about 9 days (D-0108 P2) is not adopted (prof-or T2.5 r1 M1, m3)

- Date: 2026-12-24T00:55:20Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 15.3: pack_i = max(pack_min, largest grid value <= kappa_pack x mu_bar_i), kappa_pack 2 days, pack_min 4 for perishables (P42) and 1 for non-perishables. vandonselaar2007ordering (verified, ledger seq 565; one Dutch chain, dry grocery): median case pack 12, mean 11.86, SD 6.06 (Table 3); median sales about 1.5 units a day; a median case covers 1.28 weeks of sales, cover mean 1.99, SD 2.17, max 23 weeks (p. 17, Table 3). broekmeulen2019quantifying (verified, seq 566; fresh, three chains) Table 1 medians: daily sales 0.71, 1.04, 2.18, 1.07 and case packs 4, 4, 6, 4; Table 2: top-half sellers have 1.47 times the case pack of bottom-half sellers. Arithmetic: at mu_bar 1.5 the rule gives a pack of 3 (2 days of cover) against the source's 12 (about 8 days); for the fresh medians it gives 4, 4, 4, 4 against 4, 4, 6, 4. A single kappa of 9 days (D-0108 P2) gives the fresh medians 6, 8, 16, 8. m3: the rule is undefined when kappa_pack x mu_bar < 1.

## Options considered

(a) keep the rule and argue the dry-grocery error is second order; (b) a class-specific kappa_pack of about 8 days for non-perishables, floor 1; (c) a smallest case for non-perishables at the dry median, 12 units, kappa_pack 2 for both classes; (d) one kappa_pack of about 9 days for every SKU (D-0108 P2)

## Decision

(c). P42 becomes pack_min by shelf-life class: perishables 4 (range 1 to 12), non-perishables 12 (range 1 to 24), grid values, label ASSUMPTION. 12 is the dry median of vandonselaar2007ordering Table 3, as 4 is the fresh median of broekmeulen2019quantifying Table 1, so both floors sit at a median, on the demanding side for slow movers, and neither is CITED (a median is not a minimum, D-0108). The perishable rule is unchanged. m3: the velocity term is 1 when no grid value is at or below kappa_pack x mu_bar_i. Protocol S9's P42 variant sets the perishable value to 12. Arithmetic at the dry median (mu_bar 1.5): pack 12, cover 8 days, 1.33 six-day weeks, against the source's 12 and 1.28 weeks.

## Why

(b) gives every dry SKU about the same cover (8 days), but the source's packs cluster near 12 while its cover spreads widely (SD 2.17 weeks against a median of 1.28, max 23): a near-constant pack reproduces that, a constant cover does not. (d) breaks the fresh medians that the current perishable rule already reproduces. (a) keeps a rule the only verified dry source contradicts for 40% of the SKUs at P37's defaults. Ranking impact, arithmetic on assumed values: the cycle stock of a case of n units, about n/2, costs n r (1-g) / (730 g mu) of the SKU's gross margin; at n = 12 and r = 0.25 that is 0.5% to 1.6% at mu 1.5 and 1.5% to 4.7% at mu 0.5 across g 0.15 to 0.35, and up to 23% at mu 0.1 and g 0.15. Every arm that stocks the SKU carries it, naive included, so it largely cancels in NS, and larger packs cut order fees. Non-perishables never spoil and have critical ratios near 1 (env_spec 7.1). So the change is second order for the ranking and first order for describing the store.

## How we would know it was wrong

T2.5a's report shows the simulated non-perishable packs far from vandonselaar2007ordering Table 3 (median not near 12, or cover not spread); or the pilot's H* capacity-clip rate on non-perishables is driven by the 12-unit floor against n_min x pack capacity; or a verified source gives US dry-grocery case packs well away from 12.
