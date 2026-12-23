# D-0065: env spec Lerner rule v3 (supersedes D-0052): the margin band is fixed before any elasticity estimate exists; a precision condition for 'data'; draws with a shared department component; book prices and costs to the cent

- Date: 2026-12-23T03:19:15Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0052

## Context

prof-or T1.6 r3. B5: the band P30 decides which SKUs are 'data' and so the 50% test, but T2.5 sets it at G2 inside its range, after T2.4 (same owner) can see the elasticity estimates: a forking path aimed at the guard. M-E2: an in-band estimate with t = 1.25 was labelled DATA. M-E3: independent item draws cancel across SKUs, so the store-wide price response barely varies between worlds. m11: D-0052 said 'raised' for what must be a narrowing. m12: text parity needs book cost and grid prices to the cent.

## Options considered

B5: (a) fix P30 at the G1 defaults with no further change; (b) let T2.5 replace the default only before the first registered run that computes any elasticity estimate, from verified sources alone, with the order checked in the ledger at G2, and treat any later change as a protocol-12 deviation reported against the pre-registered count; (c) leave it to G2. M-E2: (a) report the count of imprecise 'data' SKUs only; (b) a precision condition fixed now, with weak in-band SKUs labelled ASSUMPTION and counted against the 50%. M-E3: (a) state the consequences only; (b) a shared department component in each world's draw.

## Decision

B5 (b); M-E2 (b); M-E3 (b). The full rule, standing alone: (1) Unit cost c = round(p_ref (1 - 1/b_hat), 2); grid prices round(p_ref M[k], 2); margin band per shelf-life class P30 (G1 defaults: perishable 0.25 to 0.45, non-perishable 0.15 to 0.35); price-lift cap P25 = 8. (2) The classification band is P30 as recorded when the first registered run that computes any beta_tilde starts. Before it, T2.5 may replace the G1 default only by a decision whose inputs are verified sources (no elasticity output, no M5 price-response analysis), stating the mapping from source to band. That run records the band and the decision's seq (or 'G1 default'). The integrity-auditor checks the order at G2. The labels and the 50% test use that band. Any later change to P30 is a deviation under protocol 12, with the counts and the 50% result at the pre-registered band reported next to the new ones. T2.4 reports source counts under every specification it fitted. (3) Sources: data (negative, in band, s_i <= s_max = 0.5, so the estimate is at least about twice its standard error) DATA P11; weak (negative, in band, s_i > 0.5) ASSUMPTION P27, value the point estimate, drawn; edge_inelastic, edge_elastic, wrong_sign ASSUMPTION P27, value the band edge (inelastic for wrong sign), r = 1. The 50% test counts everything not 'data'. (4) Draws for data and weak SKUs: ln r = rho_d + rho_i; rho_d from N(0, s_d^2) truncated to (-a, a), one per department and world; rho_i from N(0, s_i^2 - s_d^2) truncated to (-a - rho_d, a - rho_d); a = ln(3)/3; one uniform each by inverse CDF; s_d = 0 if T2.4 cannot separate it. Levels: the same, with a = ln(2)/3 and a shared (store, department) component. Truncated mass is reported on the combined normal. Chain-wide elasticity in every world, test included. (5) Corners are reduced by narrowing the draw limit; widening beyond the innermost shift levels widens the shift grid (protocol 3.5).

## Why

B5 (a) would stop T2.5 from sourcing margins at all; (c) is the forking path. (b) leaves room for sources but closes the order, and the ledger can prove it. M-E2 (a) would let 'calibrated' describe estimates the data barely support; at t = 2 the label at least means the sign and size are resolved. M-E3 (b) puts the department-level uncertainty, the part that moves store profit, into the worlds, and widens protocol 3.5's train-world spread to something meaningful. Rounding makes the book values exact in both views.

## How we would know it was wrong

The ledger shows a T2.5 band decision after the first beta_tilde run without a deviation record; or T2.4's per-specification counts show the chosen specification maximised the 'data' count; or T2.4 cannot estimate s_d, so (4) falls back to independent draws (then L25 states the consequences); or s_max = 0.5 labels almost every SKU ASSUMPTION, which the 50% test then reports to Hari.
