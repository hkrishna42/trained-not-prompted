# D-0038: Protocol: model-oracle normalises NS (hindsight only if the oracle fails T3.3's checks); no cash floor (adopts D-0033)

- Date: 2026-12-23T02:30:22Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Draft v0 left the normalising bound and the cash floor open. env_spec (T1.6) D-0033 proposes no cash floor, cash unobserved; adopting a floor would put cash in the observation and make the true unit cost inferable, weakening the cost-shift family (env_spec sec. 9, 11).

## Options considered

Normaliser: (a) model-oracle now, hindsight as fallback by a validity-only rule; (b) choose at T3.3 by which bound is tighter on dev; (c) hindsight always. Cash floor: (d) none; (e) a floor with cash observed.

## Decision

(a) and (d). NS per (world, seed) with the model-oracle; if T3.3 cannot deliver a model-oracle that passes its brute-force checks on full-size worlds, hindsight becomes primary; NS_h is reported in every table. D(w,s)<=0 makes NS undefined on that pair for every arm (listed, kept in raw profit). No cash floor: every episode runs 180 days; peak and mean stock value at cost are reported instead, for the working-capital concern (env_spec L18).

## Why

(b) lets a choice be made after dev scores are seen; the rule in (a) reads only validity checks. The model-oracle is what PLAN.md calls 1. A floor would turn the primary metric partly into a survival score, couple days through cash that the baselines do not model, and expose true cost.

## How we would know it was wrong

T3.3 shows the model-oracle is beaten by a learned arm on most dev pairs (it is then not an informative anchor); or prof-or judges unlimited working capital implausible for the store; or a trained policy's peak stock value is far beyond any arm's on dev (red-team T2.9, T3.9).
