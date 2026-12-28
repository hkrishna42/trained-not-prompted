# D-0353: the lead-time direction of H4 claims no sign. D-0258 and D-0271 stand, cited; D-0153's reason for a built-in lean no longer holds for this arm, and its confirmatory status does.

- Date: 2026-12-28T05:43:30Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item A5 of the amendment after G1. **Sections:** protocol 1 (H4), 4.3, 7.5 (S4), 8.3, 8.6, 11.2, 13.1, 15; env_spec 17 (L20). **Approval: Hari** (H4 is confirmatory). **Review:** prof-rl, prof-stats, prof-or. **By:** before T3.5's attempt 0. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item A5. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

Leave the signed text as it is; or the text of the item.

## Decision

The text of the item enters the frozen documents word for word.

## Why

**Reason** (D-0258, D-0271, D-0289). The trained network's output becomes an order through a fixed formula, the decoder. The decoder reads stock on order, as H*'s formula does. The signed text says that the trained policies meet a longer lead time "only through its consequences". That is true of the network and no longer true of the arm.

## How we would know it was wrong

T3.6's record of the frozen configuration shows a decoder that does not read `pipeline`; or a sentence in the paper claims a direction for the design's effect against H*.
