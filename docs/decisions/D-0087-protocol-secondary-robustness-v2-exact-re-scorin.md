# D-0087: Protocol secondary robustness v2: exact re-scoring of tier1-v1 at the lost-sale penalty's range end and at leftover stock below cost (S12), replacing their decline

- Date: 2026-12-23T04:29:22Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0060

## Context

G1 r1, prof-or M4: at evaluation arms receive no reward (env_spec 14.5), and pi_L (P44) and v_T (P46) enter only the score, so a frozen arm's trajectory is identical at any value. Re-scoring tier1-v1's recorded episodes is exact and costs no runs, so declining it bought nothing. The stockout goodwill cost is the first parameter a practitioner questions (env_spec L2). env_spec response P6.

## Options considered

Keep declining P44 and P46; register exact re-scoring at their range ends; re-run the arms with the new reward.

## Decision

Everything in D-0060 stands except the decline of P44 and P46. S12 re-scores every tier1-v1 episode, anchors included, from its recorded lost units and end stock (env_spec 14.3) at pi_L = 0.5 and at v_T = 0.5, with no new runs, and reports J, NS and H2's comparisons under each. The anchors are re-scored, not re-planned, and the paper says the oracle no longer plans for the score it is judged by; NS_h is not reported under S12, since hindsight is not a bound for a score it did not optimise. P43 and the lower ends of the cost ranges stay declined.

## Why

An exact re-scoring answers 'what if lost sales cost goodwill' at no cost and with no forking path, since the trajectories are fixed. Re-running with a new reward would be a different study.

## How we would know it was wrong

A trained policy's rank changes under S12 (then the paper reports it as a sensitivity of the H2 finding, not as a correction of it).
