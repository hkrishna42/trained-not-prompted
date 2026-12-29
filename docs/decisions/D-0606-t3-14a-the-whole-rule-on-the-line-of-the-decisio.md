# D-0606: T3.14a: the whole rule on the line of the decision on train-v1: when it closes, what the program checks, and what a repair may change once a curve exists

- Date: 2026-12-29T18:15:11Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.14a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0576

## Context

Round 2 of T3.14a. Both reviewers sign the two sentences. Both show that a ppo training with a final seed of kind dev or smoke gives a curve while the line can still be changed, since D-0598 closed the time only with an official training. prof-rl also shows that D-0576 has no rule for a fault that touches both anchors, nor for a repair after which the configuration or the index is another (4.5, 10.6). The ledger holds no ppo training with a seed from 100 to 109, of any kind. The lead ruled on both points.

## Options considered

Closing time: (a) the first official training of a final seed (D-0598), with a note that forbids others; (b) the first training of a final seed of any kind, however it ended, which is what 7.1 counts as a start. A repair: (c) one anchor alone may change (D-0576); (d) every field that the repair's decision names, one by one with its reason. Another index: (e) always means the ten trainings again; (f) means them again unless every train and dev world in the two indexes is the same.

## Decision

(b), (d) and (f). This decision holds the whole rule. It supersedes D-0576, and D-0598 with it, which was made on D-0576.
THE LINE. The choice of the decision on train-v1 begins with
CURVES 4.3 | campaign=train-v1 | config=<sha256 of the trainings' configuration> | index=<sha256 of worlds/index.json> | naive=<run> | oracle=<run>
with hindsight=<run> as the last field under the fallback of 5.4, which nothing else switches on. The program finds the line in the ledger. The configuration of the analysis names stale runs and nothing else.
WHEN IT CLOSES. With the start of the first training of ppo with a seed from 100 to 109, of any kind and however it ended. The line has to be on the ledger before that. Until then a decision that supersedes its own can correct it, and the program prints which decision replaced which, with each field that changed, old and new. Exactly one line has to be in force at that moment. A line filed or superseded later stops the program.
THE CHECK. --check-line says before the first training that the line holds, or the first thing that is wrong: the form, one line in force, the hash of the configuration, that the configuration trains on all train worlds of the index and plays its curve on all its dev worlds with the seeds 1000 to 1004, the hash of the index, and that both anchors are finished official runs of their arms on every dev pair, with the files that the ledger has, and with a proven bound in every episode of hindsight.
FIXED FOR GOOD once a training with a final seed exists, in every case below: the windows (last 5 points against the 5 before), the limit of 0.025, that converged takes ten flat curves of ten, both sentences with their words under the fallback, the seeds, and that every pair with NS counts.
WHAT A REPAIR MAY CHANGE. The program stops in cases 1 and 2 until its code is changed. The change is made on constructed runs, red test first, and is reviewed by prof-rl and prof-stats, and the repair's decision by the integrity-auditor too, before the program reads a run of the study again.
(1) Trainings made again (a recorded bug fix, 4.3 and 7.1; or 10.6). The decision that 7.1 asks for names the bug, the commit, the seeds it affects and how that was shown, and what had been seen of any curve. For these seeds the run after the fix counts; the run before it is listed with the reason and not read. The files of the two groups may differ by that commit alone.
(2) A repair that touches the line (4.5, 10.6, or the fallback with Hari's approval). A new line supersedes the old one. It may differ only in the fields that the repair's decision names one by one, each with the reason why the fault touches it: naive, oracle, both, the change of oracle to hindsight, config, index. A field that is not named stays. Another config means that all ten trainings are made again, and case 1 holds for all ten seeds; the new line is then on the ledger before the first of them. Another index means the same, unless every train and dev world has the same path and sha256 in both indexes: then only sealed worlds were repaired, 7.1 gives no reason to train again, and the trainings stand. The old reading, where one exists, is printed beside the new one with its status.
(3) dev-v1 has another profit than the last checkpoint. The program stops until a decision, reviewed by prof-stats and the integrity-auditor (7.1), begins its choice with
DIFFERS 7.1 | train=<run> | dev=<run> | cause=<words>
The curves of train-v1 then stay in use, and the difference is printed beside them. A bug in frozen code is no such cause; it falls under (1). A pair that dev-v1 lacks, or another version of a world, always stops.

## Why

A training with a final seed shows the same curve whatever its kind is called, and a seed from 100 to 109 has no lawful use but the final policy (4.3, 7.1), so (b) costs nothing. What a repair may change is fixed before any curve exists, field by field, so that nobody chooses among fields after seeing one. (f) keeps the rule inside 7.1, by which a finished training is made again only for a bug that touched it or under 10.6.

## How we would know it was wrong

a repair touches something that the line does not hold, such as the seeds or the number of checkpoints; or the harness makes a training with a final seed necessary before the decision on train-v1 can be filed
