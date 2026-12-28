# D-0524: Who builds what of the rules on broken-off tuning runs, and in which order

- Date: 2026-12-28T21:05:29Z
- Actor: lead
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

llm-engineer read protocol v1.11.0 against T3.5b's code (event 4789). Nothing is to change before T3.5b's runs, but six rules of the text stand in no task's acceptance or in two, and T4.2e, T4.4b and T4.6a change the same functions of the runner without an order.

## Options considered

(a) leave it to the briefs; (b) write each rule into the one task that builds it, and order the three; (c) one large task for all

## Decision

(b). T4.2e builds everything that the runner and the client need for days on file in tuning, guard and practice runs, for a second served name and for a repair of the lab's own fault. T4.4b and T4.6a depend on T4.2e and use it. T4.4 holds the test of whether a request is itself the cause. T4.5 holds the reflection that waits. T6.2 holds the double play of ppo-ref, and T4.4 does not freeze evaluate.py before it is settled how such a checkpoint is named.

## Why

A rule that two tasks claim is built twice or not at all, and one that no task claims is found when a paid run breaks off. Every change only adds a condition.

## How we would know it was wrong

a rule of 10.10's rows T4.4 to T4.6 or T6.2 is still in no acceptance when T4.2e starts
