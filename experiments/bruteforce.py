"""Brute-force references for T3.3, independent of experiments/refdp.py and experiments/refmip.py.

- `expectimax`: the stochastic optimum of one SKU by plain recursion over days, every price, every order
  and every sales outcome, with the day's transition from tests/sim/simkit.py (pick_and_spoil,
  age_overnight, grid prices, section 5.1's pmf), which test-engineer wrote from the spec. It shares no
  code with the DP engine.
- `best_sequence`: the hindsight optimum of a world and seed by replaying every action sequence in
  the simulator itself. No model at all: the simulator scores each sequence.

Both are exponential and serve only tiny instances. `TINY` holds those instances: one SKU each, constructed
small configurations (env_spec 14.6), not worlds of T2.6. The tests and experiments/bounds_check.py use
them; nothing here produces a result by itself.
"""
import datetime
import functools
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests" / "sim"))  # test-engineer's spec kit
import simkit as K

from experiments import refmodel


def expectimax(world, seed, i=0, list_only=False):
    """max over non-anticipative policies of E[sum of rewards] for SKU i from the morning of day 0 of
    (world, seed), by env_spec 3's day. The initial state is read from the simulator's o_0."""
    tr = K.full_truth(world)
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    L, S, pack = int(tr.L[i]), int(tr.S[i]), int(tr.pack[i])
    cap, q_max = int(obs["capacity"][i]), int(world["q_max"])
    lo, hi = K.allowed_range(tr, i)
    prices = [5] if list_only else list(range(lo, hi + 1))
    hold = tr.regime == "constrained" and not tr.perishable[i]
    oh0 = tuple(obs["on_hand"][i].astype(int))
    pipe0 = tuple(obs["pipeline"][i, :L - 1].astype(int))
    p_ref, c, h = tr.p_ref[i], tr.c[i], tr.h[i]
    A = len(oh0)

    @functools.cache
    def V(t, oh, pipe, prev):
        if t == tr.T:
            return 0.0
        saturday = (tr.start + datetime.timedelta(days=t)).weekday() == 5
        js = [prev] if hold and not saturday else prices
        ip = sum(oh) + sum(pipe)
        best = -math.inf
        for j in js:
            p = K.grid_price(p_ref, j)
            lam = float(K.lam(tr, t, np.full(tr.N, p))[i])
            stock = sum(oh)
            probs = [K.nb_pmf(x, lam, tr.k[i], tr.pi[i]) for x in range(stock)]
            probs.append(max(0.0, 1.0 - sum(probs)))          # P(D >= stock)
            mean_d = (1 - tr.pi[i]) * lam
            outcomes = []
            for s, pr in enumerate(probs):
                if pr == 0.0:
                    continue
                left, z = K.pick_and_spoil(np.array(oh, dtype=float), s, S, tr.phi)
                end = float(left.sum())
                r = (p - c) * s - (1 + tr.d) * c * z - h * end
                if t == tr.T - 1:
                    r -= (1 - tr.v_T) * c * end
                outcomes.append((pr, r, K.age_overnight(left)))
            r_lost = -tr.pi_L * p_ref * (mean_d - sum(pr * s for s, pr in enumerate(probs)))
            for q in range(min(q_max, max(0, cap - ip) // pack) + 1):
                fee = tr.K if q > 0 else 0.0
                total = r_lost - fee
                for pr, r, aged in outcomes:
                    nxt = aged.copy()
                    if L == 1:
                        nxt[0] += q * pack
                        npipe = ()
                    else:
                        nxt[0] += pipe[-1]
                        npipe = (q * pack,) + pipe[:-1]
                    total += pr * (r + V(t + 1, tuple(int(x) for x in nxt), npipe, j))
                best = max(best, total)
        return best

    assert A == world["age_bins"]
    return V(0, oh0, pipe0, 5)


def best_sequence(world, seed, prices, orders):
    """max over every sequence of per-day actions (one (price index, order) per SKU from `prices` x
    `orders`) of the simulator's own J, and the arg max. Exhaustive: len(prices x orders)^(N T)."""
    N, T = world["N"], world["T"]
    per_day = list(itertools.product(itertools.product(prices, orders), repeat=N))
    env = K.env_for(world)
    best, arg = -math.inf, None
    for seq in itertools.product(per_day, repeat=T):
        env.reset(seed=seed)
        J = 0.0
        for day in seq:
            a = {"price": np.array([x[0] for x in day], dtype=np.int64),
                 "order": np.array([x[1] for x in day], dtype=np.int64)}
            J += env.step(a)[1]
        if J > best:
            best, arg = J, seq
    return best, arg


def demand_by_simulator(world, seed):
    """(T, N, 8): demand at every grid index, read from the simulator's own record. Demand depends on the
    day, the shock and the applied price only (env_spec 3 step 5), so eight episodes at a constant price,
    on a copy of the world with the free regime and the whole grid allowed, give the whole table. The
    copy keeps the world key, so it draws the same shocks."""
    w = json.loads(json.dumps(world))
    w["pricing_regime"] = "free"
    w["skus"]["price_range"] = [[0, 7]] * w["N"]
    return np.stack([K.rollout(K.env_for(w), K.const_policy(j), seed, w["T"]).record["demand"] for j in range(8)],
                    axis=2).astype(int)


def hindsight_dp(world, seed, i=0, max_order=None):
    """max over every action sequence of SKU i's own profit on (world, seed): an exact deterministic DP
    over the true state (on hand by age, pipeline, held index) with simkit's transition and the
    simulator's demand table. Exact for one SKU, since SKUs share nothing (env_spec 1). max_order caps
    the cases per order, to compare with best_sequence over the same actions."""
    tr = K.full_truth(world)
    D = demand_by_simulator(world, seed)[:, i, :]
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    L, S, pack = int(tr.L[i]), int(tr.S[i]), int(tr.pack[i])
    cap, q_max = int(obs["capacity"][i]), int(world["q_max"])
    lo, hi = K.allowed_range(tr, i)
    hold = tr.regime == "constrained" and not tr.perishable[i]
    p_ref, c, h = tr.p_ref[i], tr.c[i], tr.h[i]

    @functools.cache
    def V(t, oh, pipe, prev):
        if t == tr.T:
            return 0.0
        saturday = (tr.start + datetime.timedelta(days=t)).weekday() == 5
        js = [prev] if hold and not saturday else range(lo, hi + 1)
        ip = sum(oh) + sum(pipe)
        best = -math.inf
        for j in js:
            d = int(D[t, j])
            s = min(d, int(sum(oh)))
            left, z = K.pick_and_spoil(np.array(oh, dtype=float), s, S, tr.phi)
            end = float(left.sum())
            r = (K.grid_price(p_ref, j) - c) * s - (1 + tr.d) * c * z - h * end - tr.pi_L * p_ref * (d - s)
            if t == tr.T - 1:
                r -= (1 - tr.v_T) * c * end
            aged = K.age_overnight(left)
            top = min(q_max, max(0, cap - ip) // pack)
            for q in range((top if max_order is None else min(top, max_order)) + 1):
                nxt = aged.copy()
                if L == 1:
                    nxt[0] += q * pack
                    npipe = ()
                else:
                    nxt[0] += pipe[-1]
                    npipe = (q * pack,) + pipe[:-1]
                v = r - (tr.K if q else 0.0) + V(t + 1, tuple(int(x) for x in nxt), npipe, j)
                best = max(best, v)
        return best

    return V(0, tuple(obs["on_hand"][i].astype(int)), tuple(obs["pipeline"][i, :L - 1].astype(int)), 5)


# ------------------------------------------------------------------ the tiny instances
def sku_of(world, seed, i=0, list_only=False):
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    return refmodel.skus(obs, env.privileged("model"), q_max=world["q_max"], list_only=list_only)[i]


def tiny(t=4, mean=2.0, **over):
    """One SKU, tens of states: pack 2, capacity a few cases, three prices (indices 4 to 6), stock on
    hand at day 0 at several ages."""
    store = {k: over.pop(k) for k in list(over) if k not in K.make_world(n=1)["skus"]}
    sku = {"case_pack": [2], "price_range": [[4, 6]], "shelf_life": [3], "lead_time": [1],
           "log_base": [[float(np.log(mean))]] * (8 + t), "dispersion": [2.0]}
    sku.update(over)
    w = K.make_world(n=1, t=t, w=8, h=8, f=4, sku=sku, d_cap=3, n_min=2, j_init=2)
    w.update(store)
    return w


TINY = {
    "perishable-S2": tiny(shelf_life=[2], mean=2.5),
    "perishable-S3-phi": tiny(picking_share=0.5),
    "perishable-S4": tiny(shelf_life=[4], mean=1.2),
    "newsvendor-S1": tiny(shelf_life=[1], mean=1.5),
    "non-perishable": tiny(shelf_life=[0]),
    "non-perishable-L2": tiny(shelf_life=[0], lead_time=[2]),
    "perishable-L2-costs": tiny(lead_time=[2], zero_share=[0.3], order_fee=0.5, disposal_rate=0.1,
                                lost_sale_penalty=0.2, terminal_value=0.6),
    "perishable-L3": tiny(t=3, shelf_life=[2], lead_time=[3], mean=1.5),
    "constrained-perishable": tiny(pricing_regime="constrained", price_range=[[2, 7]]),
    "constrained-non-perishable": tiny(t=5, shelf_life=[0], pricing_regime="constrained", price_range=[[2, 7]],
                                       start_date="2013-03-01"),
    "constrained-non-perishable-L2": tiny(t=4, shelf_life=[0], lead_time=[2], pricing_regime="constrained",
                                          price_range=[[2, 7]], start_date="2013-03-01"),
    "elastic-shifted": K.with_shift(tiny(mean=1.5), "s_b", 3.0),
    "life-shifted": K.with_shift(tiny(shelf_life=[4]), "f_S", 2.0),
}


def short(world, t):
    """The same world cut to its first t days."""
    w = dict(world, T=t)
    w["skus"] = dict(world["skus"], log_base=world["skus"]["log_base"][:world["W"] + t])
    w["calendar"] = {"events": world["calendar"]["events"][:t + world["F"]],
                     "snap": world["calendar"]["snap"][:t + world["F"]]}
    return w
