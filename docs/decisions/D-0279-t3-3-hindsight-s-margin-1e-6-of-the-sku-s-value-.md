# D-0279: T3.3: hindsight's MARGIN (1e-6 of the SKU's value, at least 1e-6) is empirical, not derived; HiGHS's tolerances are its defaults; route 3 is checked against the exact routes at T = 180

- Date: 2026-12-25T05:26:35Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl (major) and prof-or (minor), T3.3 r1: D-0211 adds MARGIN to each programme's dual bound to cover solver tolerance, asserted from tolerances of about 1e-7. A dual feasibility tolerance of 1e-7 summed over a 180-day programme's columns times their ranges can exceed 1e-6 of a small SKU's value, so the margin is not derived. scipy's milp passes HiGHS only disp, presolve, time_limit, node_limit and mip_rel_gap; every other option is HiGHS's default: primal and dual feasibility 1e-7, mip_feasibility 1e-6, mip_abs_gap 1e-6 (read from scipy 1.18.1's HighsOptions and recorded by bounds_check's route3 section in R-20261225-024533-c9838a). HiGHS applies them to the scaled problem, so no bound on the unscaled dual error follows from them alone.

## Options considered

(a) call MARGIN empirical and check it where route 3 is used: force route 3 on every full-size SKU an exact route solves, T = 180, and report programme minus exact; (b) derive a rigorous bound: re-solve the LP relaxation for its duals and compute a Neumaier-Shcherbina safe dual bound, giving up the root cuts' tightening; (c) a larger margin.

## Decision

(a). MARGIN is unchanged and is described as empirical in the argument note (section 5) and here. bounds_check's route3 section is the evidence: R-20261225-024533-c9838a (scratch, from the worktree at 036f23f): 32 SKUs, all through the MIP with its one-node limit, dual never below the exact value (dual_below_exact 0), looseness 0.04% to 4.1% of the exact value (mean 0.94%), smallest absolute slack 0.20 against a margin of at most about 0.009; status 4 on all 32 and the time limit on none. So on none of these SKUs was the margin what kept the bound valid, and none tests a relaxation tight to within the margin.

## Why

(b) is rigorous but loosens every route-3 bound by the cuts' gain and adds a second solve per SKU, for an error the checks have never seen; (c) is no more derived than (a). (a) measures the question at the scale of use: if the programme's dual were ever below an exact optimum, the margin would be what stood between hindsight and an arm beating it.

## How we would know it was wrong

route 3's dual (before the margin) is below the exact value on any SKU in the route3 section, or within the margin of it; any arm's profit exceeds the bound on any pair (protocol 10.6); or HiGHS's defaults change with a scipy version (the section records them).
