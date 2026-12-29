# D-0576: T3.14a: one line in the decision on train-v1 carries what the ten final curves are read with, and what may change once curves exist

- Date: 2026-12-29T16:24:22Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.14a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0554

## Context

Round 1 of T3.14a (prof-rl, prof-stats) showed that the configuration of the analysis, which is written after the curves exist, could turn rising curves into converged: by naming another old decision, or by its key fallback. A run named as stale was read without a word. Three cases that the protocol foresees (a training made again, an anchor repaired, a mismatch with dev-v1 that has a cause) had no rule. The lead ruled on the four points. No run of train-v1 exists.

## Options considered

Where the choice stands: (a) in the configuration of the analysis, with more checks; (b) in the text of the decision's file, by the run IDs in it (D-0554); (c) in one fixed first line of the decision's choice, which the ledger's hash chain holds, as D-0559 does. The three cases: (d) code for all of them now; (e) stops for all; (f) code for the mismatch with dev-v1, which changes no reading, and stops for the other two, with a rule fixed now.

## Decision

(c) and (f). The program itself looks for the one decision whose choice begins with the line below; the configuration names only stale runs.
CURVES 4.3 | campaign=train-v1 | config=<sha256 of the ten runs' configuration> | index=<sha256 of worlds/index.json> | naive=<run> | oracle=<run>
Under the fallback of 5.4 the last field is hindsight=<run>, and nothing else switches the fallback on. The program stops if no decision or more than one carries such a line, if the one was superseded, if it was filed after the first official training of a final seed, or if a hash or an arm is another. The two sentences stand in the code, for both anchors.
FIXED FOR GOOD once a run of train-v1 exists, in every case below: the windows (last 5 points against the 5 before), the limit of 0.025, that converged takes ten flat curves of ten, both sentences, the seeds, and that every pair with NS counts.
WHAT MAY CHANGE, case by case. (1) A training made again (a recorded bug fix, 4.3 and 7.1, or 10.6): the decision that 7.1 asks for names the bug, the commit, the seeds and what had been seen of any curve. Only this may then change in the program: for the seeds that it names the run after the fix counts, the run before it is listed and not read, and the files of the two groups may differ by that commit alone. (2) An anchor repaired or replaced by the fallback (4.5): on the decision of 4.5, a new line that differs from the old one in the run of that anchor alone, or in its arm if Hari approved the fallback, supersedes it; the reading with the old anchor is printed beside the new one with its status. Where 4.5 has trainings made again too, (1) holds for them. In both cases the program stops until its code is changed. The change is made on constructed runs, red test first, and prof-rl and prof-stats review it, and the integrity-auditor the decision, before the program reads a run of the study again. (3) dev-v1 has another profit than the last checkpoint: the program stops until a decision, reviewed by prof-stats and the integrity-auditor (7.1), begins its choice with
DIFFERS 7.1 | train=<run> | dev=<run> | cause=<words>
The curves of train-v1 then stay in use, and the difference is printed beside them. A bug in frozen code is no such cause; it falls under (1). A pair that dev-v1 lacks, or another version of a world, always stops.

## Why

What is filed before the first training cannot follow from a curve. A line that a program finds by itself leaves the analyst nothing to name, and the ledger is append-only. Case (3) needs no choice between runs, so its code can be written now; the other two depend on which code and which runs are involved, and code written blind for them would be a way around the stop. The words under the fallback stand in the code because 4.5 wants them fixed, and a configuration written later could not be shown to be free of the curves.

## How we would know it was wrong

the decision on train-v1 cannot begin with this line, for example because another program wants its own first line there; or the decision on the fallback fixes other words than the code has, which then has to change before the first training
