# D-0312: T2.4a: how a fit is searched for, where the rulings leave it open

- Date: 2026-12-27T23:17:14Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

What a fit maximises, the equation for the between-item spread omega and when a fit has converged are ruled (events 2818, 2826 and 2833). The way there is not. On simulated sales harder than the recovery sets, my first search stopped without converging or crept, and in one case it moved omega the wrong way. Those trials are scratch and are cited for no number.

## Options considered

(a) A general optimiser from scipy. (b) Newton steps with exact derivatives and the ruled limits as the aim. (c) The same with a far tighter aim, the ruled limits deciding only at the last iteration, and safeguards for the hard cases.

## Decision

(c). The terms of the count probability are sums over the counts and not differences of log gamma functions, which are all rounding once k is large. Only directions in which the information is negative are repaired. No coefficient moves by more than 10 in a step. omega moves only on a settled fit, by the secant or by doubling the last step, and at most halves at once; where the variances alone exceed the equation's left side it goes up. The search aims at 5e-10 nats and 0.001% of omega, and has 200 iterations. omega is searched up to 1000, and an end there counts as not converged, which is stricter than the words.

## Why

The estimate is then the same to many digits whatever the start, so two people who run the code get the same parameter file. A fit that cannot be found stops the run, as ruled, and does not pass for one that was found.

## How we would know it was wrong

A fit of T2.4 stops without converging, or a start from other values ends at a higher penalised likelihood.
