"""Probe 11: Q_max = 64 cases (P07) against capacity, on stores with fast sellers: days on which capacity would let an
order of more than 64 cases through, so the action space and not the capacity is the limit (env_spec 6, 16 item 5)."""
import numpy as np
import storegym
from rtkit import store
for level in (1, 4, 10):
    hit = np.zeros(20); n = 0
    for w in range(20):
        W = store(w, q_max=64)
        W["skus"]["log_base"] = (np.array(W["skus"]["log_base"]) + np.log(level)).tolist()
        obs, _ = storegym.StoreEnv(world=W).reset(seed=0)
        hit += obs["capacity"] / obs["case_pack"] >= 65
        n += 1
    print(f"mean sales x {level}: share of SKUs whose capacity exceeds 64 cases: perishable {hit[:12].sum() / 12 / n:.3f}, non-perishable {hit[12:].sum() / 8 / n:.3f}")
