# D-0387: The supplement takes four more small items before its second review (Y11): S7's labels, item-stores in 4.10, T3.1's run IDs from main, and two duties in 10.10

- Date: 2026-12-28T08:02:40Z
- Actor: lead
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.9b's supplement (second version, 8a1b60a) is about to go back to its four reviewers, and Hari signs once. Four small points came up beside it that each need a change of the frozen protocol. (1) prof-stats ruled on D40 of T3.7d (event 3706): S7 names a winner's curse for ppo's tuning seed and for the prompts alone, although heuristic, pto and the pac- arms were kept or dropped on the same pairs, and the configuration of ppo's ten final seeds was chosen on them too. (2) D-0383 reads "fewer than 20 SKUs in those worlds" in 4.10 as fewer than 20 distinct item-stores behind the share or the median; the text does not say so. (3) The protocol cites eight runs of T3.1 that were made in a worktree; seven were repeated from main with the same result (event 3687). (4) The supplement gives the integrity-auditor two new duties in 10.4, and the auditor's row in 10.10 does not name them. No arm has a score on a dev, test or shift world.

## Options considered

(a) Put all four in now, as item Y11, read by the reviewers whose field each is. (b) Leave them for a later amendment, with one more lift of the freeze, one more review and possibly one more signature. (c) Leave them out: S7's labels stay in the table alone, D-0383 stands beside 4.10, the paper cites the runs from main while the protocol cites the older ones, and 10.10 stays short.

## Decision

(a). S7 gets prof-stats' words of event 3706; 4.10 says item-stores as D-0383 has it; seven run IDs change as event 3687 lists them, and R-20261225-022402-5cefa8 stays; 10.10's row of the integrity-auditor names the search of the session logs and the check of replies on file. None of the four is on the list that protocol 12 reserves for Hari.

## Why

Every lift of the protocol's freeze costs a review and, until the harness patch is in, makes every run recorded under it stale, so changes are collected. S7's labels matter for what a reader takes from the table: without them only our own arm looks unselected, which leans towards us. The other three make the text say what is already decided or done.

## How we would know it was wrong

A reviewer finds that one of the four changes a confirmatory hypothesis, its pairs, its test or a store, or that a repeated run differs from the run whose ID it replaces.
