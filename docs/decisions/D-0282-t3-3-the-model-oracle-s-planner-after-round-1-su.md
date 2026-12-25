# D-0282: T3.3: the model-oracle's planner after round 1 (supersedes D-0235): an age-blind plan orders as the twin would on the day the order lands (t + L - 1) and prices as the twin would today at the stock on hand; base-stock rules unchanged

- Date: 2026-12-25T09:01:01Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0235

## Context

prof-or's T3.3 round 1 (blocking, confirmed by the lead) found that at L > 1 Choice.act read the L = 1 twin's plan at day t at the stock projected to the morning of t + L - 1. The twin's order of day tau lands on tau + 1, so the order was chosen for demand L - 1 days too early, and today's price was set from the projected stock, not the shelf. prof-rl found 3, 3 and 4 replans at d_L +2, +4, +6, which the documentation said could not happen. The L = 5 test used flat demand and could not see either.

## Options considered

(a) order = the twin's order of day t + L - 1 at the projected stock; price = the twin's price of day t at the stock on hand; both stocks clipped to the twin's top state; no order when t + L - 1 > T - 1. (b) read both at day t + L - 1 at the projected stock (the price would then be chosen for a future day's shelf). (c) drop age-blind candidates at L > 1 and keep the restricted DP and the base-stock rules. (d) a twin that carries the pipeline (state explosion again: the reason these SKUs were restricted).

## Decision

(a), in refdp.Choice.act and its vectorised copy refdp.actions (a test checks them equal state by state). At L = 1, t + L - 1 = t and the projection is the position itself, so nothing changes there unless a state lay above the twin's top, where (a) clips instead of replanning.

## Why

(a) matches arrival days exactly (both orders land on the morning of t + L) and lets today's price act on today's shelf. (b) prices for the wrong shelf. (c) discards candidates that still win after the fix (scratch, weekly pattern at L = 4, 300 paths: the misread age-blind plan lost to a weekday-aware order-up-to rule by z about -20, the corrected one beat it by z about +12). (d) reopens what the budget closed. Clipping makes the plan defined on every state, so a played policy is always the valued one. Test-first: test_at_a_long_lead_time_the_age_blind_branch_follows_the_week (weekly pattern, L = 4, against a weekday-aware order-up-to rule written in the test) and test_an_age_blind_plan_knows_every_state_and_orders_nothing_that_lands_after_the_horizon fail on 7d84c62 and pass on 0c6bdfe (R-20261225-023340-4371a0, 140 passed). The replans' cause was found by a scratch diagnosis of 7d84c62 (all ten were age-blind plans whose projected stock lay 1 to 20 units above the twin's top state), and the clip removes it.

## How we would know it was wrong

the weekly tests fail; choose() on the branches section's solvable instances picks a candidate other than the best by exact value; a plain rule written for a check beats the chosen plan on fresh model paths by more than sampling error at any L; the oracle replans at any level for a reason other than a left-out sales outcome; naive beats the oracle on a SKU by more than sampling error at any level (lead_time naive check); or any L = 1 output of the reference runs moves for a reason other than the grid of D-0232's successor (none moved: R-20261225-024533-c9838a and R-20261225-033722-91530c against the earlier cited runs).
