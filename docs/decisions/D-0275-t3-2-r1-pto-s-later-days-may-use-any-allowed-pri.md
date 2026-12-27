# D-0275: T3.2 r1: pto's later days may use any allowed price; a slow perishable is planned with a later-day run-out markdown and a value averaged over horizon ends; scenario draws indexed by day

- Date: 2026-12-25T03:35:05Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or r1 B1: an order sells only on later days, whose base price D-0255 kept within one grid step of the static optimum, so no order could count on a deeper markdown, against protocol 4.9's 'jointly with the orders in the plan, markdowns included'. His correction (task-T3.1 r2) withdraws the examples at x = 0.42 and 0.48 (x = mean x life / case) for a constant price; the reading of 4.9 stands. m5 asks for draws that change by the day. Recorded before the first look at any result on his 12 cases or the 2 added ones. All ratios here are scratch, on 18 development cases of my own at known demand, and are in-sample: the choices below were made on them.

## Options considered

Later-day price: (a) the base price over every allowed index, one constant price per plan; (b) also a run-out rule: each later day of a perishable is priced at the highest index, at most the base, whose expected demand sells every unit on the shelf by its last day; (c) as (b), for every perishable; (d) a 'one lot today, then never again' candidate; (e) counting an order's whole life in the run-out. Value: (f) one horizon end; (g) the mean over ends from 4.9's shortest to 0.5, 1 or 2 shelf lives later. Draws: (h) once per episode; (i) a new digital shift of the Sobol net and new antithetic normals every morning, seeded by the day.

## Decision

(a) for every SKU. (b) and (g) at 0.5 shelf lives only for a slow perishable, one whose case outlasts its shelf life at the best constant price; the rule is searched from the static optimum and kept only if the plan values it above the best constant price. (i). PARAMS: base removed, extra_days replaced by spread 0.5; nothing else tuned.

## Why

The rule has nothing to tune and prices as a store does, dear while fresh and deep before expiry; a constant price must be low from the first day. With one end, waiting a day always looked better than ordering, because a late order's costs fell outside the horizon, so the slow SKU was never ordered. Scratch, final code, 800 paths, 3 nets or fewer a case: 12 ordinary cases mean 0.986, lowest 0.960 (before: 0.983, 0.949); 6 slow cases mean 0.942, lowest 0.847 (before: 0.617, 0). (c) lost 2 to 5 points on fast short lives (0.954 on life 3, mean 2.5) for no gain there: a markdown policy that re-plans daily is already covered by today's price. (d) over-ordered the fast cases; (e) fell to 0.31 on a life-2 case. Ends 1 and 2 shelf lives later were worse on the slow cases (lowest 0.62 and 0.60). (i) stops one draw's error lasting 180 days and keeps the forecast a pure function of the history and the seed. CPU, scratch, one free full-size episode: 32 s, against 60.

## How we would know it was wrong

On prof-or's cases (registered, first look) the changed planner misses his bar, mean 0.97 and each case 0.95, by more on the slow cases than here, or falls below the old planner on the ordinary ones; or the slow test switches a SKU back and forth between two ways of planning as its forecast moves, seen as orders far more often than the optimum's; or a registered episode exceeds 60 CPU s; or the fitted worlds (T2.4) hold many perishables near the slow test's boundary.
