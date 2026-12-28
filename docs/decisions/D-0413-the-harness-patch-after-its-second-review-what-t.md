# D-0413: The harness patch after its second review: what the lead ruled on the auditor's and red-team's findings, and a rule on where an analysis starts

- Date: 2026-12-28T12:11:11Z
- Actor: lead
- Session: S-0445
- Task: T0.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Both reviewers read the second version of the patch (sha256 eb3e603c86fd5f5f0506aedb8e01a93094af2968f5d253a58f8770ae8fab6dc7) and said revise: the integrity-auditor with B1, M1 and m1 (event 3909), red-team with F1 to F10 (event 3920). All that round 1 had raised is closed, but for points that were ruled open. While reading the patched code the lead found one more gap: run_is_citable() asks where an official run was started and whether its code was clean, but not where an analysis run was. A table in the paper could so rest on an analysis that ran changed code in a worktree. My rulings went to the patch's author in one message at about 10:53 UTC; this record puts them on file before the third round.

## Options considered

For each point: (a) the repair that the reviewer proposed; (b) a narrower one; (c) leave it and say so. For the whole: (d) let Hari sign the second version and repair the rest with a second patch and a second signature. Hari has asked for one signature, not several (28 December).

## Decision

All of it goes into the one patch, each point as small as it can be and with a test. (1) B1: an official run that plays no episode goes stale with the freezes analysis, realism and fit; for the campaign calibration-v1 the campaign's name decides, whether a run names worlds or not. (2) F1, blocking: the record holds the folder in which the command starts. An official run is refused unless that is the top folder of the lab's main checkout, and C4 asks the same. (3) Mine: an analysis run can back a claim, a design figure or a table only if it was started there too, with clean code. It is not refused at the start. For a design figure the same is asked of every run that it rests on, since nobody could make the number again otherwise. (4) F2 and m1: a waiver on an official run needs --decision D-xxxx, which exists and names the run. No waiver covers a file that was added after the run; Hari takes such a file away. (5) F3: the decision for a further campaign on a sealed world has to exist and to name the arm, at the start and in C14. (6) F4: the decision behind a design figure has to name the claim's ID, when it is filed and in C7. (7) F5: the guard refuses git update-ref as a whole, git reflog delete, drop and expire, and a change of core.logAllRefUpdates or of a setting that begins with gc.reflogExpire, and .git/logs/ is on the policy's list of protected paths; the lead pushes after each commit that carries the ledger. (8) F6: Hari's line first asks that .gitignore is as committed. F7 to F9 are repaired as red-team proposes. F10 is closed in another way: a command may set a HARNESS_ variable only in a lab that has HARNESS_HOME set and lies in the system's temporary folder, because the proposed test would have stopped two of the project's own tests. (9) M1: the words that Hari signs are a file in the repository, committed before the third round, and the line checks its hash too. (10) The four lab skills that describe these commands, and the numbers in docs/INTEGRITY.md, change in the same patch, since C0 covers them and a later change would cost a second signature. (11) B15, wider than in the second version: a design figure may rest on runs of every kind but smoke, and no longer on dev and analysis runs alone. The other conditions stay: no mock, finished, no fault, no waiver, no test, shift or variant world in the chain, and every run ended before the first official run on such a world. This record takes the place of two parts of D-0408: of its point (1) the words that a waiver covers files that were added, and of its point (4) that a design figure rests on dev and analysis runs alone.

## Why

F1 is blocking because the record would state something false, that main's clean code ran, and nobody could find out afterwards; an agent that tries a copy in scratch/ meets it by honest mistake. The same holds for (3): the paper's tables come from analysis runs. (1) follows Hari's answer to Q-038, a freeze that the run itself uses. (4) ties the waiver to the supplement's rule for a run that is set aside, which wants a reviewed decision; without it a poor score could be waived away with thirty characters. (5) and (6) replace a word that nobody checks by a record that somebody can read. (7) keeps the check on the ledger's history from being silenced with a typed command. (9) lets both reviewers read what the signature says before it is given. Option (d) would leave a known way to a false record in force until a second signature. (11) follows Q-041 itself: it asks about three figures that come from practice runs, and Hari said yes. H2's two rest on official runs on dev worlds since item X8 and are ordinary claims. H1's rests on the prompt tuning (protocol 7.8), whose runs are of kind tune, so the narrower rule would have refused the one figure that still needs it.

## How we would know it was wrong

An official or an analysis run behind a number of the paper turns out to have started outside the main checkout's top folder; a figure of the calibration stands after its code was changed; a waived run has no decision that names it; an honest run is refused by one of these rules and cannot be made any other way; or a reviewer shows in round 3 that one of the repairs opens a way that the second version had closed.
