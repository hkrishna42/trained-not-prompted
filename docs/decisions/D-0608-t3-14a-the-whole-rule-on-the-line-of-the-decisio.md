# D-0608: T3.14a: the whole rule on the line of the decision on train-v1, with every run of the trainer under any name, and no exception for another index

- Date: 2026-12-29T18:51:51Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.14a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0606

## Context

Round 3 of T3.14a; both reviewers pass it and name the same two points. The trainer never compares its arm with the ledger's, so a training of a final seed filed as smoke or ppo-ref, or with HARNESS_SEED set in its command, showed the curve, closed nothing and was missing from the starts. And D-0606 let trainings stand after another index if only sealed worlds had changed, which clashes with 10.6, with the freeze open-worlds and with T0.11's rule that no run stands after a changed world. The ledger holds 18 runs of experiments.ppo.run, all with seeds 0 to 2, and 11 more runs filed as ppo without a seed. None is a training of a final seed under the rule below. The lead ruled on both points.

## Options considered

Which runs count: (a) those filed as ppo (D-0606); (b) those whose command runs the trainer, whatever they are filed as; (c) both. The seed: (d) the record's alone; (e) also the one that the command sets. Another index: (f) the trainings stand if the train and dev worlds are the same (D-0606); (g) always the ten trainings again.

## Decision

(c), (e) and (g). This decision holds the whole rule and supersedes D-0606, and with it D-0576 and D-0598.
THE LINE. The choice of the decision on train-v1 begins with
CURVES 4.3 | campaign=train-v1 | config=<sha256 of the trainings' configuration> | index=<sha256 of worlds/index.json> | naive=<run> | oracle=<run>
with hindsight=<run> as the last field under the fallback of 5.4, which nothing else switches on. The program finds the line in the ledger. The configuration of the analysis names stale runs and nothing else.
A TRAINING OF A FINAL SEED is a run on the ledger, of any kind and however it ended, whose command names experiments.ppo.run or experiments/ppo/run.py, whatever arm it is filed as; or that is filed as ppo and does not run the evaluator. Its seeds are the one in its record and, if its command names HARNESS_SEED, every number from 100 to 109 in the command. One of them has to be from 100 to 109. Each such run is a start of each of these seeds (7.1). A completed official one that is not filed as ppo stops the program.
WHEN THE LINE CLOSES. With the start of the first training of a final seed. The line has to be on the ledger before that. Until then a decision that supersedes its own can correct it, and the program prints which decision replaced which, with each field that changed, old and new. Exactly one line has to be in force at that moment. A line filed or superseded later stops the program.
WHAT THE LEDGER CANNOT SHOW. A trainer started by a script of another name under another arm, or a run that never reached the ledger. The reviewer of the decision on train-v1 searches the commands on the ledger for the seeds 100 to 109, and shows the search.
THE CHECK. --check-line says before the first training that the line holds, or the first thing that is wrong: the form, one line in force, the hash of the configuration, that the configuration trains on all train worlds of the index and plays its curve on all its dev worlds with the seeds 1000 to 1004, the hash of the index, and that both anchors are finished official runs of their arms on every dev pair, with the files that the ledger has, and with a proven bound in every episode of hindsight.
FIXED FOR GOOD once a training of a final seed exists, in every case below: the windows (last 5 points against the 5 before), the limit of 0.025, that converged takes ten flat curves of ten, both sentences with their words under the fallback, the seeds, and that every pair with NS counts.
WHAT A REPAIR MAY CHANGE. The program stops in cases 1 and 2 until its code is changed. The change is made on constructed runs, red test first, and is reviewed by prof-rl and prof-stats, and the repair's decision by the integrity-auditor too, before the program reads a run of the study again.
(1) Trainings made again (a recorded bug fix, 4.3 and 7.1; or 10.6, which has every official run made again). The decision that 7.1 asks for names the bug, the commit, the seeds it affects and how that was shown, and what had been seen of any curve. For these seeds the run after the fix counts; the run before it is listed with the reason and not read. The files of the two groups may differ by that commit alone.
(2) A repair that touches the line (4.5, 10.6, or the fallback with Hari's approval). A new line supersedes the old one. It may differ only in the fields that the repair's decision names one by one, each with the reason why the fault touches it: naive, oracle, both, the change of oracle to hindsight, config, index. A field that is not named stays. Another config or another index means that all ten trainings are made again, without exception, and case 1 holds for all ten seeds; the new line is then on the ledger before the first of them. The old reading, where one exists, is printed beside the new one with its status.
(3) dev-v1 has another profit than the last checkpoint. The program stops until a decision, reviewed by prof-stats and the integrity-auditor (7.1), begins its choice with
DIFFERS 7.1 | train=<run> | dev=<run> | cause=<words>
The curves of train-v1 then stay in use, and the difference is printed beside them. A bug in frozen code is no such cause; it falls under (1). A pair that dev-v1 lacks, or another version of a world, always stops.

## Why

A training shows the curve of its seed whatever it is filed as, and smoke is what this lab files its smoke runs under, so the wrong name can be given in good faith. ppo-ref has the seeds 200 to 202, so no lawful run is lost. Runs filed as ppo stay in under any command, so nothing that closed the line before leaves it open now. (g) follows the frozen protocol, which no decision can set aside; its price is ten trainings again after a repair of sealed worlds.

## How we would know it was wrong

a lawful run is caught: one that names the trainer and a final seed without training it; or a repair touches something that the line does not hold
