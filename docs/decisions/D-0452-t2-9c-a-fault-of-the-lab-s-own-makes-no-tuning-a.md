# D-0452: T2.9c: a fault of the lab's own makes no tuning attempt a crash: the line runs at what an attempt may change, and the attempt is run again before its loop goes on (protocol 4.2; takes the place of D-0447)

- Date: 2026-12-28T14:46:25Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0447

## Context

Protocol 4.2 says that a crash counts as an attempt, no matter whose code broke. A prompt has 8 attempts and a file without code, so a break in our runner, client or command costs it a try for nothing that it did, and that leans towards H1. The lab-autoresearch skill goes the other way for small errors ('Fix a typo and rerun if it is trivial'), so two readers would count differently, with the scores of earlier attempts on file. The lead asked for the rule (event 4184, point 4), and D-0447 set it down earlier today. Reading it in the placed text I found three weak places. (1) It drew the line at the code of this repository, which leaves a wrong setting and a fault of an installed package open to dispute. (2) It sent each attempt whose fault is found late to the end of the loop. If attempts 5, 6 and 7 all break on one fault of ours, which also ends the loop by 4.2, attempt 7 would be run again at once and 5 and 6 after all the others. (3) It called every error in the arm's own file a crash, while by 9.4 an exception of a policy file on a day is a fallback day (event 4218). No world of the study exists and no arm has a score.

## Options considered

The line: (a) the code of this repository, as D-0447; (b) what an attempt may change by 4.2 and 9.5, which is the arm's one file, and for a prompt its call parameters; all else that the run used is the lab's, settings, files and installed packages included. A fault that is found late: (c) at the end of the loop, as D-0447; (d) before any further attempt of the loop starts, several in the order of their numbers, up to the arm's freeze; (e) it stays a crash. A fault of ours that ended no run but can change a score: (f) say nothing; (g) the attempts behind it are stale by 10.6, as after a fault that ended a run. Who decides: (h) whoever runs the loop; (i) a decision that names the fault and its repair, reviewed by prof-rl before the attempt is run again.

## Decision

(b), (d), (g) and (i), for every arm of 4.2's table, the prompts' guard, practice and the calls of 9.7 and 9.8. A crash that comes from an error in what an attempt may change counts, however small the error is. The rule holds also if only this attempt meets the fault, and a loop that had stopped for such crashes goes on. The attempt is run again under its number and with the same file, and is judged against the version kept by then. What a model had answered stands up to the first day whose prompt the repair changes. The decision says when the fault was found and what had been seen of the attempt's scores. After the arm's freeze the attempt stays a crash, and before each freeze the integrity-auditor reads the cause of every crash of the loop. Official runs keep 7.1, 9.4 and 10.4. The words are item U13 of docs/review_responses/T2.9c-supplement.md. They come into force only with Hari's approval.

## Why

No arm should lose a try to us, and nobody should settle alone, with scores on file, whose fault it was. (b) is a line that the text draws already, so it leaves no third kind of fault. With (d) one rule serves a fault that is seen at once, one that is found late and one that hits several attempts, and whoever writes the next attempt knows the result, as without the fault. With (f) whoever has the scores on file would settle whether a loop begins again, because 10.6 speaks of the simulator and 4.5 of the reference arms alone. It works mostly against our own method, because a prompt's file has no code that could break. But it gives a try back to any arm, ppo included, and a rival can then meet a version of ppo that today's rule would have cost us. So it leans on H1 to H5, and by the measure of events 4181 and 4184 it is Hari's.

## How we would know it was wrong

An error of an arm's own file passes as the lab's; or the tries given back go mostly to ppo, which the budgets table shows for each arm; or a decision comes long after the fault was found, while the loop went on; or a repair changes scores of attempts that go on counting as they were judged.
