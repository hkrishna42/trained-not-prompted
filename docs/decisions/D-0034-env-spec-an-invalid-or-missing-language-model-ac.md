# D-0034: env spec: an invalid or missing language-model action for a SKU becomes 'order zero, keep yesterday's price' (pending T1.5)

- Date: 2026-12-23T02:20:13Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol section 9 says invalid language-model actions use the fallback in docs/env_spec.md; protocol section 12 lists the fallback as an item still open. The spec must define what the environment receives when the wrapper cannot parse a SKU's action.

## Options considered

(a) order zero cases and keep yesterday's price for that SKU; (b) the naive arm's action for that SKU (list price, replace yesterday's sales); (c) repeat yesterday's whole action; (d) re-prompt the model before falling back

## Decision

(a), per SKU. A value that parses but lies outside a bound is clipped by the same rule as an RL action (docs/env_spec.md section 6), not treated as invalid. Every fallback and every clip is counted and reported (protocol section 5 counts invalid actions).

## Why

(b) and (c) give a failing model a working policy for free; that can score better than its own decisions and hides the failure. (a) is what happens when a manager places no order, uses no information beyond the observation, and is identical for every model. (d) is a context-policy question for T4.2 and T1.5 that changes cost; it can be added before (a) without changing it.

## How we would know it was wrong

T1.5 fixes a different fallback (then T1.5 wins and this is superseded); or the cost pilot (T4.3) shows invalid-action rates high enough that the fallback rather than the model drives a model's score.
