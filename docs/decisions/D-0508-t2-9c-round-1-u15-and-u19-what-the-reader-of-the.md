# D-0508: T2.9c round 1, U15 and U19: what the reader of the policy files looks for, what follows from a hit in the kept file, and what the model is told after a reply without a complete file

- Date: 2026-12-28T17:50:34Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Round 1, prof-rl (event 4568). The reading at the freeze looked for a count of days that is compared with a constant; a date, a stock raised step by step, the size of a history and an error raised on purpose pass it. U15 did not say what follows if the kept file acts on the length. After a timeout, a refusal or a cut reply the model was told that its form was wrong. And nothing fixed the time limit, the limit on output and the reasoning setting of the call that writes the file.

## Options considered

For a hit in the kept file: (a) a deviation, the file is frozen and plays, and the paper names it beside C3.2, as 9.7 has it for a playbook; (b) the last kept version without it is frozen; (c) it is only reported. For the reply: (d) one fixed wording for all cases, (e) one of four.

## Decision

(a) and (e). The files are read for anything by which a file does something else from some morning on or lets a quantity grow with the days played, and the playbooks for a rule on a numbered day, on a date or after some number of days. A rule for the first days is no fault. The settings of the call are fixed with the instruction before iteration 0, by one rule for pac-A and pac-B, and take the place of the 600 seconds of 9.4 there. It completes D-0465, D-0483 and D-0468.

## Why

(b) is a choice of a version after the loop, with its scores known, and would lean against pac. (c) says less of a breach of 4.7 than the text says of a playbook. (d) tells a model that was cut off to do again what it did, and three such replies end its loop, against pac in C3.2. It is his because it leans on C3.1 and C3.2.

## How we would know it was wrong

a file finds the length in a way that this reading passes, or the reader calls so many harmless rules a finding that the paper cannot say what they mean.
