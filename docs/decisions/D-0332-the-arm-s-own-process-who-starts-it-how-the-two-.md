# D-0332: The arm's own process: who starts it, how the two talk, and what stays the arm's word

- Date: 2026-12-28T02:17:15Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 14.5 and protocol 4.1, as T2.9b words them (X1), say that in every scored episode the arm plays in an operating-system process of its own, and what that process may be told. They leave open who starts it, how the two talk, where the input counts of ppo and the static check are made, what the clean replay of a reference arm compares, and where the record of the process and the arm's output go. experiments/evaluate.py is frozen at T4.4 and reviewed twice, so the smallest change is wanted. T3.5a will add the checkpoint by training seed, T4.6 the clock and the one new start.

## Options considered

(1) Who starts the arm: (a) the simulator's process; (b) the runner, beside the simulator's process; (c) the runner, with the simulator moved into its own process. (2) The exchange: (a) one line of JSON each way over the standard pipes; (b) pickle; (c) binary frames. (3) The arm's environment: (a) a fixed list in the code; (b) the operator's shell without the forbidden names. (4) The input counts of ppo and ppo-ref: (a) the arm's process counts; (b) the simulator's process counts, from the observations and the checkpoint. (5) The static check: (a) in the arm's process only; (b) also in the simulator's, on the arm's file before the start and on each module that the arm's process names afterwards. (6) The clean replay: (a) everything that the two processes send back is compared; (b) only the hash of the record.

## Decision

1a, 2a, 3a, 4a, 5b, 6a. The simulator's process is started with --episode alone and reads what it plays from its input. The record of each arm's process is a line in arm_process.jsonl, written before the episode's line. What an arm prints goes to blobs/arm.log and nowhere else. The training seed in the record comes from the run's --train-seed, not from the arm. A model arm's configuration and prompt lie in its folder byte for byte, as D-0331 reads the text.

## Why

1: an arm can read its parent's command line. With (a) the parent is the simulator's process, whose command line names nothing; with (b) and (c) it is the runner, whose command line has the world file and the seeds. 2: X1 wants JSON, reading a pickle can run code, and a float64 comes back from JSON as the same number. 3: nothing of the operator's shell can tell the arm anything or differ between two runs. 4: counting beside the simulator means loading the arm's feature map and its checkpoint there, which X1 forbids. So the counts are the arm's process's own word, and the simulator's process checks only their names and that they are whole numbers. They enter no score, but protocol 4.3 reports them as shares and its S8 check reads them. For an official run anyone can count again: the actions in its trajectory replay to the same observations, and the frozen checkpoint gives the counts. 5: a check made only in the arm's process would rest on that process. What stays its word is which modules it loaded; the seal does not rest on this check (14.5). 6: the paper prints shares taken from by_sku.jsonl too, so a difference there matters as much as one in the record.

## How we would know it was wrong

An arm's record differs from the earlier runner's at the same arm seed; an honest run is refused before the start; a forbidden value stands in arm_process.jsonl; a recount from an official trajectory gives other input counts than the record; or T4.6 cannot add its clock and its new start without changing what the two processes say to each other.
