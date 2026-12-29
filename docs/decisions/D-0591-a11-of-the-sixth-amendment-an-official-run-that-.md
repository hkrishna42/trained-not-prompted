# D-0591: A11 of the sixth amendment: an official run that a fault of the lab's own ended goes on from its days on file

- Date: 2026-12-29T17:01:52Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl (event 5264): 7.1 has no cause word for such a fault, an attempt without its note is never used, and no resolving decision may allow what 7.1 forbids. So the episode can only be called missing, and an arm loses it through our bug. The lead has ruled that a new item is drafted. The runner, the client and the prompt text are among the paths of each model arm's freeze (MODEL_CODE in experiments/evaluate.py), so a repair there gives the arm another tree, and 7.1's stop 10 and check C4 then object. No official run exists.

## Options considered

How it is told: (a) a decision in the place of the note, as in tuning (A2); (b) a new cause word in 7.1's note, which names the decision. Whose fault: (c) every error outside the tuned file; (d) every error outside the arm's own files of env_spec 14.5 and what they import, so that an arm's own bug stays 9.4's programming error. A repair in a frozen file: (e) never; (f) only as section 12 says of a change that cannot wait, with both trees named

## Decision

(b), (d), (f). The cause word is lab-fault, under RETRY 10.4, always with decision=. The decision names the run, the fault, the repair with a test that fails before and passes after it, every official run of any arm that the fault touched, and whether a score or profit of these arms had been read; prof-rl and the integrity-auditor review it and both have to agree, and Hari approves it if one had been read. No day with an answer on file is asked again. A lost or changed file is treated as after any other failure. It does not hold for a run that ended ok, for the simulator or a reference arm, or for a repair that changes what an arm is given or what its answers do in the store. The integrity-auditor searches the session logs for each such run.

## Why

(b) leaves 7.1's machinery whole: one note for one run, the stops, the closing note and the count of causes by arm. (c) would let an arm's own error be called the lab's. (e) would leave the commonest case, a bug in the runner, without a way. Misuse that this has to stand against: a run that goes badly is stopped or called faulty (the days stand, no profit is on file, the logs are searched); the rule is used for our arm and not for a rival (every touched run is named, the count is printed by arm); an arm's own error is relabelled (the place of the error decides, shown by the test).

## How we would know it was wrong

a lab-fault is accepted for an error that lies in an arm's own files, the counts by arm show that it helped ppo and not the rivals, or a frozen runner has to be repaired and Hari has approved no harness that lets the finished runs stand
