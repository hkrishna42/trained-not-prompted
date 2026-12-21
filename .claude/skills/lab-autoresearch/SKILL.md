---
name: lab-autoresearch
description: A bounded keep-or-discard experiment loop adapted from karpathy/autoresearch. Use for tuning one arm (a heuristic, the PPO trainer, a prompt or a policy file) on dev worlds within the iteration budget fixed in the protocol.
---

# The bounded autoresearch loop

Adapted from Andrej Karpathy's `autoresearch` (MIT licence, github.com/karpathy/autoresearch, commit
228791f). The original idea: an agent edits one file, runs a fixed-budget experiment, reads one
metric, keeps the change if the metric improved and discards it otherwise, and repeats.

We keep that shape because it is fast and auditable, and we fence it, because an unbounded loop on a
validation metric is a reliable way to overfit and to fool yourself.

## Set-up (once per arm)

- **One editable file**: `agents/ppo/train.py`, `agents/heuristic/policy.py`, `prompts/<arm>.md` or
  `agents/pac/policy.py`. Nothing else changes during the loop.
- **One fixed evaluator**, read-only: `experiments/evaluate.py` on the dev worlds, same worlds and
  seeds for every attempt, fixed time or step budget per attempt.
- **One metric**: mean normalised score on dev worlds, read from `result.json`.
- **A budget of N attempts**, taken from the protocol for this arm. Not "until it stops improving".
- **A noise band**: evaluate the untouched baseline three times with different evaluation seeds
  first. A change counts as an improvement only if it beats the current best by more than that band.
- A branch `tune/<arm>-<date>`.

## The loop

```
attempt 0: run the baseline as it is.
for attempt in 1..N:
    1. write one sentence: what you are changing and why you expect it to help
    2. edit the one file; git commit -m "tune <arm> #<k>: <idea>"
    3. ./h run exec --actor <you> --arm <arm> --kind tune --worlds dev --config ... --task <T> -- <evaluator>
    4. read the metric from results/<run>/result.json   (never from the log, never from memory)
    5. improved beyond the noise band?  keep.
       otherwise:  git revert --no-edit HEAD      (history is never rewritten here)
    6. ./h note --actor <you> --task <T> "tune <arm> #<k>: <idea> -> <metric> (<run id>) keep|discard|crash"
```

A crash counts as an attempt. Fix a typo and rerun if it is trivial; otherwise log it and move on.
Prefer the simpler of two equally good versions. Deleting code for the same score is a win.

## The fences (what differs from the original)

1. **Dev worlds only.** The evaluator refuses test and shift worlds, and the run wrapper logs any attempt.
2. **Fixed budget.** Stop at N. The original says never stop; here, stopping on time is part of the method.
3. **Everything is logged.** Every attempt is a registered `tune` run, including discards and crashes.
   `./h run list --arm <arm> --kind tune` is the experiment log.
4. **Equal budgets across arms.** The heuristic, the planner, PPO and the prompts each get the budget
   the protocol gives them, and the paper reports those budgets in a table.
5. **Then freeze.** When the budget is spent: `./h freeze add arm:<arm> --paths <files>` (lead), and
   the arm gets exactly one official evaluation on the test worlds.
6. **Report the gap.** The paper gives dev score, test score and the number of attempts for each arm.
7. **Permissions stay on.** The original suggests running with permissions disabled. We do not; the
   hooks are what make the loop trustworthy.

## When to stop early

If three attempts in a row crash for the same reason, or the metric is implausibly high (above the
oracle bound, or a sudden jump), stop and call red-team. An exploit found by a tuning loop is a
simulator bug.
