# D-0120: T1.10 r2: where an assumption range differs by class, each shift level carries one calibration-envelope label per class; 'inside' only if inside for every class; the extension rule still reaches the widest class (prof-or T1.10 r1 MA)

- Date: 2026-12-24T01:13:10Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.10 r1 MA: protocol v1.5.5 8.2 (D-0116) sets the envelope's end as the largest distance over classes, +6 days for lead time from P38's non-perishable range 1 to 7, and d_L moves every SKU (env_spec 12). So every lead-time level up to +6 would be labelled 'inside the calibration envelope', while the short class's own range ends at +1 (1 to 2 days) and the medium class's at +3 (1 to 4). The same rule covers shelf life (P35, P36) and unit cost (P30 by class). Arithmetic at the G1 values: shelf life's class ratios are 2/3 to 10/7 for both perishable classes, so its labels coincide; unit cost's (1 - g) ratios are 9/11 to 17/15 for perishables and 11/13 to 14/13 for non-perishables, so the +0.126 level (ratio 1.126) is inside for perishables and beyond for non-perishables.

## Options considered

(a) keep one label from the widest class and argue it; (b) one label from the narrowest class, so 'inside' means inside for every class; (c) one label per class, with 'inside' used alone only when every class is inside, and the classes beyond named otherwise; (d) shift each class only within its own range (a per-class d_L)

## Decision

(c). Protocol 8.2's label: for lead time, shelf life and unit cost, each level is labelled against each class's own envelope end, and a level is called inside the statistical calibration envelope only if it is inside for every class; otherwise the label names the classes beyond it. Every break-even and every location s (8.6) carries that label. The extension rule keeps the largest distance, so the grid still reaches the widest class. Arithmetic for lead time: +1 inside for all three classes; +2 and +3 beyond for short; +4, +5 and +6 beyond for short and medium.

## Why

(a) would call a 5-day lead time on a 3-to-7-day item inside the envelope, which misdescribes it, and an H4 break-even for lead time could then rest on SKUs far outside their own range under an 'inside' label. (b) is honest but discards which classes are inside, which the paper needs to read a break-even. (d) would change the factor's mechanics (env_spec 12) and H4's family-directions, a redesign. (c) is a label change only: no level, world, test or alpha moves.

## How we would know it was wrong

A lead-time, shelf-life or unit-cost result in the paper carries 'inside the calibration envelope' while some class is beyond its own range at that level; or the per-class labels cannot be computed from T2.5's recorded ranges at T2.6.
