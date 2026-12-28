# D-0386: The stop at a SKU above its own bound covers every arm, by profits rebuilt from the recorded days

- Date: 2026-12-28T07:57:33Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0345, point 4, wants the analysis stopped if a SKU's profit in by_sku.jsonl is above that SKU's bound in hindsight's report. That file exists for naive, heuristic, oracle, oracle-list and hindsight only (5.1), so by its letter ppo, pto and the models would never be compared SKU by SKU. An episode whose total is under its bound can hide one SKU above its own.

## Options considered

(a) The five arms that write by_sku.jsonl. (b) Every arm with an episode on the same pair, by the profit by SKU that is rebuilt from its recorded days (pick).

## Decision

(b), on the blocks read and on the pilot's development pairs, with the tolerance of confirm.py's comparison by episode. The stop names the episodes and no amount. A decision named in the configuration's above_bound passes it for the episodes that it names (E26), and nothing passes it under 5.4's fallback. The table products_held_to_the_bound says how many episodes were compared and how many had no bound on their pair.

## Why

A policy that was trained on the simulator is the one that would find a fault in it, so leaving it out would leave out the arm that matters most, and that silence would lean towards us. The rebuilt profit costs nothing more, since S10 needs it anyway, and it is held against the recorded profit of every episode first.

## How we would know it was wrong

The stop fires on real episodes because of the rebuilding and not because of the bound: then an episode's rebuilt profit by SKU would differ from by_sku.jsonl for an arm that has both, which by_item() refuses before the comparison.
