# D-0366: How a figure gets into the paper that does not come from the test or shift worlds: official runs in four campaigns, each listed and reviewed before its first run

- Date: 2026-12-28T05:44:07Z
- Actor: lead
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

docs/INTEGRITY.md lets a number into the paper only from an analysis of official runs, and the harness refuses every other (C7). The signed protocol plays only test and shift worlds in official runs, and yet has the paper print many figures from dev worlds, from training, from tuning and from the calibration. None of them could have been printed (integrity-auditor, event 3172, which led to Q-041). The exact old and new text of each passage, with the reason, the expected effect and a table of every figure, is X8 in docs/review_responses/T2.9b-amendment-draft.md at 1920f860bf6223ddd69ebf8650c2b692ba2a0a7a, in the words of events 3180, 3182, 3186, 3187, 3225 and 3226. It has passed prof-stats and the integrity-auditor, and prof-rl for the training runs (events 3258, 3256 and 3255; prof-or's 3259 for the reference arms, 8.9, 4.10 and T2.9's probe). Hari's approval is ledger event 3466. No official run exists, no arm has a score on a dev, test or shift world, and no M5 sales or price value has been read. T2.9b's acceptance names X1 to X6. D-0327 reads it as X1 to X7, and this record reads it as X1 to X9.

## Options considered

(a) Leave the text as it is: the paper prints none of these figures. (b) Let an analysis of dev runs back a figure, with a label: a change of the harness for every figure. (c) Official runs on dev or train worlds, or on none, made once after T2.12 in four named campaigns, each listed beforehand by a reviewed decision; the four together hold all work that can be repeated. (d) As (c), but each decision chooses which work is repeated.

## Decision

(c), word for word as in the draft: pilot-v1, dev-v1, train-v1 and calibration-v1, with a label beside each figure. Left out are only paid model calls, a machine rented for the repeat alone and attempts that a tuning loop refused. What rests on tuning that nobody repeats prints no number until Hari answers Q-041, and the paper names the runs and the decision.

## Why

The harness allows such runs already, and its check stays as strict as it is. (b) would weaken the rule for every figure, so it is asked only for what cannot be repeated (Q-041). Under (d) a figure could be left out after it was seen (integrity-auditor, report r5 on T2.9b, B5). No test on test or shift worlds changes.

## How we would know it was wrong

A figure that the protocol prints stands in no campaign's list and has no reason beside it; a campaign is made a second time because of a figure; or a repeated run does not give the same files on this machine and no cause is found.
