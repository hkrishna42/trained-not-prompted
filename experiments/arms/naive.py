"""`naive` (protocol 4.5): list price every day; one-for-one replenishment in whole cases. Deterministic,
no tuning, observation fields only (env_spec 10).

Each SKU keeps a count u, starting at 0. On every day after the first, u grows by yesterday's sales
plus yesterday's write-offs (the last column of sales_hist and spoiled_hist); on the first day it does
not, because the initial pipeline already replaces the prehistory's demand (env_spec 8). The order is
n = floor(u / case_pack) cases and u falls by n * case_pack. Protocol 4.5 does not say what happens when
n exceeds Q_max: the order is Q_max and the rest stays in u, so the action stays inside the space
(env_spec 6), as tests/sim/simkit.py's naive_policy reads it. Capacity clipping is the simulator's.
"""
import numpy as np

LIST = 5  # grid index of list price (env_spec 6)


def make(observation_space, action_space, seed):
    q_max = int(action_space["order"].nvec[0]) - 1
    u = None

    def act(obs):
        nonlocal u
        pack = np.rint(obs["case_pack"]).astype(np.int64)
        if u is None:
            u = np.zeros_like(pack)
        else:
            u = u + np.rint(obs["sales_hist"][:, -1] + obs["spoiled_hist"][:, -1]).astype(np.int64)
        n = np.minimum(u // pack, q_max)
        u = u - n * pack
        return {"price": np.full(pack.shape, LIST, dtype=np.int64), "order": n.astype(np.int64)}

    return act
