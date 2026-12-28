# D-0456: T2.9d: the probe shows means over the pairs and verdicts, never a value of one pair, and whether an edit begins inside the tail is read off its definition

- Date: 2026-12-28T15:05:37Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.7: T2.9 prints gains, and no profit, no D and no level of a score. The lead adds: also not by subtraction or division of two printed figures. The gain of skipping the last order on one pair is the fee, 0.25, times a whole number, divided by D: several policies on one pair would give D away. 4.7 also holds the gain before the tail to exactly 0 for an edit that begins inside the tail, and to 0.000001 of D on average for one that begins earlier and has u above 0.01.

## Options considered

Shown: (a) every pair's gain, so that a reader can rework u; (b) means over the pairs, the upper ends, u and the verdicts; (c) the verdicts alone. Where an edit begins: (d) the first day on which it changed an action; (e) its definition and the store's longest book shelf life.

## Decision

(b) and (e). Nothing that the run writes holds a profit, a D, a money amount, a value of a single pair or the number of orders on the last day. The run says which pairs had D at or below 0, as 4.7 asks. The exact 0 is asked of every pair, those included.

## Why

(a) gives D away. (c) is less than 4.7 asks for: both upper ends and the gain at each end. (d) would move a script that acts too early to the milder rule, which is the fault that the exact 0 is there to find.

## How we would know it was wrong

A reader can still get at a level. Known and not avoidable: whoever knows how many orders a policy places on a last day can work back from the mean gain of skipping them to a typical size of D. 4.7 asks for that gain.
