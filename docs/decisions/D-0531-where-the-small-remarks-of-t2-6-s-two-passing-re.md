# D-0531: Where the small remarks of T2.6's two passing reviews go: the wording to T7.1, the shared hashes to T2.6a, PPO's never-moved inputs to T3.5

- Date: 2026-12-28T22:22:30Z
- Actor: lead
- Session: S-0445
- Task: T2.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats and prof-rl passed T2.6, each with five minors (docs/reviews/task-T2.6__prof-stats__r1.md, task-T2.6__prof-rl__r1.md). None asks for another writing of the worlds. prof-rl's questions are about an arm that reads inputs per position and about the inputs that never move in PPO's training (C_run, protocol 4.3).

## Options considered

(1) correct arms.json, result.json and the generator; (2) leave the frozen files and put each remark where it will be used

## Decision

(2). T7.1 takes the five sentences on what the worlds show. T2.6a, which is test-engineer's work on the generator anyway, adds to the test on the index that no content_sha256 is shared between open and sealed worlds. T3.5's report names every member of C_run and says why it is there; the two price_range inputs are expected in it. The rest is said here: price_hist's entry is empty, so 12 of the 13 entries name an input; constant_in_files looks at event columns only; elasticity, demand level, unit cost and shorter shelf lives move no fixed input.

## Why

The files are right and frozen, and only their labels are thin. Every arm reads its inputs through the shared layout by SKU, so prof-rl's third remark has no effect today.

## How we would know it was wrong

an arm is built that reads inputs per position; then C is taken again from the entries with scope position, as prof-rl says
