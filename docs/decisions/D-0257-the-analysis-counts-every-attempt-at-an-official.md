# D-0257: The analysis counts every attempt at an official episode, not only the completed ones

- Date: 2026-12-25T02:03:22Z
- Actor: lead
- Session: S-0445
- Task: T3.7a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl T4.2 r2, major. Protocol 7.1's uniqueness key counts completed official episodes. Under D-0248 an episode that ends as an infrastructure failure or a budget stop leaves no completed record, so a retry without a ledger note, or a third attempt, still shows as exactly one completed episode, and C14 counts campaigns, not attempts. The runner already writes playing, not_started and infrastructure_failure to result.json, but no code reads them. T3.7a's acceptance text does not mention them and cannot be amended (Q-024).

## Options considered

(a) T3.7a's frozen analysis code counts attempts from the run folders and the ledger, with a test on constructed folders. (b) A person checks it at T3.8 and T4.7. (c) A harness check, which only Hari can add.

## Decision

(a). For each key of protocol 7.1, the analysis takes every official run in the ledger, ended or not, and counts as attempts the finished records and the episode named in playing. It lists, and stops on, any attempt after the first that has no ledger note made before that run started, any third attempt, and any episode in not_started that no later run played. Tests on constructed run folders show each of these listed, and a noted single retry accepted. T3.7a's brief and review package quote this decision and T4.7's official run waits for it. T4.7's run brief also shows that --cap-usd leaves 38 reserves (D-0248).

## Why

The rule against second looks is only as good as the code that applies it, and the fields it needs are already written. A person's check after the scores are visible is what the rule exists to avoid. The analysis is frozen before any official run, so the check cannot be shaped by a result.

## How we would know it was wrong

T3.7a's package does not quote this decision, or its tests do not include a retry without a note and a third attempt; or an official episode's folder exists whose playing entry the analysis did not count.
