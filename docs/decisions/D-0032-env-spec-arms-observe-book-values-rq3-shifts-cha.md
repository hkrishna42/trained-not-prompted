# D-0032: env spec: arms observe book values; RQ3 shifts change only the true values; a shifted world has always been shifted (prehistory included)

- Date: 2026-12-23T02:19:58Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

RQ3 evaluates frozen arms on test worlds with one parameter family moved (protocol section 8: elasticity scale, demand level, lead time, spoilage, unit cost). The lead asked that a learned policy cannot read the shift parameters off the observation. But a store manager does know the unit cost, the supplier's nominal lead time and the shelf life of what he sells, so these cannot simply be left out of the observation.

## Options considered

(a) observe the true values, so the shift is a field at day 0; (b) observe book values, apply the shift to the true values from day 0 only: the day-0 observation is identical to the base world's, but a longer lead time leaves a gap in arrivals at the start and the demand history contradicts the new level; (c) observe book values, and generate the prehistory and initial state under the true values, so the world has always differed from the books and the only evidence is what the store's own history shows (sales, arrival timing, write-offs, ages of stock)

## Decision

(c). Book values (unit cost, lead time, shelf life, holding rate, order fee, case pack, list price, capacity) are observed and are never shifted. True values drive the dynamics and the reward. Unit cost: invisible (enters only profit and cash, neither observed). Elasticity: invisible while prices stay at list (prehistory is at list price). Demand level, lead time and shelf life: visible only through the physical consequences listed in docs/env_spec.md section 11.

## Why

(a) hands the policy the shift as a feature. (b) mixes the shift with a one-off disruption at onset and gives every arm a transient that is not the misspecification RQ3 is about. (c) is the real situation RQ3 models: a store that differs from the simulator the policy was trained in, where a deployed policy sees that store's history and nothing else.

## How we would know it was wrong

A test finds a shift parameter, a true parameter or a function of one as an observation field; or the cost-family observation sequence differs from its base world's under the same seed and actions; or T1.5 or prof-or decide RQ3 should model a change at day 0, in which case (b) supersedes this.
