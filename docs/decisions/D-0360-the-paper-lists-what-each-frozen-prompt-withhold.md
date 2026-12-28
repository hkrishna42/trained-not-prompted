# D-0360: the paper lists what each frozen prompt withholds.

- Date: 2026-12-28T05:43:48Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item C6 of the amendment after G1. **Sections:** protocol 1 (H1), 4.8, 13.1. The list says "13 or 16". 4.8 is where the paper's table of what is matched comes from, so the rule goes there and 13.1 and H1 point to it. **Approval:** the list reserves none. H1 is confirmatory and gains a sentence, no test, so I recommend that Hari sees it with the A items. **Review:** prof-rl, prof-stats. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item C6. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

add the numbers to attempt 0; or state the gap (D-0249 has already chosen the words of attempt 0).

## Decision

The text of the item enters the frozen documents word for word.

## Why

**Reason.** D-0249; prof-rl's T4.2 round 2 (event 2072) and T1.11 r1. `prompts/llm.md` tells the model how to read the chain's estimate of an item's price sensitivity, that the true value can be higher or lower, and that a price cut can lift demand only so far. It does not say how much, in either case. `pto`'s attempt 0 has the spread of sensitivities as a prior (`elasticity_sd` 0.2), the cap on the lift (8) and prior spreads for six other parts of demand (`experiments/arms/pto.py`). H* uses the same cap once B1 is in. `ppo` meets all of this in its training worlds.

## How we would know it was wrong

T4.4's record is missing for a frozen prompt.
