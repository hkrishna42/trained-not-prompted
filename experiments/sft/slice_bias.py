"""T5.1 round 2 smoke run: does a short training slice reward overstock that 180 days punishes? (prof-rl B2)

Model-free: scripted policies only, on scripts/bench.py's generated timing world (synthetic; describes no
store). One base world of 180 + L days is cut to slices of T days. env_spec 13 draws U[d, i] row-major, so a
shorter slice sees the same demand on the days it shares; the world key and seed are the base's.

For each slice length T in (14, 28) it scores every policy three ways, the policy acting on days 0..T-1:
  raw         the T-day episode as the simulator scores it: end stock worth its cost (v_T = 1), orders still in
              the pipeline neither paid for nor counted (env_spec 7);
  tail_rule   T + L days; on the last L days list price and no orders; J = sum of r_t over days < T minus
              (spoilage + disposal + holding cost) over days >= T, so tail sales earn nothing and tail spoilage
              of end stock is charged;
  tail_naive  T + L days; on the last L days protocol 4.5's naive arm (fresh counter) runs on; J = the whole
              T + L days' profit, so the end state is valued by what L more days of replenishment make of it.
L = longest shelf life + longest lead time + 1, so every unit on hand or on order at the end of day T-1 sells
or spoils within the tail. Each is compared with the 180-day episode, the evaluation's length. Scores are profit
gaps to the canonical reply (list price, order yesterday's sales in cases), in units of the naive arm's revenue
over the scored days.

It also measures two things for the design, on scripted policies and not the model: the spread of the
tail-scored reward across 8 episodes of a randomised policy on one world and seed (a GRPO group under common
random numbers), and what an all-invalid reply (env_spec 14.2's whole-day fallback every day) scores.
  ./h run exec --actor rl-engineer --arm sft-slice-bias --kind smoke --seed 0 --task T5.1 -- \
      bash -c 'cd <worktree> && <scratch>/ft-env/bin/python -m experiments.sft.slice_bias'
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from scripts.bench import timing_world
from storegym import StoreEnv, text

N, SEEDS, HORIZONS, EVAL_T, GROUP = 5, 10, (14, 28), 180, 8
LAMBDA = 0.1  # memo section 5: the weight on the share of unusable SKU fields, in units of naive revenue
FALLBACK = "all invalid (fallback)"
TAIL_COSTS = ("spoilage_cost", "disposal_cost", "holding_cost")
TAIL_MAX = 23  # bench.py draws shelf lives from {0, ..., 21} and lead time 1: 21 + 1 + 1


def cut(base, t):
    """The base world's first t days (calendar t + F rows, log_base W + t rows)."""
    w = json.loads(json.dumps(base))
    w["T"] = t
    w["calendar"] = {k: v[:t + base["F"]] for k, v in base["calendar"].items()}
    w["skus"]["log_base"] = base["skus"]["log_base"][:base["W"] + t]
    return w


def cases(obs, q_max, k=1.0):
    return np.minimum(np.floor(k * np.ceil(obs["sales_hist"][:, -1] / obs["case_pack"])), q_max).astype(np.int64)


def policies(q_max):
    n5 = np.full(N, 5)

    def naive(o, s):  # protocol 4.5: list price; replace yesterday's sales and write-offs in whole cases
        if s.get("t", 0):
            s["u"] = s["u"] + o["sales_hist"][:, -1] + o["spoiled_hist"][:, -1]
        s.setdefault("u", np.zeros(N))
        s["t"] = s.get("t", 0) + 1
        n = np.minimum(np.floor(s["u"] / o["case_pack"]), q_max)
        s["u"] = s["u"] - n * o["case_pack"]
        return {"price": n5, "order": n.astype(np.int64)}

    return {"canonical": lambda o, s: {"price": n5, "order": cases(o, q_max)},
            "over x2": lambda o, s: {"price": n5, "order": cases(o, q_max, 2.0)},
            "over x3": lambda o, s: {"price": n5, "order": cases(o, q_max, 3.0)},
            "under x0.5": lambda o, s: {"price": n5, "order": cases(o, q_max, 0.5)},
            FALLBACK: lambda o, s: text.fallback_action(o),
            "naive": naive}


def randomised(q_max, rng):
    def act(o, s):  # canonical orders times a lognormal, price one grid level either side of list
        base = np.ceil(o["sales_hist"][:, -1] / o["case_pack"])
        return {"price": rng.integers(4, 7, N),
                "order": np.minimum(np.round(base * rng.lognormal(0.0, 0.5, N)), q_max).astype(np.int64)}
    return act


def play(world, seed, policy, t_act, tail=None):
    """The policy acts on days < t_act; on later days `tail` acts (default: list price, order nothing)."""
    env = StoreEnv(world=world)
    obs, _ = env.reset(seed=seed)
    state, tail_state = {}, {}
    rule = tail or (lambda o, s: {"price": np.full(N, 5), "order": np.zeros(N, dtype=np.int64)})
    for t in range(world["T"]):
        obs, *_ = env.step(policy(obs, state) if t < t_act else rule(obs, tail_state))
    rec = env.episode_record()
    window = float(rec["reward"][:t_act].sum())
    return {"J": window, "J_tail": window - float(sum(rec[k][t_act:].sum() for k in TAIL_COSTS)),
            "J_all": float(rec["reward"].sum()), "revenue": float(rec["revenue"][:t_act].sum()),
            "revenue_all": float(rec["revenue"].sum())}


def stats(xs):
    return {"mean": float(np.mean(xs)), "min": float(np.min(xs)), "max": float(np.max(xs))}


def main():
    out = os.environ.get("HARNESS_RUN_DIR")
    if not out:
        sys.exit("slice_bias: HARNESS_RUN_DIR is unset; run it under ./h run exec (lab-runs)")
    seed0 = int(os.environ.get("HARNESS_SEED") or 0)
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
    base = timing_world(n=N, t=EVAL_T + TAIL_MAX)  # its draws depend on its length, so build it once, long enough
    tail_len = int(max(base["skus"]["shelf_life"]) + max(base["skus"]["lead_time"]) + 1)
    assert tail_len <= TAIL_MAX
    q_max, pols, seeds = base["q_max"], policies(base["q_max"]), range(seed0, seed0 + SEEDS)
    # Three ways to score a T-day slice, each as (J, scale) for every policy:
    #   raw         the T-day episode as the simulator scores it;
    #   tail_rule   T + L days, list price and no orders after day T-1, tail sales not credited (J_tail);
    #   tail_naive  T + L days, the naive arm (fresh counter) after day T-1, the whole T + L days scored.
    def score(variant, t, s, p):
        if variant == "raw":
            r = play(cut(base, t), s, p, t)
            return r["J"], r
        if variant == "tail_rule":
            r = play(cut(base, t + tail_len), s, p, t)
            return r["J_tail"], r
        r = play(cut(base, t + tail_len), s, p, t, tail=pols["naive"])
        return r["J_all"], r

    variants = ("raw", "tail_rule", "tail_naive")
    scale_key = {"raw": "revenue", "tail_rule": "revenue", "tail_naive": "revenue_all"}
    rows = []
    for s in seeds:
        long = {k: play(cut(base, EVAL_T), s, p, EVAL_T) for k, p in pols.items()}
        for t in HORIZONS:
            for v in variants:
                sc = {k: score(v, t, s, p) for k, p in pols.items()}
                scale = sc["naive"][1][scale_key[v]]
                for k in pols:
                    rows.append({"seed": s, "T": t, "variant": v, "policy": k,
                                 "gap": (sc[k][0] - sc["canonical"][0]) / scale,
                                 "gap_180": (long[k]["J"] - long["canonical"]["J"]) / long["naive"]["revenue"],
                                 "R": (sc[k][0] - sc["naive"][0]) / scale - (LAMBDA if k == FALLBACK else 0.0)})
    summary = {f"T{t} {v} {k}": {m: stats([r[m] for r in rows if (r["T"], r["variant"], r["policy"]) == (t, v, k)])
                                 for m in ("gap", "gap_180", "R")}
               for t in HORIZONS for v in variants for k in pols}
    others = [k for k in pols if k != "canonical"]
    metrics = {"tail_days": tail_len, "lambda": LAMBDA}
    for t in HORIZONS:
        for v in variants:
            dev = {k: summary[f"T{t} {v} {k}"]["gap"]["mean"] - summary[f"T{t} {v} {k}"]["gap_180"]["mean"] for k in others}
            metrics[f"T{t}_{v}_overstock_bias"] = max(dev["over x2"], dev["over x3"])
            metrics[f"T{t}_{v}_max_abs_dev_from_180"] = max(abs(x) for x in dev.values())
            rank = sorted(pols, key=lambda k: -summary[f"T{t} {v} {k}"]["gap"]["mean"])
            rank180 = sorted(pols, key=lambda k: -summary[f"T{t} {v} {k}"]["gap_180"]["mean"])
            metrics[f"T{t}_{v}_same_ranking_as_180"] = rank == rank180
    for v in ("tail_rule", "tail_naive"):
        metrics[f"{v}_all_invalid_R_max"] = max(r["R"] for r in rows if r["variant"] == v and r["policy"] == FALLBACK)
    # A GRPO group's spread, by proxy: GROUP episodes of a randomised policy on one world and seed, tail_naive-scored.
    spread = {}
    for t in HORIZONS:
        stds = []
        for s in seeds:
            nv = score("tail_naive", t, s, pols["naive"])
            r = [(score("tail_naive", t, s, randomised(q_max, np.random.default_rng([s, g])))[0] - nv[0])
                 / nv[1]["revenue_all"] for g in range(GROUP)]
            stds.append(float(np.std(r)))
        spread[f"T{t}"] = stats(stds)
        metrics[f"proxy_group_std_T{t}"] = spread[f"T{t}"]["mean"]
    result = {"metrics": metrics, "summary": summary, "proxy_group_spread": spread, "rows": rows, "synthetic": True,
              "world": f"scripts/bench.py timing_world(n={N}, t={EVAL_T + TAIL_MAX}) cut to T days; describes no store",
              "definitions": "gap = (J_policy - J_canonical) / the naive arm's revenue over the scored days, per "
                             "variant; gap_180 the same on the 180-day episode. overstock_bias = max over the two "
                             "over-ordering policies of mean gap - mean gap_180 (positive: the slice charges overstock "
                             "less than 180 days does). max_abs_dev_from_180 = the largest |mean gap - mean gap_180| "
                             "over the five non-canonical policies. R = (J - J_naive) / scale, minus lambda for the "
                             "all-invalid policy (every SKU-day unusable)",
              "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
              "seed": seed0}
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
