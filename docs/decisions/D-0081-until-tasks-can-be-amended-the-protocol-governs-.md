# D-0081: Until tasks can be amended, the protocol governs where a task's text differs, and the lead adds tasks and enforces order at dispatch

- Date: 2026-12-23T04:17:01Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats's G1 r1 B1 and prof-rl's M1: several task texts and dependencies break the protocol's order or omit its controls. T3.8 writes the analysis code after T3.7, the official campaign; its acceptance names IQMs and bootstrap intervals, not the pre-registered sign-flip test. Nothing makes T3.5 and T3.6 wait for the pilot T3.3a. T3.5 cites a seed rule the protocol does not have. T3.2's text fixes a certainty-equivalent plan. The harness has task add but no command to amend an existing task's acceptance, dependencies or reviewers.

## Options considered

Ask Hari for a ./h task amend command (Q-024) and use an interim rule meanwhile. Add superseding tasks for every affected task. Leave the texts as they are.

## Decision

Interim, until Q-024 is answered. (1) A task's acceptance is read together with the frozen protocol; where they differ, the protocol governs, and its reviewers check against the protocol. (2) Every dispatch brief quotes the protocol controls that bind the task. (3) New task T3.7a: the analysis code is written, tested and frozen before T3.7; T3.7 waits for T3.7a. (4) The lead enforces at dispatch every ordering rule in the ledger notes: T2.4 after the band record; T3.3a after the simulator freeze (T2.12) and before T3.5 and T3.6; tuning after the T2.9 dev-window probe; T3.6 after T3.3; T3.7 after T3.7a.

## Why

It makes the protocol's order binding now, without waiting on a harness change, and the order stays auditable in the ledger.

## How we would know it was wrong

A task is dispatched out of the protocol's order, or a reviewer passes a task against its text where the protocol requires more.
