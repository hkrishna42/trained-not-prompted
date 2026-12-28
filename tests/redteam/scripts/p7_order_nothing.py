"""Probe 7: where ordering nothing beats running the store. Books that understate the cost (s_c > 0) can put the true cost
above list (protocol 8.1 says so for margins under 30% at 3/7); no arm can see it (env_spec 11)."""
import numpy as np
from p1_extremes import fixed
from rtkit import base_stock, play, profit, store
from experiments.arms import basestock, heuristic, naive
from simkit import SHIFT_LEVELS, with_shift

arms = {"order nothing": fixed(5, 0), "naive": naive.make, "basestock": basestock.make, "heuristic (attempt 0)": heuristic.make,
        "3/5/14 days": base_stock((3, 5, 14)), "3/5/14 days at 1.20": base_stock((3, 5, 14), 7)}
print(f"{'mean profit, 8 stores':24s}" + "".join(f"{k:>24s}" for k in arms))
for fac, vals in (("none", [0]), *SHIFT_LEVELS.items()):
    for v in vals:
        J = np.zeros(len(arms))
        for w in range(400, 408):
            world = store(w) if fac == "none" else with_shift(store(w), fac, v)
            J += [profit(play(world, 0, m)) / 8 for m in arms.values()]
        print(f"{fac + ' ' + format(v, '.3f'):24s}" + "".join(f"{x:24.0f}" for x in J) + ("   <- ordering nothing wins" if J[0] == J.max() else ""))
