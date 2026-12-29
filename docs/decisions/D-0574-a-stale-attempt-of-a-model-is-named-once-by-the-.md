# D-0574: A stale attempt of a model is named once: by the run that passes it over or by an attempt between the two

- Date: 2026-12-29T16:12:56Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0547 (1): a stale attempt at a model's episode refuses the run unless the decision it was started with names it. test-engineer left open whether a retry of a run that such a decision opened has to name the stale attempt again (T4.2e-tests.md, section 3).

## Options considered

(a) Every run names every stale attempt again in its own decision. (b) It is enough that an attempt after the stale one, at one of its episodes, was started with a decision that names it.

## Decision

(b). result.json lists the stale attempts in every run all the same, under stale_attempts.

## Why

A retry after an outage follows a note and has no decision of its own; (a) would ask for a second decision that decides nothing new. The passing over is on record once, before any reply was seen by the later run, and every result.json shows it.

## How we would know it was wrong

The review holds that D-0547 (1) means the decision of the run itself. Then the test on Past.named() at that place becomes one on the run's own decision.
