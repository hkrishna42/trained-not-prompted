# D-0416: T3.5c: one training run is one command with one configuration file; every episode of its curve is a record with the number of its checkpoint, and T2.6's open/arms.json is the list that the network's held inputs are compared with

- Date: 2026-12-28T12:23:14Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.2, 4.3, 5.1 and 7.1 and events 2229, 3386, 3493 and 3757 say what a training run has to leave behind, but not how it is told what to train, what happens if E is no multiple of a rollout, how 20 checkpoints share 5.1's record, which has no field for a checkpoint, or what the file looks like against which D-0269 has the held inputs checked. T3.5's three trainings, the ten of train-v1 and T6.2's nine levels of ppo-ref will all call the same command.

## Options considered

What it is told: (a) command-line arguments for everything; (b) one JSON file, given with the run's --config, with exactly eight keys, and the training seed from --seed (pick). E and rollouts of 2,048 store-days: (c) train the whole rollouts that fit in E and count the days really trained in metrics.store_days (pick); (d) a last, shorter rollout; (e) round E to a multiple of a rollout. The curve's records: (f) every episode in episodes.jsonl with one more key, checkpoint, 1 to 20, and the last checkpoint's lines last (pick); (g) one file for each checkpoint; (h) the last checkpoint's episodes alone, and means for the others. The list of fixed inputs: (i) fixed_inputs of open/arms.json, as scripts/worlds.py already writes it, compared input by input and with its value (pick); (j) a new, smaller file. Trajectories of an official curve: (k) blobs/trajectories, one file for each of the 600 episodes (pick); (l) none.

## Decision

(b), (c), (f), (i) and (k). The command is python -m experiments.ppo.run. A key that is missing or unknown stops it before it trains. It holds no path and no number of the study.

## Why

The harness files the configuration's hash and hands the file over; a version of a run has that hash and not the command (D4 of T3.7d's page), so with (a) nine levels would be marked as second looks at the first. (d) would be another update than attempt 0's, whose file stays as it passed T3.4, and 4.3 fixes the multiple that (e) would change. analysis/records.py keys an episode by arm, world, evaluation seed and training seed and keeps the last line, so with (f) it reads the final policy's episode, while the curve and the shares of every checkpoint can be worked out from the runner's own records; (h) would throw away episodes that 5.1 wants recorded. (j) would have T2.6 write the same facts twice. 5.1 asks for one trajectory for each episode of an official run and names blobs/ for large ones.

## How we would know it was wrong

T6.2 or T3.6 needs something that the eight keys cannot say; an analysis takes another line than the last checkpoint's for the final policy; T2.6 writes fixed_inputs in another form than scripts/worlds.py does today, so that the command refuses a right network; or a store of the study has inputs that are fixed for some stock-keeping units only, which the comparison would call a difference.
