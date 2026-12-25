"""T3.4's library cross-check (protocol 4.3) and the one checkpoint evaluator for both PPO implementations.

    python -m experiments.ppo.crosscheck --budget STORE_DAYS [--workers 10]

Runner side (env_spec 14.5): this file holds the simulator, gives the arms views, and reads the episode
record for profit. The arms (train.py, sb3_ref.py) never see it.

The rule, fixed in protocol 4.3 before T3.4 started: both implementations train with attempt 0's
hyperparameters and the same budget in store-days on an env_spec 14.6 small configuration with 5 SKUs and
60-day episodes, 10 training seeds each. Each seed's metric is its final checkpoint's mean NS over 20
evaluation episodes, anchored by naive (protocol 4.5) and the exactly solved model-oracle (T3.3,
budget 0: no restriction). They agree if the Welch two-sided 90% interval for the difference in mean
final NS lies inside (-delta, delta), delta = 0.05 (TOST at 0.05). World and anchors: D-0218; seeds, budget
rule and evaluator: D-0219.

Outputs in $HARNESS_RUN_DIR: result.json (the rule's numbers, the anchors, versions), curves.csv (every
seed's 20 checkpoints), episodes.jsonl (every final-checkpoint episode with protocol 5.1's four counts).
No checkpoint is written (D-0205).
"""
import argparse
import csv
import json
import multiprocessing as mp
import os
import platform
import signal
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

import storegym
from storegym.assign import case_packs

DELTA = 0.05                                      # protocol 0: the smallest difference of interest
SEEDS = {"single": range(300, 310), "sb3": range(310, 320)}   # disjoint: Welch's samples are independent
EVAL_SEEDS = range(5000, 5020)
LIST = 5


def reduced_world():
    """The reduced environment: a small configuration (env_spec 14.6) shaped like a train world at the
    sealed observation shapes, with N = 5 and T = 60. Packs by P34's rule, lead times 1 (P38), the store
    terms at their G1 values, and shelf lives of 3, 4 and 5 days so that the oracle's DP is exact. The
    demand is a weekly pattern on fixed means; it is a constructed configuration, not calibrated data."""
    n, t, w = 5, 60, 28
    means = [1.5, 1.0, 0.8, 4.0, 0.5]
    shelf = [3, 4, 5, 0, 0]
    classes = ["short", "short", "short", "non_perishable", "non_perishable"]
    margins = [0.35, 0.30, 0.40, 0.25, 0.45]
    prices = [2.49, 3.99, 1.79, 5.49, 7.99]
    week = np.log([1.0, 0.9, 0.9, 0.95, 1.1, 1.3, 1.2])
    log_base = [[float(np.log(m) + week[(d - w) % 7]) for m in means] for d in range(w + t)]
    return {
        "family": "small", "world_id": "t34-reduced-1", "base_world_id": None, "world_key": 3401,
        "N": n, "T": t, "W": w, "H": 28, "F": 14, "age_bins": 61, "pipeline_bins": 12,
        "start_date": "2013-04-06", "season_k": 1, "n_dept": 3, "price_grid": [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2],
        "q_max": 64, "lambda_max": 8.0, "holding_rate": 0.25, "order_fee": 0.25, "lost_sale_penalty": 0.0,
        "disposal_rate": 0.0, "terminal_value": 1.0, "picking_share": 0.0, "pricing_regime": "free",
        "d_cap": 21, "n_min": 2, "j_init": 3,
        "calendar": {"events": [[int(d % 15 == 4), int(d in (20, 21, 50))] for d in range(t + 14)],
                     "snap": [int(d % 30 < 10) for d in range(t + 14)]},
        "shift": None, "variants": [],
        "skus": {"dept": [0, 0, 1, 2, 2], "list_price": prices,
                 "unit_cost": [round(p * (1 - g), 2) for p, g in zip(prices, margins, strict=True)],
                 "case_pack": case_packs(means, classes).tolist(), "lead_time": [1] * n, "shelf_life": shelf,
                 "price_range": [[2, 7], [3, 7], [1, 6], [3, 7], [2, 7]], "log_base": log_base,
                 "elasticity": [-1 / g for g in margins], "dispersion": [3.0, 2.0, 4.0, 6.0, 1.5],
                 "zero_share": [0.0] * n, "source": ["data"] * n, "draw_r": [1.0] * n},
    }


def fixed_of(world):
    """4.3's held set for a configuration whose every lead time is 1, read from the world's own terms."""
    assert set(world["skus"]["lead_time"]) == {1} and world["pricing_regime"] == "free" and not world["shift"]
    return {"pipeline": 0.0, "lead_time": 1.0, "order_fee": float(world["order_fee"]),
            "holding_rate": float(world["holding_rate"]), "disposal_rate": float(world["disposal_rate"]),
            "pricing_regime": 0.0}


def train_views(world, n):
    return [storegym.ArmView(storegym.StoreEnv(world=world), train=True) for _ in range(n)]


def evaluate(ck, world, seeds):
    """The one checkpoint evaluator (D-0170): every checkpoint of both implementations is played through
    it, deterministically, with the hold, the substitution and the normaliser frozen as they stand in `ck`.
    Per episode: profit J from the record and protocol 5.1's four counts."""
    from experiments.ppo import train as P
    out = []
    for seed in seeds:
        env = storegym.StoreEnv(world=world)
        view, pol = storegym.ArmView(env), P.Policy(ck)
        obs, _ = view.reset(seed=seed)
        raws, truncated = [], False
        while not truncated:
            raws.append(P.features(obs))      # the raw inputs, before the arm acts on them
            obs, _, _, truncated, _ = view.step(pol.act(obs))
        out.append({"eval_seed": seed, "profit": float(env.episode_record()["reward"].sum()),
                    **P.input_counts(np.stack(raws), ck)})
    return out


def naive_profit(world, seed):
    """Protocol 4.5's naive: list price; u grows by yesterday's sales and write-offs from day 1; order
    floor(u / pack) cases (at most Q_max, the rest kept in u, as T2.8's arm reads it)."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    obs, _ = view.reset(seed=seed)
    q_max, u, truncated, first = int(view.action_space["order"].nvec[0]) - 1, 0, False, True
    while not truncated:
        pack = np.rint(obs["case_pack"]).astype(np.int64)
        if not first:
            u = u + np.rint(obs["sales_hist"][:, -1] + obs["spoiled_hist"][:, -1]).astype(np.int64)
        first, n = False, np.minimum(u // pack, q_max)
        u = u - n * pack
        obs, _, _, truncated, _ = view.step({"price": np.full(len(pack), LIST), "order": n})
    return float(env.episode_record()["reward"].sum())


def oracle_profit(world, seed):
    """T3.3's model-oracle with no work budget, so its DP is exact on every SKU (D-0203)."""
    try:
        from experiments.refdp import Oracle
    except ImportError as e:
        raise SystemExit(f"the cross-check needs T3.3's exact oracle (experiments/refdp.py): {e}") from None
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    oracle = Oracle(view.action_space, list_only=False, budget=0)
    obs, _ = view.reset(seed=seed)
    truncated = False
    while not truncated:
        obs, _, _, truncated, _ = view.step(oracle.act(obs, lambda: env.privileged("model")))
    rep = oracle.report()
    if rep["restricted_skus"]:
        raise SystemExit(f"the oracle restricted {rep['restricted_skus']} SKUs: not exactly solved")
    return float(env.episode_record()["reward"].sum()), rep


def welch(x, y):
    """Welch's two-sided 90% interval for mean(x) - mean(y), and TOST's verdict at delta."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    vx, vy = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y)
    se = float(np.sqrt(vx + vy))
    df = float((vx + vy) ** 2 / (vx**2 / (len(x) - 1) + vy**2 / (len(y) - 1)))
    diff = float(x.mean() - y.mean())
    half = float(stats.t.ppf(0.95, df)) * se
    return {"diff": diff, "se": se, "df": df, "ci90": [diff - half, diff + half],
            "agree": bool(-DELTA < diff - half and diff + half < DELTA)}


def flatness(curve):
    """Protocol 4.3's reading of a 20-point curve: Delta_flat is the mean of the last 5 points minus the
    mean of the 5 before them; flat if |Delta_flat| < delta / 2, else rising or falling."""
    d = float(np.mean(curve[-5:]) - np.mean(curve[-10:-5]))
    return {"delta_flat": d, "reading": "flat" if abs(d) < DELTA / 2 else "rising" if d > 0 else "falling"}


def one_seed(job):
    """One training run in its own process, then every checkpoint through the evaluator."""
    import torch
    torch.set_num_threads(1)
    from experiments.ppo import train as P
    impl, seed, rollouts, anchors = job
    world = reduced_world()
    fn = P.train if impl == "single" else __import__("experiments.ppo.sb3_ref", fromlist=["x"]).train_sb3
    t0, log = time.time(), []
    cks = fn(train_views(world, P.HP["n_stores"]), [world], fixed=fixed_of(world), seed=seed, rollouts=rollouts,
             on_update=lambda k, s: log.append({"rollout": k, **s}))
    train_s, curve = time.time() - t0, []
    for ck in cks:
        eps = evaluate(ck, world, EVAL_SEEDS)
        ns = [(e["profit"] - anchors[e["eval_seed"]][0]) / (anchors[e["eval_seed"]][1] - anchors[e["eval_seed"]][0])
              for e in eps]
        curve.append({"rollout": ck["rollout"], "store_days": ck["store_days"], "mean_ns": float(np.mean(ns)),
                      "mean_profit": float(np.mean([e["profit"] for e in eps])), "c_run_inputs": int(ck["c_run"].sum())})
    final = [e | {"impl": impl, "train_seed": seed, "ns": n} for e, n in zip(eps, ns, strict=True)]
    return {"impl": impl, "seed": seed, "train_seconds": train_s, "curve": curve, "final": final, "diagnostics": log}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--budget", type=int, required=True, help="training store-days per run")
    p.add_argument("--workers", type=int, default=10)
    p.add_argument("--seeds", type=int, nargs="*", help="pilot only: override the training seeds")
    p.add_argument("--impls", nargs="+", default=["single", "sb3"], choices=["single", "sb3"],
                   help="pilot only: the budget pilot trains the single-file PPO alone (D-0219)")
    a = p.parse_args(argv)
    # SIGTERM would end Python at once, leaving the pool's workers and the resource tracker alive and holding
    # the run's stdout.log (R-20261224-203022-bdb987). As an exception it closes the Pool block first, which
    # terminates them. SIGKILL still cannot be caught: never stop a run that way.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if not run_dir:
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    import stable_baselines3
    import torch

    from experiments.ppo import train as P
    per = P.HP["n_stores"] * P.HP["n_steps"]
    if a.budget % per:
        sys.exit(f"the budget must be a multiple of one rollout, {per} store-days")
    world, rollouts = reduced_world(), a.budget // per
    P.marks(rollouts, 20)                      # 20 distinct checkpoints, checked before any work
    anchors, reports = {}, []
    for s in EVAL_SEEDS:
        j_or, rep = oracle_profit(world, s)
        anchors[s] = (naive_profit(world, s), j_or)
        reports.append(rep)
        if j_or <= anchors[s][0]:
            sys.exit(f"D(w, s) <= 0 on eval seed {s}: NS is undefined (protocol 5.4)")
    seeds = {k: list(a.seeds or v) for k, v in SEEDS.items()}
    jobs = [(impl, s, rollouts, anchors) for impl in a.impls for s in seeds[impl]]
    out, runs = Path(run_dir), []
    with (open(out / "curves.csv", "w", newline="") as fc, open(out / "episodes.jsonl", "w") as fe,
          open(out / "diagnostics.jsonl", "w") as fd, mp.get_context("spawn").Pool(a.workers) as pool):
        wr = csv.writer(fc)
        wr.writerow(["impl", "train_seed", "rollout", "store_days", "mean_ns", "mean_profit", "c_run_inputs"])
        for r in pool.imap(one_seed, jobs, chunksize=1):   # in job order; each seed is written as it returns
            runs.append(r)
            wr.writerows([r["impl"], r["seed"], c["rollout"], c["store_days"], c["mean_ns"], c["mean_profit"],
                          c["c_run_inputs"]] for c in r["curve"])
            fe.writelines(json.dumps(e) + "\n" for e in r["final"])
            fd.writelines(json.dumps({"impl": r["impl"], "seed": r["seed"], **d}) + "\n" for d in r["diagnostics"])
            for f in (fc, fe, fd):
                f.flush()
    final = {impl: [float(np.mean([e["ns"] for e in r["final"]])) for r in runs if r["impl"] == impl]
             for impl in a.impls}
    rule = welch(final["single"], final["sb3"]) if len(final) == 2 else None
    result = {
        "metrics": ({"agree": rule["agree"], "diff_mean_final_ns": rule["diff"], "ci90_low": rule["ci90"][0],
                     "ci90_high": rule["ci90"][1], "welch_df": rule["df"], "delta": DELTA} if rule else {})
        | {f"{k}_final_ns_{impl}": f(v) for impl, v in final.items()
           for k, f in (("mean", np.mean), ("sd", lambda x: np.std(x, ddof=1)))}
        | {f"flatness_{r['impl']}_{r['seed']}": flatness([c["mean_ns"] for c in r["curve"]]) for r in runs},
        "final_ns_by_seed": {impl: dict(zip(map(str, seeds[impl]), v, strict=True)) for impl, v in final.items()},
        "budget_store_days": a.budget, "rollouts": rollouts, "checkpoints": 20, "eval_seeds": list(EVAL_SEEDS),
        "train_seeds": seeds, "world": world["world_id"], "hp": {k: list(v) if isinstance(v, tuple) else v for k, v in P.HP.items()},
        "anchors": {str(s): {"naive": v[0], "oracle": v[1]} for s, v in anchors.items()},
        "oracle_restricted_skus": sum(r["restricted_skus"] for r in reports),
        "train_seconds": {f"{r['impl']}-{r['seed']}": r["train_seconds"] for r in runs},
        "versions": {"python": platform.python_version(), "torch": torch.__version__,
                     "stable_baselines3": stable_baselines3.__version__, "numpy": np.__version__},
        "harness_seed": os.environ.get("HARNESS_SEED") or None,
        "record": P.describe(storegym.StoreEnv(world=world).reset(seed=0)[0], fixed_of(world)),
    }
    (out / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["metrics"], indent=1))


if __name__ == "__main__":
    main()
