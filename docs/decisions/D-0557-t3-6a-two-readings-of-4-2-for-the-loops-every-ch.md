# D-0557: T3.6a: two readings of 4.2 for the loops: every checkpoint of a ppo attempt is held to the hindsight bound, and a 31st attempt stops the loop

- Date: 2026-12-29T14:28:44Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

4.2 stops a loop if the attempt earned more than the hindsight bound on any dev pair, and a ppo training plays each pair at 20 checkpoints of which the last is scored. 4.2 has no verdict for a tune run beyond the 30 of 4.1.

## Options considered

Bound: (a) the scored checkpoint alone; (b) all 20. A 31st run: (a) passed over; (b) the program refuses the loop until a decision names the run.

## Decision

(b) in both, the stricter ones. They are Q1 and Q2 in section 10 of docs/review_responses/T3.6a-expected.md, each with a test marked test_reading_, and prof-rl is asked to confirm them in the review.

## Why

A proven bound that is beaten at any checkpoint shows a fault in the bound or the simulator, whichever checkpoint is scored (4.5), and neither reading changes a verdict. A run passed over in silence could hide that an arm had more tries than its budget.

## How we would know it was wrong

prof-rl reads 4.2's third case as the scored episodes only, or a loop is stopped at an early checkpoint by rounding in the bound
