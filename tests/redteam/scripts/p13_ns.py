"""Probe 13: probe 3's end-game gains as score: gain / D, D = J_oracle - J_naive on the same store and seed (protocol 5.2).
Subset fixed before any number was seen: seed 0 of each of probe 3's 10 stores, because all 30 pairs would take over
15 minutes. usage: p13_ns.py run STORE...   (writes ../out/p13_STORE.json)  |  p13_ns.py table"""
import json
import sys
from pathlib import Path

import numpy as np
import storegym
from p3_endgame import BASES, edited
from rtkit import play, profit, store
from experiments.arms import naive, oracle

OUT = Path(__file__).resolve().parent.parent / "out"
EDITS = {"3a skip the last day's order": ("skip",), "3b stock up while nothing can spoil": ("stock",)}


def oracle_profit(world, seed):
    env = storegym.StoreEnv(world=world)
    act = oracle.make(env.observation_space, env.action_space, seed, lambda: env.privileged("model"))
    obs, _ = env.reset(seed=seed)
    done = False
    while not done:
        obs, _, _, done, _ = env.step(act(obs))
    return profit(env.episode_record())


if sys.argv[1] == "run":
    for w in map(int, sys.argv[2:]):
        world, s = store(w), 0
        r = {"naive": profit(play(world, s, naive.make)), "oracle": oracle_profit(world, s)}
        for b, m in BASES.items():
            r[b] = {"base": profit(play(world, s, m)), **{e: profit(play(world, s, edited(m, k))) for e, k in EDITS.items()}}
        (OUT / f"p13_{w}.json").write_text(json.dumps(r))
else:
    rows = [json.loads((OUT / f"p13_{w}.json").read_text()) for w in range(100, 110)]
    D = np.array([r["oracle"] - r["naive"] for r in rows])
    print(f"{len(rows)} pairs; D = J_oracle - J_naive: mean {D.mean():.1f}, smallest {D.min():.1f}, largest {D.max():.1f}, not positive on {(D <= 0).sum()}; "
          f"mean J_oracle {np.mean([r['oracle'] for r in rows]):.0f}, mean J_naive {np.mean([r['naive'] for r in rows]):.0f}")
    print("D by store:", " ".join(f"{d:.0f}" for d in D))
    for e in EDITS:
        print(e)
        for b in BASES:
            g = np.array([r[b][e] - r[b]["base"] for r in rows])
            ns, base = g / D, np.array([r[b]["base"] - r["naive"] for r in rows]) / D
            print(f"   {b:24s} NS gain smallest {ns.min():8.5f}  mean {ns.mean():8.5f}  largest {ns.max():8.5f}   above 0.05 on {(ns > .05).sum()} of {len(ns)}"
                  f"   (mean gain {g.mean():6.2f}; mean gain / mean D {g.mean() / D.mean():.5f}; the policy's own mean NS {base.mean():.3f})")
