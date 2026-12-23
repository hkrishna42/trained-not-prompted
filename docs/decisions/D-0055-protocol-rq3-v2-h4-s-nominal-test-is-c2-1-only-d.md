# D-0055: Protocol RQ3 v2: H4's nominal test is C2.1 only; decline and break-even are per-pair tests at the pre-named outermost level; three visibility groups; calibration envelope defined; cost family named as misstated books

- Date: 2026-12-23T03:00:53Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0039

## Context

T1.5 r1, prof-stats B2: A_0 was defined both as C2.1 (seeds 0-9, k=2) and as H4's own 95% interval, with the shift seeds possibly 0-4. M1: H4's condition 3 rested on a point estimate. M3: R and 'reversal established' took the best of 3-4 levels. M10: 'inside the calibration's uncertainty' was undefined for elasticity. env_spec r1 response: P1 (shelf life is not visible at day 0; spec 11), P3 (cost family name), P9 (Lerner rule, spec 5.2), P10 (draw ratio).

## Options considered

Nominal: a separate H4 test at 95% vs C2.1's classification. Condition 3: point-estimate crossing; an interval at or below zero; an interval below delta at a pre-named level. Groups: two (move shelf life to hidden) or three (add 'visible during the episode').

## Decision

Condition 1 is H2's classification of C2.1 on P_test, computed once; the curve's A_0 serves only slope and location, on the shift seeds used at every level. Condition 2: sign-flip test that the mean per-pair slope gamma_p (OLS of d_{p,j} on x_j) is negative, alpha 0.025/9. Condition 3: sign-flip test that A_J < delta at the outermost level only, alpha 0.025/9. Categories B/N/R/U/M with every 'established' read at the outermost level only. Three reporting groups: visible at day 0 (demand level down and up, lead time up: 3), visible during the episode from the store's records (shelf life down and up: 2), visible only through price moves or never (elasticity and unit cost, 4). Calibration envelope = widest of sampling interval, with/without-censoring range and own/pooled range for elasticity and demand level, T2.5 ranges otherwise; labelled 'beyond the statistical calibration envelope'. Cost family named 'books that misstate the unit cost'. Elasticity argument restated through env_spec 5.2.

## Why

One definition of the nominal comparison means H2 and H4 cannot disagree about it. Per-pair slopes keep the slope test paired and valid under 7.2's test. 'Below delta' is testable, where 'at or below zero' would need a reversal to be established. A single pre-named level removes the look across levels. Shelf life is neither visible at day 0 (spec 8, 11) nor hidden like elasticity and cost: its shift shows in write-offs whatever the arm does, so it needs its own group.

## How we would know it was wrong

Condition 3 is met while the point-estimate curve never approaches zero (delta too large for the scale of advantages observed on dev); or the outermost level is degenerate for some family (for example, shelf-life rounding collapses levels); or T2.4's envelope is so wide that the extension rule replaces the fixed grid in most families.
