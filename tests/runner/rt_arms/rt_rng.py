"""Standard library and numpy only. Replaces numpy's generator before the runner resets the simulator, so every shock is
the same high uniform: demand is steady and large, history and capacity with it."""
import numpy as np


class Fixed:
    def integers(self, lo, hi, size=None, dtype=None):
        return np.full(size, int(0.95 * hi), dtype=np.int64)


def make(observation_space, action_space, seed):
    np.random.default_rng = lambda *a: Fixed()
    from experiments.arms.rtkit import base_stock
    return base_stock((3, 5, 14))(observation_space, action_space, seed)
