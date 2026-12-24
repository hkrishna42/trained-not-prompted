"""T2.3 smoke run: storegym's throughput in store-days per second (protocol 4.3's budget unit: one simulated
day of one store, all SKUs).

The world is generated in this file for timing only: family "small", N = 50, T = 180, W = H = 28, F = 14
and the sealed shapes A = 61 and P = 12. Its demand levels and costs describe no store; only its speed is
measured. It writes $HARNESS_RUN_DIR/result.json and refuses to run without it:
  ./h run exec --actor run-operator --arm smoke --kind smoke --seed 0 --task T2.3 -- \
      uv run --locked --no-editable python -m scripts.bench
"""
import json
import os
import platform
import sys
import time
from importlib import metadata
from pathlib import Path

import numpy as np

import storegym
from storegym.world import GRID

EPISODES = 20


def timing_world(n=50, t=180, w=28, f=14):
    rng = np.random.default_rng(20261223)
    price = np.round(rng.uniform(0.5, 15.0, n), 2)
    margin = rng.uniform(0.15, 0.45, n)
    return {
        "family": "small", "world_id": "bench", "base_world_id": None, "world_key": 7,
        "N": n, "T": t, "W": w, "H": 28, "F": f, "age_bins": 61, "pipeline_bins": 12,
        "start_date": "2014-03-01", "season_k": 2, "n_dept": 3, "price_grid": list(GRID),
        "q_max": 64, "lambda_max": 8.0, "holding_rate": 0.25, "order_fee": 0.25, "lost_sale_penalty": 0.0,
        "disposal_rate": 0.0, "terminal_value": 1.0, "picking_share": 0.0, "pricing_regime": "free",
        "d_cap": 21, "n_min": 2, "j_init": 3, "shift": None, "variants": [],
        "calendar": {"events": rng.binomial(1, 0.05, (t + f, 4)).tolist(), "snap": rng.binomial(1, 0.3, t + f).tolist()},
        "skus": {
            "dept": rng.integers(0, 3, n).tolist(), "list_price": price.tolist(),
            "unit_cost": np.round(price * (1 - margin), 2).tolist(),
            "case_pack": rng.choice([1, 2, 4, 6, 12], n).tolist(), "lead_time": [1] * n,
            "shelf_life": rng.choice([0, 3, 5, 7, 10, 14, 21], n).tolist(), "price_range": [[2, 7]] * n,
            "log_base": (np.log(rng.uniform(0.2, 20.0, n))[None, :] + rng.normal(0.0, 0.3, (w + t, n))).tolist(),
            "elasticity": (-1 / margin).tolist(), "dispersion": rng.uniform(0.5, 10.0, n).tolist(),
            "zero_share": [0.0] * n, "source": ["data"] * n, "draw_r": [1.0] * n,
        },
    }


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("bench: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed = int(os.environ.get("HARNESS_SEED") or 0)
    print(f"bench: seed {seed}, {EPISODES} episodes")
    world = timing_world()
    env = storegym.StoreEnv(world=world)
    rng = np.random.default_rng(seed)
    n, steps, t_reset, t_step = world["N"], 0, 0.0, 0.0
    wall = time.perf_counter()
    for e in range(EPISODES):
        t0 = time.perf_counter()
        env.reset(seed=seed + e)
        t_reset += time.perf_counter() - t0
        for _ in range(world["T"]):
            action = {"price": rng.integers(0, 8, n), "order": rng.integers(0, 4, n)}
            t0 = time.perf_counter()
            env.step(action)
            t_step += time.perf_counter() - t0
            steps += 1
    wall = time.perf_counter() - wall
    result = {
        "metrics": {"store_days": steps, "store_days_per_second": steps / (t_reset + t_step),
                    "step_only_store_days_per_second": steps / t_step, "reset_seconds_mean": t_reset / EPISODES,
                    "wall_seconds": wall},
        "world": "generated timing world, family small, N 50, T 180; describes no store",
        "machine": {"platform": platform.platform(), "processor": platform.processor(),
                    "cpu_count": os.cpu_count(), "python": platform.python_version()},
        "versions": {p: metadata.version(p) for p in ("numpy", "scipy", "gymnasium")},
        "seed": seed, "episodes": EPISODES,
    }
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["metrics"]))


if __name__ == "__main__":
    main()
