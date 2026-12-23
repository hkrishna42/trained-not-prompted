# D-0089: Protocol worlds v5: the seal cites env_spec 14.7 and audits declared against loaded world family for every run; shifted train and dev worlds only for ppo-ref and the pre-seal bite check; calibration rules cited to env_spec 5.3; record fields declared_worlds and base_world_id

- Date: 2026-12-23T04:32:59Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0068

## Context

G1 r1, prof-rl B1: official runs declared on another family could load sealed worlds uncounted; the loader part is the spec's (D-0082, spec 14.7), the audit part the protocol's. prof-stats M3: suspect runs, holdout and criterion were not fixed before data; the spec now fixes them in 5.3 (D-0083). env_spec G1 response P1 to P4 and P8.

## Options considered

Audit: official runs only vs every run; declared against loaded family. Shifted train/dev worlds: any run vs named runs only.

## Decision

Everything in D-0068 stands, plus the following. 4.1's loader control cites env_spec 14.7: a test world loads only for official runs declared test, a shift or variant world only for official runs declared shift, train and dev worlds (shifted or not) for runs declared train or dev; T2.2 tests a run declared dev or undeclared that tries to load a sealed world. The audit lists every run of any kind whose declared_worlds does not match its loaded world_family as 14.7 defines, plus every run with a shift factor on a train or dev base other than ppo-ref's training and the pre-seal bite check; it runs at each arm freeze, before T3.7, before T6.1 and before G6. 7.1 asserts the match for every official run. 5.1 adds declared_worlds and base_world_id. 3.5 and 8.2 cite env_spec 5.3 for suspect runs, the holdout, the candidates and the criterion: the specification is selected by that criterion and T2.4 only records it; the with-and-without and unpooled fits are 5.3's second fits. D-0083 is cited for D-0070, D-0082 is listed, and 16.1 gains rows for spec 5.3 and 14.7.

## Why

Comparing the family a run declares with the family it loaded, for every run, is the check that catches the route prof-rl found, whether or not the loader holds. Citing the spec's calibration rules keeps the one-owner rule of D-0043 and fixes them before any data.

## How we would know it was wrong

An audit finds a mismatch (then the affected arm's tuning is examined and the deviation reported); or env_spec 14.3 does not carry both fields at T2.3 (then the audit cannot run and T2.3 is not passed).
