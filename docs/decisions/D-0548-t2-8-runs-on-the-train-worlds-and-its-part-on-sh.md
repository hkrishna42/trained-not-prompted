# D-0548: T2.8 runs on the train worlds, and its part on short covers comes from a replay of basestock inside the analysis

- Date: 2026-12-29T04:23:07Z
- Actor: lead
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.8's acceptance says dev worlds. Protocol 4.2 puts the sanity ladder on train worlds, because no arm is scored on dev worlds before its attempt 0, and D-0166 fixed the 36 train worlds, seeds 0 to 4 and the criterion before any run. The lead's brief of 29 December repeated the task's wording; baseline-engineer found it (docs/review_responses/T2.8-expected.md at 91a2690a95b67997cc6ba7f41da59824689d5c9f). It also found that no run keeps what D-0537 asks for: capacity, demand, clipped days and lost units by SKU. No ladder run has been made.

## Options considered

Source of the figures by SKU: (a) the analysis plays basestock again on each train world and seed and stops unless each profit equals the recorded one; (b) the runner writes them for basestock; (c) totals of the store only

## Decision

The task text says train worlds from now on. (a) for the figures by SKU, inside experiments/ladder.py. Capacity binds on a day on which the simulator clipped the order, as env_spec 7.1 and D-0166 use it. The groups are the shelf-life classes; a class with fewer than five items keeps its name and number, and the total is left out if it would give such a class away; the number of items is the largest in any one world. D-0166's criterion stands as it is: strictly in order on every one of the 36 worlds, and the ladder counts only with 36 worlds and 180 pairs.

## Why

The protocol governs the task text (D-0081). A replay changes neither the runner, which has just passed its review, nor the simulator, which is about to be frozen, and the equality of every profit shows that it is the same episode. Totals of the store would not say what the short covers do.

## How we would know it was wrong

a replayed profit differs from the recorded one; or the short covers turn out to bind through something that no clipped order shows, such as orders that the arm holds back itself
