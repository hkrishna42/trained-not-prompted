# D-0364: the paper claims no direction and no cause for the difference between a test share of clipping and the dev share; supersedes D-0174 in these two sentences only.

- Date: 2026-12-28T05:43:58Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item D6 of the amendment after G1. **Sections:** protocol 4.3, "The reference, and how it is read" (D6.1), and 8.6 (D6.2). **Approval:** not reserved for Hari. No number, test, rule or arm changes. **It does change what the paper says:** the signed text claims a direction and a cause, and the new text claims neither. **Review:** prof-or, prof-stats, prof-advisor. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item D6. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

keep the signed words; drop the direction only; drop both; or measure the direction on fresh dev windows, which needs new worlds and runs for a share that no test reads.

## Decision

drop both. The text of the item enters the frozen documents word for word.

## Why

the design establishes neither. In 8.6, the untrained-input share at a level is not put down to the shift, for the same reason.

## How we would know it was wrong

a text of the paper says that the dev share is low or high, or gives the store, the window or the shift as the cause of the difference; or a measurement on a fresh window shows a direction, which the paper would then have to state.
