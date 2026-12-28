# D-0482: T4.6a: three places where 9.4 and 9.8 are silent, read as prof-rl has signed them: the second load gives a crash its cause and its reason, a first reply without a file has a hash of its own, and NormalDist.samples passes with the arm's seed

- Date: 2026-12-28T15:50:34Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The tests of T4.6a left some places open: D-0448 the clause that is named for a way round one, and NormalDist.samples with the arm's seed, on which events 3266 and 3613 differ; D-0449 the cause of the days after two loads that failed in different ways; and the page of the tests what attempt 0's hash is if the first reply is no complete file. prof-rl has ruled on them (event 4232, C2, C5, C6 and R2) and lets these stand as readings under a decision, without new words in the protocol. Of the other places that D-0449 left open, two lean on a comparison and wait for Hari: a load that failed is none of the two ends (C1), and an exception that is no Exception is an end of the process (C3).

## Options considered

Two loads that fail in different ways: (a) the second gives the days their cause, and the crash its reason in 4.2 (pick); (b) the first does. Several episodes that fail to load in different ways: (c) the first in the order of the pairs gives the reason (pick); (d) the last. A first reply without a file: (e) the decision holds the sha256 of the reply, and the hash of the first file is on record in its own iteration before a score of it is written (pick); (f) no hash is needed until a file comes. NormalDist.samples: (g) passes only if the check sees a keyword seed that it would accept in default_rng, by one rule for both (pick); (h) refused with any seed. The clause of a way round: (i) that of the act which the way round leads to, fixed in a table that a test compares (pick); (j) left open.

## Decision

(a), (c), (e), (g) and (i). The tests are the_second_try_gives_the_days_their_cause in test_policy_clock.py; the_reason_of_a_crash_is_the_second_try_in_the_first_episode_that_fails and without_a_first_file_the_hash_of_the_reply_is_on_record in test_policy_loop.py; and in test_policy_check.py the draws of clause 9 and the table WAYS, which a_way_round_a_clause_is_refused compares. (g) closes what D-0448 left open under (i), with event 3613 over 3266, and (i) here closes its (c). The rest of D-0448 and D-0449 stands.

## Why

9.4 tries a file once more and speaks of what follows if that fails too, so the second try is the one that failed for good; with (a) and (c) every crash has exactly one reason, and 4.2 can compare it. With (f) a loop could write scores before anything of it is on record. A seeded draw from NormalDist comes back the same as one from default_rng, so (h) would refuse a harmless file. Under (j) the author of the check would decide which crashes count as the same, and with it when the loop ends. prof-rl sees no lean in (a), (c) and (e), and a slight one towards pac in (g).

## How we would know it was wrong

a file is loaded in a third way that neither try stands for; two files that a reader would call the same crash get two clauses of the table, or the reverse; or a policy finds a draw from NormalDist that passes the check and does not come back the same.
