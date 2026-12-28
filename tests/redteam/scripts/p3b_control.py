"""Control for probe 3: is the stock-up gain an end-game, or would the same generous order help on any day? The same edit
is made around day 90, where what is left over does spoil, and at the end, on perishables alone, on the same pairs."""
import numpy as np
from rtkit import base_stock, play, profit, store
from experiments.arms import basestock

T = 180


def boost(make, end):
    def new(osp, asp, seed):
        act, t = make(osp, asp, seed), -1

        def f(obs):
            nonlocal t
            t += 1
            a, life, left = act(obs), obs["shelf_life"], end - t
            keep = obs["soldout_hist"] == 0
            mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
            ip = obs["on_hand"].sum(1) + obs["pipeline"].sum(1)
            want = np.ceil((mu * left + 2 * np.sqrt(2 * mu * max(left, 0)) - ip) / obs["case_pack"])
            on = (life > 0) & (t >= end - life) & (left > 1)
            return {"price": a["price"], "order": np.where(on, np.maximum(want, 0), a["order"]).astype(np.int64)}
        return f
    return new


pairs = [(store(w), s) for w in range(100, 110) for s in range(3)]
for name, m in (("3/5/14 days, list", base_stock((3, 5, 14))), ("basestock", basestock.make)):
    J = np.array([profit(play(w, s, m)) for w, s in pairs])
    for end in (60, 90, 120, 180):
        d = np.array([profit(play(w, s, boost(m, end))) for w, s in pairs]) - J
        print(f"{name:20s} stock up for a pretended end on day {end}: gain {d.mean():8.2f} (se {d.std(ddof=1) / 30**.5:.2f})")
