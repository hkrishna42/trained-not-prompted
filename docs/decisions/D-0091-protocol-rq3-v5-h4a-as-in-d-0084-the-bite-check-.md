# D-0091: Protocol RQ3 v5: H4a as in D-0084; the bite check runs in the pilot (T3.3a) on the frozen simulator, oracle only, report only, with the reason it may not drop a family

- Date: 2026-12-23T04:36:18Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0084

## Context

D-0084 put the dev-world bite check at T2.6, before the seal. But T2.6 can finish before T3.3 delivers the oracle, and a check on an unfrozen simulator would describe a store that may still change (the same reason D-0081 moves the pilot after T2.12). prof-advisor G1 M4 asked for the check before the seal, or a written reason why not.

## Options considered

At T2.6 before the seal; in the pilot after T2.12; report only vs a pre-stated rule that drops a family that does not move the oracle.

## Decision

Everything in D-0084 stands except the bite check's timing and arms. It runs in T3.3a, after T2.12, beside the pilot: the oracle only, on the 6 dev worlds shifted to each family-direction's outermost level, declared dev, at seed 1000, against the oracle's own nominal run on the same world and seed. It reports the oracle's mean price and mean order quantity relative to nominal per family-direction. It changes nothing: no family is dropped, the grid and H4's alpha stay. Written reason: the check shows whether the optimum moves, not whether the arms are disturbed. A shift that leaves the oracle's actions unchanged still changes what the trained and tuned arms observe, so it can still move the advantage curve, which is RQ3's question; and 6 dev worlds at one seed are too thin to justify removing a pre-registered test.

## Why

Running it where the oracle first exists on the frozen simulator gives a description that holds for the campaign. A report-only check needs no particular timing relative to the seal, since nothing it shows can reach the grid.

## How we would know it was wrong

A family-direction moves neither the oracle nor any arm on test worlds (then 8.9's post-campaign check reports it, and the paper states that this test spent alpha on a shift that did not bite).
