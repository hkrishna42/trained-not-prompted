# D-0448: T4.6a: how its tests read 9.8's list of what a policy file may hold: ten clauses, a way round a clause is refused, and the refused words come from storegym/access.py

- Date: 2026-12-28T14:31:15Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.8, as the supplement to T2.9b leaves it, lists what a policy file that a model wrote may hold. A refused file has the first clause that it breaks as its reason, and three crashes in a row for the same reason end the loop (4.2). The text does not count its clauses. It does not say what holds for a way round one, such as a second name for a module or a function of an allowed module that runs a text as Python. It does not say what a file is that is no Python at all. Events 3266 and 3613 differ on NormalDist.samples with the arm's seed. The tests come before the code (T4.6a, points 1 to 4), so they need one answer to each, or have to leave it open.

## Options considered

The clauses: (a) ten, one for each rule that a file can break alone (pick); (b) one for each part between two semicolons. A way round a clause: (c) refused, and the clause left open where the text does not settle it (pick); (d) left to the locked process. A function that runs a text, such as typing.get_type_hints: (e) refused, as eval under another name (pick); (f) passed. A file that is no Python: (g) SyntaxError and no clause, so that it counts as a file that cannot be loaded (pick); (h) the first clause. NormalDist.samples with the arm's seed: (i) no test (pick); (j) refused; (k) passed.

## Decision

(a), (c), (e), (g) and (i), as readings R1 to R3 at the top of tests/runner/test_policy_check.py. The interface stands there too: experiments/policy_check.py with CLAUSES, ten strings in the order of the list, and check(source), which gives None or the first clause that the file breaks. The tenth clause is the names of env_spec 14.5's static check, read from storegym/access.py. The module does not lie under src/, which the freeze sim holds. Each reading stands until prof-rl reads the place otherwise.

## Why

The finer the clauses, the fewer crashes count as the same, so the loop of this rival arm ends early less often. A way round that passed would leave only the lock of the process, and 9.8 asks for a check as well. No rule of the list refuses a text that Python cannot read, and 9.8 has the type of the error as the reason of a file that cannot be loaded. Where two events differ, a test would decide in prof-rl's place.

## How we would know it was wrong

prof-rl counts the clauses otherwise; a file that a reviewer finds harmless is refused by one of these readings; or the instruction cannot give the model the list in ten clauses that it understands.
