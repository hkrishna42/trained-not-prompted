# D-0371: A bytecode file that does not match its source refuses the run; the check is built in T3.5a

- Date: 2026-12-28T06:17:49Z
- Actor: lead
- Session: S-0445
- Task: T3.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer found this while testing T4.2d. Python plays a compiled file (__pycache__/NAME.cpython-312.pyc) in place of the source when the file's header carries the source's time and size. A planted one for an arm, for experiments/evaluate.py or for src/storegym/access.py plays, also in a test run of kind official, and neither the static check nor the hashes in the run's record show it: .gitignore and the harness's own list of files leave __pycache__ out. No such file exists today. It can also happen without intent: an edit of the same size within the same second leaves the old compiled file in force.

## Options considered

(a) refuse the run if a compiled file beside a checked source differs from what that source compiles to (pick). (b) Start every process with another cache folder or without bytecode. (c) Leave it to the audit. (d) Put (a) into T4.2d now.

## Decision

(a), in the runner, for every file that it checks; for experiments/evaluate.py and src/storegym it stands where stale files are refused. The test comes first, from the test-engineer who found it; rl-engineer writes the check in T3.5a, and it is reviewed there. It is on main before the first scored run that a freeze or an audit relies on (T3.3a).

## Why

(a) names the cause and costs one compile of a few files. (b) changes how every run starts, and a caller can leave it out; the finder advises against it. (c) finds the fault after the runs, if anyone looks. (d) would hold up T4.2d, which the simulator's freeze waits for, for a case that nobody has met.

## How we would know it was wrong

A run is refused for a compiled file that Python itself made from the same source, or a planted file still plays through a route that the check does not look at.
