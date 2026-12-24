# D-0176: The S8 check names its three causes: a short held_input_days in a PPO S8 episode is a simulator bug under 10.6 in full when the observation is at fault (every official run redone, tuning under the faulty version stale, as 10.6 says), and otherwise a fault of the feature map's mapping or the runner, reported with S8 as a deviation, with S8's comparisons those of the frozen arm. Each cause has its own fixed sentence (prof-or, prof-stats m2, integrity-auditor question 2, G1 r10)

- Date: 2026-12-24T05:18:07Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

G1 r10. 4.3's S8 check says that a short held_input_days in S8 means pricing_regime failed to show in the observation, a simulator bug under 10.6, and its fixed sentence says 'S8 was rerun after the fix'. But 10.6 redoes every official run and marks tuning made under the faulty version stale, with no carve-out for S8 (prof-stats m2, auditor question 2). The held-input rule also names the feature map's mapping and the runner as places a fault can lie (prof-or). T2.3d's test checks only the observation, so if it passes and S8 still comes up short, the cause is the mapping or the runner, in the PPO arm or in experiments/evaluate.py, not the simulator. No official run exists.

## Options considered

(a) route by cause: the observation to 10.6 in full, with a sentence that reports every official run redone; the mapping or the runner to a deviation reported with S8, the frozen arm's comparisons standing, as the tier1-v1 branch of the held-input rule already treats such a fault; (b) a decision now scoping a 10.6 rerun to S8 alone; (c) leave the check as it is

## Decision

(a). If T2.3d's direct test, or a check of S8's recorded observations, shows the observation at fault, 10.6 applies in full. The sentence is: 'In <n> of S8's episodes the observation did not show the constrained regime on every day; the simulator was fixed under 10.6 and every official run was redone (<decision>).' Otherwise the fault is in the feature map's mapping or the runner. It is fixed under the recorded-bug-fix rule, reported with S8, listed as a deviation, and S8's comparisons stay those of the frozen arm. The sentence is: 'In <n> of PPO's S8 episodes the held regime input did not register the constrained regime on every day, through a fault in <the feature map | the runner>; S8's comparisons are those of the frozen arm (<decision>).'

## Why

(a) makes the fixed sentences say what the governing rule makes happen, and puts each fault where its fix lives. (b) would carve out 10.6 for one fault before anyone knows its reach; 10.6's blanket rerun is the lab's general rule for simulator bugs and needs no exception. (c) names one cause where there are three, and its sentence understates 10.6.

## How we would know it was wrong

An S8 fault is reported with a sentence that does not match what was redone; or a simulator fault in S8 is handled without 10.6's full rerun and no decision says why.
