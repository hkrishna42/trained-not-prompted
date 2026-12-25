# D-0271: The protocol text on the trained arms' order decoder is amended before any trained policy is scored, and Hari is told with the G1 request

- Date: 2026-12-25T02:55:35Z
- Actor: lead
- Session: S-0445
- Task: T3.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl T3.4 r2, major. Since D-0258 the trained arms' decoder reads the true pipeline, while their networks do not. Protocol H4 (its lean), 4.3, 8.3 and 8.6 were written for a policy that reads stock on order nowhere. 8.3's fixed label says the trained policies see a lead-time shift only through its consequences, which is now false for the arm. The author's drafts (docs/review_responses/T3.4-round1.md) cover 4.3, 4.7, H4 and 8.6 but not 8.3, the lead's amendment list left out H4 as well, and no decision tied the amendment to a task. H4 is confirmatory, so section 12 asks for prof-stats, prof-rl and Hari's approval. No trained arm has been scored on any world, and no shift result exists.

## Options considered

(a) Edit the protocol now, which voids the board's G1 passes on be73a69. (b) First amendment after the G1 signature, as a condition of T3.5's first score. (c) State it in the paper only.

## Decision

(b). The first amendment after the signature carries, for the trained arms: 4.3 and 4.7 (with D-0262's two departures for T3.4's cross-check), H4's lean, 8.3 with its visibility label, and 8.6. 8.3's label has to say that the network does not read stock on order and the order formula does, from day 0. It goes through prof-stats and prof-rl, and needs Hari's approval, because H4 is confirmatory. T3.5 scores no trained policy on any world before that text is in the protocol. The message that asks Hari for the G1 signature names this change beside the faults of class H* (D-0259). The paper does not claim that the new decoder makes the lean smaller, because nobody has measured it.

## Why

The network's inputs and the formula are fixed now, before any score, so no result can shape the text. (b) keeps the passes, and prof-rl accepts that order on this condition. (c) would leave a frozen label that the code contradicts.

## How we would know it was wrong

A trained policy is scored before the amendment is in the protocol; or Hari is asked for the G1 signature without being told of it; or the amended text says how the decoder changes the lead-time decline without a measurement.
