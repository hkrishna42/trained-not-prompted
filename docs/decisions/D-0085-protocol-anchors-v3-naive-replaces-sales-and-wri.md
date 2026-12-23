# D-0085: Protocol anchors v3: naive replaces sales and write-offs; the oracle's quality is checked against exact DP in both price modes; the oracle is called the reference planner; the pricing share is the planner's

- Date: 2026-12-23T04:22:38Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0059

## Context

G1 r1. prof-or M1: naive's counter grew only by sales, so spoiled units were never re-ordered and naive decayed on perishables, inflating D. prof-or M3: the pricing share and the headroom sentence depend on the oracle's quality, and the only check was a brute-force test on tiny instances. prof-stats m2: PS measures this planner's realised pricing value. prof-or m2, m3: 'list is the static optimum' ignores inventory costs; report D / J_oracle.

## Options considered

Naive: keep sales-only replacement with an argument, or replace sales plus write-offs. Oracle quality: no further check; exact-DP gap on full-T single-SKU instances in both price modes; NS_h on dev. Headroom wording: 'little headroom' vs 'relative to the reference planner'.

## Decision

Everything in D-0059 stands, plus the following. naive's counter grows by the previous day's sales plus write-offs, so it holds its initial inventory position; D is smaller on perishables than under v1.3's rule, and the sign of every paired difference is unchanged. T3.3 reports the optimality gap of oracle and oracle-list against exact DP on the largest single-SKU instances it can solve exactly (short shelf life, short lead time, T = 180), prices free and at list, and the exact pricing share there beside the planner's. The paper calls the oracle 'the reference planner'. The pilot also reports the oracle's and the heuristic's NS_h on dev. 5.6 says PS is the pricing value this planner realises. 'List is the static optimum' carries 'ignoring inventory costs'. D / J_oracle is reported in the pilot and in tier1-v1.

## Why

A replenishment rule that never replaces spoiled stock is not one any store runs, and it would scale every NS by an artefact. A quality check that reads no compared arm creates no fork, and it is the only way a reader can tell planner shortfall from pricing value.

## How we would know it was wrong

T3.3's exact-DP gap is large in one price mode and small in the other (then PS mixes planner quality and pricing value, and the paper says so beside it); or no single-SKU instance with T = 180 is exactly solvable (then the largest solvable T is reported).
