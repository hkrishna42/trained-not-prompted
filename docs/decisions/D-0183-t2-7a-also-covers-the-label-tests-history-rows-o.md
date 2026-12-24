# D-0183: T2.7a also covers the label tests: history rows oldest first, the pipeline's days-since-ordered offset, age 0 on arrival, and the regime word

- Date: 2026-12-24T06:20:49Z
- Actor: lead
- Session: S-0001
- Task: T2.7a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer T2.7 r1 major 3 and r2 major: parity tests cannot catch a label that is wrong in the same way in both the rendered text and its parser, and T2.7a's acceptance text (seq 963) names the parser, rules, tokens and, through a note, the regime-word swap, but not the other labels. prof-rl reviews T2.7a against its acceptance, and the harness cannot amend it (Q-024).

## Options considered

(a) bind T2.7a by decision to label tests that pin each rendered label to its observation field independently of the parser: history rows oldest first, the pipeline's days-since-ordered offset, stock age 0 on arrival, and the regime word. (b) a new task for label tests. (c) leave them to scratch probes.

## Decision

(a): T2.7a's review counts these label tests as part of its acceptance, and its package cites this decision

## Why

The tests belong with the other text tests, and the same agent is writing them now. A new task would add bookkeeping for the same work. Scratch probes are not evidence.

## How we would know it was wrong

T2.7a closes without a test that turns red when any of these labels is wrong in both the text and the parser.
