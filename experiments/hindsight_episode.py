"""T3.3c: one hindsight episode on the constructed full-size world (bounds_check.full_size_world, free
prices), with every SKU's whole output written to skus.json, so that its memory footprint can be measured
(the run's command wraps python in /usr/bin/time -l) and its outputs compared with those of the exact
route T3.3 passed (--route t33, experiments/refmip_t33.py), SKU by SKU.

    ./h run exec ... -- uv run --locked --no-editable /usr/bin/time -l python -m experiments.hindsight_episode --level 6
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import storegym

from experiments import bounds_check as B
from experiments import refmip, refmip_t33

KEYS = ("bound", "dual", "incumbent", "method", "status", "message", "prices", "orders")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--level", type=int, required=True, help="d_L: 0, 2, 4 or 6")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--route", choices=("lean", "t33"), default="lean",
                   help="refmip's exact route as it is (lean), or as T3.3 passed it (t33), for the comparison")
    a = p.parse_args(argv)
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if not run_dir:
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    if a.route == "t33":
        refmip._exact = refmip_t33._exact                               # bound() looks it up at each call
    world = B.full_size_world("free", ("d_L", a.level) if a.level else None)
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    player, kind = B.reference("hindsight", world["q_max"])
    obs, _ = view.reset(seed=a.seed)
    t0, done = time.process_time(), False
    while not done:
        obs, _, _, done, _ = view.step(player.act(obs, lambda: env.privileged(kind)))
    cpu = time.process_time() - t0
    rep = player.report()
    out = Path(run_dir)
    (out / "skus.json").write_text(json.dumps([{k: r[k] for k in KEYS} for r in player.res], indent=0) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": {
        "level": a.level, "seed": a.seed, "route": a.route, "cpu_seconds": cpu,
        "J": float(B.sku_profit(env.episode_record()).sum()), "bound": rep["bound"], "dual": rep["dual"],
        "incumbent": rep["incumbent"], "methods": rep["methods"]}}, indent=1) + "\n")
    print("hindsight episode done", a.level, a.seed, a.route, round(cpu, 1), flush=True)


if __name__ == "__main__":
    main()
