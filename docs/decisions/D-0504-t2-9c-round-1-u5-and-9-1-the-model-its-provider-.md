# D-0504: T2.9c round 1, U5 and 9.1: the model, its provider and the two names of their replies are fixed by the decision of T4.3, a reply under another name is never used, and an error of our account is never an attempt of a rival

- Date: 2026-12-28T17:50:01Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1, prof-rl (event 4568). By the first words of U5.2 every reply that a call log holds stands, so a policy file or a playbook written by the wrong model could be kept and frozen. 9.1 freezes model and provider at T4.4, after all attempts, and by D-0243 nothing is compared while a configuration names no served model, so the text has no answer from attempt 0 on. And the fixed test on a request calls an attempt a crash when our account refuses it, for instance with error 402. No model has been called in this study.

## Options considered

(a) The decision of T4.3 names the ID, the provider and the two names of the replies for each model; the configuration of every arm for which a model is called carries them from attempt 0 on; a reply under another name is logged, never used, never shown to a model, and the call is made again; an error that speaks of the account is a fault of the lab. (b) Compare from T4.4 on, as today, and look at the logs of the attempts afterwards. (c) Count a reply of another model as a crash.

## Decision

(a). Beside it: the decision that makes an attempt a crash by the fixed test is reviewed by prof-rl; a rate limit that passes by itself is an outage (my clause); the third failed run, and not the second, makes an attempt a crash; a second name can be added only by a decision that shows from the documents of the provider that it is the same model; any other change of the names is a deviation. It completes D-0427 and D-0243.

## Why

With (b) a file of the wrong model would be found when the loop is over, and somebody would decide with its scores on file whether it stays. (c) takes a try from a rival for something that it did not do. T4.3 is the first run that sees the names, and no attempt comes before it. The names lean nowhere that can be foreseen, but they belong to U5, which is his as a whole (events 4181, 4184).

## How we would know it was wrong

a provider gives the same model under changing names, so that the rule stops runs without a cause; or the pilot of T4.3 shows no served name; or an error of the account cannot be told from one of the request.
