# D-0043: Which document owns what: the env spec owns simulator mechanics, the protocol owns the experiment

- Date: 2026-12-23T02:33:34Z
- Actor: lead
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's T1.6 r1 blocking B1: docs/env_spec.md and docs/RESEARCH_PROTOCOL.md, written in parallel (T1.5 and T1.6), contradict each other on three points. (1) Whether shifted lead time, shelf life and unit cost appear in the observation (spec section 12 and D-0032 say no, protocol 8.3 says yes). (2) Clip or reject an out-of-bounds action (spec sections 6 and 14.2, D-0034 vs protocol 9.4). (3) The shift levels (spec 15.4 vs protocol 8.1).

## Options considered

Env spec owns mechanics, protocol owns experimental design, and each cites the other where they meet; The protocol is the single source and the spec copies from it; The spec is the single source and the protocol copies from it

## Decision

docs/env_spec.md owns how the simulator works: the order of events, state, observation contents, action validity and clipping, costs and accounting. docs/RESEARCH_PROTOCOL.md owns the experiment: arms, shift families and their levels and grids, world splits, seeds, metrics, budgets and analysis. Where one needs the other's content, it cites the section and does not restate values. Disagreements on the boundary go to the lead, and to the board if they touch a hypothesis.

## Why

Restated values drift, as B1 shows. Splitting by subject matches each author's scope and reviewers (sim-engineer and prof-or for mechanics, protocol-author and prof-stats and prof-rl for design). Citing instead of copying makes one file the truth for each value.

## How we would know it was wrong

A value or rule still appears with different contents in both documents after their next revisions, or a reviewer finds an item that neither document owns.
