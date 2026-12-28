# D-0354: C2.2 without erratic short-life products

- Date: 2026-12-28T05:43:32Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item A6 of the amendment after G1. **Section:** protocol 7.5, a new secondary item S14. The list says "5.6 or 7"; it is a second look at C2.2, so it belongs in 7.5. **Approval: Hari** (it is printed beside a confirmatory comparison). **Review:** prof-stats, prof-or. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item A6. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

Leave the signed text as it is; or the text of the item.

## Decision

D-0287 stands; the amendment registers its figure as S14, words the shelf-life sentence that D-0287 asks for, and changes its text in two places: the interval of `<x>`, and the unit of `<n>` (prof-stats r1). The text of the item enters the frozen documents word for word.

## Why

**Reason.** D-0287. `pto` missed the standard set for it beforehand on 3 of 20 cases that prof-or chose after its code was final: 0.933, 0.757 and 0.941 of the optimum against 0.95 (R-20261225-111700-f8a817; constructed single-product cases, not a result about any store). The three are the only cases with both dispersion 0.5 or less and a shelf life of 5 days or less.

## How we would know it was wrong

the official records cannot give profit by SKU, so that `<x>` would need new runs.
