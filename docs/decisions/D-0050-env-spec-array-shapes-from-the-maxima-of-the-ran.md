# D-0050: env spec: array shapes from the maxima of the ranges and the protocol grid (61 age bins, 12 pipeline bins); small configurations allowed for tests and bounds; arms reach the simulator only through an arm view

- Date: 2026-12-23T02:44:07Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.6 r1 M7: 22 age bins and 10 pipeline bins do not cover P36's range (30 days), the protocol's longer shelf lives (divisor 1/2) or lead time +4; P05's range does not respect its own rationale. M10: T3.3's brute-force check needs N of 1 or 2 and short T. Question 9: during train-world fitting (protocol 4.3) the classical arms must not read the uncensored episode record. Protocol 16.2 S2 and S3 ask for the same sizing.

## Options considered

(a) round-1 shapes; (b) shapes per world (one policy would no longer fit every world); (c) shapes fixed from the maxima of the parameter ranges and the protocol grid, recomputed by decision before G2 if the extension rule (protocol 8.2) or T2.5 exceeds them; (d) narrow the ranges to fit 22 and 10

## Decision

(c): age bins A = 2 x 30 + 1 = 61 (longest book shelf life in P36's range, times the protocol's longest shelf-life factor, plus one bin that only non-perishables reach); pipeline bins P = 7 + 4 + 1 = 12 (longest book lead time in P38's range, plus the protocol's largest lead-time shift, plus one); F in 11 to 28; the loader refuses a world that exceeds the shapes. The simulator accepts any N >= 1, T >= 1 and small packs and capacities for tests and for T3.3; official worlds use the sealed shapes. Arms receive an arm view exposing reset, step, the observation and, in training, the reward; it exposes neither episode_record nor privileged. A test checks that, and a static check rejects arm code that names either.

## Why

(d) narrows ranges for a programming convenience; (b) breaks the shared policy and the text format. (c) sizes from what any world can need, and the zero bins cost little (the text wrapper prints non-zero cohorts only). The arm view gives heuristic, pto and PPO the same censored information in training, which is prof-or's question 9.

## How we would know it was wrong

A sealed world needs more bins than the shapes (the loader then refuses it, and the shapes are recomputed by decision before any training); or the red team reaches the episode record or the privileged channel from arm code.
