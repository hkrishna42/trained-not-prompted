# D-0578: The cost rule's second use: what the input must state, and what is refused or only shown

- Date: 2026-12-29T16:31:01Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Round 1 of T4.4a: a forgotten arm, a run of another model and a left-out episode moved the step without a word (integrity-auditor 1 to 4, prof-rl's second major finding). The lead ruled that the logs decide where they can and that the rest is shown.

## Options considered

(a) print only, refuse nothing; (b) refuse what a log or the input itself contradicts, demand a statement for the rest and print it; (c) refuse whole episodes in left_out as well

## Decision

(b). New entries: models (IDs, A first), t4_3 (the ID of T4.3's decision), absent (a reason for every arm that is open at T4.3's step and not in the sum); left_out is a list of episode and decision of 10.4, for pairs of the guard and practice episodes only. A whole episode may be left out and is printed with its days and cost.

## Why

The log's model field and the step decide the first cases without judgement. 10.4 leaves a pair out for both prompts, so a whole, paid episode can rightly be out and (c) would stop a correct calculation; (a) leaves the slip to a reader who has to look for it. Wrong if a correct calculation is refused because of one of these entries, or if an auditor finds a stated entry that the printout does not show.

## How we would know it was wrong

Not stated.
