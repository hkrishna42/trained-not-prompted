# D-0365: The five amendment texts enter the frozen documents: eight items of T1.11 that rest on earlier decisions, and the freeze lifted for this one change

- Date: 2026-12-28T05:44:04Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Items C1, C2, C3, C7, D1, D2, B4 and A7 of the amendment after G1 write out what earlier decisions already settled, and each of those stands: D-0244 (C1), D-0209 (C2), D-0248 and D-0264 (C3), D-0244 and D-0248 (C7), D-0179, D-0180, D-0184, D-0185 and D-0190 (D1), D-0157 with D-0163 (D2), D-0218 and D-0262 (B4), D-0268 (A7, filed with B1's decision). The exact old and new text of each, with the reason, the expected effect, the reviewers and what was known, is in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad. All five texts have passed their reviewers: T1.11 (events 2821 to 2824), T2.4b (events 2894, 2895, 2905, 2906, 2908), T2.6d (events 2972, 2977, 2978, 2979, 3013), T3.7c (events 3006, 3007, 3008, 3016) and T2.9b (events 3255, 3256, 3258 and 3259, each for its sixth version). The integrity-auditor rebuilt both documents from prereg-v1 with the first four drafts (event 3018); the pair with the fifth is in event 3254. Hari's approvals are ledger event 3465 for the first four texts, at the commit above, and event 3466 for T2.9b's, at 1920f860bf6223ddd69ebf8650c2b692ba2a0a7a. No official run exists, no arm has a score on a dev, test or shift world, and no M5 sales or price value has been read. The freeze 'protocol' (v1) holds both documents at prereg-v1, and protocol 12 allows a change only by this route.

## Options considered

(a) A decision for each of the eight items, and one more for the freeze. (b) One decision for the group, which also lifts the freeze for the merge of the five texts. (c) Leave the signed text as it is.

## Decision

(b). The eight texts enter word for word. The freeze 'protocol' is lifted for one change only: the blocks of the five drafts at those two commits, in the order T1.11, T2.4b, T3.7c, T2.6d, T2.9b, with each placeholder replaced by the number of its decision, and nothing else. V18 takes the place of the first new bullet of T2.4b's E10.2 in the same commit. The merge note gives the sha256 of both documents before and after V18. Both documents are frozen again at once, as version 2, and the difference from prereg-v1 goes to the reviewers and to the integrity-auditor.

## Why

None of the eight changes a rule that is not decided already, so eight more records would repeat what the cited ones say. Naming the freeze here ties its lifting to exactly the text that was reviewed and approved. One merge of all five texts means one lifting, and every later run records one version of the plan.

## How we would know it was wrong

The difference between prereg-v1 and the merged documents shows anything that is not a block of the five drafts, apart from the decision numbers; or one of the 'wrong if' conditions that the eight items or their decisions name is met.
