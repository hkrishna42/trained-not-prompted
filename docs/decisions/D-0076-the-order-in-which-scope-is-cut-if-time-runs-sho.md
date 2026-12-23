# D-0076: The order in which scope is cut if time runs short

- Date: 2026-12-23T03:44:39Z
- Actor: lead
- Session: S-0001
- Task: T1.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The T1.7 memo (prof-advisor, ledger seq 410, section C) ranks what to give up first if the schedule slips, so that a cut under pressure does not land on what the paper rests on (H2, the tuned arms, the elasticity shift).

## Options considered

The advisor's order. Cut shift families earlier. Cut the language-model arms first.

## Decision

In this order: (1) H5 and the fine-tuning tier. (2) The language-model transfer set, then pac-B, then llm-C (protocol 9.6). (3) H3 as a confirmatory claim; it becomes descriptive. (4) Shift seeds 0-9 down to 0-4 (protocol 8.7). (5) Last, and only by a recorded deviation, shift families: unit-cost books first, keeping elasticity and demand level to the end, with alpha kept at 0.025/9 and the cut family reported as not run. Never cut: the tuned heuristic and pto at full budget, the oracle and normaliser, any seed or world in the report, or H2.

## Why

Elasticity is the error that trace replay cannot supply, and it is why RQ3 exists. H2 is primary (D-0071).

## How we would know it was wrong

Scope is cut outside this order without a recorded deviation.
