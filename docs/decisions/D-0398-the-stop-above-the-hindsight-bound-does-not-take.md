# D-0398: The stop above the hindsight bound does not take away the outcomes under a block's first closing note

- Date: 2026-12-28T09:13:51Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The stop of D-0393 also ran on the copy of the tables for a block's first closing note. If an episode above its bound was repaired as 10.6 asks (the run stale, the episode played again, the block closed a second time), the result passed, but the copy shrank to one row in words. 10.3 has the outcomes under both notes printed, and 4.5 has both versions of every confirmatory result. T3.7e's author found it on constructed files.

## Options considered

(a) Leave it: the outcomes before a repair stay hidden, which leans towards us wherever the repair helped. (b) Compute the copy, and print what reads the bound as well, from a bound that an episode beat. (c) Compute the copy, with every figure that reads the bound 'not available (<the decision under 10.6>)', as E26 has it for a fault that cannot be repaired.

## Decision

(c), in confirm.repaired_since: it holds for an episode whose run, or hindsight's on its pair, a decision has made stale since. The copy stays a row in words under the fallback of 5.4, where the bound is the normaliser, and where something other than 10.6 took the episode out of the result; the row then names the episode.

## Why

No result moves and the copy gives no claim, so the change can only show more. T3.7f's rule, that a test rejects only if it rejects under every closing note, needs an outcome to read there. prof-stats has it as D44 for a ruling; until then this stands.

## How we would know it was wrong

a copy lacks H2's rows although the only fault was an episode that has since been repaired under 10.6, or a figure in it reads a bound that an episode beat.
