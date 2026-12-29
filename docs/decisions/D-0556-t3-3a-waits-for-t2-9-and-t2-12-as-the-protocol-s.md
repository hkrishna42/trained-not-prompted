# D-0556: T3.3a waits for T2.9 and T2.12, as the protocol says

- Date: 2026-12-29T14:26:52Z
- Actor: lead
- Session: S-0445
- Task: T3.3a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.10's row of T3.3a and the order in 10.10 put the pilot after T2.12 and T2.9, and 4.7 lets no pilot and no tuning loop start before the end-game probe has passed. The task list named neither as a dependency of T3.3a, so ./h showed it as ready, and the lead's handovers and messages said that the pilot can start with Hari's signature on D-0538.

## Options considered

(a) add both dependencies; (b) leave the list and rely on the brief

## Decision

(a) T3.3a depends on T2.9 and T2.12 too. What Hari's signature on D-0538 lets start is T2.8's ladder, the realism report T2.10 and, after them, T2.9. The pilot comes after G2's freeze.

## Why

The protocol governs the task texts (D-0081). A pilot on a store whose end value may still change would have to be played again, and its figures would have been seen.

## How we would know it was wrong

the protocol's order is changed by an amendment
