# D-0356: T3.3a starts with the reference arms alone; the report is fixed and has no threshold; who may open the figures by SKU.

- Date: 2026-12-28T05:43:37Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item B3 of the amendment after G1. **Sections:** protocol 8.9, 10.1, 10.7, 10.10. The list names 8.9 and 10.10. The rule itself belongs in 10.1, which says what the pilot runs, so 8.9 and 10.10 only point to it. **Approval:** not reserved for Hari; it changes no hypothesis, metric, normaliser or test world. **Review:** prof-or, prof-rl, prof-stats; the integrity-auditor for the rule of conduct. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item B3. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

one run of everything; thresholds of 10, 20 or 25% that reopen the planner (rejected in event 2427); this.

## Decision

The text of the item enters the frozen documents word for word.

## Why

**Reason** (event 2427, section 4). What we learn about the reference planner on calibrated worlds must be on file before any compared arm has a score there. Otherwise a reading of the planner could be shaped by who is ahead.

## How we would know it was wrong

a run of a compared arm on a dev world is dated before the first runs' report; or the search at a freeze finds that a tuning author opened one of the named files.
