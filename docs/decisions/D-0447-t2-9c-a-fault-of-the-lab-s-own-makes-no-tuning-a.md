# D-0447: T2.9c: a fault of the lab's own makes no tuning attempt a crash; the attempt is run again once prof-rl has reviewed the decision that shows the fault (protocol 4.2)

- Date: 2026-12-28T14:29:48Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Protocol 4.2 says that a crash counts as an attempt, whoever's code broke. A prompt has 8 attempts and a file without code, so a break in our runner, client or command costs it a try for nothing that it did, and that leans towards H1. The lab-autoresearch skill goes the other way for small errors ('Fix a typo and rerun if it is trivial'), so two readers would count differently, and they would do it with the scores of earlier attempts on file. The lead asked for the rule (event 4184, point 4), from the list 'Seen, not changed' of T2.9c's page. No world of the study exists and no arm has a score.

## Options considered

(a) it counts, as today; (b) it is no crash, and whoever runs the loop decides that the fault is ours; (c) it is no crash: a decision names the fault and its repair, prof-rl reviews it, and only then the attempt is run again under its number and with the same file; (d) as (c), but a fault that is found only after a later attempt has started stays a crash.

## Decision

(c), for every arm of 4.2's table, the prompts' guard, practice and the calls of 9.7 and 9.8. The arm's file is the one whose hash attempt 0 has on record; everything else in the repository is the lab's, and so is the command that started the run. An error in the arm's own file, or in a prompt's call parameters, is a crash, however small. The rule holds also if only this attempt meets the fault. What a model had answered stands up to the first day whose prompt the repair changes. If the repair can change a score or a verdict on file, the attempts behind it are stale, as 10.6 has it. If the fault is found late, the attempt is run again at the end of the loop and judged against the version kept by then; after the arm's freeze it stays a crash. Before each freeze the integrity-auditor reads the cause of every crash of the loop. Official runs keep 9.4 and 10.4. The blocks are item U13 of docs/review_responses/T2.9c-supplement.md. They come into force only with Hari's approval.

## Why

No arm should lose a try to us, and nobody should settle alone, with scores on file, whose fault it was. It works mostly against our own method, because a prompt's file has no code that could break. But it gives a try back to any arm, ppo included, and a rival can then meet a version of ppo that today's rule would have cost us. So it leans on H1 to H3 and H5, and by the measure of events 4181 and 4184 it is Hari's. (b) would let the one who sees the scores choose. (d) would keep from a rival a try that is known to have been lost to us; with the file fixed by its hash, the review, and one search of all crashes before every freeze, (c) leaves no choice in the other direction.

## How we would know it was wrong

An error of an arm's own file passes as the lab's; or the tries given back go mostly to ppo, which the budgets table shows for each arm; or a repair changes scores of attempts that go on counting as they were judged.
