# D-0125: T1.10 r3: where a class's range is given per endpoint, a level is inside for that class only if every endpoint, moved as env_spec 12 moves it, stays inside its own range; the extension still uses the widest endpoint. Supersedes D-0120 in that part only (prof-or T1.10 r2 MC)

- Date: 2026-12-24T01:23:20Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0120

## Context

prof-or T1.10 r2 MC: protocol v1.5.6 8.2 labels each level per class (D-0120) but does not say what a class's envelope end is when its range is given per endpoint: P30's g_lo and g_hi (unit cost), P35's and P36's lower and upper days (shelf life). D-0120's context took the widest value over a class's endpoints, the reading 8.2 rejects across classes. A factor moves every endpoint at once (env_spec 12). Arithmetic at the G1 values, (1 - g) ratios: perishable g_lo 0.25 over 0.15 to 0.30 gives 17/15 and 14/15, g_hi 0.45 over 0.40 to 0.55 gives 12/11 and 9/11; non-perishable g_lo 0.15 over 0.10 to 0.20 gives 18/17 and 16/17, g_hi 0.35 over 0.30 to 0.45 gives 14/13 and 11/13. Unit-cost levels 1 + s_c = 0.7, 0.788, 0.888, 1.126, 1.268, 1.429.

## Options considered

(a) inside for a class only if every one of its endpoints, moved by the factor as env_spec 12 moves it (whole-day rounding for shelf life), stays inside that endpoint's own range; (b) argue that the widest endpoint is right within a class (D-0120's reading)

## Decision

(a), one rule in 8.2. Class ends at the G1 values (arithmetic): unit cost, perishable 14/15 to 12/11, non-perishable 16/17 to 18/17. Labels: all six unit-cost levels are beyond for both classes; shelf life, f_S = 2^(-1/3) and 2^(1/3) inside for short and medium, the other four levels beyond for both (with env_spec 12's rounding); lead time unchanged (one default per class, so the rule reduces to the class's range). The extension rule keeps the widest value over every endpoint of every class, so no family's grid changes (unit cost's widest ends 9/11 and 17/15 and shelf life's 2/3 and 10/7 lie inside their grids). A level beyond for every class is labelled 'beyond the statistical calibration envelope' with no class named. Everything else in D-0120 stands.

## Why

A factor moves both ends of a class's range together, just as d_L moves every class together, so the reason 8.2 gives against the widest reading across classes applies within a class too: under (b) a unit-cost level would be called inside while one of the class's band edges has left its range. (b) has no argument that survives that symmetry. (a) is a label rule only: no level, world, test or alpha moves.

## How we would know it was wrong

A unit-cost, shelf-life or lead-time result in the paper is labelled inside while some endpoint of some class has left its range at that level; or T2.6 cannot compute the moved endpoints from T2.5's recorded ranges.
