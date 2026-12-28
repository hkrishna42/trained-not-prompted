# D-0536: One more figure before the question on corners goes to Hari: the static gain over list in money, for a whole store

- Date: 2026-12-28T22:50:25Z
- Actor: lead
- Session: S-0445
- Task: T2.6e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's advice on the ways on after env_spec 5.2's check fired (event 4904) asks for it. The mean static gain that D-0534 names weights the 11 data SKUs equally and says nothing about what they earn.

## Options considered

(1) ask Hari with the figures there are; (2) calculate the gain in money first; (3) wait for S13 on dev pairs from the pilot's first runs, which needs arms

## Decision

(2). For each of the 42 open train and dev worlds: the sum over the 50 SKUs of the static profit at the best allowed price less that at list, divided by the sum over the 50 SKUs of the static profit at list, both by storegym's static_profit at the world's true values with stock not limiting. Reported: the mean, the median, the smallest and the largest over the 42 worlds, in per cent with two decimals. Nothing by SKU, source, department or world. No arm, no key, no sealed world, no M5 file.

## Why

It uses functions that exist and a few seconds of time, and both ways that are open depend on how large the gain is for a store. prof-or named beforehand what would change the advice: more than about 1% of store profit.

## How we would know it was wrong

the mean over the worlds is far from what the equal-weight mean gives for SKUs of average profit; then one of the two programs has a fault or a few SKUs carry the store
