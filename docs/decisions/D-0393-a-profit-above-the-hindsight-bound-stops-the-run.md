# D-0393: A profit above the hindsight bound stops the run, and a decision that names the episode lets it go on without any figure that reads the bound

- Date: 2026-12-28T08:47:38Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0345, point 4, wants a stop if an arm's profit on a pair is above hindsight_bound on that pair. Event 3453 (E26) says what follows: no episode leaves, and what rests on the bound is not available. Open were the tolerance, how the decision reaches the code, and what holds for development worlds, for 5.4's fallback and for 7.8's records.

## Options considered

Tolerance: (a) none, (b) the runner's own, 1e-8 of the profit. Release: (a) a switch, (b) a list above_bound of episodes, each with its decision. Under the fallback: (a) the same release, (b) none.

## Decision

(b) in each. confirm.above has the one tolerance and confirm.hold_to_bound decides everywhere: the closed blocks, S8, S9, dev-v1 and pilot-v1, whose episodes are named with their run, and 7.8's records under the fallback. The message counts and names the episodes and prints no profit. A name in above_bound that lies above no bound is refused, so the list cannot be filled in advance. With an entry S5's rerun with NS_h, every NS_h and hindsight's own rows say not available, with the decision. Under the fallback nothing passes, because the bound is the normaliser there and what follows is an amendment (4.5).

## Why

A profit above a true upper bound means that the simulator, the bound or the record is wrong, for all pairs and not for that episode alone. A second tolerance would let an episode pass here that the runner refuses, or the other way round.

## How we would know it was wrong

the runner's tolerance changes and this one does not.
