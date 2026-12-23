# D-0079: H2 is primary (D-0071 restated with its reasoning corrected)

- Date: 2026-12-23T04:16:45Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0071

## Context

prof-advisor's G1 r1 B2: D-0071's reasoning repeated a misreading of gym-invmgmt Table 4, which the lead, the G1 package and the advisor's own T1.2 review and T1.7 memo shared. MSSP-I, at 95% of oracle, is given the true demand parameters, so it corresponds to our oracle, not our heuristic. The uninformed planner and base-stock arms score 66 and 58, below PPO-Transformer's 75. StoreBench's trained model is a fine-tuned language model, not a PPO policy. So the prior against the trained policy is weaker than D-0071 said.

## Options considered

Keep H2 primary with the reasoning corrected. Return to H1 primary.

## Decision

H2 stays primary and H1 stays a secondary confirmatory family at its own alpha, as in D-0071. The reasoning no longer rests on a prior against PPO. It rests on H2's 120 pairs, matched attempts and store-days, and on H2 anchoring H4, with the prior now genuinely open in both directions.

## Why

The choice never depended on the misread prior; the power and matching arguments stand alone, and the corrected reading makes H2 more informative, not less.

## How we would know it was wrong

The G1 board finds another reason H2 cannot carry the paper, or Hari decides the prompted-model comparison must lead.
