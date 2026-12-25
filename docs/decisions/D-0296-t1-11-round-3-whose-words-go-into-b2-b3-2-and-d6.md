# D-0296: T1.11 round 3: whose words go into B2, B3.2 and D6 where the reviewers touch the same place

- Date: 2026-12-25T19:57:20Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Round 3 of the first amendment (B2, D5, D6): D5 and D6 pass with prof-stats, prof-rl and prof-or; B2 is revise with all three, on wording only. Several findings touch the same sentences. prof-rl and prof-stats gave different rules for what is run again after a validity failure of the planner and for repair or fallback; prof-advisor settled both (event 2535). integrity-auditor asks for one clause in B3.2, which had passed (event 2531). prof-advisor offers one optional wording in 8.6 (event 2530).

## Options considered

(a) take one wording for each place, named here; (b) let the author merge the wordings freely; (c) send the overlaps back to the reviewers first.

## Decision

(a). B2.1's rule on what is run again, on repair or fallback, and the matching sentences in 5.4, 10.6, 11.1 and 15: event 2535's texts, word for word. Exact against estimated value of a candidate, base-stock as a rule of the heuristic's kind, the descriptions of age-blind, base-stock and the static price, the absent markdown, and B2.2: prof-or's words, which contain prof-rl's points on the same places. The shares in B2.4 (pairs, pooled figure, the sentence for the case of none, B2.7's SKU-pairs): prof-stats' words, with prof-or's two additions to B2.4 beside them. The abstract sentences of 13.2 and 13.5: prof-rl's words. The warning that a share or D can move because the kind of plan changes: prof-stats' sentence in 5.4 and prof-rl's at H4's curves. B3.2: integrity-auditor's two changes. 8.6, the untrained-input share: prof-advisor's sentence, as a second block of D6. The three reference arms and naive are frozen as arm:oracle, arm:oracle-list, arm:hindsight and arm:naive, each with the files it runs; a repaired one is frozen again under the same name. The optional harness change in event 2535 goes to Hari as a question of its own and blocks nothing.

## Why

Each place gets one owner whose finding is the most specific there, as D-0289 did for round 1. The two real disagreements went to prof-advisor and not to the lead. Every reviewer still judges the diff.

## How we would know it was wrong

a reviewer finds in the diff that a point of theirs was lost; or two of these texts contradict each other once they stand in the same section; or the merged text differs from event 2535's.
