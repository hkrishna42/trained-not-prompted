# D-0518: T2.9c round 3, U27: the training runs of ppo-ref are official runs of train-v1, with a version for each family-direction and level, and arm:ppo-ref is frozen before its first episode in shift-v1

- Date: 2026-12-28T18:59:30Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl's answer to the question that round 2 left open (event 4660, major 3; note 4642). The transfer gap of 8.8 is printed, and by 7.1 a figure enters the paper only from an official run. 7.1 did not say of which campaign these training runs are, its version by code, config and budget would have made eight of nine runs with one seed second looks, and 10.8 has a check at a freeze that no text named.

## Options considered

(a) They belong to train-v1, and 7.1, 10.10's row on the campaigns and T6.2's row say so. (b) A campaign of their own. (c) They are not official, and the transfer gap is reported in the form of 13.2, without a number.

## Decision

(a), in the words of prof-rl. It goes into this page as an item of its own and into the first step, because it has to be in force before the decision of train-v1 is filed. That corrects note 4642, which had the date before T6.2 trains the first of them.

## Why

(b) would need a fifth campaign beside the four of D-0366. (c) would take a planned secondary result out of the paper. By the measure of events 4181 and 4184 it leans on no comparison of H1 to H5: ppo-ref is in none of them, and the transfer gap is secondary and descriptive. So it does not need Hari.

## How we would know it was wrong

a comparison of H1 to H5 is found that reads ppo-ref; or the decision of train-v1 has to be filed before the levels of 8.2 are recorded.
