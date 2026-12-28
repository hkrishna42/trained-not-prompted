# D-0442: T3.3e: a policy's simulated days follow the rule for groups alone; 8.9's two numbers of SKU-pairs stand; what holds if T2.4 chooses fewer than 33 items

- Date: 2026-12-28T13:54:26Z
- Actor: lead
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0434

## Context

D-0434 closed, by D-0409's measure, the clip rate, U_c, WR_c and e_c by shelf-life class where one to four items may have such days, and 8.9's two numbers of SKU-pairs in a small group. Protocol 10.1 and 13.5 ask for the first four always, and the authors who tune need them. The integrity-auditor has ruled on it (event 4150): D-0409 is about open files made from recorded sales. It also found that episodes.jsonl, which is public, has the sums by class in four fields (received_units_by_class, spoiled_units_by_class, unstocked_sku_days_by_class, order_clips_by_class), so that a class of fewer than ten items would be open there for each pair. By P37's shares that can happen only if T2.4 chooses fewer than 33 items; 50 give classes of 15, 15 and 20.

## Options considered

(a) D-0434 as it stands; (b) a class follows the rule for groups alone, 8.9's two numbers stand under three conditions, and a rule for fewer than 33 chosen items; (c) every figure by class always open; (d) as (b), with the four fields moved out of episodes.jsonl now.

## Decision

(b). (1) In the open files of the pilot's programs the clip rate, U_c, WR_c, e_c, the unstocked SKU-days and the table of differing days follow products.shown: open from ten items on, if no smaller class follows from them. The number of items behind them stands. (2) 8.9's number of SKU-pairs planned exactly at both levels, and of those whose kind of plan changed, stand whatever the number of items, on three conditions: for each family, direction and level over all six worlds together and never by world; no item named, and not from which kind to which; the mean price and the order quantities beside them stay under the rule for groups. (3) From D-0434 stays: the groups that Q-042 would let out are closed until Hari's answer is on file as a signed event, what is held back stands in blobs/closed.json with the reason in its open row, and no run of these programs writes a claims file. (4) If T2.4 chooses fewer than 33 items, no episodes.jsonl of a drawn world, nor a file with the same rows, goes into git until the four fields by class have moved to by_sku.jsonl, as static_profit did (D-0308), or Hari has let them out by name. The same holds for 13.5's sentences on a class of fewer than ten. The lead reads the number chosen in T2.4's open record before any arm plays a drawn world.

## Why

The days of a policy's play are an outcome of the simulator, pooled over a class, and no recorded fact of one item. Closing a rate in one public file while another has its sums protects nothing. Without 8.9's two numbers a reader could not see that a mean price moved because of the planner and not because of the shift, so holding them back would lean towards us. They give no value (event 3448). This differs from D-0419 (3): the count of plans without a markdown gives a setting of the plan that 10.10 keeps from the authors, while the kind of plan is one of the things that Q-042 asks about. (d) would change the runner before its freeze for a case that may not occur.

## How we would know it was wrong

Hari reads D-0307 as covering every simulated count that rests on one item; or an episodes.jsonl of a drawn world with a class of fewer than ten items is found in a commit; or somebody works out a value of a single item from the class rates of a constructed store with 15, 15 and 20 items.
