# D-0059: Protocol normaliser v2: the model-oracle is a reference policy, not a bound; the normaliser never changes after T3.3; small gaps listed; hindsight reports the solver's proven bound; no cash floor unchanged

- Date: 2026-12-23T03:01:37Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0038

## Context

T1.5 r1: prof-rl question 2 (what if the oracle is beaten on most dev pairs); prof-stats m4 (noisy small D(w,s)). env_spec r1 P4 and D-0046: on full-size worlds the model-oracle is a policy, not a bound; hindsight's reported value must be a proven bound.

## Options considered

Change normaliser if the oracle is often beaten; keep it and report. Small gaps: ignore; drop; list.

## Decision

Everything in D-0038 stands, including no cash floor. Added: the model-oracle is called a reference policy (knows true parameters, t and T, not shocks) and its value is never called a bound; NS above 1 is possible without a bug; once T3.3 records the normaliser it never changes, and an oracle beaten on many pairs is reported as a finding with NS_h beside it; pairs with D(w,s) below 0.1 times the world's median D are listed and kept; hindsight's reported value is the solver's proven optimum or dual bound.

## Why

Changing the normaliser after scores exist would read them, which the rule forbids. Listing small gaps shows their influence without a choice about dropping them.

## How we would know it was wrong

T3.3 cannot produce a proven hindsight bound for full-size worlds (then NS_h is not reported and the paper says so).
