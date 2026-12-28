# D-0408: The harness patch: what the lead ruled where Hari's 22 answers and the two first reviews left it open

- Date: 2026-12-28T10:36:09Z
- Actor: lead
- Session: S-0445
- Task: T0.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Hari said yes in chat to all 22 open questions (event 3506). The changes to protected files that follow from them, and T0.10, are in one patch (docs/ops/harness_patch). The integrity-auditor (event 3720) and red-team (event 3737) said revise. The patch was built again after the lead's rulings, which so far stood only in messages to its author. Hari signs the patch as a whole, so what goes beyond the words of the 22 answers has to be named before the signature.

## Options considered

For each open point: (a) what the reviewers proposed; (b) something narrower or wider; (c) leave it out and name it as open. The points that go beyond the 22 answers could also wait for a second patch and a second signature. Hari asked for one, not several (28 December).

## Decision

(1) A waiver for a run (N1): only the integrity-auditor or Hari may waive what stands against one finished run on that day: a second end, a call log that does not fit its count, a wrong checkout, files that are missing, changed or added. Every finding is kept in its words. The run is out for good, also if a file comes back: no claim, design figure or table rests on it, and the analysis does not count it (T3.7f). A new finding fails again. (2) Which files may be missing (B14) stands as a list in harness/policy.json and is not read from .gitignore. In the lab that made or imported a run every missing file is a failure, whatever its kind or size. (3) Three freezes are read by no arm: analysis, realism and fit (B13). When one of them changes, the analyses made under it go stale and no arm's official run does. (4) A design figure (B15) rests on dev and analysis runs alone, names the decision that defines it (--design D-xxxx), and all its runs ended before the first official run on a test, shift or variant world. (5) A task's gate cannot be amended, only Hari takes a reviewer off, and the decision has to name the task (B2). (6) Of a file copied into the paper the last copy counts, and a table goes stale like a claim (N2, N3). (7) Whether the code is clean is found by comparing the files with the commit itself, and h and the hooks start Python with -I (N4, N5). (8) Evidence that comes after a pass stands beside the passed text and replaces nothing (B8; red-team had asked to refuse it). (9) On open worlds an arm without a freeze does not go stale (red-team 17: no change). (10) The author's 17 choices in the README, under Within the parts, are taken as they stand.

## Why

(1) Without a waiver one fault that nobody can repair shuts every gate for good; with it the price is the run itself, so it buys nothing. (2) An ignore file anybody can edit must not decide between a failure and a warning. (3) The episodes of an arm do not depend on the analysis code, and a repair there must not cost weeks of runs; the analyses are cheap and are made again. (4) The first official campaigns play dev and train worlds and come before any score on a sealed world, so the seal and not the word official is the line that matters; the page of the 22 says so to Hari. (5) and (8) keep the owner's last evidence possible and the reviewer's no in force. (6) and (7) close ways found on the day in which a table, a compiled file or a planted module could stand in place of what the ledger names. All of N1 to N5 are named to Hari one by one before the signature.

## How we would know it was wrong

A waived run turns up behind a number in the paper; a file that this Mac made is missing and C4 only warns; a design figure rests on a run that ended after a sealed world was played; a gate stays shut by a fault that no command can clear; or one of the two reviewers shows in round 2 that a point opens a way that was closed before.
