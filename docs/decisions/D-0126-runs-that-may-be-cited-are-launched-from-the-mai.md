# D-0126: Runs that may be cited are launched from the main checkout until the harness records a worktree's own commit (Q-026)

- Date: 2026-12-24T01:23:28Z
- Actor: lead
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

./h run exec records commit and dirty from the main checkout (tools/harness.py line 708, cwd=ROOT) but runs the command in the caller's directory. A run launched from an agent's worktree therefore names the wrong commit. Seen in T2.2 run R-20261224-012055-4bbba4 (records d8aac2b, which has no tests/sim). Raised with Hari as Q-026, whose text calls it Q-025 and points to this decision as D-0125.

## Options considered

(a) launch every run that may be cited from the main checkout at a committed state, and treat worktree runs as scratch. (b) keep worktree runs and name the worktree commit in the task evidence. (c) stop using worktrees for code tasks.

## Decision

(a), with (b) as a stopgap for runs already made: worktree runs are scratch, and the evidence runs are rerun from main by run-operator after the branch is merged

## Why

The run record is what the provenance checks and the paper rely on, so it must name the code that ran. Rerunning from main after a reviewed merge is cheap for test runs. Worktrees stay useful for keeping parallel edits apart. The fix is a harness change, so it is Hari's (Q-026, possibly inside T0.10).

## How we would know it was wrong

A run made from main after a merge gives a different outcome from the worktree run it replaces, or a cited run is later found to have been launched from a worktree.
