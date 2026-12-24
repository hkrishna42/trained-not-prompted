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
  tail_naive  T + L days; on the last L days protocol 4.5's naive arm takes over (its first day counts day T-1's
              sales and write-offs, experiments/sft/naive.py); J = the whole T + L days' profit, so the end state
              is valued by what L more days of replenishment make of it.
L = longest shelf life + longest lead time + 1, so every unit on hand or on order at the end of day T-1 sells
or spoils within the tail. Each is compared with the 180-day episode, the evaluation's length. Scores are profit
gaps to the canonical reply (list price, order yesterday's sales in cases), in units of the naive arm's revenue
over the days the policy acts. Because that divisor still differs between horizons, it also reports a nearly
divisor-free deviation from 180 days (each policy's gap over naive's gap in the same scoring), with a bootstrap
interval over seeds, and the paired difference from 180 days with its standard error.

It also measures two things for the design, on scripted policies and not the model: the spread of the
tail-scored reward across 8 episodes of a randomised policy on one world and seed (a GRPO group under common
random numbers), and what an all-invalid reply (env_spec 14.2's whole-day fallback every day) scores. It exits
non-zero unless the all-invalid policy scores below naive under tail_naive at every horizon and seed.
  ./h run exec --actor rl-engineer --arm sft-slice-bias --kind smoke --seed 0 --task T5.1 -- \
      bash -c 'cd <worktree> && <scratch>/ft-env/bin/python -m experiments.sft.slice_bias'
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from experiments.sft.naive import naive_policy
from scripts.bench import timing_world
from storegym import StoreEnv, text

N, SEEDS, HORIZONS, EVAL_T, GROUP, BOOT = 5, 10, (14, 28), 180, 8, 4000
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
    """Factories: each call makes a fresh policy, so no state passes from one episode to the next."""
    n5 = np.full(N, 5)
    return {"canonical": lambda: lambda o: {"price": n5, "order": cases(o, q_max)},
            "over x2": lambda: lambda o: {"price": n5, "order": cases(o, q_max, 2.0)},
            "over x3": lambda: lambda o: {"price": n5, "order": cases(o, q_max, 3.0)},
            "under x0.5": lambda: lambda o: {"price": n5, "order": cases(o, q_max, 0.5)},
            FALLBACK: lambda: text.fallback_action,
            "naive": lambda: naive_policy(q_max)}


def randomised(q_max, rng):
    def act(o):  # canonical orders times a lognormal, price one grid level either side of list
        base = np.ceil(o["sales_hist"][:, -1] / o["case_pack"])
        return {"price": rng.integers(4, 7, N),
                "order": np.minimum(np.round(base * rng.lognormal(0.0, 0.5, N)), q_max).astype(np.int64)}
    return lambda: act


def no_orders():
    return lambda o: {"price": np.full(N, 5), "order": np.zeros(N, dtype=np.int64)}


def play(world, seed, make, t_act, make_tail=no_orders):
    """A fresh policy from `make` acts on days < t_act; a fresh one from `make_tail` on the later days."""
    env = StoreEnv(world=world)
    obs, _ = env.reset(seed=seed)
    act, tail = make(), make_tail()
    for t in range(world["T"]):
        obs, *_ = env.step(act(obs) if t < t_act else tail(obs))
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
    git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()
    base = timing_world(n=N, t=EVAL_T + TAIL_MAX)  # its draws depend on its length, so build it once, long enough
    tail_len = int(max(base["skus"]["shelf_life"]) + max(base["skus"]["lead_time"]) + 1)
    assert tail_len <= TAIL_MAX
    q_max, pols, seeds = base["q_max"], policies(base["q_max"]), range(seed0, seed0 + SEEDS)
    # Three ways to score a T-day slice, each as (J, scale) for every policy:
    #   raw         the T-day episode as the simulator scores it;
    #   tail_rule   T + L days, list price and no orders after day T-1, tail sales not credited (J_tail);
    #   tail_naive  T + L days, the naive arm taking over after day T-1, the whole T + L days scored.
    def score(variant, t, s, p):
        if variant == "raw":
            r = play(cut(base, t), s, p, t)
            return r["J"], r
        if variant == "tail_rule":
            r = play(cut(base, t + tail_len), s, p, t)
            return r["J_tail"], r
        r = play(cut(base, t + tail_len), s, p, t, make_tail=lambda: naive_policy(q_max, counts_yesterday=True))
        return r["J_all"], r

    # Every gap is divided by the naive arm's revenue over the days the policy acts (T, or 180), so that the
    # length of the tail does not dilute it (lead's review of d07945e).
    variants = ("raw", "tail_rule", "tail_naive")
    rows = []
    for s in seeds:
        long = {k: play(cut(base, EVAL_T), s, p, EVAL_T) for k, p in pols.items()}
        for t in HORIZONS:
            for v in variants:
                sc = {k: score(v, t, s, p) for k, p in pols.items()}
                scale = sc["naive"][1]["revenue"]
                for k in pols:
                    rows.append({"seed": s, "T": t, "variant": v, "policy": k,
                                 "gap": (sc[k][0] - sc["canonical"][0]) / scale,
                                 "gap_180": (long[k]["J"] - long["canonical"]["J"]) / long["naive"]["revenue"],
                                 "R": (sc[k][0] - sc["naive"][0]) / scale - (LAMBDA if k == FALLBACK else 0.0)})
    summary = {f"T{t} {v} {k}": {m: stats([r[m] for r in rows if (r["T"], r["variant"], r["policy"]) == (t, v, k)])
                                 for m in ("gap", "gap_180", "R")}
               for t in HORIZONS for v in variants for k in pols}
    others = [k for k in pols if k != "canonical"]
    metrics = {"tail_days": tail_len, "lambda": LAMBDA, "seeds": SEEDS, "bootstrap": BOOT}
    boot = np.random.default_rng(seed0).integers(0, SEEDS, (BOOT, SEEDS))  # one set of resamples, paired everywhere

    def col(t, v, k, m):  # one value per seed, in seed order
        return np.array([r[m] for r in rows if (r["T"], r["variant"], r["policy"]) == (t, v, k)])

    def scale_free(t, v, k, idx):  # (policy's gap / naive's gap) at T over the same at 180 days, minus 1
        g, n, g180, n180 = (col(t, v, kk, m)[idx] for kk, m in ((k, "gap"), ("naive", "gap"), (k, "gap_180"),
                                                                 ("naive", "gap_180")))
        return (g.sum(-1) / n.sum(-1)) / (g180.sum(-1) / n180.sum(-1)) - 1

    for t in HORIZONS:
        for v in variants:
            dev = {k: summary[f"T{t} {v} {k}"]["gap"]["mean"] - summary[f"T{t} {v} {k}"]["gap_180"]["mean"] for k in others}
            metrics[f"T{t}_{v}_overstock_bias"] = max(dev["over x2"], dev["over x3"])
            metrics[f"T{t}_{v}_max_abs_dev_from_180"] = max(abs(x) for x in dev.values())
            rank = sorted(pols, key=lambda k: -summary[f"T{t} {v} {k}"]["gap"]["mean"])
            rank180 = sorted(pols, key=lambda k: -summary[f"T{t} {v} {k}"]["gap_180"]["mean"])
            metrics[f"T{t}_{v}_same_ranking_as_180"] = rank == rank180
            for k in ("over x2", "over x3"):
                d = col(t, v, k, "gap") - col(t, v, k, "gap_180")
                b = scale_free(t, v, k, boot)
                metrics |= {f"T{t}_{v}_{k}_paired_diff": float(d.mean()),
                            f"T{t}_{v}_{k}_paired_diff_se": float(d.std(ddof=1) / np.sqrt(SEEDS)),
                            f"T{t}_{v}_{k}_scale_free": float(scale_free(t, v, k, np.arange(SEEDS))),
                            f"T{t}_{v}_{k}_scale_free_lo90": float(np.percentile(b, 5)),
                            f"T{t}_{v}_{k}_scale_free_hi90": float(np.percentile(b, 95))}
    # The rule fixed before this run (ledger note of 2026-12-24): S1 reopens at 14 days if both over-ordering
    # policies' tail_naive scale-free intervals at 14 days include 0.
    metrics["rule_reopen_14_days"] = all(metrics[f"T14_tail_naive_{k}_scale_free_lo90"] <= 0.0
                                         <= metrics[f"T14_tail_naive_{k}_scale_free_hi90"] for k in ("over x2", "over x3"))
    for v in ("tail_rule", "tail_naive"):
        metrics[f"{v}_all_invalid_R_max"] = max(r["R"] for r in rows if r["variant"] == v and r["policy"] == FALLBACK)
    # A GRPO group's spread, by proxy: GROUP episodes of a randomised policy on one world and seed, tail_naive-scored.
    spread = {}
    for t in HORIZONS:
        stds = []
        for s in seeds:
            nv = score("tail_naive", t, s, pols["naive"])
            r = [(score("tail_naive", t, s, randomised(q_max, np.random.default_rng([s, g])))[0] - nv[0])
                 / nv[1]["revenue"] for g in range(GROUP)]
            stds.append(float(np.std(r)))
        spread[f"T{t}"] = stats(stds)
        metrics[f"proxy_group_std_T{t}"] = spread[f"T{t}"]["mean"]
    checks = {"all_invalid_below_naive_under_tail_naive": metrics["tail_naive_all_invalid_R_max"] < 0.0}
    result = {"metrics": metrics, "checks": checks, "summary": summary, "proxy_group_spread": spread, "rows": rows,
              "synthetic": True,
              "world": f"scripts/bench.py timing_world(n={N}, t={EVAL_T + TAIL_MAX}) cut to T days; describes no store",
              "definitions": "gap = (J_policy - J_canonical) / the naive arm's revenue over the days the policy acts, "
                             "per variant; gap_180 the same on the 180-day episode. paired_diff = mean over seeds of "
                             "gap - gap_180, with its standard error. scale_free = (sum of the policy's gaps / sum of "
                             "naive's gaps) at T, over the same at 180 days, minus 1: nearly divisor-free, since "
                             "within a seed both gaps share the divisor, but each seed's gaps are divided by its own "
                             "naive revenue before the seeds are summed, so the divisor still weights the seeds; "
                             "lo90 and hi90 are the 5th and 95th percentiles over "
                             f"{BOOT} bootstrap resamples of the seeds, the same resamples for every quantity. "
                             "overstock_bias = max over the two over-ordering policies of mean gap - mean gap_180. "
                             "max_abs_dev_from_180 = the largest |mean gap - mean gap_180| over the five non-canonical "
                             "policies. R = (J - J_naive) / scale, minus lambda for the all-invalid policy",
              "worktree": {"commit": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
              "seed": seed0}
    Path(out, "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({"metrics": metrics, "checks": checks}, indent=1))
    if not all(checks.values()):
        sys.exit(f"slice_bias: checks failed: {[k for k, v in checks.items() if not v]}")


if __name__ == "__main__":
    main()
