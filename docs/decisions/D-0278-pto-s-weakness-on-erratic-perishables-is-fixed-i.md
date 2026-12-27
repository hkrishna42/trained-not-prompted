# D-0278: pto's weakness on erratic perishables is fixed in one bounded round before review, and judged on new cases prof-or sets afterwards

- Date: 2026-12-25T04:54:16Z
- Actor: lead
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

R-20261225-035026-0539cb (scratch, from the author's worktree): on prof-or's 12 cases the changed planner's mean ratio is 0.949 against a bar of 0.97, and case 7 (dispersion 0.5, life 3, margin 0.25) reaches 0.742 against 0.95. The planner before the change missed too (0.952 and 0.735). prof-or r1, question 1: a miss is fixed before attempt 0 or stated as a limit beside C2.2. The author's scratch cases suggest two causes: too few scenarios for heavy-tailed demand, and the markdown rule being withheld from these SKUs.

## Options considered

(a) state the limit and go to review; (b) wait for T2.4's fitted dispersions and then decide; (c) fix it now, without a stop rule; (d) fix it now in one round with a stop rule and new cases.

## Decision

(d). One design round by the author, for erratic perishables only unless the evidence says otherwise. The 14 cases are now development cases (D-0276). When the arm's hash is final, prof-or sets new cases, among them erratic perishables, and a registered run from main judges the arm on them by the same bar. If it still misses, the miss is stated as a limit beside C2.2 with its size, and there is no third round. The CPU limit stays 60 s an episode (D-0252); if the fix needs more, the author records a new limit of at most 120 s with the measured cost. No merge and no round 2 review until then.

## Why

pto is one of the two comparators of the primary hypothesis H2, and this weakness leans towards our own claim, so stating it as a limit is the weaker answer when a likely cause is known. Sales of single products in a store are often erratic, so waiting for T2.4 would probably end in the same work, later. The stop rule keeps this from becoming tuning on the test: the new cases are set by the reviewer after the code is fixed and are used once. One review of the final arm costs less than two.

## How we would know it was wrong

T2.4's fitted worlds hold almost no perishables with a dispersion near 0.5; or the fix lowers the mean on the ordinary cases by more than 0.01; or the new cases show the same miss, which means that the cause was not the one assumed.
