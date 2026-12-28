# D-0311: T2.4a: the fitting code is one package outside storegym, on numpy and scipy only, and it is frozen as one folder

- Date: 2026-12-27T23:17:11Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4 runs code that is frozen before its first read of M5 (D-0301). env_spec 5.3 as amended (D-0304) asks for a count model per department with item elasticities shrunk by an estimated spread, a clustered standard error beside it and exact counts of parameters. uv.lock has numpy and scipy, but not statsmodels, pandas or a plotting library. T2.6's generator needs the same rules (reference price, calendar columns, hash order, price bounds) for the worlds.

## Options considered

(a) Inside src/storegym. (b) A package of its own, analysis/calibration, with a penalised-likelihood fit written on numpy and scipy, from which T2.6 imports the rules. (c) Add statsmodels and pandas to the lock and build on their models. (d) Scripts without a package.

## Decision

(b). m5.py reads the files, rules.py holds the rules, model.py the likelihood and its fit, fit.py T2.4's run, worldcheck.py the check before G2, simulate.py and recovery.py the test on simulated sales. The folder is frozen by its path and hash, and every result carries that hash, those of the simulator's modules it imports and that of uv.lock.

## Why

The simulator's freeze should not depend on the fit, nor the fit's on the simulator's. One function per rule, used by the fit and by the worlds, means that they cannot differ. No library in reach fits this model with the ruled spread, so (c) would add two dependencies and still need the same code. The derivatives are checked against finite differences, the counts' probabilities against scipy and storegym's own draw, and the whole against known true values.

## How we would know it was wrong

A recovery run made from main fails a tolerance of commit 4952560 or 4b7cf40, or an independent fit of the same model gives other estimates than rounding explains.
