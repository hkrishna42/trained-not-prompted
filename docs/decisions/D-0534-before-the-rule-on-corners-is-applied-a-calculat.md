# D-0534: Before the rule on corners is applied, a calculation shows what each draw limit would do, and what the narrow price range has to do with it

- Date: 2026-12-28T22:32:24Z
- Actor: lead
- Session: S-0445
- Task: T2.6e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.6e's run R-20261228-223052-a00cd1 finds 33% corners among the data SKU-worlds, above env_spec 5.2's 10%. The rule's lever is the draw limit of protocol 3.5, now ln(3)/3 for the log elasticity ratio. All 50 SKUs may be priced at 0.90, 1.00 and 1.10 of list only, so every best price other than list counts as a corner.

## Options considered

(1) apply the rule at once: narrow the limit until the share is at most 10%; (2) leave the limit and say why the rule does not fit; (3) first calculate, from the fit's parameter file alone, what each limit gives, then put the choice to the board and to Hari

## Decision

(3). For the 11 data SKUs, over the truncated normal draw of 5.2 step 4 and with no world key: for limits of 1, 0.75, 0.5, 0.4, 0.3, 0.25, 0.2, 0.15 and 0.1 times ln(3)/3 the expected share of corners, split into best price 0.90 and best price 1.10, the mean static gain over list, the mean truncated mass; the widest limit at which the share is at most 10%; and, at the present limit, the share of draws whose best price on P06's whole grid lies outside 0.90 to 1.10, and at an end of that whole grid. Every figure is over all 11 SKUs together. Nothing else is computed, and M5 is not read.

## Why

Both ways change what the study can show about pricing, and neither can be judged without these numbers. The parameter file is the fit's own, no arm has a score, and the figures cannot favour one arm knowingly. The check against the 33% of the written worlds shows whether the calculation is right.

## How we would know it was wrong

the expected share at the present limit is far from the 33% that the 42 worlds show, allowing for the department's shared draws
