# D-0071: H2 is the primary hypothesis, and H1 becomes a secondary confirmatory family

- Date: 2026-12-23T03:44:19Z
- Actor: lead
- Session: S-0001
- Task: T1.7
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

T1.7 office-hours memo, prof-advisor, ledger seq 410, section E1. Protocol v1.2 makes H1 primary (PPO against each prompted model), on 6 to 24 pairs with the least matched budgets, and the literature already expects prompted models to trail. H2 (PPO against the tuned heuristic and pto) has 120 pairs, matched attempts and store-days, a live prior in both directions, and it anchors H4.

## Options considered

Keep H1 primary. Make H2 primary and keep H1 confirmatory at its own alpha. Make H1 and H2 co-primary. Use one composite hypothesis.

## Decision

H2 is primary. H1 stays confirmatory as a secondary family at its own alpha. The title rule (protocol 13.4) and the reporting order follow H2. Recorded before any result exists, so it is not a forking path.

## Why

The advisor's E1: the expected result should not carry the paper. Co-primary makes H1 unsupportable at 6 pairs, and a composite hides the likely split result.

## How we would know it was wrong

The G1 board finds H2 is not the question the paper is about, or Hari decides the prompted-model comparison must lead.
