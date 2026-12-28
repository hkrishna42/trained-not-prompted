# D-0418: T3.5c: what the pilot's analysis reads, gives and refuses: the input shares of the last checkpoints' episodes, no score of a pair, and a stop wherever a run is not the one that 4.3's rule speaks of

- Date: 2026-12-28T12:23:27Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.3 wants the untrained-input and the clip-input shares reported for the T3.5 pilot and does not say of which of its 20 checkpoints; event 3542 wants them pooled, by training seed and by field. The rule on E's doubling and 4.2's noise term are read once, from the first runs, and cannot be read again if an input was wrong. 7.1 asks that a training made twice gives the same files apart from times, paths and the runs' own IDs.

## Options considered

Shares: (a) of the last checkpoints' episodes, with those of every checkpoint beside its score (pick); (b) of all 20 checkpoints together. Wrong or missing inputs: (c) stop with the reason (pick); (d) a warning in the result. What it prints: (e) the mean NS for each checkpoint and seed (pick); (f) NS or profit of each pair too. A repeat: (g) compare the ledger's own hashes of all files, but for result.json without its seconds, episodes.jsonl without run_id and campaign, and arm_process.jsonl and stdout.log not at all (pick); (h) compare the 20 checkpoints alone.

## Decision

(a), (c), (e) and (g). read stops unless its inputs are exactly the run that gave E, the trainings with seeds 0, 1 and 2 at that E and one run each of naive and oracle; if a run did not end ok, is a timed run, used another train.py, configuration, curve or world version, or lacks an episode; if an episode was played from another file than its checkpoint's; if a held input moved; if NS is defined on no pair; and if E was worked out for other hours than 8 while a world is not of family small. Pairs without NS are left out, counted and named (5.4).

## Why

The shares that 4.3 sets beside later figures are those of final policies; an early checkpoint has seen less, so it has more untrained inputs, and (b) would mix the two. A pilot read from a wrong input would fix E, the thresholds and T3.6's start, and 4.3 gives no second reading, so a stop costs least. Nothing in 4.2 or 4.3 needs a pair's score before T3.6. With (h) a difference in the curve or in the training episodes would not show.

## How we would know it was wrong

A reviewer or the paper needs the shares of the whole curve's episodes as one number; read refuses a pilot that 4.3 would count; or same calls two honest repeats different, or misses a difference that 7.1 does not allow, since it leaves the process records to the reader.
