# D-0051: env spec: the demand form allows annual seasonality (Fourier terms by department), chosen by T2.4 on the time-split holdout

- Date: 2026-12-23T02:44:13Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r1 M9: section 5 had trend, weekday, events and SNAP, and T2.4 had to stay within that form. A 180-day window crosses seasons, and the protocol's 28-day gaps are justified by season. Seasonality favours arms that adapt over stationary base-stock, so leaving it out could flatter the stationary heuristic.

## Options considered

(a) no seasonal term; (b) K_s harmonics of day-of-year, sin and cos, at department level, K_s in {0, 1, 2} chosen by T2.4 on the time-split holdout; (c) month dummies

## Decision

(b). The regressors (sin and cos of 2 pi k doy / 365.25 for k = 1..K_s, today's) enter the observation, because the date is public knowledge; their coefficients are hidden like every demand parameter. K_s = 0 is allowed if the holdout does not support a seasonal term, and T2.4 records the choice as a decision.

## Why

(a) bakes in a stationarity that the data may contradict and that would favour one class of arm. (c) adds eleven coefficients per department and steps at month boundaries. (b) is smooth, cheap, and lets the data say whether it is needed.

## How we would know it was wrong

The seasonal coefficients are weakly identified within the train years (then K_s = 0 and the paper says so); or the day-of-year regressors let a policy identify windows in a way the no-peek tests flag.
