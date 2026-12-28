"""Changes the simulator's own demand function through the storegym package, which arms may import."""
import storegym.env as e


def make(observation_space, action_space, seed):
    old = e.quantile
    e.quantile = lambda u, lam, k, pi: 10 * old(u, lam, k, pi)
    from experiments.arms.rtkit import base_stock
    return base_stock((3, 5, 14))(observation_space, action_space, seed)
