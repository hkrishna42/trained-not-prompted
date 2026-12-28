# D-0433: T3.3e: e_c and the heuristic's estimate by 30-day block come from one replay of attempt 0 in the program's own process, before attempt 1

- Date: 2026-12-28T13:33:25Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.1 asks for e_c, the unstocked SKU-days on which a case was expected to pay, counted on attempt 0's 30 dev episodes with the plain second version beside the arm, and for the arm's own estimate by 30-day block (4.10). No file of a run holds the arm's estimate or what a case was expected to earn. 10.1 allows a replay in a run of kind dev if every row equals attempt 0's.

## Options considered

(a) one replay of the 30 episodes in the program's own process, with the runner's functions load_arm, arm_seed, unstocked and summarize, for both figures; (b) the runner writes both during attempt 0 itself; (c) the estimate of the plain second version in the place of the arm's. When: (d) before attempt 1, while the arm's file is attempt 0's; (e) at any time, from the file as it stood at that commit.

## Decision

(a) and (d). The arm's estimate is read each morning from the variable rate that its act() keeps. The run refuses to start if a file under experiments/ that attempt 0's process wrote down has another hash here, or if its own process lacks the settings that the runner gives an arm's process. It writes its own episodes.jsonl, and the numbers of episodes and store-days for the budgets table (13.1). Where a row or a SKU-day differs, it reports the difference and no count.

## Why

(b) changes the runner for the figure of one arm. (c) is the estimate of the second version, and 10.1 asks for that of H*. (e) needs a checkout of another commit, which the rule for cited runs does not have (D-0413).

## How we would know it was wrong

a row differs on a dev world although neither the arm nor the simulator changed; or a later heuristic keeps its estimate under another name, in which case the run ends with an error and gives no figure
