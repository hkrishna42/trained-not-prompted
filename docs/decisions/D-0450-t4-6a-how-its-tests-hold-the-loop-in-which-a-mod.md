# D-0450: T4.6a: how its tests hold the loop in which a model writes its policy file: experiments/pac_loop.py, a loop that can be cut into runs, what a complete file is and what the model is told of a refused attempt

- Date: 2026-12-28T14:31:29Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.8 gives pac-A and pac-B a loop of 31 iterations with one call each, and says what a call may contain, that 4.2's keep rule applies, when three equal crashes end the loop and that every file is recorded. 9.2 keeps the true parameters, the episode's length and the names of worlds and splits from the model. The text leaves open what a reply has to look like to be a complete file, and how the loop is cut into runs, when 4.2 has each attempt as a registered run and lets the loop resume after an audit. It leaves open how attempt 0's hash can be in a decision before a score, when the model writes that file inside the loop. And it leaves open what the model learns of an attempt that was not kept, and what a file is that can be loaded in some of its episodes only.

## Options considered

A complete file: (a) a reply that is one block of Python and nothing else (pick); (b) the one block of a reply with other words; (c) the last of several blocks. Runs: (d) the loop can be cut between any two iterations, with --after for the run before, and one run may play several, as the scripted one of the acceptance does (pick); (e) one run for all 31. Attempt 0's hash: (f) a run that is not told it writes the file and ends before a score, and the next one is told it (pick); (g) the loop writes it down itself. An attempt that was not kept: (h) the model learns what 9.8 lists behind its colon, and no score (pick); (i) its scores too. A file that can be loaded in some of its episodes: (j) a crashed attempt (pick); (k) scored on the others. The word dev, and what a policy raises or prints on a day: (l) not told (pick); (m) told.

## Decision

(a), (d), (f), (h), (j) and (l), as readings R9 to R14 at the top of tests/runner/test_policy_loop.py. The interface stands there in five points: main() and its arguments, the reply, the two messages of a call, the iteration in the call log, and the entries of result.json. The words of the instruction are the author's, but for three sentences that the loop offers as SAYS, so that a test finds them. Each reading stands until prof-rl reads the place otherwise. (a) costs this rival arm attempts, so it should be read first.

## Why

(a) leaves nothing to choose between: a rule that takes a block out of a reply decides which text is the file. (e) would lose every paid iteration when a run breaks off, and leaves no place for 4.2's audit. A loop cannot file a decision, so (g) would not be what 4.2 asks for. (h) and (l) keep to the list of 9.8, and an error on a day can carry what the policy saw. (j) follows 9.4, which calls the attempt a crashed one in the loop, and 4.2 judges an attempt on all of its pairs.

## How we would know it was wrong

the two models often put words around one good block, so that (a) ends a loop that the text would let go on; prof-rl reads one of R9 to R14 otherwise; or a loop of the study cannot be registered in the form of (d).
