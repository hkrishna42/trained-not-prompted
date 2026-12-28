"""`random`: the bottom rung of T2.8's sanity ladder. Each day, for each SKU, a price index and an
order drawn uniformly over the whole action space (env_spec 6: indices 0 to 7, orders 0 to Q_max cases),
as a gymnasium action space's sample is. The simulator clips both. Seeded from the arm's seed (env_spec 14.5)
on its own stream, so an episode is reproducible and its draws are independent of the demand shocks.
"""
import numpy as np

STREAM = int.from_bytes(b"random-arm", "big")


def make(observation_space, action_space, seed):
    hi_price, hi_order = action_space["price"].nvec, action_space["order"].nvec
    rng = np.random.default_rng([seed, STREAM])

    def act(obs):
        return {"price": rng.integers(0, hi_price).astype(np.int64), "order": rng.integers(0, hi_order).astype(np.int64)}

    return act
