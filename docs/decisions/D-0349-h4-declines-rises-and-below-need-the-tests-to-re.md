# D-0349: H4: "declines", "rises" and "below `δ`" need the tests to reject on two scales.

- Date: 2026-12-28T05:43:19Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item A1 of the amendment after G1. **Sections:** protocol 0, 1 (H4), 7.5, 7.7, 8.4, 8.5, 8.6, 11.1, 11.2, 15. **Approval: Hari** (confirmatory hypothesis, frozen analysis). **Review:** prof-stats, prof-rl, prof-or. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item A1. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

**Options.**

| Option | For | Against |
|---|---|---|
| (a) both scales must reject (**pick**) | each scale misreads a change the other reads correctly | costs power |
| (b) the nominal scale alone | cures the lead-time case | misreads a change in store size: at twice the demand all profits roughly double, so an unchanged relative advantage would "rise", and at half the demand it would "decline" |
| (c) the level's own scale, with the nominal one in a second column | no loss of power | the confirmatory sentence could still be made by naive's collapse. prof-advisor rejects it, and so do I |
| (d) currency, or one mean `D` for all pairs | simple | large stores would dominate the mean. The pair's own nominal `D` keeps every pair on H2's scale |

## Decision

(a), with one set of pairs for each family-direction and fixed sentences where only one scale rejects or the two reject in opposite directions. The text of the item enters the frozen documents word for word.

## Why

a shift moves the normaliser, so each scale alone can turn a change in the anchors, or in the size of the store, into a finding about the arms.

## How we would know it was wrong

in most family-directions one scale alone rejects, or the two reject in opposite directions, so that H4a says little; or the pair rule leaves out more than a tenth of the pairs of any family-direction; or the known-answer tests of 7.7 do not print the four expected sentences.
