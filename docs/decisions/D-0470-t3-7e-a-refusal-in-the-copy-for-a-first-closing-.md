# D-0470: T3.7e: a refusal in the copy for a first closing note still takes this part away alone; the condition on which that block's outcomes are then cited, and the key of the configuration that the second run needs

- Date: 2026-12-28T15:24:40Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Follows the first point of D-0399, which stands. prof-stats signs that reading (E47, event 4047) on a condition, which needs a second registered analysis run whose copy for the first closing note has S10 to S14 and 5.4's lists. Its report read the code as able to make that run, with above_bound naming the episode. I tried it on the constructed case of section 12 of docs/review_responses/T3.7e-expected.md, and it could not: confirm.write held each name in above_bound against the run itself before the copy existed, and in this case an item is above its bound in the copy alone. The lead first ruled (28 December, afternoon) that this check comes after the copy and lets such a name through in above_bound. Built and tried on the same case, that form took every figure that reads the hindsight bound away from the run itself as well (event 3453, E26): 11 of its own tables and 564 of its claims were other than in the first run, and H2's text said that the check with the hindsight bound could not be made, although the first run had made it. No verdict, estimate or interval of a test moved. All inputs are constructed; no arm has a score.

## Options considered

(a) Leave the check as it is: the condition cannot be met. (b) Names for the copy in above_bound, with the check after the copy: built, tried and dropped; two registered runs would have two texts for H2 from the same episodes. (c) A key of its own, above_bound_first_note, that the copy alone reads. (d) The copy lets a repaired item through by itself, as T3.7d's D44 does for a whole episode: no second run would be needed, but confirm.py would have to know the items before its own rerun with NS_h, the widest change of the confirmatory code.

## Decision

The condition, word for word: "If the row of this part ever stands in a first note's copy because of an item above its bound, no result of that block is cited before S10 to S14 and 5.4's lists under the first note have been made in a second registered analysis run and are printed beside the later ones." For that run (c), by the lead's ruling: the configuration has above_bound_first_note {episode: the decision of its repair}, which confirm.under_first_note alone reads. Everything outside the copy is then equal to the first run's, and a test holds that file by file. The run stops, with the reason, at a name of an episode that is above its bound now (the old stop), that was above none on an item alone at the first closing note, that stands under above_bound too, or for which there is no copy or not this part of it. The head of the copy names the repair. The small groups stay closed in that copy (event 3514), or two runs would give a small group's value on the repaired episodes. Whoever makes the second run compares its claims.json and its tables with the first run's and writes into the note on the run that they are equal.

## Why

Without (c) or something like it the condition of a reviewer's signature cannot be kept. (c) adds one term where the names of the copy are put together, one check after the copy exists and one line at its head; the old check stays word for word, and a run without the key does what it did. It is code of the confirmatory analysis, so both reviewers of T3.7e read it with the second round.

## How we would know it was wrong

A name under the key changes anything outside the copy; a name that covers nothing passes; or a real case comes in which the second run cannot be made with nothing but that key added to the configuration.
