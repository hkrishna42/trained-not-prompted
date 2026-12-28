# D-0377: D-0371's check binds in a run of every kind, and judges each file where the process that loads it looks for compiled files

- Date: 2026-12-28T07:03:20Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0371 refuses a run if Python would play a compiled file that holds other code than its source. It says that for experiments/evaluate.py and src/storegym the check stands where stale files are refused, which is in official runs only. But it wants the check on main before T3.3a, and T3.3a's acceptance asks for dev runs; the tuning and every learning curve are dev runs too. Event 3579 widened the files, not the kinds of run, and test-engineer's cases for these files are all of kind official (cddae0cf6face7893cea0e7fbbcdd1445b4ebcde), so they pass under either reading. Second point: PYTHONPYCACHEPREFIX in the shell moves the compiled files of the runner's process and of the episode's into another folder. The arm's process is not told of it (env_spec 14.5's fixed list) and looks beside the source.

## Options considered

Which runs: (a) official runs only, as D-0371's words say; (b) every kind (pick); (c) every kind, but only a warning outside official runs. Where to look: (d) for every file both beside the source and in the folder that the shell names; (e) for each file where the process that loads it looks (pick); (f) refuse a run whose shell sets PYTHONPYCACHEPREFIX.

## Decision

(b) and (e). main() checks right after it has read its arguments, in the runner's process and again in each episode's: evaluate.py and storegym as that process imports it, llm_client.py for llm-A, llm-B and llm-C, and evaluate.py and src/storegym as the arm's process loads them. The files of an arm are judged with the static check in any run, those of a reference arm as the episode's process finds them and those of any other arm beside the source.

## Why

(a) leaves out the runs that D-0371 dates itself by. (c) puts the fault into a log, to be found after the runs if anyone looks, which is why D-0371 rejected the audit. The cost is small: 0.02 to 0.04 CPU seconds for nine files in a scratch timing, and the cost run on T3.5a's page measures it in place. A wrong refusal costs the deletion of one file, which the message names. (d) refuses a run for a file that no process plays, against event 3579's second point. (f) forbids the variable that event 3576 gives to the four runs before T3.3a.

## How we would know it was wrong

A run of any kind is refused for a compiled file that Python made from the same source (experiments/tests/test_compiled.py tries every source under experiments/ and src/); or a planted file plays in a process for which the check looked in another place; or the cost run shows more than a tenth of a CPU second per episode for it.
