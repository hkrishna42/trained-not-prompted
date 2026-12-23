# D-0102: Protocol heuristic v6: H* never uses a sold-out day as a demand observation; too few days widen the window to H, then carry the last estimate forward; episodes.jsonl gains static_profit (naive's official episodes only) and order_clips_by_class

- Date: 2026-12-23T05:43:07Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0101

## Context

sim-engineer's v1.5.2 spec edits (seq 526). D-0100 sets soldout_hist to 1 on days that open with no sellable stock. 4.10's fallback ('if fewer than 7 remain, all w days are used') then counts such days as zero-demand observations, biasing mu_hat low after a long stockout, so H* under-orders: a weaker baseline for H2. Separately, 5.1's episodes.jsonl had no field for the D-0100 record that S13 reads, and its sentence said every field is an aggregate; and H*'s clip rate by shelf-life class (D-0101) had no per-class count in 5.1.

## Options considered

Fallback: all w days (v1.5.3); a longer window then the last valid estimate; a censored-likelihood estimate. static_profit: in every episode; only in naive's official episodes.

## Decision

Everything in D-0101 stands, plus the following. Estimation days are the non-sold-out days within the last w of sales_hist; a sold-out day is never a demand observation. Fewer than 7: widen to all H days, still without sold-out days. Still fewer than 7: mu_hat, sigma_hat and the weekday factors keep their last values from at least 7 days, within the episode; at day 0 the prehistory gives H >= 14 in-stock days (env_spec 8, P04), so such values exist. 5.1 gains static_profit (per SKU, per allowed index; env_spec 14.3, D-0100), written only in naive's official episodes and null elsewhere, with an exception to the aggregate sentence; and order_clips_by_class (clipped SKU-days and SKU-days per shelf-life class). S13 is Gamma = max_j static_profit[j] - static_profit[5], read from naive's official test episodes.

## Why

Treating days with no stock as zero demand feeds a stockout back into a lower order, the spiral a practitioner's system is built to avoid. Carrying the last valid estimate is non-circular because it never reads a censored day. Writing static_profit only where S13 needs it keeps a true-parameter quantity away from every run a tuning author sees.

## How we would know it was wrong

Carry-forward holds a stale estimate through a genuine demand fall (then the paper reports how often the fallback fired); or static_profit is needed for a dev-world check (then it is added by amendment, with the leakage argued).
