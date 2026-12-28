# D-0391: What the analysis takes from the ledger: attempts, training runs, retries and official dev runs, and which of them is a second look

- Date: 2026-12-28T08:47:11Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

5.5, X8 (7.1) and 13.2 want counts that no episode holds: each arm's tuning attempts, a second completed training run of one version and seed, retries after a signal apart from those after an outage (D-0345), and the official runs on development worlds. The text leaves open how each is recognised. prof-stats ruled on the readings D4, D21, D23, D33 and D40 (events 3496, 3534, 3706); D41 and D42 are with prof-stats.

## Options considered

Attempts: (a) every tuning run by a rule on its command, (b) every run of kind tune that no decision names as attempt 0, stale or no attempt. Second looks: (a) mark by the command, (b) by version, that is code, configuration and budget, and seed; stale runs counted or not. Cause of a retry: (a) the word in the note, (b) what the failed run's files show.

## Decision

(b) in each. A run of kind tune counts as an attempt unless a decision names it otherwise, crashes included, so a forgotten entry makes the count too high and never too low. Attempt 0 is checked: the decision with its hash stands before the run, and the run shows that hash. A training run's version is its code, configuration and budget; the second completed run of one version and seed is a second look, and which was first is read from 7.1's clock if one ran on another machine. A run that is stale by 10.6 is no look. A retry stands under a signal if the failed run ended with a negative code, with 128 + n for n from 1 to 64 (uv run reports a killed process so: 137 and 139 tried with uv 0.11.12) or with the runner's own line in its log; the note's word stands beside it.

## Why

The count of attempts is the denominator of every winner's curse in S7, so it must not depend on somebody remembering a run. The note has one word, machine-lost, for a lost machine and for a process that a signal ended, and D-0345 wants the two apart.

## How we would know it was wrong

a run of kind tune that is no attempt stands without a decision (the count is then too high), or two versions of an arm share a configuration's hash (then a mark is false; for ppo-ref see section 18, point 9 of the page).
