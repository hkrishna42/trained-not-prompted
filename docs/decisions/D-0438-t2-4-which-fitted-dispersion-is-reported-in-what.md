# D-0438: T2.4: which fitted dispersion is reported, in what form, and where the new programs lie

- Date: 2026-12-28T13:52:53Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

No open record says how large the fitted dispersions are (event 4104), and D-0273 and D-0287 rest on assumed sizes. The closed parameter file carries k_hat, the fitted value, and k, the same held between 0.01 and 1,000,000. D-0429 froze the folder analysis/calibration by the hash of all its files. No fitted value of M5 exists yet.

## Options considered

Which: (a) k; (b) k_hat; (c) both. Form: (i) quantiles; (ii) quantiles and the share of item-stores below a given size. Place: a new file inside analysis/calibration, or directly in analysis/.

## Decision

(a) and (i), directly in analysis/. k is what the worlds carry. fit.summary's quantiles over all item-stores, by department and by shelf-life class; under the zero-inflated form also of the plain size with the same variance, (1 - pi) / (1/k + pi) (D-0287). No share below a size. The other new programs of T2.4 and T2.5a lie directly in analysis/ too.

## Why

D-0163 has every report of the simulator's demand use the k it carries, and the assumed sizes are the simulator's. How many item-stores lie at the floor or the ceiling is in the fit's record already. A share below a size is a number of item-stores that one or two items can make up, so it would need a small-group rule of its own. A new file inside analysis/calibration would change code.tree, which the freeze and the runs' records carry.

## How we would know it was wrong

A reviewer needs the share below a size to judge D-0273, and the quantiles do not bracket it.
