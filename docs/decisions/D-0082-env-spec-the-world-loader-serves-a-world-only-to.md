# D-0082: env spec: the world loader serves a world only to a run whose declared world family matches; shifted train and dev worlds keep their base family; the declared family is recorded

- Date: 2026-12-23T04:20:28Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

G1 r1 prof-rl B1: env_spec 16 item 16 let test, shift and variant worlds load whenever HARNESS_RUN_KIND is official. An official run declared --worlds dev (or with no --worlds) could therefore load a test world for an unfrozen arm, and the harness's freeze, G2 and campaign checks and C14, which key on the declared worlds, would not count it. Also, protocol 8.8's ppo-ref trains on shifted train worlds, and prof-advisor's M4 bite check would need shifted dev worlds, but the spec defined shift factors only on test worlds.

## Options considered

(a) keep the kind-only seal; (b) the loader serves a family only if HARNESS_WORLDS names it: declared train or dev, any kind, gives train and dev worlds (shifted or not) and small configurations; declared test needs kind official and gives test worlds only; declared shift needs kind official and gives test-based shift and variant worlds only; undeclared gives train, dev and small configurations only; (c) also refuse train and dev worlds in official test and shift runs

## Decision

(b), which includes (c) for test and shift runs. A shift factor may apply to any base world. A shifted test world is a sealed shift world; a shifted train or dev world keeps its base family, and its factor is recorded. Which runs may use shifted train or dev worlds (ppo-ref, a pre-seal bite check) is the protocol's to say and the auditor's to check. The episode record carries declared_worlds (HARNESS_WORLDS) beside the loaded world's family, base family and any shift factor or variant. T2.2 tests that an official run declared dev, or undeclared, that requests a test world is refused, and likewise a shift or variant world requested by a run declared test.

## Why

(a) is the hole prof-rl showed. (b) makes the loader and the harness's own checks read the same declaration, so a test-world load is always a counted test evaluation. Keeping shifted train and dev worlds in their base family supports ppo-ref and any bite check without adding a sealed family, and the recorded factor lets the auditor find every such run.

## How we would know it was wrong

A legitimate pre-registered run needs worlds from two declared families at once; or the harness's checks key on something other than HARNESS_WORLDS; or an audit finds a run on shifted train or dev worlds that the protocol does not allow.
