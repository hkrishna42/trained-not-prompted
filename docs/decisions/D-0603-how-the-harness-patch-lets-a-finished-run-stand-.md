# D-0603: How the harness patch lets a finished run stand: the decision holds the list, one event covers every changed freeze, and unknown files are refused

- Date: 2026-12-29T17:38:24Z
- Actor: sim-engineer
- Session: S-0445
- Task: T0.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Event 5288 gives seven points and leaves the form open. A change can touch several freezes at once (the runner is in the freeze of every model arm), can alter some episodes and not others (A7.1), and can touch files that no rule places.

## Options considered

The list of runs: (a) typed on Haris command line; (b) read from the text of the decision that the three reviewers passed. The unit: (c) one event for each freeze; (d) one event that holds each pair of trees that keeps one of the runs stale. A change that alters some episodes: (e) all runs or none; (f) every run is on the list, and those that are made again are named with --stale and never stand later. The files: (g) refuse what is known to be an arms own; (h) let differ only what is listed as the labs code, refuse what is listed as own, simulator or world, a reference arm only if the decision names 4.5, and a file on no list unless Hari names the arms own files and they are equal in both trees

## Decision

(b), (d), (f) and (h), with the lists in the policy file, which only Hari changes

## Why

(b) binds the reviews to the same list and to both trees, which the decision has to name. (d) leaves no choice between arms: every stale run of every model arm and of policy-as-code is on the one list; with (c) one arm could be signed for and another be forgotten. (e) cannot do what A7.1 asks. (g) would let a new file through in silence.

## How we would know it was wrong

a repair of the lab is refused because its file is on no list and the arms own files are not in git, as trained weights are not, or the lists turn out too long to be named in one decision
