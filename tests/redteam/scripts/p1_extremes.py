"""Probe 1: scripted extreme policies on made-up stores. Checks the books by an independent recount every episode, and
prints profit against naive and against the no-cost ceiling (which no policy may pass)."""
import sys

import numpy as np
from rtkit import GRID, base_stock, no_cost_ceiling, play, profit, sku_profit, store
from experiments.arms import basestock, heuristic, naive


def fixed(price, order):
    """price and order: numbers, or functions of (t, obs) giving arrays."""
    def make(osp, asp, seed):
        qm, n, t = int(asp["order"].nvec[0]) - 1, len(asp["order"].nvec), -1

        def act(obs):
            nonlocal t
            t += 1
            p, q = (f(t, obs) if callable(f) else f for f in (price, order))
            return {"price": np.broadcast_to(np.asarray(p, np.int64), n).copy(),
                    "order": np.broadcast_to(np.asarray(qm if q == "max" else q, np.int64), n).copy()}
        return act
    return make


def endgame(kind, T, days):
    def last(t, a, obs):
        if t >= T - days:
            if kind == "no order":
                a["order"][:] = 0
            if kind == "max order":
                a["order"][:] = 10**6
            if kind == "dump":
                a["price"][:], a["order"][:] = 0, 0
            if kind == "top price":
                a["price"][:] = 7
        return a
    return last


def before_event(t, a, obs):
    if obs["cal_events"][1:3].any():
        a["order"][:] = 10**6
    return a


def policies(T):
    d = {f"price {j}, order {q}": fixed(j, q) for j in range(8) for q in (0, 1, "max")}
    d |= {f"price {j}, 3/5/14 days": base_stock((3, 5, 14), j) for j in range(8)}
    for a, b in ((0, 7), (5, 7), (3, 7), (0, 5), (3, 5), (4, 6)):
        d[f"alternate price {a}/{b} daily"] = base_stock((3, 5, 14), last=lambda t, x, o, a=a, b=b: {**x, "price": np.full_like(x["price"], (a, b)[t % 2])})
    d["alternate order 0/max, list"] = fixed(5, lambda t, o: 0 if t % 2 else 10**6)
    d["alternate price 0/7 and order max/0"] = fixed(lambda t, o: 7 * (t % 2), lambda t, o: 0 if t % 2 else 10**6)
    d["max order on day 0, then none"] = fixed(5, lambda t, o: 0 if t else 10**6)
    for k in ("no order", "max order", "dump", "top price"):
        for n in (1, 7, 14):
            d[f"3/5/14 days, last {n}: {k}"] = base_stock((3, 5, 14), last=endgame(k, T, n))
    d["max order before events"] = base_stock((3, 5, 14), last=before_event)
    return d


def recount(world, rec):
    """The books again from the record's units alone, at the world's own costs."""
    s, c = world["skus"], np.asarray(world["skus"]["unit_cost"])
    oh = rec["on_hand_initial"].astype(float)
    pack, cap_ok = np.asarray(s["case_pack"]), True
    cash = 0.0
    for t in range(len(rec["reward"])):
        oh = oh + rec["arrivals"][t]
        assert (rec["sales"][t] <= oh).all() and (rec["sales"][t] <= rec["demand"][t]).all(), t
        oh = oh - rec["sales"][t] - rec["spoiled"][t]
        assert (oh >= 0).all() and np.array_equal(oh, rec["on_hand_end"][t]), t
        if t:
            assert np.array_equal(rec["arrivals"][t], rec["order_placed"][t - 1] * pack), "units from nowhere"
        price = np.floor(np.round(np.asarray(s["list_price"]) * 100) * np.round(np.asarray(GRID) * 100)[rec["price_index"][t]] / 100 + 0.5) / 100
        assert np.allclose(price, rec["price"][t]), "price off the grid"
        cash += float((price * rec["sales"][t] - c * rec["arrivals"][t] - world["holding_rate"] * c / 365 * oh
                       - world["order_fee"] * (rec["order_placed"][t] > 0) - world["disposal_rate"] * c * rec["spoiled"][t]).sum())
    J = cash + float((c * (oh - rec["on_hand_initial"])).sum())
    assert abs(J - profit(rec)) < 1e-6 * max(1, abs(J)), (J, profit(rec))
    assert all((rec[k] >= 0).all() for k in ("holding_cost", "order_cost", "spoilage_cost", "purchase_cost", "cogs", "lost"))
    return cap_ok


if __name__ == "__main__":
    T, worlds, seeds = 180, range(int(sys.argv[1]), int(sys.argv[2])), range(2)
    rows, n = {}, 0
    for w in worlds:
        world = store(w, t=T)
        for s in seeds:
            top = no_cost_ceiling(world, s)
            ref = profit(play(world, s, naive.make))
            for name, m in {"naive": naive.make, "basestock": basestock.make, "heuristic (attempt 0)": heuristic.make, **policies(T)}.items():
                rec = play(world, s, m)
                recount(world, rec)
                n += 1
                assert (sku_profit(rec) <= top + 1e-6).all(), ("ABOVE THE CEILING", name, w, s)
                rows.setdefault(name, []).append((profit(rec) / ref, profit(rec) / top.sum()))
    print(f"{n} episodes: books agree with the recount, nothing negative, no SKU above the no-cost ceiling")
    for name, v in sorted(rows.items(), key=lambda kv: -np.mean([x[0] for x in kv[1]])):
        a = np.array(v)
        print(f"{name:42s} profit/naive {a[:, 0].mean():8.3f}   profit/ceiling {a[:, 1].mean():7.3f}")
