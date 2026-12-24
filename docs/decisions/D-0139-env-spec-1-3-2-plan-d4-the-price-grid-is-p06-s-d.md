# D-0139: env_spec 1.3.2 (plan D4): the price grid is P06's default in every world and is not an observation field; the loader refuses any other grid

- Date: 2026-12-24T02:02:02Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

14.2 makes the wrapper list each SKU's allowed prices in currency and as multipliers, which needs the grid M (P06), but no section 10 field carries it; the world dict does (D-0109). P06 is a design value that no registered run varies (section 15.2; protocol 13.1), and the action space MultiDiscrete([8]*N) already fixes the grid's length.

## Options considered

(a) the loader refuses any grid but P06's default, so the grid is design knowledge like Q_max and the wrapper uses it as a constant; (b) a new observation field carrying the grid.

## Decision

(a), for every family, small configurations included. Varying P06 would first need the grid as an observation field, by decision.

## Why

A value that is the same in every world carries no world information, so it belongs in the document, not the observation. The wrapper's allowed prices are then a function of list_price, price_range and that constant, and parity is unchanged. (b) adds a field that never varies, and an action space whose size the grid fixes would still need a decision to change. The refusal makes 'no run varies P06' enforced rather than assumed.

## How we would know it was wrong

A registered run, a sensitivity or T3.3's exact-DP instances need a grid other than P06's default. Or a reviewer shows the wrapper's prices cannot be reproduced from the observation and this constant.
