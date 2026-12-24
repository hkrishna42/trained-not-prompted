# D-0105: Start lanes A and B (T2.2 tests, T2.5 parameters) before G1 passes, at Hari's instruction

- Date: 2026-12-24T00:03:40Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Hari, in chat 2026-12-24: too much time on signatures, get to building now. PLAN.md section 8 puts lanes A and B after G1 and the protocol freeze (T1.9). G1 waits on items only Hari can close. T2.2 and T2.5 have their dependencies met and produce no results.

## Options considered

(a) wait for G1 and T1.9 before any phase-2 work. (b) start T2.2 and T2.5 now against the G1-candidate spec (docs/env_spec.md sha256 2626e621, protocol v1.5.4 at 0aebf89), with no result-producing runs. (c) also start T2.3 and T2.1 now.

## Decision

(b): start T2.2 and T2.5 now against the G1-candidate spec, no result-producing runs, T2.3 and T2.1 wait

## Why

Tests and a sourced parameter table produce no hypothesis results, so starting them early does not weaken the pre-registration. G1 and G2 still have to pass before anything counts. If G1 changes the spec, T2.2 and T2.5 are revised before their review. T2.3 waits for T2.2 (tests first). T2.1 waits for Hari's licence answer (Q-020), since its acceptance requires the source Hari approved.

## How we would know it was wrong

G1 changes env_spec.md in a way that makes much of T2.2 or T2.5 rework, or any run made before T1.9 is later cited as a result.
