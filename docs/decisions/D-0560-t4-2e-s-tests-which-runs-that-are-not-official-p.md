# D-0560: T4.2e's tests: which runs that are not official play from file, and how a repaired fault of the lab's own is told to the runner

- Date: 2026-12-29T14:35:19Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.4 has tuning, guard and practice runs go on from file, and 4.2 has replies stand up to the first prompt that a repair changes. Neither says by what the runner knows such a run, when two runs are of one attempt, or where it learns of a repair: 7.1's note has no cause for a fault of the lab's own.

## Options considered

Which runs: (a) kind tune of an arm that calls a model; (b) dev too; (c) an argument. The same attempt: (d) the configuration's hash; (e) that and the prompt file's. A repair: (f) a new cause word in 7.1's note; (g) the decision that starts the run names the earlier one, as for a run that is set aside

## Decision

(a), (e), (g). A live run is never held against a mock run. The second failure is one of the whole attempt, not of one episode. A run whose starting decision names an earlier tune run goes on from it, also if that one is stale, has another configuration or ended ok, and its calls are new from the first changed prompt of each episode on. An official run with a changed prompt stops as before.

## Why

analysis/confirm.py counts the runs of 9.5's guard among those of kind tune, and D-0248 keeps dev and smoke runs as they are. An attempt may change the prompt file alone, so the configuration's hash cannot tell two attempts apart. (f) would change the protocol; (g) is the way that D-0412 and D-0547 already use.

## How we would know it was wrong

T4.4b or T4.5 starts an attempt, a guard or a practice episode as a dev run: the runner would then ask the model again after a failure without a word
