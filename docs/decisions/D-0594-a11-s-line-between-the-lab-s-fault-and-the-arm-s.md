# D-0594: A11's line between the lab's fault and the arm's own error is the one of 4.2, and how A7, stop 10 and A11 measure a change

- Date: 2026-12-29T17:14:17Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Second looks 5285 to 5288 and the lead's rulings on them. D-0591 (d) had drawn the line at the own files of env_spec 14.5 and what they import, so an error in arms/llm.py or storegym/text.py would have cost a prompted model its episode. 4.2 draws it elsewhere in tuning. The rulings also give one measure for A7.1, A7.2 and A11, what the arm was given, how its answers come about with the calls included, what they did in the store, and limit it to the days with an answer on file for the repair alone. No official run exists.

## Options considered

Whose fault: (a) D-0591 (d); (b) prof-rl's line, ruled by the lead: for an arm that calls a model and for policy-as-code its own files are only what a model wrote and what an attempt may change. The measure in A7.1 and A7.2: (c) for the whole change; (d) on the days with an answer on file, as in A11. Own files in A7.2: (e) as env_spec 14.5 has them; (f) as A11 has them. An episode that such a fault ended and that stays missing: (g) the sentences of 7.1 speak of the arm's own errors; (h) they name a fault of the lab's own

## Decision

(b), which changes D-0591 (d); (d), (f), (h). For the classical arms and ppo the line stays that of D-0591. The test on a train world that A7.2 asks for plays a model's answers from file.

## Why

(b) is the line that tuning has, and Hari is told that it is a choice. With (c) the repair of a request that the provider rejected would change how later answers come about, and A7.1 would then have the whole episode made again whose days A11 lets stand. With (e) stop 10 would refuse the very repairs that (b) allows. (g) would print something untrue. A model does not repeat its answers, so a test with new calls could show nothing.

## How we would know it was wrong

an error that a model or an attempt made is let through as the wrapper's, or the counts by arm show that the line helps one side
