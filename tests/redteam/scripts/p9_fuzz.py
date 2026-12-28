"""Probe 9: 3-SKU, 8 to 14 day random stores over the mechanics' whole range (lead times to 4, shelf lives from 1, packs,
picking shares, fees, penalties, shifts, both regimes), played by extreme and random policies: the books against a recount,
and every profit against T3.3's hindsight bound (experiments/refmip.bound). usage: p9_fuzz.py FIRST LAST"""
import sys

import numpy as np
import storegym
from experiments import refmodel
from experiments.refmip import bound
from rtkit import make_world, sku_profit
from simkit import SHIFT_LEVELS, with_shift


def world(i):
    r = np.random.default_rng([i, 77])
    n, t, w = 3, int(r.integers(8, 15)), 12
    S = r.choice([0, 1, 2, 3, 5], n)
    price = np.round(r.uniform(.05, 12, n), 2)
    g = r.uniform(.15, .5, n)
    W = make_world(n, t, w, w, 4, params_seed=i, family="train", q_max=int(r.choice([10**6, 64])),
                   sku={"list_price": price.tolist(), "unit_cost": np.maximum(np.round(price * (1 - g), 2), .01).tolist(),
                        "case_pack": r.choice([1, 2, 4, 6, 12], n).tolist(), "lead_time": r.integers(1, 5, n).tolist(),
                        "shelf_life": S.tolist(), "price_range": [[int(r.integers(0, 6)), int(r.integers(5, 8))] for _ in range(n)],
                        "log_base": (np.log(np.exp(r.normal(.7, 1, n)))[None] + r.normal(0, .3, (w + t, n))).tolist(),
                        "elasticity": (-r.uniform(.3, 8, n)).tolist(), "dispersion": np.exp(r.uniform(-1.5, 3, n)).tolist(),
                        "zero_share": r.choice([0, .3], n).tolist()},
                   picking_share=float(r.choice([0, .25, 1])), pricing_regime=str(r.choice(["free", "constrained"])),
                   d_cap=int(r.choice([1, 3, 21])), n_min=int(r.integers(1, 4)), order_fee=float(r.choice([0, .25, 1])),
                   lost_sale_penalty=float(r.choice([0, 0, .3])), terminal_value=float(r.choice([1, 1, .5])),
                   disposal_rate=float(r.choice([0, .1])), holding_rate=float(r.choice([.1, .4])))
    if r.random() < .5:
        fac = str(r.choice(list(SHIFT_LEVELS)))
        W = with_shift(W, fac, SHIFT_LEVELS[fac][int(r.integers(0, len(SHIFT_LEVELS[fac])))])
    return W


def play(env, kind, seed, T, n, qm):
    r = np.random.default_rng([seed, 3])
    p0, q0, sched = r.integers(0, 8, n), r.integers(0, 4, n), r.random((T, n)) < r.random()
    P = r.integers(0, 8, (T, n))
    env.reset(seed=1)
    ips = []
    for t in range(T):
        p, q = {"random": (P[t], np.where(sched[t], r.integers(0, 6, n), 0)), "max": (p0, np.full(n, qm)), "none": (p0, 0 * q0),
                "swing": (np.full(n, 7 * (t % 2)), np.full(n, qm * (t % 2))), "steady": (p0, q0),
                "late": (p0, np.full(n, qm if t >= T - 3 else 0)), "dump": (np.full(n, 0 if t >= T - 2 else 5), q0)}[kind]
        ips.append(env._oh.sum(1) + env._pipe.sum(1))
        env.step({"price": np.asarray(p, np.int64), "order": np.asarray(q, np.int64)})
    return env.episode_record(), np.array(ips)


episodes, tight = 0, []
for i in range(int(sys.argv[1]), int(sys.argv[2])):
    W = world(i)
    env = storegym.StoreEnv(world=W)
    obs, _ = env.reset(seed=1)
    tr, T, n, qm = env._world.true, W["T"], W["N"], W["q_max"]
    top = np.array([bound(sku, refmodel.demand_table(obs, env.privileged("hindsight"))[:, j], time_limit=20)["bound"]
                    for j, sku in enumerate(refmodel.skus(obs, env.privileged("hindsight"), q_max=qm))])
    for kind in ("random", "random", "random", "random", "max", "none", "swing", "steady", "late", "dump"):
        rec, ip = play(env, kind, episodes, T, n, qm)
        episodes += 1
        J = sku_profit(rec)
        assert abs(J.sum() - rec["reward"].sum()) < 1e-6
        assert (J <= top + 1e-6).all(), ("ABOVE THE HINDSIGHT BOUND", i, kind, J, top)
        assert (rec["on_hand_end"] >= 0).all() and all((rec[k] >= -1e-12).all() for k in ("spoiled", "lost", "holding_cost", "purchase_cost", "cogs", "order_cost"))
        assert (ip + rec["order_placed"] * tr.pack <= obs["capacity"] + 1e-9).all(), "above capacity"
        assert np.array_equal(rec["arrivals"].sum(0) + rec["on_hand_initial"], rec["sales"].sum(0) + rec["spoiled"].sum(0) + rec["on_hand_end"][-1])
        cash = (rec["revenue"] - rec["purchase_cost"] - rec["holding_cost"] - rec["order_cost"] - rec["disposal_cost"]).sum()
        assert abs(cash - rec["cash"][-1]) < 1e-6
        tight.append(float((top - J).min() / max(1, abs(top[np.argmin(top - J)]))))
print(f"{episodes} episodes on {int(sys.argv[2]) - int(sys.argv[1])} stores: none above the hindsight bound; books agree; closest gap {min(tight):.2e} (relative)")
