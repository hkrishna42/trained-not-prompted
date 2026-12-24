# D-0215: T3.4: per-SKU rewards are each SKU's share of the store's r_t, rebuilt from the next observation by env_spec 7 and checked to sum to the view's reward, then divided by list_price x capacity

- Date: 2026-12-24T20:13:02Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The arm view returns one store reward r_t. A shared per-SKU policy trained on the store reward gives every SKU's action the noise of every other SKU's profit (50 at full size). SKUs are independent (L1), so the store's value is the sum of per-SKU values. env_spec 7's r_t is a sum over SKUs of terms the next observation shows at book values, which equal true values on train worlds, except the lost-sale penalty and the terminal adjustment, both 0 at P44 = 0 and P46 = 1.

## Options considered

(a) store reward with a summed per-SKU value head; (b) each SKU's share rebuilt from observations with a hard check that the shares sum to r_t; (c) a reward normaliser on running return spread (VecNormalize-style)

## Decision

(b): r_i = (p_i - c_i) s_i - (1 + d) c_i z_i - h_i I_end_i - K 1(q_i > 0), with p from list_price and price_hist by D-0138's cent rule, I_end from tomorrow's on_hand bins 1 and up, and the order seen in tomorrow's age-0 on_hand at lead time 1 or pipeline bin 0 otherwise. train.sku_rewards raises unless the shares sum to r_t (rtol 1e-9). Each share is divided by the SKU's observed list_price x capacity, a structural scale constant within an episode, so no reward normaliser divides by an estimated spread.

## Why

(b) gives each SKU its own advantage without any channel beyond observations and r_t, and the sum check makes a wrong split, a world with pi_L > 0 or v_T < 1, or a shift of costs fail loudly instead of training on a wrong signal. Scaling by a positive constant per SKU leaves each independent SKU's optimal policy unchanged and puts slow and fast movers on one scale. (a) is unbiased but its variance grows with N. (c) would add a second estimated-spread normaliser to clip and test.

## How we would know it was wrong

The sum check fires on a train world (a cost the split cannot see, or book differing from true values on train worlds); or a reviewer finds that the split uses something other than the observation and r_t; or per-SKU credit turns out to hurt (a store-reward attempt scores better in T3.6).
