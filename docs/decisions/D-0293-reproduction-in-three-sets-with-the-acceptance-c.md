# D-0293: Reproduction in three sets, with the acceptance corrected: what changes for T3.10, T4.7a, T6.1a, T3.6, T6.2 and T3.7

- Date: 2026-12-25T14:45:47Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0292

## Context

D-0292 gave T3.10, T4.7a and T6.1a the acceptance that their set 'is complete'. In 10.8 a set was complete as soon as its episodes had been played, so the acceptance was met before anything was rerun (found by protocol-author). prof-stats' final text (event 2485) says that a set is closed, and that its reproduction is complete after the reruns.

## Options considered

(a) keep D-0292; (b) correct the acceptance and keep the rest of D-0292.

## Decision

(b), from the moment Hari has approved the amendment's item C5. T3.10's acceptance becomes: 'Set 1 of 10.8 is closed and drawn from, its drawn runs are rerun from a clean clone and reported as 10.8 says, and its reproduction is complete as 10.8 defines it.' Two tasks are then added, owner integrity-auditor, reviewer prof-stats, with the same acceptance for their set: T4.7a (set 2, after T3.7 and T4.7, gate G4) and T6.1a (set 3, after T6.1, gate G6). Their briefs say that the auditor makes a smoke run after the closing note if no other run is due. At the freezes of arm:ppo (T3.6) and arm:ppo-ref (T6.2) the integrity-auditor checks that each checkpoint's sha256 is that of a file its training run recorded, whether or not Hari approves the sets. T7.7's acceptance stays. Already true under 10.1: T3.7 does not start before every arm of tier1-v1 and llm-v1 is frozen (T4.4 to T4.6) unless Hari releases tier1-v1 by a decision. T3.7 plays pac-A and pac-B with the other arms; if Hari releases it early, T4.7 plays them. If Hari declines the sets, T3.10 keeps its recorded acceptance and the two tasks are not added.

## Why

An acceptance that is met before the work starts checks nothing. The reasons for the three sets are those of D-0292.

## How we would know it was wrong

Hari declines C5's sampling change, or T6.1's projection shows that a tenth of shift-v1 cannot be rerun in the time available.
