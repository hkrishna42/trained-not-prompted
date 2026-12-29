# D-0583: Draft of v1.12.0, item A6: the definition and the weights of the one pooled figure for the event and SNAP effects

- Date: 2026-12-29T16:46:10Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0582 promises one figure in whole per cent over all 50 SKUs and all 36 train worlds, event and SNAP days together, and leaves the definition to me. Demand is multiplicative in the effects (env_spec 5.1), some effects raise it and others lower it, and SNAP days are far more frequent than event days. 4.8 keeps from the authors of the prompts how large these effects usually are. Nothing has been calculated, and I have seen no fitted effect.

## Options considered

Measure: (a) the net change, sum of m less sum of m0, over the sum of m0; (b) the mean absolute change, sum of |m - m0| over the sum of m0. Weights: (c) every SKU-day the same; (d) by expected units without the effects; (e) by money at list. When: (f) as soon as Hari has approved; (g) after the last tuned arm is frozen.

## Decision

(b), (d), (g). m is expected demand at list in the world as written, m0 the same with the event, run-up and SNAP terms at zero, and both sums run over the 180 days of each of the 36 train worlds that have an event column or SNAP at 1, and over the 50 SKUs. One number, times 100, rounded to a whole number once at the end. No other figure stands in the record.

## Why

In (a) a day with less demand hides one with more, so the size could look small although an arm that ignores the calendar errs on both days; D-0582 names this as the way in which the figure would be wrong. (d) weights a day by what an order would have to cover, and a slow item's large factor does not count like a fast one's. (e) would need prices and answers a question on money that the figure cannot answer. (f) would give every arm's author a size that 4.8 keeps from the prompts, and the definition is fixed now, so waiting leaves nothing to choose. What (b) still hides: the direction, an event and SNAP of opposite sign on one SKU-day, and a few large event days among many ordinary SNAP days.

## How we would know it was wrong

a reviewer shows that the average over many SNAP days makes the event days look harmless to a reader of H2, or the integrity-auditor finds that the absolute form tells more than the form cleared in event 5233
