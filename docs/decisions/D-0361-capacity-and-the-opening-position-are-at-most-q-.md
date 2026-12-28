# D-0361: capacity and the opening position are at most `Q_max` cases, so P07 needs no refusal.

- Date: 2026-12-28T05:43:50Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item D3 of the amendment after G1. **Sections:** env_spec 6, 8, 15.2 (P07), 16 (item 5), 17 (L11); protocol 4.5, 8.8, 10.10, 13.1. **Approval: Hari,** because the rule sets capacity and opening stock in test and shift worlds too. None exists yet. **Review:** prof-or, prof-rl, prof-stats. **By:** T2.6. T2.3e waits for it. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item D3. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

**Options.**

| Option | For | Against |
|---|---|---|
| (a) seed-free capacity: `D_cap` days of the world's true expected demand, the lead's proposal in D-0188 | one check for each world, at load | **it tells every arm the truth.** `capacity` is observed, and `capacity / 21` would be the SKU's true mean demand at list without noise, in shifted worlds too. Section 11, item 3 forbids emitting that, and today's rule "reveals nothing the history does not" (section 8) |
| (a') seed-free capacity from the chain-wide sales rate `mu_bar` (P22), as case packs use | one check for each item; reveals nothing | a store that sells three times the chain's rate gets no more room, which is a worse planogram than a noisy one (prof-or r1) |
| (b) skip the seed and take the next one | simple | the evaluated seeds then depend on the demand they draw: a selection |
| (c) drop the pair | simple | the same, and it loses pairs |
| (d) raise `Q_max`, with an alarm | rarely binds | still seed-dependent, and it widens every arm's action space |
| (e) cap capacity itself at `Q_max` cases, and cut the opening stock to that limit (**pick**) | `Q_max` can then never bind before capacity, for any world and seed. Nothing is refused, skipped or revealed. The manager sees the smaller number | an item that needs more than 64 cases for 21 days holds less than 21 days |

## Decision

(e) with the opening rule of event 2442. The text of the item enters the frozen documents word for word.

## Why

**Why (e).** It keeps `D_cap` = 21 and the prehistory mean, and adds one bound where the trouble is. The bound is built from the case pack and `Q_max`, which are the same in every world. It binds when an item sells more than about 3 cases a day (64 / 21, arithmetic). Whether any item does is not known before T2.6b's count.

## How we would know it was wrong

P07's revisit rule fires; or T2.6b shows the opening stock cut on more than a few SKUs unshifted. Then `Q_max` is too small for this store.
