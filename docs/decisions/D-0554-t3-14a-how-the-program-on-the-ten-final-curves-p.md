# D-0554: T3.14a: how the program on the ten final curves picks its runs, and when it says converged

- Date: 2026-12-29T14:11:36Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.14a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.3 lets the paper call PPO converged only if all ten final seeds are flat. The acceptance of T3.14a leaves three things open: what happens to a completed training that 10.6 or a bug fix replaces, how the one run each of naive and oracle is known, and when 5.4's words stand beside converged. No run of train-v1 exists yet.

## Options considered

Replaced trainings: (a) stop at two completed official runs of one seed, without exception; (b) a key stale in the configuration, as records.py has it. Anchors: (c) the analyst names them in the configuration; (d) the program reads them from the file of the campaign's decision, which names exactly one run of each arm. Words of 5.4: (e) only under the fallback, as the acceptance says; (f) beside every converged, as 5.4 says.

## Decision

(a), (d) and (f). The program finds the ten trainings, the two anchors and the runs of dev-v1 in the ledger by itself, and stops if the inputs are others. The words of 5.4 are in one claim with converged. The decision on train-v1 therefore has to name exactly one official run of naive and one of oracle (of hindsight under the fallback), and no other run of these arms.

## Why

Each is the stricter reading. With (b) or (c) somebody could choose between runs after a curve was seen. 5.4 asks for its words beside any converged and makes no condition of the fallback. In one claim the two cannot be printed apart.

## How we would know it was wrong

10.6 or a bug fix makes a training again: then the program stops, and what it reads needs a decision and a change of its code. Or the decision on train-v1 has to mention a second run of naive or oracle.
