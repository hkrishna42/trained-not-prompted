# D-0073: A Phase 2 pilot that could prove us wrong, and the pricing share, pre-registered with fixed triggers

- Date: 2026-12-23T03:44:19Z
- Actor: lead
- Session: S-0001
- Task: T1.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Memo seq 410, B. The cheapest test, before any PPO training, is a set of dev-world runs: naive, the oracle, an ordering-only oracle with prices held at list, and the heuristic with a small tuning budget. Two numbers decide a lot: the pricing share of the gap, (oracle minus list-price oracle) divided by the gap, and the heuristic's NS.

## Options considered

Run it in Phase 2 with its triggers written now. Run it without written triggers. Skip it.

## Decision

Register it in the protocol before the freeze. The list-price oracle becomes a pre-registered secondary quantity on dev and test worlds. The pilot runs as registered dev runs before any T3.x tuning. The protocol fixes now what each pilot result triggers: the pricing share is reported, and if the heuristic's NS is near 1 or the pricing share near zero, the paper says so and is reframed. No trigger may be a change to the simulator, the margin band or the shift grid to give the trained policy room.

## Why

In a few CPU hours it shows whether the joint pricing claim and H2's headroom are real. Written triggers stop a forking path at the level of the environment.

## How we would know it was wrong

A pilot result is used to change the simulator, the margin band or the shift grid after it is seen.
