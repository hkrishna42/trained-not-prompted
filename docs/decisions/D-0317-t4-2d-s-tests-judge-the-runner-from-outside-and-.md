# D-0317: T4.2d's tests judge the runner from outside, and play the old way again to compare

- Date: 2026-12-28T00:40:59Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The tests are written before the code. The red team's script, p5_static_check.py, calls ev.play() inside one process and points ev.ARMS_DIR at its arms. But an arm's arguments, environment, open files and parent process exist only when the runner starts real processes, and a test that calls play() would fix the shape of code that llm-engineer has yet to write. Condition (4) of the task also needs the present runner's records after the present runner is gone.

## Options considered

(a) Call ev.play() with ARMS_DIR replaced, as the red team did. (b) Use the command line only, in a throwaway copy of the runner's files with the test arms among the lab's arms, and keep the old records as numbers in a file. (c) As (b), but play the old way again: tests/runner/beside.py puts the arm beside the simulator in one process, with the arm seed that the runner hands over.

## Decision

(c). The red team's five arm files are kept as they were but for the line that imports their shared policy, and are started through the command line.

## Why

Of evaluate.py the tests use only the command line, main's send and sleep for the scripted double, and in beside.py summarize, model_fields and the constants TRAINED, MODEL_ARMS, PRIVILEGED and TRAJECTORY. Stored numbers would have to be made again whenever the record changes, and X1's seed rule changes those of pto and random. The seed is read from the runner, so one test covers both steps of condition (4): it holds while the arm gets the evaluation seed, and after X1's rule is switched on. That beside.py plays as the present runner does is shown by the same test, which passes on today's evaluate.py.

## How we would know it was wrong

llm-engineer has to rename something that beside.py uses, or a fault shows in the lab's own checkout that a copied tree does not show.
