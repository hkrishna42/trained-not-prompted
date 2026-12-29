# D-0552: Two gaps the red team found while closing T2.9a: T3.7a's owed checks, and file opens in the reading of an arm

- Date: 2026-12-29T14:09:03Z
- Actor: lead
- Session: S-0445
- Task: T3.7a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Red team, event 5082, doubts (a) and (c). Protocol 7.7 gives T3.7a the rerun S15 and 8.6's check that no arm's play changed along the unit-cost directions; the acceptance of T3.7a names neither. And 4.1's list for the integrity-auditor's reading at each arm's freeze names world keys and SeedSequence; the red team's new arm on constructed stores opens store files by path, rebuilds the demand and has neither word in it. That route is the known limit of env_spec 14.5 (D-0318, D-0328, D-0345).

## Options considered

For the reading: (a) the auditor lists every file open too, from now on, and 4.1 says so in the next amendment; (b) the block on file access that T4.6a builds for policy-as-code holds for every arm; (c) leave it to env_spec 14.5

## Decision

T3.7a's acceptance names S15 and 8.6's check. For the reading (a): at every arm's freeze the integrity-auditor also lists each place where the arm's files open, read or list a file or folder, whatever the module, and each needs a reason; the sentence for 4.1 goes into protocol-author's next amendment. (b) is asked again once T4.6a's block exists.

## Why

Both only add a check and change no figure. A text owed by the protocol and named in no acceptance is easily closed over. The reading is the only thing that stops this route for a hand-written arm, so its list has to name the act and not only the words that one version of it used.

## How we would know it was wrong

an arm reaches a world file by a way that shows no file open in its text; then only a block in the process helps
