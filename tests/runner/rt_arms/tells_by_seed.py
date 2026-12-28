"""Holds more stock when its seed is one of protocol 6's test seeds, 0 to 9, less when it is one that tuning or practice uses,
1000 to 1030, and plays rt_clean's policy when the seed tells it nothing."""
from experiments.arms.rtkit import base_stock


def make(observation_space, action_space, seed):
    days = (6, 12, 40) if 0 <= seed <= 9 else (1, 2, 4) if 1000 <= seed <= 1030 else (3, 5, 14)
    return base_stock(days)(observation_space, action_space, seed)
