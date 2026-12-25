# D-0292: Reproduction in three sets: what changes for T3.10, T4.7a, T6.1a, T3.6, T6.2 and T3.7

- Date: 2026-12-25T14:40:46Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor's words for 10.8 (event 2480) draw the reproduction sample once for each of three sets of official runs, each with its own seed. The old text drew once, after tier1-v1's last run. That run can come from pac-A or pac-B (phase 4), while T3.10 belongs to G3; and nothing replayed a shift-v1 episode, on which H4 rests, because T7.7 only rebuilds tables and figures from filed records. Recorded acceptances cannot be edited (Q-024).

## Options considered

(a) three sets, each with its own seed; (b) one draw as signed, G3 waiting for the policy-as-code arms and no shift episode replayed; (c) say less in the text and change no task.

## Decision

(a), from the moment Hari has approved the amendment's item C5. T3.10's acceptance becomes: 'Set 1 of 10.8 is drawn, rerun from a clean clone and reported as 10.8 says, and is complete.' Two tasks are then added, owner integrity-auditor, reviewer prof-stats, with the same acceptance for their set: T4.7a (set 2, after T3.7 and T4.7, gate G4) and T6.1a (set 3, after T6.1, gate G6). At the freezes of arm:ppo (T3.6) and arm:ppo-ref (T6.2) the integrity-auditor checks that each checkpoint's sha256 is that of a file its training run recorded. T7.7's acceptance stays. Already true today under 10.1, and now written down: T3.7 does not start before every arm of tier1-v1 and llm-v1 is frozen (T4.4 to T4.6) unless Hari releases tier1-v1 by a decision. T3.7 plays pac-A and pac-B with the other arms; if Hari releases it early, T4.7 plays them.

## Why

The random tenth that docs/INTEGRITY.md promises then holds for every campaign whose arms call no model, G3 does not wait for phase 4's reproduction, and H4's runs are checked. The cost is a tenth of shift-v1's CPU time again, about 380 short reruns for each of pac-A and pac-B by the auditor's arithmetic.

## How we would know it was wrong

Hari declines C5's sampling change, or T6.1's projection shows that a tenth of shift-v1 cannot be rerun in the time available.
