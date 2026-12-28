# D-0428: T2.9c: ppo is not frozen before its ten checkpoints repeat their actions; only how the policy is run may be changed for that, by a list made beforehand and without a look at a score (protocol 10.4)

- Date: 2026-12-28T13:01:26Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

At T3.6 each of the ten checkpoints of ppo plays one 180-day episode twice, and all actions have to be equal (event 3570; protocol 10.4 and 10.10, v1.10.0). The text does not say what happens if they are not. 10.4 would then treat ppo like policy-as-code, but stop 8 of 7.1 and the reproduction of 10.8 go on asking for identical replays. So the failure would come back at G3, with the first scores on the test worlds known. The ten checkpoints exist only after the official training runs, so a change of the text at T3.6 comes after official runs, and the rule on frozen files has the runs made again that it affects. In the last round of T2.9b prof-rl held an amendment at that point to be early enough (docs/review_responses/T2.9b-supplement-round4.md, section What stays open).

## Options considered

(a) leave it to an amendment at T3.6; (b) except ppo from stop 8 and from the tolerance of 10.8, as 10.8 does for days that the clock cuts in policy-as-code; (c) settle it now: ppo is not frozen before all ten repeat; only how the policy is run may be changed, by a list made before anything on it is tried; the first change with which all ten repeat is taken without a look at a score; if none helps, only a change of the text that Hari approves says what follows

## Decision

(c). The blocks are item U10 of docs/review_responses/T2.9c-supplement.md. They come into force with the next change of the text after the supplement of T2.9b, once the reviews have passed and a decision has lifted the freeze.

## Why

At T3.6 every tuning score is known and the final policy has been trained, so the pull would be towards (b), a looser check for our own arm alone. (c) can only cost ppo: it can delay its freeze or bar it. No score is read when a change is chosen, and no weight, input, setting or seed may be changed. (a) comes to the same only if nobody yields to that pull, and it would have official runs made again. The case is unlikely: the policy is feed-forward, takes the largest output, draws nothing (event 3570) and runs in a process with one thread, which I have read in the code and nobody has tried.

## How we would know it was wrong

a change on the list alters more than the last digits, so that the scores of the policy on dev worlds move by more than noise; a fault shows itself only after the freeze; or a score of the final policy in the new way had been read before the change was chosen
