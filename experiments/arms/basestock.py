"""`basestock` (D-0166): the top rung of T2.8's sanity ladder, a simple base-stock policy at the newsvendor
critical ratio (env_spec 7.1). Observation fields only (env_spec 10), no tuning.

Per SKU, each day:
- price: list (grid index 5) every day; no markdown;
- demand estimate: mean and sample sd of sales_hist over its days with soldout_hist = 0, the sd floored
  at sqrt(mean). A sold-out day is never a demand observation. With fewer than 7 such days the last
  estimate made from at least 7 is kept, so a long stockout never lowers it (protocol 4.10's rule);
- critical ratio from book values, with g = 1 - unit_cost / list_price, r = holding_rate, d =
  disposal_rate and no lost-sale penalty: g / (g + r (1-g) / 365) for a non-perishable (env_spec 7.1),
  and g / (g + (1-g)(1+d) / SL + r (1-g) / 365) for book shelf life SL >= 1 (protocol 4.10's form,
  which is 7.1's newsvendor ratio at SL = 1 and rises towards the non-perishable form as SL grows);
- order-up-to level S = mu (L+1) + z(CR) sd sqrt(L+1), with L the book lead time and daily review;
- order: the fewest whole cases that bring the inventory position (on_hand plus pipeline) to at least
  S, capped at Q_max (env_spec 6). Capacity clipping is the simulator's.

It is protocol 4.10's class H* with the parts that make H* a tuned heuristic taken out: no weekday
factors, no reorder gap (pure base-stock), no perishable cap, no outdating adjustment, no markdowns.
"""
from statistics import NormalDist

import numpy as np

LIST = 5          # grid index of list price (env_spec 6)
MIN_DAYS = 7      # in-stock days needed for a fresh estimate (protocol 4.10)
Z = NormalDist().inv_cdf


def critical_ratio(list_price, unit_cost, holding_rate, disposal_rate, shelf_life):
    g = 1.0 - unit_cost / list_price
    hold = holding_rate * (1.0 - g) / 365.0
    spoil = np.where(shelf_life > 0, (1.0 - g) * (1.0 + disposal_rate) / np.maximum(shelf_life, 1.0), 0.0)
    return g / (g + spoil + hold)


def make(observation_space, action_space, seed):
    q_max = int(action_space["order"].nvec[0]) - 1
    est = None

    def act(obs):
        nonlocal est
        sales, keep = obs["sales_hist"], obs["soldout_hist"] == 0
        n = keep.sum(axis=1)
        mu = np.where(keep, sales, 0.0).sum(axis=1) / np.maximum(n, 1)
        var = np.where(keep, (sales - mu[:, None]) ** 2, 0.0).sum(axis=1) / np.maximum(n - 1, 1)
        sd = np.maximum(np.sqrt(var), np.sqrt(mu))
        if est is None:   # the first morning: the prehistory is in stock (env_spec 8)
            est = mu, sd
        else:
            fresh = n >= min(MIN_DAYS, sales.shape[1])
            est = np.where(fresh, mu, est[0]), np.where(fresh, sd, est[1])
        mu, sd = est
        cr = critical_ratio(obs["list_price"], obs["unit_cost"], obs["holding_rate"][0], obs["disposal_rate"][0],
                            obs["shelf_life"])
        z = np.array([Z(min(max(float(c), 1e-9), 1 - 1e-9)) for c in cr])
        k = obs["lead_time"] + 1.0
        level = mu * k + z * sd * np.sqrt(k)
        ip = obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)
        cases = np.where(ip < level, np.ceil((level - ip) / obs["case_pack"]), 0.0)
        return {"price": np.full(len(cr), LIST, dtype=np.int64),
                "order": np.minimum(cases, q_max).astype(np.int64)}

    return act
