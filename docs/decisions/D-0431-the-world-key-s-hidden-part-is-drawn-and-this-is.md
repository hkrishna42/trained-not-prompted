# D-0431: The world key's hidden part is drawn, and this is the SHA-256 of its file

- Date: 2026-12-28T13:24:46Z
- Actor: lead
- Session: S-0445
- Task: T2.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 13 (D-0309; approved by Hari in event 3465) gives every world a key that nobody can guess: it holds a part r of 64 hexadecimal digits, drawn once by a committed script. The draw comes after the freeze of the fitting code and the generator (D-0429, event 4107; order: event 3568) and before T2.4's first run that reads recorded sales or prices, so that nobody can choose r by what it does to a fitted store. The integrity-auditor looked at the checkout and the environment before it (event 4117).

## Options considered

There is nothing to choose: the rule allows one draw. A second one would need Hari's decision (env_spec 13), and the paper gives the number of runs of the script, failed ones included.

## Decision

The generator takes the file blobs/world-secret.txt of run R-20261228-132404-852c52 (event 4119, commit 246420cfd1d95743624eb3b2e7c119f0831e8568), and refuses any other. SHA-256 of that file: 8341d116cf2919e2d4f985e5ca4699c23d78ba85559c11575cf215a5e9220e89. Runs of the script so far, by the ledger: 1. No person and no agent opens the file or prints it before protocol 3.5 (L3) allows it; programs that only hash it may read it. It is published then.

## Why

A decision has to record the hash, and the ledger with it has to be pushed, before T2.4 starts (env_spec 13; protocol 10.10). From then on anyone can check later that the published digits are the ones that were drawn here, before a sale was read.

## How we would know it was wrong

A world of the study rests on a file with another hash, a run or a session log shows that somebody opened or printed the file, or a second draw exists without Hari's decision.
