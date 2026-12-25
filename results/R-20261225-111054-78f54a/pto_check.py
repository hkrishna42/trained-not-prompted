"""How good is `pto`? The checks prof-or asked for in T3.2 round 1 (docs/reviews/task-T3.2__prof-or__r1.md).

    python -m experiments.pto_check --sections cases            question 1's 14 cases, in-sample since D-0278; question 5
    python -m experiments.pto_check --sections forecast         questions 2 and 3
    python -m experiments.pto_check --sections replay           question 4
    python -m experiments.pto_check --sections full             questions 5 and 6, and minor finding m4
    python -m experiments.pto_check --sections new              his 20 new cases for the final arm (ledger 2385, 2388)

Run from the repository root under ./h run exec: it writes only in $HARNESS_RUN_DIR (result.json, rows.jsonl, and a
copy of this script and of every version of the arm it played). Development on small configurations and constructed
worlds with assumed values (protocol 4.2); no train, dev or test world is read, and nothing here is a score.

Every section plays the whole arm through its own make(), with PARAMS as shipped. Where it is given the truth, only
Forecast.update is replaced: the sampler, the planner and the records are the arm's.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import multiprocessing
import os
import resource
import shutil
import signal
import subprocess
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from experiments import refdp, refmodel
from experiments.bounds_check import K, full_size_world

ROOT = Path(__file__).resolve().parents[1]
LIST, MULT = 5, np.arange(5, 13) / 10
# D-0256's file, D-0275's (what prof-or's 14 cases were first played with), and the arm in this checkout.
VERSIONS = {"before": "9404a8c", "D-0275": "3281094", "after": None}
ONE_DRAW = {"before"}                                               # its scenario draws last the whole episode


def load(name, folder):
    """A version of the arm as a module of its own, its source kept in the run folder."""
    path, rev = Path(folder) / f"pto_{name.replace(' ', '_')}.py", VERSIONS[name]
    path.write_bytes((ROOT / "experiments/arms/pto.py").read_bytes() if rev is None else subprocess.run(
        ["git", "show", f"{rev}:experiments/arms/pto.py"], cwd=ROOT, capture_output=True, check=True).stdout)
    module = module_at(path)
    module.sha256, module.one_draw = hashlib.sha256(path.read_bytes()).hexdigest(), name in ONE_DRAW
    return module


def module_at(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def neighbours(k, grid):
    """Weights on the arm's grid that keep the mean of 1 / k, and with it the variance of a day's demand at a given mean:
    on the two values either side of k, or on k alone if the grid holds it."""
    assert grid[0] <= k <= grid[-1]
    w, hi = np.zeros(len(grid)), int(np.searchsorted(grid, k))
    w[hi] = 1.0
    if grid[hi] != k:
        w[hi - 1] = (1 / k - 1 / grid[hi]) / (1 / grid[hi - 1] - 1 / grid[hi])
        w[hi] -= w[hi - 1]
    return w


def told(pto, level, beta, k, effects, mixed=False):
    """The arm's Forecast with the truth for an estimate: one department, no trend. If the arm's grid does not hold every
    dispersion, they get a demand table of their own, made by the arm's own function; or, `mixed`, the arm weighs the two
    neighbouring grid values. Its sampler and PARAMS are untouched. No other line of the arm reads a dispersion once
    update() is replaced: plan() knows it from the scenarios."""
    n, grid = len(level), pto.PARAMS["k_grid"]
    theta = np.r_[level, np.zeros(n), beta, effects]
    exact = not mixed and not set(k) <= set(grid)
    weights = np.eye(n) if exact else np.array([neighbours(x, grid) for x in k])

    class Told(pto.Forecast):
        def update(self, obs):
            self.members, self.weights = {0: np.arange(n)}, weights
            self.theta, self.precision = {0: theta}, {0: 1e12 * np.eye(len(theta))}

        def scenarios(self, obs, days):
            demand = super().scenarios(obs, days)
            if exact:                                               # demand() reads the table when it is called
                self.table = pto.quantiles(pto.PARAMS["scenarios"], tuple(k))
            return demand
    return Told


# ------------------------------------------------------------------------- question 1: against the exact optimum
WEEKDAY = np.array([0, 0, 0.05, 0.1, 0.25, 0.3, -0.1])              # log factors by weekday, Monday first; day 0 a Monday
FROM, TO, PLAN_TO, PATHS, NETS = 20, 80, 140, 2000, 8

# prof-or's cases, fixed in his report: life, pack, mean a day, k, margin, lead time, capacity, weekday pattern. First
# played by D-0275's file (R-20261225-035026-0539cb); D-0278's round was made on them, so for the arm now they are
# development cases.
CASES = {1: (7, 4, 0.24, 1, 0.35, 1, 8, False), 2: (7, 4, 0.28, 1, 0.35, 1, 8, True),
         3: (7, 4, 0.36, 1, 0.35, 1, 8, False), 4: (20, 4, 0.10, 1, 0.35, 1, 8, True),
         5: (5, 4, 0.40, 1, 0.45, 1, 8, False), 6: (5, 4, 2.0, 1, 0.45, 1, 16, True),
         7: (3, 4, 3.0, 0.5, 0.25, 1, 20, False), 8: (3, 4, 3.0, 4, 0.25, 1, 20, True),
         9: (0, 12, 0.2, 1, 0.25, 1, 24, False), 10: (0, 12, 2.0, 1, 0.25, 1, 48, True),
         11: (3, 2, 2.5, 2, 0.35, 2, 20, False), 12: (3, 2, 2.5, 2, 0.35, 3, 20, True),
         # Added before any result, after his correction (task-T3.1__prof-or__r2.md): x = mean x life / case of 0.75 and
         # 0.90, near break-even, on the SKU of cases 1 to 3.
         13: (7, 4, 0.75 * 4 / 7, 1, 0.35, 1, 8, False), 14: (7, 4, 0.90 * 4 / 7, 1, 0.35, 1, 8, True)}

# The cases the arm was developed on: D-0255's twelve, and six slow ones made for B1. Not evidence of quality.
DEV = {f"d{i}": c for i, c in enumerate([
    (2, 2, 2.5, 2, 0.33, 1, 16, False), (3, 2, 2.5, 2, 0.33, 1, 20, False), (4, 2, 2.5, 2, 0.33, 1, 24, False),
    (3, 2, 1.0, 1, 0.40, 1, 8, False), (4, 4, 1.0, 4, 0.40, 1, 12, False), (5, 2, 1.0, 1, 0.30, 1, 12, False),
    (3, 4, 5.0, 4, 0.25, 1, 40, False), (4, 4, 5.0, 2, 0.40, 1, 48, False), (2, 1, 5.0, 1, 0.45, 1, 32, False),
    (1, 1, 6.0, 2, 0.40, 1, 29, False), (0, 6, 2.0, 2, 0.25, 1, 42, False), (0, 12, 5.0, 1, 0.30, 1, 105, False),
    (14, 12, 0.41, 20, 0.35, 1, 24, False), (10, 6, 0.30, 4, 0.35, 1, 12, False), (10, 6, 0.45, 1, 0.45, 1, 12, False),
    (8, 4, 0.70, 1, 0.35, 1, 12, False), (6, 6, 0.80, 2, 0.45, 1, 12, False), (12, 4, 0.25, 2, 0.40, 1, 12, False)],
    start=1)}


def exact_sku(case, days=PLAN_TO):
    """T3.3's one-SKU problem of a case: price 4, fee 0.25, holding rate 0.25, elasticity -1/margin, an empty shelf."""
    S, pack, mean, k, margin, L, cap, weekly = case
    cost = round(4 * (1 - margin), 2)
    lam = mean * np.exp(WEEKDAY[np.arange(days) % 7] * weekly)
    return refmodel.Sku(T=days, t0=0, prices=4 * MULT, allowed=tuple(range(8)), hold=False, saturday=np.zeros(days, bool),
                        prev=LIST, lam=lam, lift=np.minimum(MULT ** (-1 / margin), 8.0), k=k, pi=0.0, c=cost,
                        h=0.25 * cost / 365, K=0.25, d=0.0, pi_L=0.0, v_T=1.0, p_ref=4.0, phi=0.0, pack=pack, cap=cap,
                        q_max=64, L=L, S=S, on_hand=(0,) * max(S, 1), pipeline=(0,) * (L - 1))


def case_env(case):
    """The simulator on a case's SKU, for the spaces and the first observation an arm is given."""
    S, pack, mean, k, margin, L, _cap, _weekly = case
    return K.env_for(K.make_world(
        n=1, t=10, w=28, h=28, f=14, n_dept=1, season_k=0, d_cap=21, q_max=64,
        calendar={"events": [[0]] * 24, "snap": [0] * 24},
        sku={"dept": [0], "list_price": [4.0], "unit_cost": [round(4 * (1 - margin), 2)], "elasticity": [-1 / margin],
             "case_pack": [pack], "lead_time": [L], "shelf_life": [S], "price_range": [[0, 7]], "dispersion": [float(k)],
             "log_base": [[np.log(mean)]] * 38}))


class ArmError(Exception):
    """Raised for an error inside the arm, so that it is told from one in this script."""


class Player:
    """The arm on a case, for refdp.simulate: path m is played by the arm of the m-th episode seed, in turn. The forecast is told
    the truth, so its action depends only on the state and the day (the weekday, if its draws never change), and each
    pair is planned once."""

    def __init__(self, pto, case, seeds, mixed=False):
        S, _pack, mean, k, margin, _L, cap, weekly = case
        env = case_env(case)
        self.obs, _ = env.reset(seed=0)
        self.obs = {**self.obs, "capacity": np.array([float(cap)]), "spoiled_hist": 0 * self.obs["spoiled_hist"]}
        self.na, self.nets, self.known = max(S, 1), len(seeds), {}
        self.period = 7 if getattr(pto, "one_draw", False) else PLAN_TO

        class Day(told(pto, [np.log(mean)], [-1 / margin], [k], np.r_[WEEKDAY * weekly, 0.0, 0.0], mixed)):
            def record(self, obs):
                self.rows, self.y = np.zeros((1, 9)), np.empty((1, 28 + int(obs["day"])))
        self.forecast, shipped, pto.Forecast = Day, pto.Forecast, Day
        try:
            self.acts = [pto.make(env.observation_space, env.action_space, seed) for seed in seeds]
        except Exception as e:
            raise ArmError(case) from e
        finally:
            pto.Forecast = shipped

    def __call__(self, t, X):
        j, q = np.empty(len(X), dtype=np.int64), np.empty(len(X), dtype=np.int64)
        for m, row in enumerate(X.tolist()):
            key = (t % self.period, m % self.nets, *row)
            if key not in self.known:
                on_hand, pipeline = np.zeros((1, 61)), np.zeros((1, 12))
                on_hand[0, :self.na], pipeline[0, :len(row) - self.na] = row[:self.na], row[self.na:]
                obs = {**self.obs, "day": t, "on_hand": on_hand, "pipeline": pipeline, "weekday": np.eye(7)[t % 7]}
                try:
                    a = self.acts[m % self.nets](obs)
                    self.known[key] = int(a["price"][0]), int(a["order"][0])
                except Exception as e:
                    raise ArmError(f"day {t}, state {row}") from e
            j[m], q[m] = self.known[key]
        return j, q, 0


def window(sku, act, u):
    """Each path's profit a day over days FROM to TO - 1: at v_T = 1 the TO-day total less the FROM-day total, on the
    same paths. And the orders placed on those days, per path."""
    placed = np.zeros(len(u))

    def counted(t, X):
        j, q, miss = act(t, X)
        placed[:] += (q > 0) * (t >= FROM)
        return j, q, miss
    late = refdp.simulate(replace(sku, T=TO), counted, u)[0]
    return (late - refdp.simulate(replace(sku, T=FROM), act, u)[0]) / (TO - FROM), placed


def optimum(case):
    """(the SKU, its exact policy, the profit the solver states for it over days 0 to PLAN_TO - 1)."""
    sku = exact_sku(case)
    exact, na = refdp.solve(sku, tail=1e-10), max(sku.S, 1)

    def act(t, X):
        a = [exact.act(t, row[:na], row[na:], None) for row in X.tolist()]
        return np.array([x[0] for x in a]), np.array([x[1] for x in a]), 0
    return sku, act, exact.value0


def compare(case, arms, paths=PATHS, nets=NETS):
    """The exact optimum's and each arm's profit a day on the same demand paths. se: of the gap, over the nets."""
    sku, act, _ = optimum(case)
    u = np.random.default_rng(20261225).random((paths, TO))
    best, orders = window(sku, act, u)
    row = {"optimum": best.mean(), "optimum_orders": orders.mean(), "arms": {}}
    for name, pto in arms.items():
        t0 = time.process_time()
        got, orders = window(sku, Player(pto, case, range(nets)), u)
        gaps = [(got - best)[n::nets].mean() for n in range(nets)]
        row["arms"][name] = {"profit": got.mean(), "ratio": got.mean() / best.mean() if best.mean() > 0 else np.nan,
                             "gap": got.mean() - best.mean(),
                             "se": np.std(gaps, ddof=1) / nets**0.5 if nets > 1 else None, "orders": orders.mean(),
                             "cpu_s": time.process_time() - t0}
    return row


def sec_cases(out, arms, cases):
    """Bar (prof-or): mean ratio >= 0.97 and every case >= 0.95; under 0.10 a day at the optimum, the gap is judged."""
    rows = {}
    for name, case in cases.items():
        row = rows[name] = compare(case, arms)
        out({"section": "cases", "case": name, "settings": case, **row})
        print(f"case {name} {case}: optimum {row['optimum']:.4f} a day, {row['optimum_orders']:.1f} orders;", "; ".join(
            f"{a}: ratio {r['ratio']:.4f}, gap {r['gap']:+.4f} (se {r['se']:.4f}), {r['orders']:.1f} orders, {r['cpu_s']:.0f} s"
            for a, r in row["arms"].items()), flush=True)
    metrics = {}
    for a in arms:
        ratio = {c: r["arms"][a]["ratio"] for c, r in rows.items()}         # nan where the optimum never stocks
        judged = {c: x for c, x in ratio.items() if rows[c]["optimum"] >= 0.10}
        first = [x for c, x in judged.items() if c in list(cases)[:12]]                  # the 12 he fixed
        metrics[a] = {"mean_ratio_all": np.nanmean(list(ratio.values())), "min_ratio_all": np.nanmin(list(ratio.values())),
                      "mean_ratio_optimum_from_0.10": np.mean(list(judged.values())),
                      "mean_ratio_optimum_from_0.10_first_12": np.mean(first),
                      "below_0.95": [c for c, x in judged.items() if x < 0.95],
                      "optimum_below_0.10": {c: rows[c]["arms"][a]["gap"] for c in rows if c not in judged},
                      "declined": [c for c, r in rows.items() if r["arms"][a]["orders"] == 0],
                      "declined_by_optimum": [c for c, r in rows.items() if r["optimum_orders"] == 0]}
    return metrics


# ------------------------------------------ the final arm on prof-or's new cases, by his rules (ledger events 2385 and 2388)
FINAL = "c124b746acef7d86854b2dc96b41f9ae7ac1561107b9d542794f139934ad4711"          # the arm he set them for (D-0284)
NEW_SEED = 2026122520                                               # of the demand paths, for this section's run alone
NEW = {1: (3, 4, 2.2, 0.5, 0.40, 1, 20, False), 2: (5, 4, 1.1, 0.25, 0.35, 1, 16, True),
       3: (6, 4, 0.8, 0.5, 0.25, 1, 16, False), 4: (7, 4, 0.6, 0.25, 0.45, 1, 16, True),
       5: (11, 4, 1.4, 0.3, 0.30, 1, 20, False), 6: (18, 4, 0.3, 0.25, 0.35, 1, 12, True),
       7: (6, 4, 0.6, 2, 0.30, 1, 12, False), 8: (13, 4, 0.25, 1, 0.40, 1, 12, True),
       9: (7, 4, 0.15, 1, 0.30, 1, 8, False), 10: (3, 8, 4.5, 3, 0.35, 1, 32, True),
       11: (4, 12, 7.0, 2, 0.25, 1, 48, False), 12: (5, 6, 3.4, 1.5, 0.45, 1, 30, True),
       13: (9, 4, 1.3, 1, 0.25, 1, 16, False), 14: (12, 6, 3.0, 2, 0.35, 1, 24, True),
       15: (21, 4, 0.35, 0.8, 0.45, 1, 12, False), 16: (0, 12, 0.6, 0.4, 0.15, 1, 24, True),
       17: (0, 12, 4.0, 0.8, 0.35, 1, 84, False), 18: (4, 4, 1.6, 0.5, 0.35, 2, 20, True),
       19: (10, 4, 1.0, 1, 0.30, 3, 16, False), 20: (0, 12, 1.5, 0.6, 0.25, 4, 32, True)}
GROUPS = {"A erratic perishables": range(1, 7), "B slow perishables": range(7, 10), "C fast, short life": range(10, 13),
          "D medium life": range(13, 16), "E non-perishables": range(16, 18), "F lead times 2 to 4": range(18, 21)}


def watched(sku, act, u):
    """What happened on days FROM to TO - 1, for each path: window()'s profit a day and orders, units written off, and over
    the days with stock on the shelf their number, the units lost, the prices and the days below list. With an empty shelf
    the price changes nothing, and the exact solver then names the lowest one."""
    na = max(sku.S, 1)
    seen = {key: np.zeros(len(u)) for key in ("ever_ordered", "written_off", "stocked", "lost", "price", "below")}

    def seeing(t, X):
        j, q, miss = act(t, X)
        np.maximum(seen["ever_ordered"], q > 0, out=seen["ever_ordered"])                  # from day 0
        if t >= FROM:
            D, stock = refmodel.quantile(u[:, t], sku.lam[t] * sku.lift[j], sku.k, sku.pi), X[:, :na].sum(axis=1)
            s, on = np.minimum(D, stock).astype(np.int64), stock > 0
            seen["written_off"] += refdp.post_sale(sku, X, s)[1]
            for key, x in (("stocked", 1), ("lost", D - s), ("price", sku.prices[j]), ("below", j < LIST)):
                seen[key] += on * x
        return j, q, miss
    seen["profit"], seen["orders"] = window(sku, seeing, u)
    return seen


def means(seen):
    """watched(), over its paths."""
    m, days = {key: float(x.mean()) for key, x in seen.items()}, float(seen["stocked"].mean()) or np.nan
    return {"profit": m["profit"], "orders": m["orders"], "ever_ordered": bool(seen["ever_ordered"].any()),
            "units_written_off": m["written_off"], "share_of_days_with_stock": m["stocked"] / (TO - FROM),
            "with_stock_units_lost": m["lost"], "with_stock_mean_price": m["price"] / days,
            "with_stock_share_below_list": m["below"] / days}


def solve(case, u, pipe):
    """The exact optimum of a case, in a process of its own: its value, the same by simulation, and its play."""
    try:
        t0 = time.monotonic()
        sku, act, value = optimum(case)
        seconds, total = time.monotonic() - t0, refdp.simulate(sku, act, u)[0]
        paths = watched(sku, act, u)
    except MemoryError:
        return pipe.send("out of memory")
    pipe.send({"solve_s": seconds, "peak_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
               * (1 if sys.platform == "darwin" else 1024), "value": value, "simulated": total.mean(),
               "value_se": total.std(ddof=1) / len(u)**0.5 if len(u) > 1 else 0.0, "optimum": means(paths), "paths": paths})


def attempt(case, u, limit=3600):
    """solve()'s answer, or in words why there is none: too much memory, or more than `limit` seconds."""
    context = multiprocessing.get_context("spawn")
    mine, its = context.Pipe(duplex=False)
    child = context.Process(target=solve, args=(case, u, its))
    child.start()
    its.close()
    try:
        return mine.recv() if mine.poll(limit) else f"over {limit / 60:g} minutes"
    except EOFError:                                                # it ended without an answer
        child.join()
        if child.exitcode == -signal.SIGKILL:                       # how the system stops a process that takes its memory
            return "out of memory (killed)"
        raise RuntimeError(f"the solver failed on {case}, see its traceback above") from None
    finally:
        child.kill()
        child.join()


def fitted(case, attempt):
    """His rule for a case too large to solve: a pack less capacity, and again, down to two packs. Returns the case as
    solved, attempt()'s answer, and what stopped each larger capacity; (None, None, all of them) if nothing fits."""
    pack, cap, tried = case[1], case[6], {}
    while not tried or cap >= 2 * pack:
        now = (*case[:6], cap, *case[7:])
        answer = attempt(now)
        if not isinstance(answer, str):
            return now, answer, tried
        tried[cap] = answer
        cap -= pack
    return None, None, tried


def judge(rows, groups, unsolved=()):
    """His bar on {case: {"optimum": profit a day, "arm": the same, or None after an error inside the arm}}. Under 0.10 a
    day at the optimum a case has no ratio, is not in the mean, and passes if at most 0.01 a day is lost. Point estimates
    decide. An error is a miss, and there is then no mean, no mean of that group and no total."""
    large = [c for c, r in rows.items() if r["optimum"] >= 0.10]
    ratio = {c: rows[c]["arm"] / rows[c]["optimum"] for c in large if rows[c]["arm"] is not None}
    gap = {c: r["arm"] - r["optimum"] for c, r in rows.items() if r["arm"] is not None}

    def mean(cases):
        return np.mean([ratio[c] for c in cases]) if cases and all(c in ratio for c in cases) else None
    by_ratio, by_gap = [c for c, x in ratio.items() if x >= 0.95], [c for c in gap if c not in large and gap[c] >= -0.01]
    misses = {c: {"error": True} if c not in gap else {"ratio": ratio[c], "gap": gap[c]} if c in ratio else {"gap": gap[c]}
              for c in rows if c not in by_ratio and c not in by_gap}
    total, met = sum(r["optimum"] for r in rows.values()), bool(not misses and large and mean(large) >= 0.97)
    result = f"{'met' if met else 'not met'} on {len(rows)} of {len(rows) + len(unsolved)} cases" + (
        f"; not solved: {', '.join(map(str, unsolved))}" if unsolved else "")
    return {"result": result, "bar_met": met, "mean_ratio": mean(large), "cases_in_mean": len(large),
            "passed_by_ratio": by_ratio, "passed_by_gap": by_gap, "misses": misses,
            "above_1.01": {c: x for c, x in ratio.items() if x > 1.01},
            "groups": {g: {"mean_ratio": mean(own := [c for c in large if c in members]), "cases": len(own)}
                       for g, members in groups.items()},
            "total_over_total": sum(r["arm"] for r in rows.values()) / total if len(gap) == len(rows) and total else None}


def played(pto, case, seed, mixed, u):
    """watched() for the arm of one episode seed on paths u, and its CPU time; or the traceback of an error inside the arm."""
    t0 = time.process_time()
    try:
        return watched(exact_sku(case), Player(pto, case, [seed], mixed), u), time.process_time() - t0
    except ArmError:
        return traceback.format_exc(), time.process_time() - t0


def open_arm(path):
    global ARM                                                      # in a process of the pool
    ARM = module_at(path)


def played_there(task):
    return played(ARM, *task)


def all_played(pto, tasks, processes):
    """played() for each task, in order. Each stands alone, so the number of processes changes nothing but the time."""
    if processes == 1:
        yield from (played(pto, *task) for task in tasks)
        return
    with ProcessPoolExecutor(processes, multiprocessing.get_context("spawn"), open_arm, (pto.__file__,)) as pool:
        yield from pool.map(played_there, tasks)


def beside(theirs, parts):
    """The arm's row beside the optimum's paths: parts are played() by seed, and path m was played by seed m % NETS."""
    cpu = {"cpu_s": sum(seconds for _, seconds in parts)}
    if errors := [part for part, _ in parts if isinstance(part, str)]:
        return {"arm": None, "error": errors[0], **cpu}
    mine = {key: np.empty(len(x)) for key, x in theirs.items()}
    for n, (part, _) in enumerate(parts):
        for key, x in part.items():
            mine[key][n::NETS] = x
    got, best = mine["profit"], theirs["profit"]
    by_seed = [(got - best)[n::NETS].mean() for n in range(NETS)]
    large = best.mean() >= 0.10
    return {"arm": means(mine), "ratio": got.mean() / best.mean() if large else None, "gap": (got - best).mean(),
            "se_paths": (got - best).std(ddof=1) / len(got)**0.5, "se_seeds": np.std(by_seed, ddof=1) / NETS**0.5,
            "ratio_by_seed": [got[n::NETS].mean() / best[n::NETS].mean() for n in range(NETS)] if large else None,
            "gap_by_seed": by_seed, **cpu}


def said(row):
    if row["arm"] is None:
        return row["error"]
    text = f"gap {row['gap']:+.4f} a day (se {row['se_paths']:.4f} over paths, {row['se_seeds']:.4f} over seeds)"
    if row["ratio"] is None:
        return f"{text}, judged by it: the optimum earns under 0.10 a day; by seed {np.round(row['gap_by_seed'], 4).tolist()}"
    return (f"ratio {row['ratio']:.4f}{' ABOVE 1.01' if row['ratio'] > 1.01 else ''}, {text}; ratio by seed "
            f"{np.round(row['ratio_by_seed'], 4).tolist()}")


def sec_new(out, pto, cases, seed, paths=PATHS, processes=1):
    """Every case solved and checked, then every case played by the arm, path m by its episode seed m % 8, on the same
    demand paths. A dispersion off the arm's grid is played twice: told exactly, which counts, and as its neighbours."""
    u, solved, wrong = np.random.default_rng(seed).random((paths, PLAN_TO)), {}, []
    for name, case in cases.items():
        now, best, tried = fitted(case, lambda c: attempt(c, u))
        if now is None:
            out({"section": "new", "case": name, "settings": case, "not_solved": tried})
            print(f"case {name} {case}: NOT SOLVED {tried}", flush=True)
            continue
        solved[name] = now, best["optimum"], best.pop("paths")
        agrees = bool(abs(best["simulated"] - best["value"]) <= 4 * best["value_se"])
        out({"section": "new", "case": name, "settings": now, "larger_capacities": tried, **best, "agrees": agrees})
        print(f"case {name} {now}: solved in {best['solve_s']:.0f} s, {best['peak_bytes'] / 1e9:.2f} GB; larger capacities "
              f"{tried or 'none'}; value {best['value']:.4f}, simulated {best['simulated']:.4f} (se {best['value_se']:.4f})"
              f"{'' if agrees else ' DISAGREE'}", flush=True)
        if not agrees:
            wrong.append(name)
    if wrong:
        sys.exit(f"the solver and its simulation disagree by over 4 standard errors on {wrong}: the comparison is broken")
    versions = {name: (False, True) if case[3] not in pto.PARAMS["k_grid"] else (False,) for name, (case, *_) in solved.items()}
    parts = all_played(pto, [(solved[name][0], n, mixed, u[n::NETS]) for name, both in versions.items() for mixed in both
                             for n in range(NETS)], processes)
    rows = {}
    for name, (case, optimum, theirs) in solved.items():
        exact, *other = [beside(theirs, list(itertools.islice(parts, NETS))) for _ in versions[name]]
        rows[name] = {"optimum": optimum["profit"], "arm": exact["arm"] and exact["arm"]["profit"]}
        out({"section": "new", "case": name, "settings": case, "optimum": optimum, **exact,
             **({"neighbours": other[0]} if other else {})})
        print(f"case {name} {case}: {said(exact)}", flush=True)
        for who, what in (("optimum", optimum), ("arm", exact["arm"])):
            print("   ", who, {k: v if isinstance(v, bool) else round(v, 4) for k, v in (what or {}).items()}, flush=True)
        if other:
            print(f"    no bar, k as its two neighbours on the arm's grid: {said(other[0])}", flush=True)
    verdict = judge(rows, GROUPS, [name for name in cases if name not in solved])
    print(verdict["result"], flush=True)
    return verdict


# ------------------------------------------------------------ questions 2 and 3: the forecast at episode length
WEEK, SNAP, EVENT = np.array([-0.25, -0.15, 0.0, 0.0, 0.1, 0.3, 0.2]), 0.25, 0.4    # by weekday; day 0 is a Friday
MEANS = np.array([1.0, 2, 3, 4, 6, 8, 12, 20])


def known_world(t, sku=None, scale=1.0, **kw):
    """N = 8 SKUs in one department whose log mean is env_spec 5.1's with the coefficients above, true elasticities off
    the book's by r, and dispersions 1 and 4. Assumed values. Returns the world, the log levels and r."""
    n, w, f = 8, 28, 14
    level, r = np.log(MEANS * scale), np.array([0.75, 1.3] * 4)
    snap = (np.arange(-w, t + f) % 30 < 10).astype(int)
    event = (np.arange(-w, t + f) % 23 == 0).astype(int)
    lb = level[None, :] + (WEEK[(4 + np.arange(-w, t)) % 7] + SNAP * snap[:-f] + EVENT * event[:-f])[:, None]
    world = K.make_world(n=n, t=t, w=w, h=w, f=f, d_cap=21, season_k=0, n_dept=1,
                         calendar={"events": event[w:, None].tolist(), "snap": snap[w:].tolist()},
                         sku={"dept": [0] * n, "list_price": [4.0] * n, "unit_cost": [2.8] * n,
                              "elasticity": (-(4 / 1.2) * r).tolist(), "draw_r": r.tolist(),
                              "case_pack": [1] * n, "lead_time": [1] * n, "shelf_life": [0] * n,
                              "price_range": [[2, 7]] * n, "log_base": lb.tolist(),
                              "dispersion": [1.0, 1.0, 4.0, 4.0] * 2, **(sku or {})}, **kw)
    return world, level, r


CONFIGS = {"as tested (never spoils)": {}, "short life": {"sku": {"shelf_life": [3] * 8, "case_pack": [4] * 8}},
           "slow, life 7": {"sku": {"shelf_life": [7] * 8, "case_pack": [4] * 8}, "scale": 0.1}}
MORNINGS, RATES = (0, 28, 90, 180), (0, 0.5, 2, 8, np.inf)          # morning 0 has the 28 days before the episode


def episode(pto, forecast, world, seed, morning=None):
    """The arm's profit over days 0 to 179. morning(t, obs, act's prices, the arm's forecast) is called on MORNINGS."""
    made, shipped = [], pto.Forecast

    class Seen(forecast):
        def __init__(self, seed):
            super().__init__(seed)
            made.append(self)
    pto.Forecast = Seen
    env = K.env_for(world)
    act = pto.make(env.observation_space, env.action_space, seed)
    pto.Forecast = shipped
    obs, _ = env.reset(seed=seed)
    for t in range(world["T"]):
        a = act(obs)
        if morning:
            morning(t, obs, a["price"], made[0])
        obs, *_ = env.step(a)
    return float(env.episode_record()["reward"][:180].sum())


def graded(pto, kw, seed):
    """One world and seed: the graded forecasts, and the store's profit with the arm's own forecast and told the truth."""
    world, level, _ = known_world(184, **kw)
    log_base, beta, k = (np.array(world["skus"][key]) for key in ("log_base", "elasticity", "dispersion"))
    Told, rows = told(pto, level, beta, k, np.r_[WEEK, SNAP, EVENT]), []
    blind, knows, rng = pto.Forecast(seed), Told(seed), np.random.default_rng([seed, 1])

    def morning(t, obs, price, mine):
        blind.record({**obs, "soldout_hist": 0 * obs["soldout_hist"]})
        blind.update(obs)
        if t not in MORNINGS:
            return
        knows.record(obs)
        knows.update(obs)
        for i in range(8):
            d = int(obs["lead_time"][i]) + 1
            lam = np.exp(log_base[28 + t:28 + t + d, i]) * min(MULT[price[i]] ** beta[i], 8.0)
            true = rng.negative_binomial(k[i], k[i] / (k[i] + lam), (4000, d)).sum(axis=1)
            for name, f in (("pto", mine), ("flag ignored", blind), ("told the truth", knows)):
                x = f.scenarios(obs, d)(i, np.array([price[i]]), d)[:, 0].sum(axis=0)
                lo, hi = np.quantile(x, [0.1, 0.9], method="inverted_cdf")
                rows.append((name, t, np.exp(level[i]), ((true >= lo) & (true <= hi)).mean(),
                             ((x >= lo) & (x <= hi)).mean(), x.mean() / lam.sum() - 1))
    return rows, episode(pto, pto.Forecast, world, seed, morning), episode(pto, Told, world, seed)


def sec_forecast(out, arms, seeds):
    """Demand over lead time + 1 days at the price the arm charged that morning, held. coverage: the true probability,
    by 4,000 draws, of the forecast's 10% to 90% interval. Demand is whole units, so an interval holds more than 80%:
    `content` is what the forecast itself gives it, and the arm told the truth is the yardstick."""
    pto, metrics = arms["after"], {}
    for config, kw in CONFIGS.items():
        rows, own, truth = zip(*(graded(pto, kw, seed) for seed in range(seeds)), strict=True)
        rows = [x for part in rows for x in part]
        table = {}
        for name in ("pto", "flag ignored", "told the truth"):
            for t in MORNINGS:
                for a, b in itertools.pairwise(RATES):
                    v = np.array([x[3:] for x in rows if x[0] == name and x[1] == t and a <= x[2] < b])
                    if len(v):
                        cell = {"n": len(v), "coverage": v[:, 0].mean(), "content": v[:, 1].mean(), "bias": v[:, 2].mean(),
                                "rms": np.sqrt((v[:, 2] ** 2).mean())}
                        table[f"{name}|day {t}|{a} to {b}"] = cell
                        print(f"{config} | {name} | day {t} | {a} to {b} a day | coverage {cell['coverage']:.3f} "
                              f"(content {cell['content']:.3f}) | bias {cell['bias']:+.3f} | rms {cell['rms']:.3f}", flush=True)
        gap = np.array(own) - np.array(truth)                       # paired by seed
        cost = {"seeds": seeds, "profit_told_the_truth": np.mean(truth), "cost_of_errors": -gap.mean(),
                "se": gap.std(ddof=1) / len(gap)**0.5, "share": -gap.mean() / np.mean(truth)}
        print(f"{config} | cost of forecast errors {cost['cost_of_errors']:.2f} (se {cost['se']:.2f}) of "
              f"{cost['profit_told_the_truth']:.2f}, share {cost['share']:.4f}", flush=True)
        out({"section": "forecast", "config": config, "table": table, "cost": cost})
        metrics[config] = {"table": table, "cost": cost}
    return metrics


# --------------------------------------------------------------- question 4: the lost demand of the timing run
def play(pto, world, seed=0):
    """(episode record, CPU seconds spent in the arm, by day)."""
    env = K.env_for(world)
    act, cpu = pto.make(env.observation_space, env.action_space, seed), []
    obs, _ = env.reset(seed=seed)
    for _ in range(world["T"]):
        t0 = time.process_time()
        a = act(obs)
        cpu.append(time.process_time() - t0)
        obs, *_ = env.step(a)
    return env.episode_record(), cpu


def sec_replay(out, arms, run="R-20261225-015932-901d18", world_run="R-20261225-015449-d1e6f8"):
    """The recorded episode played again by D-0256's file, its totals checked, its lost units split."""
    recorded = json.loads((ROOT / "results" / run / "episodes.jsonl").read_text().splitlines()[0])
    world = json.loads((ROOT / "results" / world_run / "world.json").read_text())
    S, L, metrics = np.array(world["skus"]["shelf_life"]), np.array(world["skus"]["lead_time"]), {}
    for name in ("before", "after"):
        rec, _ = play(arms[name], world)
        demand, lost = rec["demand"], rec["lost"]
        if name == "before":
            again = {"demand_units": demand.sum(), "sales_units": rec["sales"].sum(), "lost_units": lost.sum(),
                     "spoiled_units": rec["spoiled"].sum(), "stockout_sku_days": (lost > 0).sum()}
            assert all(int(v) == recorded[key] for key, v in again.items()), (again, "is not the recorded episode")
        split = {}
        for s in sorted(set(S)):
            for lead in sorted(set(L[S == s])):
                m = (S == s) & (L == lead)
                split[f"life {s}, lead {lead}"] = {"skus": int(m.sum()), "demand": demand[:, m].sum(), "lost": lost[:, m].sum(),
                                                   "never_ordered": int((rec["order_placed"][:, m].sum(axis=0) == 0).sum())}
                print(name, f"life {s}, lead {lead}", split[f"life {s}, lead {lead}"], flush=True)
        metrics[name] = {"demand": demand.sum(), "lost": lost.sum(), "lost_non_perishable": lost[:, S == 0].sum(),
                         "demand_non_perishable": demand[:, S == 0].sum(), "split": split}
    out({"section": "replay", "run": run, **metrics})
    return metrics


# ---------------------------------------------- questions 5 and 6 and m4: one episode at the official shapes
def full_episode(pto, world):
    """(record, CPU seconds in the arm, price moves). A move: how much more the plan expected of its best price than of
    yesterday's, with the best order for each, and the plan's whole value, over its horizon, on the 128 scenarios that
    every version tries every candidate on."""
    simulate, plan, today, moves, cpu = pto.simulate, pto.plan, [], [], 0.0
    search = {}

    def simulated(*args):
        value = simulate(*args)
        if args[1].shape[2] == 128:                                 # plan()'s last such call is today's search
            search["value"], search["price"] = value, args[-2]
        return value

    def planned(s, D):
        j, q = plan(s, D)
        today.append((s.price, j, search["price"], search["value"]))
        return j, q
    env = K.env_for(world)
    act = pto.make(env.observation_space, env.action_space, 0)
    pto.simulate, pto.plan = simulated, planned
    obs, _ = env.reset(seed=0)
    for t in range(world["T"]):
        today.clear()
        t0 = time.process_time()
        a = act(obs)
        cpu += time.process_time() - t0
        for i, (price, j, tried, value) in enumerate(today):
            held = np.abs(price / obs["list_price"][i] - obs["price_hist"][i, -1]).argmin()
            if t and held != j and (tried == held).any():
                moves.append((value.max() - value[tried == held].max(), max(value.max(), 1e-9)))
        obs, *_ = env.step(a)
    pto.simulate, pto.plan = simulate, plan
    return env.episode_record(), cpu, np.array(moves)


def sec_full(out, arms):
    """CPU time in the arm; SKUs with no order from day 28 on; how often the price moves and what for."""
    metrics = {}
    for name, pto in arms.items():
        for regime in ("free", "constrained"):
            world = full_size_world(regime)
            rec, cpu, gain = full_episode(pto, world)
            S, idle = np.array(world["skus"]["shelf_life"]), rec["order_placed"][28:].sum(axis=0) == 0
            m = metrics[f"{name}, {regime}"] = {
                "cpu_s": cpu, "declined": int(idle.sum()), "declined_mean_a_day": rec["demand"].mean(axis=0)[idle].tolist(),
                "fill": 1 - rec["lost"].sum() / rec["demand"].sum(),
                "fill_non_perishable": 1 - rec["lost"][:, S == 0].sum() / rec["demand"][:, S == 0].sum(),
                "price_moves_share_of_sku_days": len(gain) / rec["demand"].size,
                "move_gain_median": np.median(gain[:, 0]), "move_gain_median_share_of_plan": np.median(gain[:, 0] / gain[:, 1]),
                "moves_gaining_under_1_percent": (gain[:, 0] < 0.01 * gain[:, 1]).mean(),
                "clips": int(rec["price_clipped"].sum() + rec["order_clipped"].sum())}
            out({"section": "full", "arm": name, "regime": regime, **m})
            print(name, regime, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}, flush=True)
    return metrics


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sections", nargs="+", required=True, choices=["cases", "forecast", "replay", "full", "new"])
    p.add_argument("--dev-cases", action="store_true", help="the development cases instead of prof-or's")
    p.add_argument("--processes", type=int, default=1, help="of `new`, for the arm's play; changes the time alone")
    p.add_argument("--seeds", type=int, default=20, help="episodes per configuration in `forecast`")
    a = p.parse_args(argv)
    if "new" in a.sections and a.sections != ["new"]:
        p.error("the new cases are run alone, and only by the final arm")
    if not os.environ.get("HARNESS_RUN_DIR"):
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    folder = Path(os.environ["HARNESS_RUN_DIR"])
    shutil.copy(__file__, folder / Path(__file__).name)
    arms, done = {name: load(name, folder) for name in (["after"] if a.sections == ["new"] else VERSIONS)}, {}
    if a.sections == ["new"] and arms["after"].sha256 != FINAL:
        sys.exit(f"experiments/arms/pto.py has sha256 {arms['after'].sha256}, not {FINAL}, for which the cases were set")
    with open(folder / "rows.jsonl", "x") as rows:
        def out(row):
            rows.write(json.dumps(row, default=float) + "\n")
            rows.flush()
        for name in a.sections:
            done[name] = {"cases": lambda: sec_cases(out, arms, DEV if a.dev_cases else CASES),
                          "forecast": lambda: sec_forecast(out, arms, a.seeds), "replay": lambda: sec_replay(out, arms),
                          "full": lambda: sec_full(out, arms),
                          "new": lambda: sec_new(out, arms["after"], *((DEV, 20261225) if a.dev_cases else (NEW, NEW_SEED)),
                                                 processes=a.processes)
                          }[name]()
            print(json.dumps({name: done[name]}, default=float), flush=True)
    (folder / "result.json").write_text(json.dumps({
        "metrics": done, "arms": {name: {"revision": VERSIONS[name], "sha256": m.sha256, "PARAMS": m.PARAMS}
                                  for name, m in arms.items()},
        "note": "development on constructed instances with assumed values, before pto's attempt 0; not a score"},
        indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
