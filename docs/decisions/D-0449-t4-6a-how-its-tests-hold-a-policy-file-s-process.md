# D-0449: T4.6a: how its tests hold a policy file's process, its two clocks and its retry: --policy for two arms alone, each limit on a line of its own, and the stricter reading where 9.4, 9.8 and env_spec 14.5 leave two

- Date: 2026-12-28T14:31:23Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.8 refuses a policy file's process every import beyond the standard library and numpy, other files, connections and other processes. 9.4 gives it 5 seconds a day, 60 seconds until it is ended, one new start, and fallback days with a cause. The text leaves open how the runner is told the file, how a test can play without waiting for the limits, which files belong to the Python installation, whether a refusal that the file catches is a crash, whether a signal or a new folder is refused, what an answer is that cannot be written as JSON, and whether an error in make() is one of loading. 10.4 has the result give the number of days on which the process ended only now, and gives that number no name.

## Options considered

The file: (a) an argument --policy, required for pac-A and pac-B and refused for every other arm (pick); (b) a fixed path under experiments/arms/. The limits: (c) two lines of evaluate.py, DAY_SECONDS = 5 and END_SECONDS = 60, which a test rewrites in its copy (pick); (d) arguments or environment variables. The installation: (e) the files of the standard library and of numpy (pick); (f) those of every installed package. A refusal that the file catches: (g) a crash all the same (pick); (h) none. A signal to another process, a new folder: (i) refused (pick); (j) passed. An answer that cannot be JSON, such as a set: (k) an action outside the action space (pick); (l) an exception. make(): (m) part of loading (pick); (n) part of day 0. The number of 10.4: (o) ended_only_now in the entry of from_file (pick); (p) a file of its own.

## Decision

(a), (c), (e), (g), (i), (k), (m) and (o). The interface and readings R4 to R6 stand at the top of tests/runner/test_policy_process.py, R7 and R8 at the top of test_policy_clock.py. What D-0412 fixes for every arm holds here too. Three places are left open, with no test: whether a first load that failed is one of the two ends, the cause of the days that follow when two loads failed in different ways, and SystemExit on a day. Each reading stands until prof-rl reads the place otherwise.

## Why

The loop plays another file at each iteration, so a fixed path would change with each. A limit that a run can set is one that somebody can move, while a changed line of a frozen file shows. The simulator is an installed package, so (f) would let a file read its source. 9.8 calls each refusal a crash, and with (h) a file could try its ways out unseen. A signal can end the runner's process and so bring about a retry. With (k) the policy itself raised nothing, and 9.4 has a cause of its own for a wrong action. Before make() has returned there is nobody to send a morning to.

## How we would know it was wrong

a file that keeps 9.8's list is refused something that it needs; a way out is found that none of the 43 tries; a test waits for a real limit because the code keeps it elsewhere; or prof-rl reads one of R4 to R8 otherwise.
