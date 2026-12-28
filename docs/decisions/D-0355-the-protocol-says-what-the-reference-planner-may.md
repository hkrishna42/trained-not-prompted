# D-0355: the protocol says what the reference planner may play, under event 2427's four conditions; that the planner is final; and what follows if a reference arm is found faulty. It changes D-0085 in one point: the normaliser may change after a validity failure, never once an official run on test or shift worlds exists.

- Date: 2026-12-28T05:43:35Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item B2 of the amendment after G1. **Sections:** protocol 4.5, 5.4, 5.6, 7.1 and 10.8 (in C5.1 and C5.3), 7.6, 8.4 (two sentences, in A2.2), 8.9, 10.6, 11.1, 11.2, 13.1, 13.2, 13.4, 13.5, 15. env_spec does not change. **Approval: Hari** (normaliser). **Review:** prof-or, prof-rl, prof-stats. **Round 3:** all three asked for changes of wording. D-0296 says whose words stand where. Events 2543 and 2545 give the rule for a faulty yardstick; they replace the words of event 2535. **Round 4:** all three passed it. The small points they left are in the text, and so are the sentences of events 2555 to 2559. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item B2. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

leave "a strong planner" as signed; or state it, with the shares and a fixed sentence. For a faulty planner: 10.6 with no exception; keep the other arms' runs; or the rule of events 2535, 2543 and 2545. The planner itself is not reopened: D-0288 and D-0295 stand, cited.

## Decision

state it, with that rule. The text of the item enters the frozen documents word for word.

## Why

two candidates are the same kind of rule as an arm we compare, and a reader must be able to see how much of the yardstick they make. And what is run again must be fixed before anyone knows a score. A repaired reference arm is frozen again under its own name (D-0296).

## How we would know it was wrong

the shares cannot be made from `by_sku.jsonl`; or the planner changes for any reason but a validity failure; or a text says that NS = 1 is optimal, quotes one kind's gap for another, or calls the ceiling an estimate of the shortfall; or a repaired arm is frozen under a new name; or an arm frozen before the first official run is tuned again after it.
