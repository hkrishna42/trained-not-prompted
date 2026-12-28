# D-0375: T2.4a: the study's coverages get a standard error by department, and its counterpart with omega held counts the same SKUs

- Date: 2026-12-28T06:45:12Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats read the additions of round 2 and asks for two more figures in the study of 200 simulated sets (event 3587; the lead's order of 28 December). No coverage of the study has a standard error, the failed 82.5 per cent included. And the table of the SKUs that a world draws (drawn_skus, D-0346) has no counterpart with omega held at its true value, so it cannot say how much of their shortfall comes from omega. The study fits every department both ways already. All sales in it are simulated. The figures of the study are known; those of the counterpart and of the standard errors are not.

## Options considered

For the counterpart: (a) the SKUs that the fit labels data or weak, with the estimates of the fit that holds omega (pick). (b) The SKUs that the fit with omega held labels so. (c) No counterpart, and T2.4's report gives no cause. For the standard error: (d) the department as the unit, by the formula of event 3587 (pick). (e) The simulated set of three departments as the unit. (f) None, and T2.4's report calls the figure at the floor of omega rough.

## Decision

(a) and (d), as drawn_skus_with_omega_held, in_departments and coverage95_se in tests/calibration/seldom_t24a.py. Neither has a limit. The criterion of 87 per cent and 1.7 is judged as before, and it has failed. The file says that both were added after the figures were known.

## Why

Under (a) the same SKUs are compared at the same places of the table, so the difference between the two coverages is omega's. Under (b) the groups change with the labels as well. (a) costs no fit, so (c) has no reason. (d): each department is fitted alone, and its SKUs share beta_d and omega. The three departments of a set share nothing that the fit estimates, so (e) would only leave fewer units.

## How we would know it was wrong

The counterpart has other numbers of SKUs than the table, or someone uses one of the new figures as a limit or to judge the criterion again.
