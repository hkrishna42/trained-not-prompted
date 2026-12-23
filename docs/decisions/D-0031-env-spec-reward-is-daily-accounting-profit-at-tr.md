# D-0031: env spec: reward is daily accounting profit at true cost; leftover stock is worth its cost; day 180 is a truncation and days remaining are not observed

- Date: 2026-12-23T02:19:47Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The score J must equal the sum of daily rewards, give no end-of-episode exploit, and not favour an arm that knows when the episode ends. A stationary base-stock heuristic cannot play an end-game. Purchases are paid on receipt and the unit cost is constant within a world, so inventory at cost is unambiguous.

## Options considered

(a) cash-flow reward, leftover stock worth zero; (b) cash-flow reward plus leftover stock at unit cost as a terminal bonus; (c) accounting reward each day (revenue - cost of units sold - cost of units spoiled - holding - order fees), equal to (b) in total by telescoping, with days remaining hidden; (d) leftover stock at a salvage fraction below cost

## Decision

(c). Gymnasium truncated=True at day T, never terminated (no cash floor, see the cash-floor decision). Neither the array observation nor the text wrapper gives the episode length, the day index or days remaining.

## Why

(a) and (d) pay a policy to run stock down before the end, which no ongoing store does and which a stationary heuristic cannot copy; (b) and (c) make leftover stock neutral (bought at c, worth c), so ending high or low earns nothing except through holding cost and the spoilage after T that is not charged. (c) gives the learner the same total as (b) without a large negative reward on each delivery day. Hiding the horizon removes the information an end-game needs. The remaining leak (units that would spoil after T are valued at cost) is listed as a shortcut in docs/env_spec.md.

## How we would know it was wrong

The red-team end-game probes (stock up, or run down, over the last 14 days; T2.9) change J by more than the dev-world seed noise band, or a trained policy's orders in the last S_max+L_max days differ systematically from mid-episode orders.
