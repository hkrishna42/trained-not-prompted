"""Probe 2: random search over simple parametric policies for the highest profit on made-up stores.
usage: p2_search.py SEARCH_SEED POLICIES [free|constrained]. Prints the best policies, re-scored on fresh stores, beside
naive, the shipped arms and the no-cost ceiling; stops at the first episode above the ceiling or off the books."""
import sys

import numpy as np
from p1_extremes import recount
from rtkit import no_cost_ceiling, play, profit, sku_profit, store
from experiments.arms import basestock, heuristic, naive

T = 120


def draw(rng):
    return {"days": rng.uniform((0, 0, 0), (7, 14, 25)).round(1).tolist(), "price": rng.integers(3, 8, 3).tolist(),
            "alt": int(rng.integers(-3, 4)) if rng.random() < .4 else 0, "period": int(rng.integers(2, 15)), "duty": int(rng.integers(1, 7)),
            "mark": [int(rng.integers(1, 4)), int(rng.integers(0, 6)), float(rng.uniform(.2, 2))] if rng.random() < .6 else None,
            "scarce": [float(rng.uniform(.3, 2)), int(rng.integers(5, 8))] if rng.random() < .5 else None,
            "every": int(rng.choice([1, 1, 2, 3, 5, 7])), "event": float(rng.uniform(1, 3)) if rng.random() < .3 else 1.0,
            "end": [int(rng.integers(1, 15)), str(rng.choice(["none", "max", "low", "high"]))] if rng.random() < .4 else None}


def policy(z):
    def make(osp, asp, seed):
        qm, t, mu = int(asp["order"].nvec[0]) - 1, -1, None

        def act(obs):
            nonlocal t, mu
            t += 1
            life = obs["shelf_life"]
            cls = np.where(life == 0, 2, np.where(life <= 7, 0, 1))
            beta = obs["list_price"] / (obs["list_price"] - obs["unit_cost"])
            at_list = obs["sales_hist"] * obs["price_hist"] ** beta[:, None]          # sales read back to list price
            keep = obs["soldout_hist"] == 0
            new = (at_list * keep).sum(1) / np.maximum(keep.sum(1), 1)
            mu = new if mu is None else np.where(keep.sum(1) >= 7, new, mu)
            p = np.asarray(z["price"])[cls] + (z["alt"] if t % z["period"] < z["duty"] else 0)
            on = obs["on_hand"].sum(1)
            if z["scarce"]:
                p = np.where(on < z["scarce"][0] * mu, np.maximum(p, z["scarce"][1]), p)
            if z["mark"]:
                left = life[:, None] - np.arange(obs["on_hand"].shape[1])
                old = (obs["on_hand"] * ((life[:, None] > 0) & (left <= z["mark"][0]))).sum(1)
                p = np.where(old > z["mark"][2] * mu * z["mark"][0], z["mark"][1], p)
            days = np.asarray(z["days"])[cls] * (z["event"] if obs["cal_events"][1:4].any() else 1)
            q = np.ceil((mu * days - on - obs["pipeline"].sum(1)) / obs["case_pack"])
            if t % z["every"]:
                q = 0 * q
            if z["end"] and t >= T - z["end"][0]:
                q = {"none": 0 * q, "max": q + 10**6}.get(z["end"][1], q)
                p = {"low": 0 * p, "high": 0 * p + 7}.get(z["end"][1], p)
            return {"price": np.clip(p, 0, 7).astype(np.int64), "order": np.clip(q, 0, qm).astype(np.int64)}
        return act
    return make


if __name__ == "__main__":
    seed, count, regime = int(sys.argv[1]), int(sys.argv[2]), (sys.argv[3:] or ["free"])[0]
    rng = np.random.default_rng([seed, 2])

    def pairs(first):
        out = [(store(w, n=10, t=T, regime=regime), 0) for w in range(first, first + 6)]
        return [(w, s, no_cost_ceiling(w, s)) for w, s in out]

    def score(make, ps):
        out = []
        for w, s, top in ps:
            rec = play(w, s, make)
            recount(w, rec)
            assert (sku_profit(rec) <= top + 1e-6).all(), "ABOVE THE CEILING"
            out.append(profit(rec) / top.sum())
        return float(np.mean(out))

    tune, fresh, seen = pairs(200), pairs(300), []
    while len(seen) < count:
        if len(seen) > 150 and rng.random() < .6:                                      # move one of the best
            z, y = dict(seen[int(rng.integers(0, 10))][1]), draw(rng)
            for k in rng.choice(list(z), 2, replace=False):
                z[k] = y[k]
        else:
            z = draw(rng)
        J = score(policy(z), tune[:2])
        if len(seen) < 20 or J > seen[min(len(seen) - 1, 30)][0]:
            J = score(policy(z), tune)
        seen = sorted(seen + [(J, z)], key=lambda x: -x[0])
    print(f"{regime}, search seed {seed}: {len(seen)} policies, no episode above the no-cost ceiling, all books agree")
    for name, m in (("naive", naive.make), ("basestock", basestock.make), ("heuristic (attempt 0)", heuristic.make)):
        print(f"   {name:22s} share of the ceiling on fresh stores {score(m, fresh):.3f}")
    for J, z in seen[:4]:
        print(f"   found: search stores {J:.3f}, fresh stores {score(policy(z), fresh):.3f}  {z}")
