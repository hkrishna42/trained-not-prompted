# D-0455: T2.9d: the 30 train pairs of the end-game probe are 30 different train worlds at the first seed, in hash order

- Date: 2026-12-28T15:05:24Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.7 probes an end-game added to heuristic on 30 train pairs that the script names before it runs, and gives no rule for them. The study has 36 train worlds (3.3, 3.4). Section 6 has no line for this probe's seeds. No world of the study exists, and no hash of a real world ID has been worked out.

## Options considered

(a) All pairs of the unshifted train worlds and the seeds given, seed by seed in the order given, and within a seed by ascending h(endgame, world_id) of protocol 3.1; the first 30. With 36 worlds that is 30 different worlds at the first seed, 1000. (b) The dev evaluator's shape: the first six worlds in that order at the seeds 1000 to 1004. (c) All 180 pairs in the hash order of world and seed together, the first 30. (d) T2.9's brief lists them by hand.

## Decision

(a). The program takes every world file of the folder on the command line and stops if one is missing, so nobody chooses by leaving a world out. The other probe policies play the same 30 pairs; their gains there decide nothing (4.7).

## Why

4.7 divides the spread by the root of the number of pairs, which treats the pairs as independent. Pairs of one world share its store and its parameter draw, so 30 worlds come closest to that; under (b) the same formula promises more precision than 6 worlds give. (a) is worlds times seeds, so one run of experiments/evaluate.py plays naive or oracle on it, which (c) does not allow. (d) leaves a choice to a person. Seed 1000 is the first of the dev evaluator's seeds and no test seed.

## How we would know it was wrong

T2.6 writes fewer than 30 train worlds, so that a second seed comes in and pairs share a world; or prof-stats wants the dev evaluator's clustering mirrored, which is (b).
