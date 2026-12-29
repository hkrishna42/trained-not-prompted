# D-0566: T2.9e's tests: how D-0310's rule is read where its words leave a choice, and the one name they fix

- Date: 2026-12-29T15:57:02Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The tests of the changed end value come before the code. D-0310 fixes the rule, but not which running total it means, whether a unit that fits only in part counts, what an arm may see of v, what the field is called, or what the record holds. The tests need an answer to each. All on constructed stores.

## Options considered

Running total: (a) of the units counted in full; (b) of all units, oldest first. Part of a unit: (a) does not count in full; (b) counts by its part, as in the red team's scratch version. v: (a) seen by no arm, in 14.4's channel for the three reference arms only; (b) an observed book value. Record: (a) today's fields, with terminal_adjustment holding the whole rule; (b) a new field for the cost of the units beyond the limit.

## Decision

(a) four times. The world's field is terminal_excess_value, a number in [0, 1]; a world without it has v = 1, today's store, and null is refused. mu, S and c are true values under a shift, and mu is at list under every regime and price.

## Why

Event 2976, where the rule comes from, says 'the running total of units counted in full', and its linear limits for the bound mean the same. The whole unit is the stricter reading. v_T is not observed today, so v is not either, and an arm that does not see v plays the same at every v. A new field would break acceptance 2 (byte for byte at v = 1), and below 1 the units beyond the limit follow from terminal_adjustment and the stock left.

## How we would know it was wrong

prof-or reads D-0310 otherwise on any of these points: then the hand cases on docs/review_responses/T2.9e-tests.md change first, and the tests with them.
