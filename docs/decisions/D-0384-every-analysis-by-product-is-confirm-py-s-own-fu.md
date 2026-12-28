# D-0384: Every analysis by product is confirm.py's own function, on records with another profit

- Date: 2026-12-28T07:55:43Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

7.5's S10 to S14 and 5.6 ask for 7.2's means, intervals, second estimates and left-out pairs on the profit of some items (by elasticity source, without erratic short-life products) or at another price of a lost sale or of the end stock. analysis/confirm.py has all these rules for the whole store, and T3.7e's acceptance forbids a second copy of a rule. by_sku.jsonl exists for five arms only (5.1), so for ppo, pto and the models the profit by SKU has to come from the recorded days.

## Options considered

(a) Functions of their own for sums over items, with 7.2's rules written again. (b) A mask over items as an argument through confirm.py's functions. (c) A copy of the checked records whose profit, bound and price-label fields are rebuilt by SKU from the recorded days and then restricted to some items or re-scored, handed to confirm.py's gather, scored, again, ends and seed_values as they are (pick).

## Decision

(c). products.by_item() rebuilds each episode's profit by SKU from its recorded days and its world file (env_spec 14.3), and part() and rescore() make the other profit. It refuses an episode whose SKUs do not add up to the recorded profit, whose profits by SKU differ from by_sku.jsonl where that file has it, or whose world file has another sha256 than the record. 7.3's summaries and 5.4's small gaps are analysis/describe.py's.

## Why

(a) is the second copy that the acceptance forbids: a later repair in confirm.py would not reach it. (b) changes a file that another agent owns, in many places. With (c) a change of a rule reaches S10 to S14 without a line here, and every arm is treated alike. The simulator is the second implementation: the re-scored profit is what the simulator pays in a world with the other price.

## How we would know it was wrong

With every item in one source the figures by source differ from the main table's (a test holds them equal); or a rebuilt profit fails the runner's own tolerance of 1e-8 on real episodes, which would stop the analysis and show a field of 14.3 that rebuilt() does not have.
