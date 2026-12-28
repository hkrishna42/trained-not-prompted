# D-0473: T4.3b: how the cost rule of protocol 9.6 counts where the text leaves something open

- Date: 2026-12-28T15:36:50Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.6 lists the parts of the projection and seven cuts, but it does not say what a reflection call costs, what cut 5 does to the prompt guard, what happens to a cut that has nothing to drop, whether a total equal to 90 percent fits, or how many policy-as-code calls an arm makes in the projection. The readings R1 to R9 with the place of each number are in docs/review_responses/T4.3b-expected.md, written before the code (commit cd56a059).

## Options considered

(a) Count each open point the way that makes the projection larger, so that a cut is never missed; (b) count what the text says and nothing more, name every open point and which way it leans; (c) ask for an amendment of 9.6 first.

## Decision

(b). A reflection call counts as one simulated day of model A (R1). The practice arm's days are priced like llm-A's (R2). Cut 5 changes the evaluator from 2 dev episodes to 1 and leaves the guard at 4 episodes per model (R6). A cut that has nothing to drop is passed over: cut 4 without an llm-C, cut 2 without a pac-B (R9). A total equal to 90 percent of what is unspent fits, because 9.6 cuts when the projection exceeds it. Each policy-as-code arm makes 31 calls, iteration 0 and iterations 1 to 30. All 9 attempts and the guard are counted although a loop can end early (R7).

## Why

The rule has to be fixed before any cost or score is known, and the reviewer can check a reading only if it is written down beside the sentence that it reads. (a) would hide the margin inside the count. (c) is not needed to run T4.3: no number in 9.6 changes, and an amendment can still settle a reading before the pilot's costs are put in.

## How we would know it was wrong

The integrity-auditor or the protocol-author reads one of these sentences another way, or the measured cost of T4.3 lands so near a limit that R2, R4 or R5, which lean low, could change the step.
