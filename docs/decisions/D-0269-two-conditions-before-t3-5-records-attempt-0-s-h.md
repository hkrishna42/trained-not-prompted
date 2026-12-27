# D-0269: Two conditions before T3.5 records attempt 0's hash: the held list is checked against T2.6's, and the runner checks the training seed

- Date: 2026-12-25T02:51:11Z
- Actor: lead
- Session: S-0445
- Task: T3.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer T3.4 r1, questions 1 and 2. Protocol 10.10 asks for the held set C computed from T2.6's list of inputs that are constant in training. T2.6 does not exist yet, and FIXED_G1 in experiments/ppo/train.py is written by hand under D-0214. Also, since D-0267 each checkpoint carries its training seed, but the runner still takes act.train_seed from the arm file without comparing the two. Tasks cannot be amended (Q-024).

## Options considered

(a) Bind both to T3.5 as conditions on the hash. (b) Leave the first to T3.6's freeze audit and the second to review. (c) Do both now.

## Decision

(a). Before attempt 0's hash is recorded: (1) a test in test_ppo.py reads T2.6's list and compares it with FIXED_G1, and a registered run from main shows it passing; T2.6's brief therefore asks for its list as a file that a program can read. (2) experiments/evaluate.py takes the training seed from the checkpoint, or refuses an arm whose act.train_seed differs from it, with a test. T3.5's and T2.6's briefs and packages quote this decision.

## Why

Attempt 0's hash fixes what every later attempt is compared with, so a wrong held set or a mislabelled seed has to be found before it. (c) is not possible for the first, since the list does not exist, and the second would change the runner while T4.2a is changing the same file.

## How we would know it was wrong

Attempt 0's hash is recorded without a registered pass of both checks, or T2.6's list turns out not to be readable by a program.
