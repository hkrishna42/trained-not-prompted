# D-0481: T4.6a: how its tests hold the loop in which a model writes its policy file, after prof-rl's rulings: one closed block is the file whatever stands around it (in place of D-0450), and what stays of R9 to R13

- Date: 2026-12-28T15:50:28Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0450

## Context

D-0450 took a reply for a complete file only if it is one block of Python and nothing else (R14), and asked that this be read first, since it costs the rival arm attempts. prof-rl has ruled otherwise (event 4232, part B). Of the other readings of D-0450 it has signed R10 and R12 as they are and R9 and R13 with a condition; R11 it finds to be the letter of 9.8 but not good design. Events 4232 and 4280 also say how the loop tells the model about an episode (part A), because a count gives away the episode's length, which 9.2 keeps from it. Protocol 9.8 has words for none of this yet: A, B, C1, C3, C4 and R11 go to Hari on one page, whose words the author of T2.9c writes. This record takes the place of D-0450 as a whole, so it repeats what stays.

## Options considered

A complete file: (a) a reply that is one block and nothing else (D-0450); (b) the one closed block of a reply, with the words around it left out; without a line that begins with three backquotes the whole reply, if Python can parse it and it defines make at its top level; and no other reply, nor one that was cut off at the token limit (pick); (c) the last of several blocks. Runs: (d) the loop can be cut between any two iterations, with --after for the run before, and each iteration has one reply for good (pick); (e) one run for all 31. Attempt 0's hash: (f) a run that is not told it writes the file and ends before a score, and the next one is told it (pick); (g) the loop writes it down itself. An attempt that was not kept: (h) the letter of 9.8, no score of it, until Hari signs (pick); (i) its mean NS and NS per world at once. A file that can be loaded in some of its episodes only: (j) a crashed attempt (pick); (k) scored on the others. The word dev, and what a policy raises or prints on a day: (l) not told (pick); (m) told.

## Decision

(b), (d), (f), (h), (j) and (l). (b) holds for pac-A and pac-B alike and is fixed before the first paid call; the words around a block and those of an incomplete reply are logged and stand in no later call, and the instruction says that no line of the file may begin with three backquotes. To (d) prof-rl's two conditions belong: a folder that another run has already gone on from is refused in --after, and a reply that was paid for in a run that broke off comes from its log and is not asked for again. The tests are what_is_a_complete_file, each_iteration_has_one_reply_for_good and those of R10 to R13 in tests/runner/test_policy_loop.py, where the interface and the readings stand. docs/review_responses/T4.6a-tests.md names the tests that go back if Hari says no to B, and the one that turns round if he says yes to R11.

## Why

With one closed block nothing has to be chosen, so (a) buys no safety, and it costs pac one of 31 iterations for each slip, and the rest of its loop after three in a row. (b) leans towards the rival, which is the safe side for our own claims. A bare word is Python too, hence make at the top level. A second reply for one iteration would be a second draw, for or against pac by whoever chooses. For (f), (j) and (l) D-0450's reasons hold: a loop cannot file a decision, 9.4 calls the attempt a crashed one, and an error on a day can carry what the policy saw. (l) leans slightly against pac, and the paper says so beside the known asymmetry of 9.8. (h) leans against pac as well, so it stands only until the change is signed.

## How we would know it was wrong

Hari does not sign B; the two models often answer with two blocks, with an open one or beyond the token limit, so that the rule still ends a loop that a person would let go on; the loop cannot tell from the runs' folders that another run has gone on from one; or a loop of the study cannot be registered in the form of (d).
