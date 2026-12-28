# D-0357: `sft-small` trains on slices of train worlds with the train view's reward.

- Date: 2026-12-28T05:43:40Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item B5 of the amendment after G1. **Section:** env_spec 14.5, 14.6. **Approval:** not reserved. **Review:** prof-rl, prof-or. **By:** any T5 training run. **Reason:** `docs/T5.1_finetune_design.md`, sections 4.1 and 11 (item 1); event 1230. Training needs the train view's reward, and 14.5 gives it only to `heuristic`, `pto`, `ppo` and `ppo-ref`. "The other two items" of the list are the slices as small configurations and who plays the tail. They are the second and third part below. T5.1's other open points, the environment's lock file and the money, are not text of these documents. **Effect:** H5: without it `sft-small` cannot be trained. It gets what `ppo` already has, on train worlds only. Its reward is its profit less naive's, divided by naive's revenue, less a penalty for unusable fields (T5.1 section 5). H1 to H4: none. **Known:** no training run exists. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item B5. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

a separate reward path outside the arm view (rejected: it would go round the seal); this.

## Decision

The text of the item enters the frozen documents word for word.

## Why

**Reason:** `docs/T5.1_finetune_design.md`, sections 4.1 and 11 (item 1); event 1230. Training needs the train view's reward, and 14.5 gives it only to `heuristic`, `pto`, `ppo` and `ppo-ref`. "The other two items" of the list are the slices as small configurations and who plays the tail. They are the second and third part below. T5.1's other open points, the environment's lock file and the money, are not text of these documents. **Effect:** H5: without it `sft-small` cannot be trained. It gets what `ppo` already has, on train worlds only. Its reward is its profit less naive's, divided by naive's revenue, less a penalty for unusable fields (T5.1 section 5). H1 to H4: none. **Known:** no training run exists.

## How we would know it was wrong

a training instance is built from a dev, test, shift or variant world, or a full slice with the train world's own key does not reproduce that world's episode.
