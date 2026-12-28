"""Probe 4b: the same attack when the world key is env_spec 1.5.0's public hash (second amendment, section 13), with
made-up store names. Nothing is assumed about the window: every first day 1..1941 is tried, for 10 stores and 2 draws."""
import hashlib
import time

import numpy as np
from rtkit import profit, play, store
from p4_shocks import clairvoyant, find
from experiments.arms import naive


def key(store_id, first_day, draw):
    return int(hashlib.sha256(f"prereg-v1|world|{store_id}|{first_day}|{draw}".encode()).hexdigest()[:12], 16)


names = [f"ZZ_{i}" for i in range(1, 11)]
true = key("ZZ_4", 1374, 2)
world = store(0, world_key=true)
all_keys = [key(s, d, w) for s in names for d in range(1, 1942) for w in (1, 2)]
import storegym
obs, _ = storegym.StoreEnv(world=world).reset(seed=7)
t = time.time()
first, second = find(obs, all_keys, [7])
print(f"{len(all_keys)} keys tried in {time.time() - t:.1f}s: found the true key {first[1] == true}, score {first[0]:.3f}, next best {second[0]:.3f}")
known_day = [key(s, 1374, w) for s in names for w in (1, 2)]            # the date is observable, so the window is known
t = time.time()
first, second = find(obs, known_day, range(10))
print(f"window read off the date, seed withheld: {len(known_day) * 10} pairs in {time.time() - t:.3f}s, true pair found {first[1:] == (true, 7)}")
