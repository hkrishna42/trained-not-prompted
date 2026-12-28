# D-0427: T2.9c: a tuning attempt, an episode of the prompt guard or a practice episode that is broken off waits and is played on from file, and is lost only if a fixed test shows that it is itself the cause (protocol 4.2, 9.7, 9.8, 10.4)

- Date: 2026-12-28T13:01:20Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

A tuning attempt of an arm that calls a model can lose an episode to its provider twice (prof-rl, event 3972, last point; event 3981). 4.2 says that a crash counts as an attempt. 10.4 speaks of official runs. The rules of D-0248, which D-0264 leaves in force for dev, tune and smoke runs, allow one retry in a run of its own. That spreads an attempt over two runs, which the code of the keep rule refuses, and no text says what a second failure means. The same gap is in the guard of 9.5, in the practice episodes and reflection calls of 9.7 and in the calls of 9.8. Whoever decides it when it happens has the dev scores of earlier attempts on file. A lost attempt weakens the arm that calls the model, and that favours our own learning arm in H1.

## Options considered

What a broken-off attempt counts as: (a) a crash; (b) it is played again from day 0 until it has a result, under a limit of tries or money, and is a crash past the limit; (c) it waits and goes on from file, however often it fails. What ends the wait: (d) nothing; (e) a number of failures; (f) one fixed test which shows that the request is itself the cause, and beside it only a model that is no longer served or a cap that Hari does not raise, which is a deviation. The test: (g) beside the request of the kept version for the same day; (h) beside the last request that the model answered; made (i) once or (j) twice, a day apart. How a further run holds the episodes: (k) one run holds them all, the finished ones from file; (l) a run of its own for each broken episode, as D-0248 has it. Arms that call no model: (m) the same rule, run again from the beginning; (n) left as it is

## Decision

(c), (f), (h), (j), (k) and (m). Once the text is in force this takes the place of rules 2 to 5 of D-0248 for tuning attempts, for the guard of 9.5 and for practice. Rule 1 (a finished episode stands), rule 6 (no score is a reason to play or to drop) and the rule on the cap stay, and for other dev and smoke runs all of D-0248 stays. The configurations of sft-small keep the rule of the memo of T5.1. The blocks are item U5 of docs/review_responses/T2.9c-supplement.md. They come into force with the next change of the text after the supplement of T2.9b, once the reviews have passed and a decision has lifted the freeze.

## Why

(a) takes attempts only from arms that call a model: it leans towards H1, against C3.2 for policy-as-code and against C3.1 for practice, and three outages in a row would end a loop. (b) draws days anew that somebody has seen, costs up to an episode for each try and ends in (a) past its limit. (c) has no lean that I can name. It costs calendar time and the failed tries: no answered day is asked again, so the answered calls stay within the projection of 9.6, and the tenth that 9.6 leaves free has to carry the rest. (d) could wait for ever on a request that the provider rejects, such as a limit on output tokens that it does not allow, because 9.4 counts every HTTP error as a transport error. (e) would bring (a) back. (f) reads no score and leaves nothing to choose. (h) instead of (g), because the last answered request is usually that of the day before from the same attempt, so that the two differ in little; it also exists for attempt 0, for practice and for the calls of 9.8. (j), because the test can cost a rival of ours an attempt, and a provider can fail for one kind of request and for some hours only. (k) keeps an attempt one run, as 4.2 and the code of the keep rule have it. (m), because a rule for the model arms alone would treat the classical arms worse. By a stricter measure of the integrity-auditor (event 2937) the item may be for Hari to approve. So it has a record of its own and can wait without the others.

## How we would know it was wrong

an attempt waits so long that the arms cannot be frozen before T3.7 and Hari has to release tier1-v1 for that reason (10.1); the failed tries take more than the tenth that 9.6 leaves free; the test calls an attempt a crash although the provider was at fault; or the runner cannot play a finished episode of a tuning run from its call log to the last day
