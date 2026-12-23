# D-0077: Protocol v1.3: implements the T1.7 decisions D-0071 to D-0076 and env_spec D-0070; H2 first, abstract sentences fixed per outcome, list-price oracle and pricing share, Phase 2 pilot with fixed triggers, framing rules, scope-cut order; carried minors

- Date: 2026-12-23T03:53:04Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.7
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0062

## Context

Lead's T1.7 decisions on prof-advisor's memo (seq 410): D-0071 (H2 primary, H1 a confirmatory secondary family), D-0072 (H3 a replication; S2 secondary), D-0073 (list-price oracle; pricing share; pilot before tuning, with triggers that never change the simulator, band or grid), D-0074 (framing if most SKUs are weak or edge), D-0076 (cut order); memo section D (outcome-conditional abstract sentences). env_spec D-0070 (supersedes D-0065 and D-0069), spec items T1 to T4. Carried minors: prof-stats T1.5 r3 r1 to r6; prof-rl T1.5 r3 three minors.

## Options considered

For the pilot: extra heuristic attempts beyond its 30, or the first 5 of its 30; trigger thresholds now or at the pilot. For the title rule: follow H2 alone; follow H2 and H1; exempt an outcome-neutral title.

## Decision

Everything in D-0062 stands except the following. H2 is primary and first in sections 1, 7.5 and 13; H1 is a confirmatory secondary family at alpha 0.025. 13.2 fixes the abstract's first sentence for H2 holding, a classical arm ahead, and not distinguished, plus H1's second sentence. 13.4: a directional title is kept only if H2 is supported against both classical arms and no prompted model is ahead under H1; an outcome-neutral title chosen before any result is unaffected; the scope stays these trained policies. H3 is reported as a replication; S2 secondary. oracle-list (the model-oracle with prices at list) runs on dev and in tier1-v1; pricing share PS = 1 - NS(oracle-list), secondary (5.6, S11). Phase 2 pilot after T3.1 and T3.3 and before T3.5 and T3.6: naive, oracle, oracle-list and the heuristic's attempts 0 to 5, which count towards its 30, on the dev evaluator's pairs. Triggers fixed now: always report PS_dev and NS_dev; NS_dev >= 0.9 gives the little-headroom sentence; PS_dev <= 0.1 gives the ordering-study framing; no pilot result may change the simulator, P30, the shift grid, the arms, budgets, hypotheses or analysis. 13.5 holds the framing rules, including D-0074's. 10.9 holds D-0076's cut order, and 9.6 and 8.7 state how they agree with it. Amended in D-0063, D-0064, D-0066 and D-0068: D-0070 cited throughout; the draw described as one truncation per SKU through a shared department score; the spread label's w > 0 and w = 0 cases; the holdout-selected specification; shift worlds on their base world's key (spec 13); the size-gate sentence (r1); H3 and H5 claims scoped to these arms (r2); S10 subset denominators and counts (r4); the guard 'reduces' drift (r5); the shift-seal audit at every arm freeze; T2.2 tests the loader guard variable; T4.8 checks for an end-game kept by the prompt loop.

## Why

Each item is a decision already taken by the lead or the spec, or a reviewer's minor. This records how the protocol implements them, so that the G1 board can review v1.3 against one record. Counting the pilot's attempts within the heuristic's 30 keeps budgets matched. Fixing the thresholds and the framing sentences now leaves nothing to choose after the pilot or the test results.

## How we would know it was wrong

The G1 board finds a T1.7 decision implemented differently from its record; or the pilot's thresholds of 0.9 and 0.1 are judged arbitrary enough to need prof-or's view before the freeze; or a framing rule could be met in a way the fixed sentences do not cover.
