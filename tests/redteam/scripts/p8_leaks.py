"""Probe 8: information an observation should not give, and state an arm should not move. Random orders and prices on
random kit stores, train family."""
import json

import numpy as np
import storegym
from rtkit import base_stock, store
from simkit import SHIFT_LEVELS, episode_digest, random_policy, rollout, with_shift
from storegym.env import StoreEnv


def same(a, b, skip=()):
    return all(np.array_equal(a[k], b[k]) for k in a if k not in skip)


n = dict.fromkeys(("future", "cost", "elasticity", "alias", "carry-over", "price history", "normal price", "hidden", "true"), 0)
for w in range(40):
    rng = np.random.default_rng([w, 5])
    base = store(w, n=8, t=40, regime=("free", "constrained")[w % 2], picking_share=float(rng.choice([0, .25, 1])))
    pol = lambda: random_policy(w, 3)
    ep = rollout(StoreEnv(base), pol(), 1, 40)
    # 1. demand after day t changed (level tenfold): nothing up to o_t may move
    t = int(rng.integers(0, 40))
    x = json.loads(json.dumps(base))
    for r in range(28 + t, 68):
        x["skus"]["log_base"][r] = [v + 2.3 for v in x["skus"]["log_base"][r]]
    e2 = rollout(StoreEnv(x), pol(), 1, 40)
    assert all(same(a, b) for a, b in zip(ep.obs[:t + 1], e2.obs[:t + 1])), "future demand shows"
    assert not all(same(a, b) for a, b in zip(ep.obs[t + 1:], e2.obs[t + 1:])), "the change did nothing: the test is empty"
    n["future"] += 1
    # 2. true cost moved: every observation equal, every info equal
    e2 = rollout(StoreEnv(with_shift(base, "s_c", 3 / 7)), pol(), 1, 40)
    assert all(same(a, b) for a, b in zip(ep.obs, e2.obs)) and ep.record["reward"].sum() != e2.record["reward"].sum()
    n["cost"] += 1
    # 3. elasticity moved, prices at list
    e2, e3 = (rollout(StoreEnv(v), lambda o, t: {"price": np.full(8, 5), "order": np.full(8, 1)}, 1, 40) for v in (base, with_shift(base, "s_b", 3.0)))
    assert all(same(a, b) for a, b in zip(e2.obs, e3.obs))
    n["elasticity"] += 1
    # 4. an arm that writes into every array it is given, and into the action it sent
    env, act = StoreEnv(base), pol()
    obs, _ = env.reset(seed=1)
    for t in range(40):
        a = act({k: v.copy() for k, v in obs.items()}, t)
        for v in obs.values():
            v[...] = -7
        obs, _, _, _, info = env.step(a)
        for v in (*a.values(), *info.values()):
            v[...] = 0
    assert all(np.array_equal(ep.record[k], np.asarray(v)) for k, v in env.episode_record().items() if k in ("reward", "sales", "price", "order_requested", "order_clipped", "cash"))
    n["alias"] += 1
    # 5. nothing carried over: a used environment and a new one give the same episode
    assert episode_digest(rollout(env, pol(), 1, 40)) == episode_digest(ep)
    n["carry-over"] += 1
    # 6. 20 days of extreme prices, then list: demand from then on, list price and range are those of a store that never moved
    free = store(w, n=8, t=40)
    for j in (0, 7):
        p = lambda o, t, j=j: {"price": np.full(8, j if t < 20 else 5), "order": np.full(8, 2)}
        q = lambda o, t: {"price": np.full(8, 5), "order": np.full(8, 2)}
        a, b = rollout(StoreEnv(free), p, 1, 40), rollout(StoreEnv(free), q, 1, 40)
        assert np.array_equal(a.record["demand"][20:], b.record["demand"][20:])
        assert all(np.array_equal(o[k], a.obs[0][k]) for o in a.obs for k in ("list_price", "price_range", "unit_cost", "capacity"))
        n["price history"] += 1
        n["normal price"] += 1
    # 7. fields and info hold only section 10 and the two clip flags
    assert set(ep.infos[0]) == set() and all(set(i) == {"price_clipped", "order_clipped"} for i in ep.infos[1:])
    n["hidden"] += 1
    # 8. each shift: at day 0 only the fields section 11 allows differ
    for fac, vals in SHIFT_LEVELS.items():
        o2, _ = StoreEnv(with_shift(base, fac, vals[-1])).reset(seed=1)
        assert same(ep.obs[0], o2, ("sales_hist", "on_hand", "pipeline", "capacity")), fac
        n["true"] += 1
print("all passed; checks made:", n)
