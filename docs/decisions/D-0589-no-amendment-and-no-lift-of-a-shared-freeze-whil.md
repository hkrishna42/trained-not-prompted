# D-0589: No amendment and no lift of a shared freeze while a campaign of an arm whose answers may not repeat is running or unread

- Date: 2026-12-29T16:57:25Z
- Actor: lead
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Reviews of the sixth amendment, item A7 (events 5258 and 5264): the harness treats a run made before an amendment as stale, so a finished episode of a language model could back no claim, and drawing it again is a second draw. prof-rl adds that single episodes could be chosen for a redraw once scores are known, and that policy-as-code arms belong in the rule, because a replay of theirs need not repeat. No official run exists.

## Options considered

(a) ask Hari now for a harness that can let a run stand after an amendment; (b) a rule that avoids the case, and Hari's harness change only if it is ever needed; (c) the draft's words alone

## Decision

(b). From the first official run of an arm that calls a model or runs a model's code until its episodes have entered the closed analysis, no amendment goes in and no freeze that the arm uses is lifted. A broken-off episode is finished first. If a change cannot wait, Hari is asked before it, with the list of that arm's finished and broken episodes, what in the change touches them, and whether any score of them had been read; an episode can then stand only with a harness that he has approved for it. The amendment's A7 says the same with the reviewers' words.

## Why

It costs nothing before the first official run, needs no change of the harness now, and closes the choice after a result. Everything that needs an amendment is to be found before G5.

## How we would know it was wrong

a fault is found in the middle of a campaign that has to be repaired in a frozen file; then the way in the last part applies
