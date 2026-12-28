# D-0523: T4.3 waits for the rule on a reply under another name

- Date: 2026-12-28T21:00:52Z
- Actor: lead
- Session: S-0445
- Task: T4.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T4.2e is new: protocol v1.11.0's rule on served names (T2.9c, U5) is not in the client or the runner yet. T4.3 makes the study's first paid calls. T4.2e's review names prof-rl and the integrity-auditor.

## Options considered

(a) T4.3 depends on T4.2e; (b) T4.3 runs first and the rule follows before T4.4

## Decision

(a): T4.3's dependencies become T4.2, T3.5b and T4.2e. The pilot itself records the served names, and the code that tells a pilot from another run is part of T4.2e.

## Why

A paid call whose reply the rules forbid to use would be spent for nothing, and the pilot's episodes are the first test of the rule on a live answer.

## How we would know it was wrong

T4.2e turns out to need something that only the pilot can show
