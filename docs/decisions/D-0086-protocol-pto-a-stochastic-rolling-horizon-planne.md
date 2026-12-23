# D-0086: Protocol pto: a stochastic rolling-horizon planner (sample-average or quantile) with a censoring-aware forecast and joint pricing, not a certainty-equivalent plan

- Date: 2026-12-23T04:23:04Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

G1 r1, prof-or B1: protocol 4.1 and T3.2's acceptance fixed pto as 'online demand estimate feeding a certainty-equivalent rolling plan'. In a lost-sales store with perishables and case packs, a mean-demand plan carries no safety stock; the nearest precedent's strongest causal method was a stochastic programme; pto is one of H2's two comparators, so its weak form would sandbag the primary hypothesis.

## Options considered

(a) keep the CE plan with a written argument and rename it 'certainty-equivalent planner'; (b) redefine pto as a stochastic plan against the forecast distribution, re-solved daily, with censoring-aware forecasts and joint pricing.

## Decision

(b), in protocol 4.9. Objective: expected profit over a horizon of at least book lead time plus book shelf life (lead time plus 14 days for non-perishables). Re-solved daily, with only day 1 applied. Uncertainty by sample-average approximation over forecast scenarios, or an equivalent quantile plan; CE does not qualify even with a safety-stock term. Prices from each SKU's allowed grid planned jointly with orders. A forecast of env_spec 5.1's form, estimated online, treating sold-out days as censored. Observation only. 30 attempts and E store-days. The paper's name is 'a stochastic predict-then-optimise planner'. T3.2's task text to be amended under Q-024; until then the protocol governs (D-0081).

## Why

H2's comparators must be as strong as a practitioner would build. A planner that ignores demand uncertainty in a lost-sales perishable store is the weaker variant lab-integrity warns against, and the tuning loop cannot repair a frozen class.

## How we would know it was wrong

The stochastic plan cannot be solved within the runtime the runner allows per day (then the scenario count or horizon is cut by decision before attempt 0, and the paper says so); or prof-or judges the class still missing a standard element.
