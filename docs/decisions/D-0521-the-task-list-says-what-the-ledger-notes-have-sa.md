# D-0521: The task list says what the ledger notes have said: dependencies and acceptance of thirteen tasks

- Date: 2026-12-28T20:42:57Z
- Actor: lead
- Session: S-0445
- Task: T2.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Until Hari signed the harness patch (event 4716) a task could not be amended (Q-024), so changes to dependencies and acceptance texts stood in ledger notes and briefs only, and ./h task ready listed tasks that must not start.

## Options considered

(a) leave the notes as they are; (b) amend each task by what its notes already say, and nothing more; (c) write new tasks in place of the old ones

## Decision

(b). Dependencies are added, none is taken away: T2.4 on T2.4a, T2.4b, T2.4c, T2.6c, T2.3e, T2.10a; T2.6 on T0.10 and T2.5a; T3.3a on T3.5a, T3.3b, T4.2d, T3.5b, T3.3e; T3.5 on T3.5b, T3.5c; T4.3 on T3.5b; T3.6 on T3.3e, T3.6a; T4.4 on T3.3e, T2.9c, T4.4a, T4.4b; T2.12 on T2.9c, T2.7c; T4.6 on T4.6a. T2.6b gets the text that D-0291 put in force (event 3911). T3.5b, T3.7f, T4.6 and T5.6 keep their text and get one sentence that lists what later events added.

## Why

The list of docs/ops/harness_patch/after_the_signature.md, step 5, with the tasks added since (T3.6a, T4.4a, T4.4b, T2.7c) and T2.5a's own reason. Every change only adds a condition, so no task passes more easily.

## How we would know it was wrong

a task becomes ready before something its notes ask for, or two tasks wait for each other
