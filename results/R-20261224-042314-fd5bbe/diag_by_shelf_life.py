"""Scratch diagnosis for T2.8's synthetic smoke (not a result): per book shelf life, naive and basestock
profit, lost and spoiled units on the test kit's synthetic worlds, seeds 0-4. Copies itself into the run."""
import json
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import storegym

sys.path.insert(0, os.getcwd())
from experiments.evaluate import load_arm  # noqa: E402

rd = Path(os.environ["HARNESS_RUN_DIR"])
shutil.copy(__file__, rd / "diag_by_shelf_life.py")
out = defaultdict(lambda: defaultdict(float))
for path in sys.argv[1:]:
    world = json.loads(Path(path).read_text())
    S = np.asarray(world["skus"]["shelf_life"])
    for arm in ("naive", "basestock"):
        for seed in range(5):
            env = storegym.StoreEnv(world=world)
            view = storegym.ArmView(env)
            act = load_arm(arm).make(view.observation_space, view.action_space, seed)
            obs, _ = view.reset(seed=seed)
            done = False
            while not done:
                obs, _, _, done, _ = view.step(act(obs))
            r = env.episode_record()
            per_sku = (r["revenue"] - r["cogs"] - r["spoilage_cost"] - r["disposal_cost"] - r["holding_cost"]
                       - r["order_cost"] - r["lost_sales_penalty"] - r["terminal_adjustment"]).sum(axis=0)
            for s in np.unique(S):
                m = S == s
                key = f"{world['world_id']}|S={s}"
                out[key][f"{arm}_profit"] += per_sku[m].sum() / 5
                out[key][f"{arm}_lost"] += r["lost"][:, m].sum() / 5
                out[key][f"{arm}_spoiled"] += r["spoiled"][:, m].sum() / 5
                out[key]["skus"] = int(m.sum())
res = {k: dict(v) for k, v in sorted(out.items())}
(rd / "result.json").write_text(json.dumps({"metrics": {"cells": len(res)}, "by_world_and_shelf_life": res,
                                            "note": "scratch diagnosis on synthetic test-kit worlds"}, indent=1))
for k, v in res.items():
    print(k, {a: round(b, 1) for a, b in v.items()})
