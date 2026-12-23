# D-0084: Protocol RQ3 v4: a direction-free slope test (H4a) gives RQ3 a confirmatory answer whatever H2 shows; an oracle-only bite check on dev worlds before the seal, reported only

- Date: 2026-12-23T04:21:21Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0063

## Context

G1 r1, prof-advisor M1: if H2 fails, every family-direction falls to categories R or U and RQ3 has no confirmatory claim; a direction-free test of the per-pair slope, independent of C2.1, would answer it either way. prof-advisor M4: the memo's pre-seal bite check (seq 410, A4) was not adopted; 8.9 checks bite only after shift-v1 runs.

## Options considered

Slope: keep the decline-only test conditional on C2.1 vs add the rising side, unconditional. Bite: post-campaign only (v1.3) vs an oracle-only check on dev worlds before the seal; reported only vs allowed to drop a family.

## Decision

Everything in D-0063 stands, plus the following. H4a: for each of the 9 family-directions, the sign-flip test of 7.2 on the per-pair slopes gamma_p in both directions, each at alpha = 0.025/9, needing no nominal advantage. The lower side is H4b's condition 2 (unchanged); the upper side is new. H4b is the break-even part, unchanged. Bite check before the seal: at T2.6, the oracle and naive run on the 6 dev worlds shifted to each family-direction's outermost level, with the dev evaluator's seeds, and the oracle's mean price and mean order quantity against nominal are reported. The result never changes the grid, never drops a family and never changes alpha; a family that does not bite on dev is reported as such and still runs. 8.9's post-campaign check stays.

## Why

H4a reuses H4b's own slope test and adds only its other side, so RQ3's first half has a confirmatory answer under the outcome our sources treat as plausible. A dev-world, oracle-only check reads no compared arm, so it reveals no learner's score; forbidding it from changing anything keeps it from becoming a pilot-driven grid change.

## How we would know it was wrong

The bite check is used to argue for cutting a family (then that cut is a deviation under 10.9 and 12); or H4a's upper side rejects in a family where the curve's points are all negative (then the paper reports the rise with the curve, and the sentence stays as fixed).
