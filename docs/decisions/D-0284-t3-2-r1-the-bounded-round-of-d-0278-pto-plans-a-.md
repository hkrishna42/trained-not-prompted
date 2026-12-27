# D-0284: T3.2 r1, the bounded round of D-0278: pto plans a perishable with later-day markdowns unless life demand exceeds a case by one standard deviation, screens candidates on 128 scenarios and decides on 1,024; CPU limit 120 s an episode

- Date: 2026-12-25T09:51:39Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0278: one design round for pto's weakness on erratic perishables, then the arm is final. R-20261225-035026-0539cb: case 7 at 0.742 and case 13 at 0.889 of the optimum, bar 0.95; cases 11 and 12 below the planner before. Assumed causes: 128 scenarios are too few for heavy-tailed demand, and D-0275's test (mean life demand under a case) withholds the markdown rule from an erratic SKU. Everything quoted below is SCRATCH and in-sample: prof-or's 14 cases and my own were used to choose.

## Options considered

Who gets the rule: (a) D-0275's test; (b) unless mean life demand exceeds a case by 1 sd of life demand; (c) every perishable (rejected in D-0275). Scenarios: (d) 128; (e) 512 or 1,024 for all candidates; (f) 1,024 in two stages, 128 to screen and 8, 16 or 32 finalists on all; (g) 4,096. Policy: (h) the rule from every base price. Flips: (i) nothing; (j) a dead band or memory that holds a SKU to one way of planning. CPU: 60 s, or up to 120 s.

## Decision

(b) with margin_sd 1.0; (f) with 1,024 scenarios, 128 to screen, 16 finalists, for every SKU; (i). The search over orders moves its window only to a strictly better value, so it always ends. The CPU limit becomes 120 s an episode and replaces the 60 s of D-0252; the rest of D-0252, D-0255 and D-0275 stands.

## Why

Case 7 goes to 0.983; mean over prof-or's 12 0.987 (D-0275's file 0.949), over all 14 0.984 (0.943). Both halves are needed: on case 7 without (b) 0.740, with (b) but 128 scenarios 0.953. (b) separates the development cases: those the rule helps or leaves alone lie under 0.96 sd, those it harms over 1.1. (f) equals the full search with 16 or 32 finalists; 8 loses e1 (0.845 against 0.942). (g) and (h) gave nothing consistent on e1 and e6. (j): an arm made to switch every day loses at most 0.007 against the better way on four cases near the boundary, and on full_size_world after day 28, free regime, three SKUs change way (11, 13 and 16 times in 152 days) and the other 27 perishables never. Ordinary cases d1 to d12, same settings: 0.992 against 0.986. CPU on bounds_check.full_size_world: 95 s free, 80 s constrained.

## How we would know it was wrong

On the new cases prof-or sets after this, the arm misses his bar (mean 0.97, each case 0.95): then the miss is stated beside C2.2 with its size and there is no third round. Or an episode takes more than 120 CPU s, which longer lives or lead times than full_size_world's could cause (not measured). Or T2.4's fitted worlds hold many perishables with dispersion near 0.25 (e6 stays at 0.91) or near break-even (case 13 at 0.942).
