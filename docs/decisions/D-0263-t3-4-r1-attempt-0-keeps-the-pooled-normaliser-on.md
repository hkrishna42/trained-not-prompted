# D-0263: T3.4 r1: attempt 0 keeps the pooled normaliser on the on_hand/capacity age bins, clipped at 10, and enters T3.5 with it; removing the clip's effect there is a candidate tuning attempt

- Date: 2026-12-25T02:10:24Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl T3.4 r1 minor and question 5. In the cited cross-check R-20261225-004403-5fd625, on_hand/capacity inputs sat at the clip on 6,530 (single-file) and 6,054 (SB3) of 3,660,000 input-days, and some input was at the clip on 27.2 and 25.3 of 60 days per episode. An age bin that is empty on nearly every row has a small pooled spread, so a filled bin's normalised value is large: above the clip for most quantities, though a small quantity can stay inside it (prof-rl's own correction). The network then cannot tell one old unit from twenty in such a bin, while H* reads every bin exactly. By the mechanics, bins past every perishable's shelf life are filled only by non-perishable stock; I have not measured which bins clip. The order decoder counts the whole inventory position exactly (D-0258), so the clip blurs age detail and what the network can infer about the stock level, not what the decoder orders against it. No dev score of any arm has been seen.

## Options considered

(a) keep for attempt 0; (b) change attempt 0 before its hash: give the capacity ratios (on_hand, sales_hist, spoiled_hist, case_pack over capacity), which lie on a structural scale already, no estimated spread, and normalise only the raw fields; (c) add a total-stock input, on_hand summed over ages over capacity, beside the bins

## Decision

(a). Attempt 0 enters T3.5 with the configuration that passed 4.3's cross-check. (b) and (c) are recorded as candidate attempts for T3.6, to be kept or discarded by 4.2's keep rule on the dev evaluator like any other change.

## Why

The cross-check validated this configuration as attempt 0 (4.3: matched settings use attempt 0's hyperparameters); changing it now would need a second attempt of the check with new seeds, and 4.3's rerun rule exists for bug fixes, so the design would then be steered by an evaluation already seen to pass. The artefact is the one 4.3's clip fields were written to count, and it is printed beside C2.1 with the frozen clip. Whether (b) or (c) helps is unknown without a dev score, which is exactly the question a tuning attempt answers under equal budgets. The handicap, if any, falls against ppo, so keeping it cannot flatter H2.

## How we would know it was wrong

T3.5's pilot shows a clip-input share far larger than the cross-check's (then the bins are a bigger problem on train worlds than on t34-reduced-1, and the lead decides whether to change attempt 0 before T3.6); a T3.6 attempt implementing (b) or (c) is kept by a wide margin (then attempt 0 was handicapped, and the paper says so); or the board rules the handicap must go before attempt 0's hash (then a decision, and the check's attempt 2 on seeds 320 to 339).
