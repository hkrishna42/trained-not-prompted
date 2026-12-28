# D-0362: the figures by SKU go to `by_sku.jsonl`, written by the four reference arms and `heuristic` in every kind of run. D-0200, D-0240 and D-0289 stand, cited.

- Date: 2026-12-28T05:43:53Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item D4 of the amendment after G1. **Sections:** protocol 5.1, 5.4. **Approval:** not reserved: the normaliser does not change. **Review:** prof-stats, prof-or, prof-rl, integrity-auditor. **Reason:** D-0200, D-0240, D-0289. The runner writes `reference_report` and `hindsight_bound`, and the binding table lacks them. The pilot's figures by SKU (A4, B3) need realised profit by SKU on dev worlds, which no run writes today: `episodes.jsonl` holds store totals, and trajectories come from official runs only (prof-stats, prof-rl r1). Task T3.3b changes the runner before T3.3a's first run. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item D4. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

Leave the signed text as it is; or the text of the item.

## Decision

The text of the item enters the frozen documents word for word.

## Why

D-0200, D-0240, D-0289. The runner writes `reference_report` and `hindsight_bound`, and the binding table lacks them. The pilot's figures by SKU (A4, B3) need realised profit by SKU on dev worlds, which no run writes today: `episodes.jsonl` holds store totals, and trajectories come from official runs only (prof-stats, prof-rl r1). Task T3.3b changes the runner before T3.3a's first run.

## How we would know it was wrong

an `NS_h` in any table was computed from hindsight's `profit`; or the profits by SKU do not add up to the episode's profit.
