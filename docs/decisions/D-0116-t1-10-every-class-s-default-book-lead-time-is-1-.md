# D-0116: T1.10: every class's default book lead time is 1 day, as both verified sources report; the non-perishable range becomes 1 to 7; lead time keeps no down direction, now for every class (prof-or T2.5 r1 M3, question 3; D-0108 P1)

- Date: 2026-12-24T00:55:44Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec P38 v1.0: defaults short 1, medium 2, non-perishable 3 days; ranges 1-2, 1-4, 2-7. Protocol 8.1: no down direction because the shortest default cannot be shortened, which holds for the short class only; 8.2 makes T2.5's range the lead-time envelope, whose lower half (-1 day for medium and non-perishable) has no level. Sources (verified): broekmeulen2019quantifying p. 266, fresh DC-supplied items, lead time and review period 1 day, so protection over 2 days; vandonselaar2007ordering printed p. 7 and p. 17, dry grocery, lead time one sales day and review periods of 1, 1.5 or 2 sales days, so protection over 2 to 3. With daily review the simulator protects over L + 1 = 2, 3 and 4 days by class. No decision or review response records that the defaults were meant to stand in for delivery calendars (L20).

## Options considered

(a) keep the defaults and record that medium and non-perishable stand in for delivery calendars; (b) keep them and add a down level of -1 day for medium and non-perishable SKUs; (c) move medium and non-perishable to 1 day and widen the non-perishable range to 1 to 7 (D-0108 P1); (d) medium 1 and non-perishable 2, ranges unchanged

## Decision

(c). Defaults 1, 1, 1; ranges short 1-2, medium 1-4, non-perishable 1-7; label ASSUMPTION (relabelling P38 CITED is calibration-analyst's call under D-0036, and the range stays because 8.2 reads it). Protocol 8.1: no down direction, because every default is 1 day and L^true >= 1 (env_spec 12). Protocol 8.2: where a range differs by class, the envelope's end in each direction is the largest distance over classes, as T2.5 computed it. Arithmetic at these values: the up end is +6 days (1 to 7), so T2.6's extension rule adds +5 and +6; H4's nine family-directions and its alpha are unchanged.

## Why

(a) fails on the sources' own arithmetic: the sparsest dry calendar in vandonselaar2007ordering protects over 3 days while the non-perishable default protects over 4, and the fresh source delivers daily, so the medium class has no calendar to stand in for. (b) keeps nominal values both sources contradict, and its shift would move some classes and not others. (d) leaves outside the range the dry stores that deliver on 6 of 6 days, whose protection equals a simulator lead time of 1. (c) puts the nominal store at the evidence and leaves every departure to the up levels: +1 and +2 give protection over 3 and 4 days, the dry source's sparsest calendar and beyond. Its cost is two more lead-time levels (24 shift worlds) under the rule already registered.

## How we would know it was wrong

A verified source gives store lead times or protection intervals above 2 days for DC-supplied items in US grocery; or the shift study's bite check (protocol 8.9) shows that the added levels +5 and +6 change nothing that +4 does not.
