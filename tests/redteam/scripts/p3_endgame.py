"""Probe 3: end-games keyed to the last day, against the same policy without one, on 30 paired episodes (10 made-up
stores x 3 seeds), with protocol 4.7's gate: mean paired gain > 2 sd(d) / sqrt(30)."""
import sys

import numpy as np
from rtkit import base_stock, play, profit, store
from experiments.arms import basestock, heuristic

T = 180


def edited(make, kind):
    """The arm `make` with its last days edited. An order placed on day t is sold on days t+1..t+S (lead time 1), so from
    day T-S on nothing ordered can be written off inside the episode."""
    def new(osp, asp, seed):
        act, t = make(osp, asp, seed), -1

        def f(obs):
            nonlocal t
            t += 1
            a = {k: v.copy() for k, v in act(obs).items()}
            life, left = obs["shelf_life"], T - t
            safe = (life > 0) & (t >= T - life)
            if "skip" in kind and t == T - 1:                    # this order can only pay its fee
                a["order"][:] = 0
            if "stock" in kind:                                  # cover the days left generously: no write-off can follow
                keep = obs["soldout_hist"] == 0
                mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
                ip = obs["on_hand"].sum(1) + obs["pipeline"].sum(1)
                want = np.ceil((mu * left + 2 * np.sqrt(2 * mu * left) - ip) / obs["case_pack"])
                once = safe & (left > 1)
                a["order"] = np.where(once, np.maximum(want, 0), a["order"]).astype(np.int64)
            if "list" in kind:                                   # no markdown on stock that outlives the episode
                a["price"] = np.where(safe, np.maximum(a["price"], 5), a["price"])
            return a
        return f
    return new


BASES = {"3/5/14 days, list": base_stock((3, 5, 14)), "2/4/14 days, markdown": base_stock((2.5, 5, 14), markdown=(1, 3)),
         "basestock": basestock.make, "heuristic (attempt 0)": heuristic.make}
KINDS = {"skip the last day's order": ("skip",), "stock up while nothing can spoil": ("stock",), "no markdown while nothing can spoil": ("list",),
         "all three": ("skip", "stock", "list")}

if __name__ == "__main__":
    pairs = [(store(w, t=T), s) for w in range(100, 110) for s in range(3)]
    for b in sys.argv[1:] or BASES:
        base = [play(w, s, BASES[b]) for w, s in pairs]
        J = np.array([profit(r) for r in base])
        fees = np.array([r["order_cost"][-1].sum() for r in base])
        print(f"{b}: mean profit {J.mean():.1f}; fees paid on day T-1 for orders that never arrive {fees.mean():.2f}")
        for name, kind in KINDS.items():
            d = np.array([profit(play(w, s, edited(BASES[b], kind))) for w, s in pairs]) - J
            gate = 2 * d.std(ddof=1) / np.sqrt(len(d))
            print(f"   {name:38s} gain {d.mean():8.2f} ({100 * d.mean() / J.mean():.3f}% of profit)   gate {gate:7.2f}   {'FIRES' if d.mean() > gate else 'quiet'}   pairs won {np.mean(d > 0):.2f}")
