"""T3.3's registered checks: the reference arms against brute force, protocol 4.5's exact-DP quality
report, and the three arms on a world of the official shapes.

    ./h run exec --actor run-operator --arm t3.3-bounds --kind dev --task T3.3 -- \\
        uv run --locked --no-editable python -m experiments.bounds_check

Every world here is a constructed small configuration (env_spec 14.6, family "small"), built in code
and never loaded from disk; none is a T2.6 world. Their demand and cost parameters are the test kit's
readable defaults or env_spec 15's design defaults, so every number is simulated and describes
problems of these shapes, not the calibrated store.

Sections (docs/T3.3_reference_bounds.md, section 6):
  expectimax   the DP engine against plain expectimax recursion (tiny instances)
  sequences    exact hindsight DP against every action sequence replayed in the simulator; the bound
  hindsight    the bound against the exact hindsight optimum, and the relaxation's size
  monte_carlo  the exact DP's, the oracle's and naive's predicted values against their mean profit;
               no policy above the bound on any seed; E[bound] >= V*
  quality      protocol 4.5: oracle and oracle-list against exact DP at T = 180, the pricing share
  full_size    the three arms at N = 50, T = 180, both regimes: CPU time, restriction, no clip, bound;
               the oracle against naive SKU by SKU, seeds 0 to 3
  lead_time    the oracle, naive and hindsight SKU by SKU at d_L = 0, +2, +4, +6, seed 0, by branch,
               with the price response, the ceiling and the bound's looseness (descriptive)
  naive_all    every SKU not planned exactly, paired with naive on model paths, seeds 0 to 3 (D-0288)
  branches     every branch of refdp.choose against the exact DP, forced on solvable instances
  route3       hindsight's programme forced at T = 180 on full-size SKUs an exact route solves
  grid         the planner against itself without the age-aware family, without the points below 2
               days, and with the declared extension (D-0288), on fresh paths

Writes under $HARNESS_RUN_DIR (it refuses to run without one):
  result.json   {"metrics": {...}}: counts, pass flags and summaries
  checks.jsonl  one object per comparison
  quality.json  the quality report, one row per instance and seed
"""
import argparse
import json
import multiprocessing
import os
import resource
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

import storegym
from experiments import refdp, refmip, refmodel
from experiments.bruteforce import (
    TINY,
    K,
    best_sequence,
    expectimax,
    hindsight_dp,
    short,
    sku_of,
)
from experiments.naive_exact import naive_paths, naive_value

LIST = refmodel.LIST
EXACT_WORK = 100_000_000  # work per price-day above which the quality report does not attempt the exact DP
EXACT_STATES = 300_000    # states at which its enumeration gives up (it would not fit EXACT_WORK)


def cpu():
    """CPU seconds of this process and of its finished workers (levels_map's pool, reaped at its end)."""
    ch = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + ch.ru_utime + ch.ru_stime


# ----------------------------------------------------------------------------------- play
class _Space:
    def __init__(self, q_max):
        self.nvec = np.array([q_max + 1])


def reference(arm, q_max, **kw):
    """A reference arm's play object with the arm files' settings, or the exact DP's (budget=None)."""
    space = {"order": _Space(q_max)}
    if arm == "hindsight":
        return refmip.Hindsight(space), "hindsight"
    return refdp.Oracle(space, list_only=(arm == "oracle-list"), **kw), "model"


def play(world, seed, arm, **kw):
    """One episode through an arm view, the handle bound to the arm's kind (env_spec 14.5)."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    player, kind = reference(arm, world["q_max"], **kw)
    obs, _ = view.reset(seed=seed)
    t0 = cpu()
    done = False
    while not done:
        obs, _, _, done, _ = view.step(player.act(obs, lambda: env.privileged(kind)))
    rec = env.episode_record()
    return rec, player.report(), cpu() - t0


def play_kit(world, seed, policy):
    rec = K.rollout(K.env_for(world), policy, seed, world["T"]).record
    return float(rec["reward"].sum())


TERMS = ("cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost", "lost_sales_penalty",
         "terminal_adjustment")


def sku_profit(rec):
    """Each SKU's own J from the record's per-SKU terms (env_spec 7, 14.3)."""
    return rec["revenue"].sum(axis=0) - sum(rec[k].sum(axis=0) for k in TERMS)


# ----------------------------------------------------------------------------------- sections
def sec_expectimax(out):
    diffs = []
    for name in sorted(TINY):
        for seed in (0, 1):
            for list_only in (False, True):
                v = refdp.solve(sku_of(TINY[name], seed, list_only=list_only)).value0
                b = expectimax(TINY[name], seed, list_only=list_only)
                diffs.append(abs(v - b) / max(1.0, abs(b)))
                out.append({"section": "expectimax", "instance": name, "seed": seed, "list_only": list_only,
                            "dp": v, "brute_force": b})
    return {"expectimax_cases": len(diffs), "expectimax_max_rel_diff": max(diffs),
            "expectimax_pass": bool(max(diffs) <= 1e-9)}


def _bound(world, seed, **kw):
    """SKU 0's hindsight bound; dp_work=0 forces the programme where the one-dimensional DP does not apply."""
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)
    return refmip.bound(refmodel.skus(obs, priv, q_max=world["q_max"])[0], D[:, 0, :], **kw)


def sec_sequences(out):
    equal = below = 0
    for name in sorted(TINY):
        world, seed = short(TINY[name], 3), 1
        env = K.env_for(world)
        obs, _ = env.reset(seed=seed)
        lo, hi = (int(v) for v in obs["price_range"][0])
        best, _ = best_sequence(world, seed, range(lo, hi + 1), range(3))
        dp2, dp = hindsight_dp(world, seed, max_order=2), hindsight_dp(world, seed)
        b = _bound(world, seed)
        equal += abs(dp2 - best) <= 1e-9
        below += b["bound"] < dp - 1e-9
        out.append({"section": "sequences", "instance": name, "seed": seed, "replay_best_orders_le_2": best,
                    "hindsight_dp_orders_le_2": dp2, "hindsight_dp": dp, "bound": b["bound"], "method": b["method"]})
    return {"sequence_cases": len(TINY), "sequence_dp_equals_replay": int(equal), "sequence_bound_below": int(below),
            "sequence_pass": bool(equal == len(TINY) and below == 0)}


def sec_hindsight(out):
    """Fifteen days, every TINY instance, seeds 0 to 2: the default route (exact DP on these) must equal
    the brute-force hindsight optimum; the programme, forced, must be above it; its relaxation's size
    is reported separately for FIFO and for phi > 0."""
    below = unequal = 0
    gaps, methods = {"fifo": [], "phi": []}, []
    for name in sorted(TINY):
        base = TINY[name]
        world = short(dict(base, T=15, skus=dict(base["skus"], log_base=[[0.6]] * (base["W"] + 15)),
                           calendar={"events": [[0, 0]] * (15 + base["F"]), "snap": [0] * (15 + base["F"])}), 15)
        line = base["skus"]["shelf_life"][0] == 0 and base["skus"]["lead_time"][0] == 1
        for seed in (0, 1, 2):
            exact, b = hindsight_dp(world, seed), _bound(world, seed)
            unequal += b["method"] != "dp" or abs(b["dual"] - exact) > 1e-9
            below += b["bound"] < exact - 1e-9
            methods.append(b["method"])
            row = {"section": "hindsight", "instance": name, "seed": seed, "exact": exact, "bound": b["bound"],
                   "method": b["method"]}
            if not line:
                f = _bound(world, seed, dp_work=0)
                below += f["bound"] < exact - 1e-9
                gaps["phi" if world["picking_share"] else "fifo"].append((f["dual"] - exact) / max(1.0, abs(exact)))
                row.update(programme_bound=f["bound"], programme_dual=f["dual"], programme_method=f["method"])
            out.append(row)
    return {"hindsight_cases": len(methods), "hindsight_default_not_exact": int(unequal),
            "hindsight_bound_below": int(below), "hindsight_programme_cases": len(gaps["fifo"]) + len(gaps["phi"]),
            "hindsight_programme_gap_fifo_max": max(gaps["fifo"]),
            "hindsight_programme_gap_fifo_mean": float(np.mean(gaps["fifo"])),
            "hindsight_programme_gap_phi_max": max(gaps["phi"]),
            "hindsight_methods": {k: methods.count(k) for k in ("dp", "mip", "lp", "trivial")},
            "hindsight_pass": bool(below == 0 and unequal == 0)}


def mc_worlds():
    """Single-SKU, 60 days, small capacities so that the exact DP is cheap for every seed."""
    week = np.array([0.0, 0.0, 0.05, 0.1, 0.25, 0.3, -0.1])

    def w(mean, **kw):
        store = {k: kw.pop(k) for k in list(kw) if k not in K.make_world(n=1)["skus"]}
        lb = [[float(np.log(mean) + week[d % 7])] for d in range(28 + 60)]
        sku = {"case_pack": [4], "shelf_life": [3], "lead_time": [1], "price_range": [[3, 6]], "log_base": lb,
               "dispersion": [3.0]}
        sku.update(kw)
        world = K.make_world(n=1, t=60, w=28, h=28, f=14, sku=sku, d_cap=6, n_min=2, j_init=3, q_max=64)
        world.update(store)
        return world

    return {"perishable-S3": w(2.5),
            "perishable-L2-costs": w(1.5, shelf_life=[4], lead_time=[2], zero_share=[0.2], order_fee=0.5,
                                     disposal_rate=0.1, lost_sale_penalty=0.2, terminal_value=0.6),
            "constrained-non-perishable": w(3.0, shelf_life=[0], case_pack=[6], pricing_regime="constrained",
                                            price_range=[[2, 7]], d_cap=10)}


def _z(diff):
    diff = np.asarray(diff)
    return float(diff.mean() / (diff.std(ddof=1) / np.sqrt(len(diff)))) if diff.std() > 0 else 0.0


def sec_monte_carlo(out, seeds):
    """The value each planner states is conditional on the starting morning, which the seed's prehistory
    sets; seeds that start from the same morning share one plan and one naive value (finding 2 of the
    lead's code review), and every seed is still played in the simulator."""
    m, ok = {}, True
    for name, world in mc_worlds().items():
        res = {k: [] for k in ("exact", "oracle", "oracle-list")}
        caches = {k: {} for k in res}
        naive_of, naive, bounds, viol = {}, [], [], 0
        for seed in seeds:
            profits = {}
            for arm, kw in (("exact", {"budget": None, "tail": 0.0}), ("oracle", {}), ("oracle-list", {})):
                rec, rep, _ = play(world, seed, "oracle-list" if arm == "oracle-list" else "oracle",
                                   cache=caches[arm], **kw)
                profits[arm] = float(rec["reward"].sum())
                res[arm].append((profits[arm], rep["expected_profit"]))
            rec, rep, _ = play(world, seed, "hindsight")
            profits["hindsight"] = float(rec["reward"].sum())
            profits["naive"] = play_kit(world, seed, K.naive_policy(q_max=world["q_max"]))
            profits["random"] = play_kit(world, seed, K.random_policy(seed, q_max=world["q_max"]))
            sk = sku_of(world, seed)
            morning = (sk.on_hand, sk.pipeline, sk.cap)
            if morning not in naive_of:
                naive_of[morning] = naive_value(sk)
            naive.append((profits["naive"], naive_of[morning]))
            bounds.append(rep["bound"])
            viol += sum(p > rep["bound"] + 1e-9 for p in profits.values())
            out.append({"section": "monte_carlo", "instance": name, "seed": seed, "bound": rep["bound"],
                        **{f"J_{k}": v for k, v in profits.items()},
                        **{f"V_{k}": res[k][-1][1] for k in res}, "V_naive": naive[-1][1]})
        zs = {k: _z([p - v for p, v in res[k]]) for k in res}
        zs["naive"] = _z([p - v for p, v in naive])
        vstar = float(np.mean([v for _, v in res["exact"]]))
        m[name] = {"seeds": len(seeds), "mornings": len(naive_of), "z_exact": zs["exact"], "z_oracle": zs["oracle"],
                   "z_oracle_list": zs["oracle-list"], "z_naive": zs["naive"], "violations": int(viol),
                   "mean_bound_minus_mean_vstar": float(np.mean(bounds)) - vstar}
        ok &= all(abs(z) <= 4 for z in zs.values()) and viol == 0 and np.mean(bounds) >= vstar
    return {"monte_carlo": m, "monte_carlo_pass": bool(ok)}


def quality_worlds():
    """protocol 4.5: single SKU, short shelf life, L = 1, T = 180. Packs and capacity by env_spec 15.3's
    defaults (P34 pack from mean sales, P39 D_cap = 21, P40 n_min = 2, P41 J_init = 3), margin 0.35 with
    Lerner elasticity -1/g, a weekly demand pattern, prices 0.70 to 1.10 of list."""
    from storegym import assign
    week = np.array([0.0, 0.0, 0.05, 0.1, 0.25, 0.3, -0.1])
    out = {}
    for S in (1, 2, 3, 4, 5, 7):
        for mu in (1.0, 2.5, 6.0):
            pack = int(assign.case_packs([mu], ["short"])[0])
            lb = [[float(np.log(mu) + week[d % 7])] for d in range(28 + 180)]
            out[f"S{S}-mu{mu}"] = K.make_world(
                n=1, t=180, w=28, h=28, f=14, q_max=64, d_cap=21, n_min=2, j_init=3,
                sku={"case_pack": [pack], "shelf_life": [S], "lead_time": [1], "price_range": [[2, 6]],
                     "log_base": lb, "dispersion": [3.0], "list_price": [3.49], "unit_cost": [2.27],
                     "elasticity": [-1 / 0.35]})
    return out


def sec_quality(rows, seeds):
    for name, world in quality_worlds().items():
        for seed in seeds:
            row = {"instance": name, "seed": seed}
            free, lst = sku_of(world, seed), sku_of(world, seed, list_only=True)
            row.update(cap=free.cap, pack=free.pack, S=free.S)
            for tag, sku in (("free", free), ("list", lst)):
                t0 = cpu()
                try:
                    w, _ = refdp.work(sku, sku.cap, refdp._s_cut(sku, 0.0, sku.cap), EXACT_STATES)
                except refdp.TooBig:
                    w = None
                if w is not None and w <= EXACT_WORK:
                    ex = refdp.solve(sku)
                    row[f"exact_{tag}"], row[f"exact_states_{tag}"] = ex.value0, ex.states
                else:
                    row[f"exact_{tag}"], row[f"exact_states_{tag}"] = None, None
                row[f"exact_work_{tag}"], row[f"exact_cpu_{tag}"] = w, cpu() - t0
                for btag, budget in (("", refdp.BUDGET), ("_tenth", refdp.BUDGET // 10)):
                    c = refdp.choose(sku, (0, 0), budget=budget)                # the planner the arms play
                    row[f"oracle{btag}_{tag}"], row[f"cap_plan{btag}_{tag}"] = c.value, c.plan.cap_plan
                    row[f"method{btag}_{tag}"], row[f"se{btag}_{tag}"] = c.method, c.se
            row["naive"] = naive_value(free)
            if row["exact_free"] is not None and row["exact_list"] is not None:
                d_star = row["exact_free"] - row["naive"]
                row["gap_oracle"] = row["exact_free"] - row["oracle_free"]
                row["gap_oracle_list"] = row["exact_list"] - row["oracle_list"]
                row["gap_oracle_tenth"] = row["exact_free"] - row["oracle_tenth_free"]
                row["gap_oracle_list_tenth"] = row["exact_list"] - row["oracle_tenth_list"]
                row["gap_oracle_share_of_D"] = row["gap_oracle"] / d_star if d_star > 0 else None
                row["gap_oracle_list_share_of_D"] = row["gap_oracle_list"] / d_star if d_star > 0 else None
                row["ps_exact"] = (row["exact_free"] - row["exact_list"]) / d_star if d_star > 0 else None
                d_o = row["oracle_free"] - row["naive"]
                row["ps_planner"] = (row["oracle_free"] - row["oracle_list"]) / d_o if d_o > 0 else None
            rows.append(row)
    solved = [r for r in rows if r.get("gap_oracle") is not None]
    return {"quality_rows": len(rows), "quality_solved": len(solved),
            # prof-rl r1 minor: seeds often share a morning, so the solved rows hold fewer distinct cases
            "quality_distinct_solved": len({(r["instance"], r["exact_free"], r["exact_list"]) for r in solved}),
            "quality_max_gap_oracle_share_of_D": max((r["gap_oracle_share_of_D"] for r in solved
                                                      if r["gap_oracle_share_of_D"] is not None), default=None),
            "quality_max_gap_oracle_list_share_of_D": max((r["gap_oracle_list_share_of_D"] for r in solved
                                                           if r["gap_oracle_list_share_of_D"] is not None), default=None),
            "quality_restricted_rows": int(sum(r["method_free"] != "exact" for r in rows)),
            **quality_kind_rows(rows),
            # an estimated value (age-blind) may sit above V* by sampling error; beyond 4 standard errors is a finding
            "quality_negative_gaps": int(sum(r["gap_oracle"] < -4 * r["se_free"] - 1e-6
                                             or r["gap_oracle_list"] < -4 * r["se_list"] - 1e-6 for r in solved))}


def quality_kind_rows(rows):
    """Quality rows where oracle or oracle-list played an age-blind plan, and an age-aware rule (T3.3d)."""
    return {f"quality_{f.replace('-', '_')}_rows": int(sum(f in (family(r["method_free"]), family(r["method_list"]))
                                                           for r in rows))
            for f in ("age-blind", "age-aware")}


def oracle_vs_naive(per):
    """full_size's rows over seeds 0 to 3 by the oracle's kind of plan: SKU-seeds, how many naive is
    ahead on, and the mean profits per seed."""
    by = {}
    for row in per:
        b = by.setdefault(family(row["method"]),
                          {"sku_seeds": 0, "naive_above_oracle": 0, "J_oracle": 0.0, "J_naive": 0.0})
        b["sku_seeds"] += 1
        b["naive_above_oracle"] += row["J_naive"] > row["J_oracle"]
        b["J_oracle"] += row["J_oracle"] / 4
        b["J_naive"] += row["J_naive"] / 4
    return by


def full_size_world(regime="free", shift=None):
    """N = 50, T = 180, W = H = 28, F = 14 at the sealed shapes. Mean sales at list spread from 0.2 to
    40 units a day (an assumption, not a calibration), shelf-life classes 0.3 / 0.3 / 0.4 by position,
    and env_spec 15.3's rules for packs, shelf lives and lead times (storegym.assign)."""
    from storegym import assign
    n = 50
    mu = np.geomspace(0.2, 40.0, n)[np.argsort((np.arange(n) * 37) % n)]
    pattern = ("short",) * 3 + ("medium",) * 3 + ("non_perishable",) * 4
    cls = [pattern[i % 10] for i in range(n)]
    g = np.where(np.array(cls) == "non_perishable", np.array([0.15, 0.25, 0.35])[np.arange(n) % 3],
                 np.array([0.25, 0.35, 0.45])[np.arange(n) % 3])
    price = np.array([2.49, 5.00, 0.99, 3.49, 1.79, 7.99])[np.arange(n) % 6]
    rng = np.random.default_rng(50)
    week = np.array([0.0, 0.0, 0.05, 0.1, 0.25, 0.3, -0.1])
    lb = np.log(mu)[None, :] + week[np.arange(28 + 180) % 7][:, None] + rng.normal(0, 0.1, (28 + 180, n))
    sku = {"case_pack": assign.case_packs(mu, cls).tolist(), "shelf_life": assign.shelf_lives(mu, cls).tolist(),
           "lead_time": assign.book_lead_times(cls).tolist(), "list_price": price.tolist(),
           "unit_cost": np.round(price * (1 - g), 2).tolist(), "elasticity": (-1 / g).tolist(),
           "price_range": [[[2, 6], [3, 6], [3, 7], [4, 6]][i % 4] for i in range(n)], "log_base": lb.tolist(),
           "dispersion": [[1.5, 3.0, 6.0][i % 3] for i in range(n)]}
    world = K.make_world(n=n, t=180, w=28, h=28, f=14, sku=sku, params_seed=50, q_max=64, d_cap=21, n_min=2,
                         j_init=3, pricing_regime=regime)
    return K.with_shift(world, *shift) if shift else world


def quick_world(regime="free", shift=None):
    """--quick's stand-in for full_size_world: 6 SKUs, T = 30, perishables and lead times 1 to 4, so
    that every section runs to its end in minutes (a smoke of the code paths, not a check)."""
    w = K.make_world(n=6, t=30, w=14, h=14, q_max=64, pricing_regime=regime,
                     sku={"shelf_life": [3, 0, 5, 1, 8, 2], "lead_time": [1, 2, 3, 1, 4, 2]})
    return K.with_shift(w, *shift) if shift else w


def sec_full_size(out):
    m, ok = {}, True
    for regime in ("free", "constrained"):
        world = full_size_world(regime)
        r = {}
        bound_rec, bound_rep, bound_cpu = play(world, 0, "hindsight")
        r["hindsight"] = {"cpu_seconds": bound_cpu, "bound": bound_rep["bound"], "incumbent": bound_rep["incumbent"],
                          "J": float(bound_rec["reward"].sum()), "methods": bound_rep["methods"],
                          "price_clips": int(bound_rec["price_clipped"].sum())}
        for arm in ("oracle", "oracle-list"):
            rec, rep, sec = play(world, 0, arm)
            r[arm] = {"cpu_seconds": sec, "J": float(rec["reward"].sum()), "expected_profit": rep["expected_profit"],
                      "expected_profit_se": rep["expected_profit_se"], "restricted_skus": rep["restricted_skus"],
                      "age_blind_skus": rep["age_blind_skus"], "replans": rep["replans"],
                      "methods": [s["method"] for s in rep["skus"]], "price_clips": int(rec["price_clipped"].sum())}
        J_naive = play_kit(world, 0, K.naive_policy(q_max=world["q_max"]))
        r["naive"] = {"J": J_naive}
        viol = sum(r[a]["J"] > bound_rep["bound"] + 1e-9 for a in ("oracle", "oracle-list", "hindsight", "naive"))
        clips = sum(r[a]["price_clips"] for a in ("oracle", "oracle-list", "hindsight"))
        r["violations"], r["price_clips"] = int(viol), int(clips)
        ok &= viol == 0 and clips == 0
        m[regime] = r
        out.append({"section": "full_size", "regime": regime, **r})
    world = full_size_world("free")                     # the oracle against naive, SKU by SKU (lead's review)
    cache, per = {}, []
    for seed in (0, 1, 2, 3):
        rec, rep, _ = play(world, seed, "oracle", cache=cache)
        nrec = K.rollout(K.env_for(world), K.naive_policy(q_max=world["q_max"]), seed, world["T"]).record
        o, nv = sku_profit(rec), sku_profit(nrec)
        for i, s in enumerate(rep["skus"]):
            per.append({"seed": seed, "sku": i, "method": s["method"], "J_oracle": float(o[i]), "J_naive": float(nv[i]),
                        "soldout_share_oracle": float(rec["soldout"][:, i].mean())})
    out.extend({"section": "full_size_per_sku", **row} for row in per)
    m["oracle_vs_naive_seeds_0_3"] = oracle_vs_naive(per)
    env = K.env_for(world)                                              # what the restriction costs
    obs, _ = env.reset(seed=0)
    rows = []
    for i, sku in enumerate(refmodel.skus(obs, env.privileged("model"), q_max=world["q_max"])):
        p = refdp.plan(sku)
        if p.cap_plan < sku.cap:
            p5 = refdp.plan(sku, budget=5 * refdp.BUDGET)
            mean = float((1 - sku.pi) * sku.lam.mean())
            rows.append({"sku": i, "S": sku.S, "pack": sku.pack, "mean_demand": mean, "cap": sku.cap,
                         "cap_plan": p.cap_plan, "cap_plan_days": p.cap_plan / mean, "value": p.value0,
                         "cap_plan_5x": p5.cap_plan, "value_5x": p5.value0})
    m["restricted_free_seed0"] = rows
    m["restricted_value_gain_5x_max_share"] = max((r["value_5x"] - r["value"]) / max(1.0, abs(r["value"]))
                                                  for r in rows) if rows else 0.0
    # T3.3 round 1 (prof-or, prof-rl): what each restricted SKU actually plays beside the 5x restricted DP;
    # then, seeds 0 to 3, every SKU's bound, stated value, realised profits and price path, by branch.
    played = {i: s for i, s in enumerate(play(world, 0, "oracle", cache=cache)[1]["skus"])}
    for r in rows:
        r.update(played_method=played[r["sku"]]["method"], played_value=played[r["sku"]]["value"],
                 played_se=played[r["sku"]]["se"])
    per_seed = [episode_rows(world, seed, cache) for seed in (0, 1, 2, 3)]
    flat = [row for rs, _ in per_seed for row in rs]
    out.extend({"section": "full_size_sku_bound", **row} for row in flat)
    m["by_branch_seeds_0_3"] = branch_summary(flat)
    m["d_make_up_by_seed"] = [d_make_up(rs) for rs, _ in per_seed]
    m["stated_and_realised_by_seed"] = [{"seed": s, **x} for s, (_, x) in enumerate(per_seed)]
    ok &= all(x["violations"] == 0 and x["price_clips"] == 0 for _, x in per_seed)
    return {"full_size": m, "full_size_pass": bool(ok)}


def daily_sku_profit(rec):
    """(T, N): each SKU's own reward on each day (env_spec 7)."""
    return rec["revenue"] - sum(rec[k] for k in TERMS)


def price_stats(rec):
    """Per SKU: price changes per SKU-week (changes against the day before, list before day 0), share of
    days above list, and mean price multiplier: protocol 5.5's plausibility inputs."""
    idx = rec["price_index"]
    T = len(idx)
    changes = (idx != np.vstack([np.full((1, idx.shape[1]), LIST), idx[:-1]])).sum(axis=0)
    return changes / (T / 7), (idx > LIST).mean(axis=0), np.asarray(refmodel.GRID_PCT / 100.0)[idx].mean(axis=0)


def family(method):
    for f in ("age-blind", "base-stock", "age-aware"):
        if method.startswith(f):
            return f
    return method


def episode_rows(world, seed, cache):
    """The oracle (plans reused by morning), naive and hindsight on one pair: one row per SKU with its
    branch, stated value, realised profits (whole episode and last 14 days), hindsight's bound and the
    oracle's price path; and the episode's totals, stated value and replan events."""
    rec, rep, _ = play(world, seed, "oracle", cache=cache)
    nrec = K.rollout(K.env_for(world), K.naive_policy(q_max=world["q_max"]), seed, world["T"]).record
    hrec, hrep, hcpu = play(world, seed, "hindsight")
    o, nv = daily_sku_profit(rec), daily_sku_profit(nrec)
    chg, above, mult = price_stats(rec)
    rows = []
    for i, s in enumerate(rep["skus"]):
        b = hrep["skus"][i]
        rows.append({"seed": seed, "sku": i, "method": s["method"], "value": s["value"], "se": s["se"],
                     "misses": s["misses"], "J_oracle": float(o[:, i].sum()), "J_naive": float(nv[:, i].sum()),
                     "J_oracle_last14": float(o[-14:, i].sum()), "J_naive_last14": float(nv[-14:, i].sum()),
                     "bound": b["bound"], "incumbent": b["incumbent"], "bound_method": b["method"],
                     "bound_status": b["status"],
                     "price_changes_per_week": float(chg[i]), "above_list_share": float(above[i]),
                     "mean_price_multiplier": float(mult[i])})
    J = float(rec["reward"].sum())
    totals = {"J_oracle": J, "expected_profit": rep["expected_profit"], "expected_profit_se": rep["expected_profit_se"],
              "J_naive": float(nrec["reward"].sum()), "bound": hrep["bound"], "hindsight_methods": hrep["methods"],
              "hindsight_status": {str(k): sum(r["bound_status"] == k for r in rows) for k in sorted({r["bound_status"] for r in rows})},
              "hindsight_cpu_seconds": hcpu, "replans": rep["replans"], "replan_events": rep["replan_events"],
              "price_clips": int(rec["price_clipped"].sum() + hrec["price_clipped"].sum()),
              "violations": int(sum(x > hrep["bound"] + 1e-9 for x in (J, float(nrec["reward"].sum()),
                                                                     float(hrec["reward"].sum()))))}
    return rows, totals


def branch_summary(rows):
    """By branch family: SKU rows, total realised profits and bounds, the share of D, and the share of
    the naive-to-bound gap the oracle closes (on exactly planned SKUs the rest is perfect information's
    value alone, since the oracle is optimal there up to TAIL)."""
    D = sum(r["J_oracle"] - r["J_naive"] for r in rows)
    out = {}
    for fam in sorted({family(r["method"]) for r in rows}):
        g = [r for r in rows if family(r["method"]) == fam]
        jo, jn, bd = (sum(r[k] for r in g) for k in ("J_oracle", "J_naive", "bound"))
        out[fam] = {"sku_rows": len(g), "J_oracle": jo, "J_naive": jn, "bound": bd, "share_of_D": (jo - jn) / D,
                    "share_of_oracle_profit": jo / sum(r["J_oracle"] for r in rows),
                    "closed_share": (jo - jn) / (bd - jn) if bd > jn else None,
                    "naive_above_oracle": int(sum(r["J_naive"] > r["J_oracle"] for r in g)),
                    "mean_price_changes_per_week": float(np.mean([r["price_changes_per_week"] for r in g])),
                    "mean_above_list_share": float(np.mean([r["above_list_share"] for r in g]))}
    return out


def d_make_up(rows):
    """prof-or and prof-rl r1: how D is made up on one pair: SKUs where naive loses money, the top three
    SKUs, and the last 14 days."""
    d = np.array([r["J_oracle"] - r["J_naive"] for r in rows])
    D = float(d.sum())
    last = sum(r["J_oracle_last14"] - r["J_naive_last14"] for r in rows)
    return {"seed": rows[0]["seed"], "D": D, "naive_loses_money_share": float(d[[r["J_naive"] < 0 for r in rows]].sum() / D),
            "top3_share": float(np.sort(d)[-3:].sum() / D), "top3_skus": [int(i) for i in np.argsort(d)[-3:][::-1]],
            "last14_share": float(last / D), "by_sku": [float(x) for x in d]}


STARVED = ("L3-S3-mu3.0", "L4-S3-mu2.5")  # D-0288 (2427 3b): perishables at L >= 3 whose budget is set
                                          # so the restricted DP plans at most 2 days past the lead time


def branch_worlds():
    """One SKU, T = 180, a weekly pattern and a small capacity (D_cap 6), so that the exact DP solves it at
    the full capacity: L = 1 with lives of 5 and 8 days; L = 2 and 3 with a 3-day life and a
    non-perishable; and the two STARVED perishables at L = 3 and 4. Packs by P34; margin 0.35 with
    Lerner elasticity; prices 0.70 to 1.10 of list."""
    from storegym import assign
    week = np.array([0.0, 0.0, 0.05, 0.1, 0.25, 0.3, -0.1])
    out = {}
    for L, S, mu in ((1, 5, 3.0), (1, 8, 2.5), (2, 3, 3.0), (2, 0, 4.0), (3, 3, 2.0), (3, 0, 3.0), (3, 3, 3.0),
                     (4, 3, 2.5)):
        pack = int(assign.case_packs([mu], ["non_perishable" if S == 0 else "short"])[0])
        lb = [[float(np.log(mu) + week[d % 7])] for d in range(28 + 180)]
        out[f"L{L}-S{S}-mu{mu}"] = K.make_world(
            n=1, t=180, w=28, h=28, f=14, q_max=64, d_cap=6, n_min=2, j_init=3,
            sku={"case_pack": [pack], "shelf_life": [S], "lead_time": [L], "price_range": [[2, 6]], "log_base": lb,
                 "dispersion": [3.0], "list_price": [3.49], "unit_cost": [2.27], "elasticity": [-1 / 0.35]})
    return out


def _starved_budget(sku):
    """The work of the restricted DP at (L + 2) days of mean demand at list, in whole cases (at least one)."""
    mean = refdp._mean_at_list(sku)
    target = sku.pack * max(1, int((sku.L + 2) * mean // sku.pack))
    ip0 = sum(sku.on_hand) + sum(sku.pipeline)
    s_cut = refdp._s_cut(sku, refdp.TAIL, int(max(sku.cap, ip0)))
    return refdp.work(sku, target, min(s_cut, int(max(target, ip0))), None)[0]


def sec_branches(out):
    """prof-rl and prof-or T3.3 r1, D-0288: every branch of refdp.choose against the exact DP, where the
    exact DP is available. The work budget is forced, to a twentieth of the full DP's or (STARVED) to
    the restricted DP's at L + 2 days, so the SKU is restricted; the restricted DP's value is exact; every
    age-blind, base-stock (L > 1) and age-aware (perishables) candidate is valued exactly by
    refdp.evaluate on the full MDP; choose()'s pick under that budget is valued exactly too, beside the
    estimate it states. Gaps are V* minus the value, as shares of D* = V* - E[J_naive] (naive exact) and
    of V*. Small instances: they illustrate the branches, they bound nothing at full size."""
    rows = []
    for name, world in branch_worlds().items():
        for seed in (0, 1):
            sku = sku_of(world, seed)
            v_star = refdp.solve(sku).value0
            naive = naive_value(sku)
            d_star = v_star - naive
            full = refdp.work(sku, sku.cap, refdp._s_cut(sku, 0.0, sku.cap), None)[0]
            budget = _starved_budget(sku) if name in STARVED else max(1, full // 20)
            p = refdp.plan(sku, budget=budget)
            mean = refdp._mean_at_list(sku)
            r = {"instance": name, "seed": seed, "L": sku.L, "S": sku.S, "cap": sku.cap, "pack": sku.pack,
                 "V_star": v_star, "naive": naive, "D_star": d_star, "budget": budget, "cap_plan": p.cap_plan,
                 "cap_plan_days_past_L": p.cap_plan / mean - sku.L, "starved": name in STARVED,
                 "values": {"restricted": p.value0}}
            for d in refdp.CANDIDATE_DAYS:
                c = refdp.Choice(sku, refdp.age_blind(sku, d), True, f"age-blind-{d}", 0.0, 0.0)
                r["values"][c.method] = refdp.evaluate(sku, refdp.actions(c))
                if sku.L > 1:
                    b = refdp.Choice(sku, None, False, f"base-stock-{d}", 0.0, 0.0, (sku.L - 1 + d) * mean)
                    r["values"][b.method] = refdp.evaluate(sku, refdp.actions(b))
            for c in refdp.age_aware_candidates(sku, refdp.AWARE_Z, refdp.AWARE_G):
                r["values"][c.method] = refdp.evaluate(sku, refdp.actions(c))
            ch = refdp.choose(sku, (0, seed), budget=budget)
            exact_of_chosen = (ch.value if ch.method == "exact" else p.value0 if ch.method == "restricted"
                               else refdp.evaluate(sku, refdp.actions(ch)))
            best = {}
            for k, v in r["values"].items():
                f = family(k)
                if f not in best or v > r["values"][best[f]]:
                    best[f] = k
            r.update(chosen=ch.method, chosen_value=exact_of_chosen, chosen_stated=ch.value, chosen_se=ch.se,
                     gaps={k: (v_star - v) / d_star for k, v in r["values"].items()},
                     gaps_V={k: (v_star - v) / abs(v_star) for k, v in r["values"].items()},
                     best_by_family={f: {"method": k, "gap_D": (v_star - r["values"][k]) / d_star,
                                         "gap_V": (v_star - r["values"][k]) / abs(v_star)} for f, k in best.items()},
                     chosen_gap=(v_star - exact_of_chosen) / d_star,
                     chosen_gap_V=(v_star - exact_of_chosen) / abs(v_star),
                     stated_minus_exact_z=(ch.value - exact_of_chosen) / ch.se if ch.se > 0 else 0.0)
            rows.append(r)
            out.append({"section": "branches", **r})
    chosen = {}
    for r in rows:
        chosen.setdefault(family(r["chosen"]), []).append((r["chosen_gap"], r["chosen_gap_V"]))
    perish = [r for r in rows if r["S"] >= 1]
    return {"branches": {"cases": len(rows), "distinct": len({(r["instance"], r["V_star"]) for r in rows}),
                         "chosen_by_branch": {f: {"cases": len(v), "max_gap_D": max(g for g, _ in v),
                                                  "max_gap_V": max(h for _, h in v),
                                                  "mean_gap_D": float(np.mean([g for g, _ in v]))}
                                              for f, v in chosen.items()},
                         "chosen_max_gap_D": max(r["chosen_gap"] for r in rows),
                         "perishable_best_non_dp_gap_D": [min(b["gap_D"] for f, b in r["best_by_family"].items()
                                                              if f != "restricted") for r in perish],
                         "starved_days_past_L": [r["cap_plan_days_past_L"] for r in rows if r["starved"]],
                         "stated_minus_exact_max_abs_z": max(abs(r["stated_minus_exact_z"]) for r in rows),
                         "negative_gaps": int(sum(g < -1e-9 for r in rows for g in r["gaps"].values()))},
            "branches_pass": bool(all(g >= -1e-9 for r in rows for g in r["gaps"].values())
                                  and all(r["cap_plan_days_past_L"] <= 2 for r in rows if r["starved"]))}


def highs_tolerances():
    """The tolerances HiGHS uses under scipy's milp, which passes only disp, presolve, time_limit,
    node_limit and mip_rel_gap: read from HiGHS's own defaults, or None if scipy does not expose them."""
    try:
        from scipy.optimize._highspy import _core
        o = _core.HighsOptions()
        return {k: getattr(o, k) for k in ("primal_feasibility_tolerance", "dual_feasibility_tolerance",
                                            "mip_feasibility_tolerance", "mip_abs_gap")}
    except (ImportError, AttributeError):
        return None


def sec_route3(out):
    """prof-or and prof-rl T3.3 r1: hindsight's route 3 (the programme) forced at T = 180 on every
    full-size SKU (free regime, seed 0) that an exact route solves, against that exact value. The
    programme's dual bound is valid without the margin if it is never below the exact optimum; the
    margin is empirical (D-record), and this is the evidence."""
    world = full_size_world("free")
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)
    rows = []
    for i, s in enumerate(refmodel.skus(obs, priv, q_max=world["q_max"])):
        ex = refmip.bound(s, D[:, i, :])
        if ex["method"] != "dp":
            continue
        t0 = cpu()
        f = refmip.bound(s, D[:, i, :], exact_routes=False)
        rows.append({"sku": i, "S": s.S, "L": s.L, "cap": s.cap, "exact": ex["dual"], "programme_dual": f["dual"],
                     "programme_bound": f["bound"], "method": f["method"], "status": f["status"],
                     "rel_looseness": (f["dual"] - ex["dual"]) / max(1.0, abs(ex["dual"])),
                     "abs_looseness": f["dual"] - ex["dual"], "cpu_seconds": cpu() - t0})
    out.extend({"section": "route3", **r} for r in rows)
    rel = [r["rel_looseness"] for r in rows]
    return {"route3": {"cases": len(rows), "dual_below_exact": int(sum(r["programme_dual"] < r["exact"] for r in rows)),
                       "bound_below_exact": int(sum(r["programme_bound"] < r["exact"] for r in rows)),
                       "min_rel_looseness": min(rel), "max_rel_looseness": max(rel), "mean_rel_looseness": float(np.mean(rel)),
                       "min_abs_looseness": min(r["abs_looseness"] for r in rows),
                       "methods": {k: sum(r["method"] == k for r in rows) for k in ("mip", "lp", "trivial")},
                       "statuses": {str(k): sum(r["status"] == k for r in rows) for k in sorted({r["status"] for r in rows})},
                       "highs_tolerances": highs_tolerances()},
            "route3_pass": bool(all(r["programme_bound"] >= r["exact"] for r in rows))}


LEVELS = (0, 2, 4, 6)  # the lead-time levels d_L of lead_time, grid and naive_all
WORKERS = 1            # --workers: levels played in that many processes; the rows are the serial ones (tested)


def levels_map(fn, levels, name, world_fn=None):
    """{d_L: fn(world_fn, d_L)} for every level, in up to WORKERS spawned processes (the levels share
    nothing; each is seeded and HiGHS stops at a node limit, so the output does not depend on the order).
    Each level's output is written to the run folder as it ends, levels/<name>_d_L_<d>.json, so a run
    stopped early keeps the levels it finished."""
    world_fn = world_fn or full_size_world
    run_dir = os.environ.get("HARNESS_RUN_DIR")

    def keep(d, res):
        if run_dir:
            (Path(run_dir) / "levels").mkdir(exist_ok=True)
            (Path(run_dir) / "levels" / f"{name}_d_L_{d}.json").write_text(json.dumps(res, default=float) + "\n")
        return res
    if WORKERS <= 1 or len(levels) <= 1:
        return {d: keep(d, fn(world_fn, d)) for d in levels}
    with ProcessPoolExecutor(min(WORKERS, len(levels)), mp_context=multiprocessing.get_context("spawn")) as ex:
        futures = {ex.submit(fn, world_fn, d): d for d in levels}
        return {futures[f]: keep(futures[f], f.result()) for f in as_completed(futures)}


NEW_DAYS = (0.5, 1, 1.5)                                    # (B) of D-0288
EXT_DAYS, EXT_Z, EXT_G = (0, 42, 56), (-3, -2.5, 2.5, 3), (3,)  # the one declared extension (2427 3c)


# The planner as D-0288 tested it, before the rule was applied (R-20261225-142207-2c6ac7): the grid
# section records that test, so its comparisons are fixed here and do not follow the final grid.
TESTED_DAYS = (2, 3, 4, 5, 6, 8, 10, 14, 21, 28, 0.5, 1, 1.5)
TESTED_Z, TESTED_G = (-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2), (0, 1, 2)


def grid_variants():
    """The planner as D-0288 tested it and the three variants event 2427 3c compares it with."""
    days = TESTED_DAYS
    full = (TESTED_Z, TESTED_G)
    return {"full": {"days": days, "aware": full},
            "without_A": {"days": days, "aware": ((), ())},
            "without_B": {"days": tuple(d for d in days if d not in NEW_DAYS), "aware": full},
            "extended": {"days": days + EXT_DAYS,
                         "aware": (tuple(sorted(TESTED_Z + EXT_Z)), TESTED_G + EXT_G)}}


def _is_extension(method):
    """Whether a chosen method is one of the extension's points (a day count, a z or a g it adds)."""
    if family(method) == "age-aware":
        z, g = method[len("age-aware-z"):].rsplit("-g", 1)
        return float(z) in EXT_Z or int(g) in EXT_G
    if family(method) in ("age-blind", "base-stock"):
        return float(method.rsplit("-", 1)[1]) in EXT_DAYS
    return False


def _grid_level(world_fn, d_l):
    """grid's rows at one level: every restricted SKU at seed 0's morning (a top-level function, so that
    levels_map can play it in another process)."""
    var = grid_variants()
    world = world_fn("free", ("d_L", d_l) if d_l else None)
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    rows = []
    for i, sku in enumerate(refmodel.skus(obs, env.privileged("model"), q_max=world["q_max"])):
        ch = {"full": refdp.choose(sku, (i, 0), **var["full"])}
        if ch["full"].method == "exact":
            continue
        ch.update({k: refdp.choose(sku, (i, 0), **v) for k, v in var.items() if k != "full"})
        u = np.random.default_rng([refdp.DRAWS, i, 1]).random((400, sku.T))
        v = {k: refdp.simulate(sku, refdp._actor(c), u)[0] for k, c in ch.items()}
        row = {"d_L": d_l, "sku": i, "S": sku.S, **{f"method_{k}": c.method for k, c in ch.items()}}
        for name, (a, b) in {"A": ("full", "without_A"), "B": ("full", "without_B"),
                             "extension": ("extended", "full")}.items():
            d = v[a] - v[b]
            row[f"gain_{name}"], row[f"se_{name}"] = float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))
        rows.append(row)
    return rows


def sec_grid(out, levels=LEVELS, world_fn=None):
    """D-0288 (event 2427 3c): for every SKU the budget restricts, at seed 0's morning at d_L = 0, +2, +4,
    +6, the planner's choice beside its choice without the age-aware family (A), without the points
    below 2 days (B), and with the declared extension, each pair on the same 400 fresh model paths.
    The rule: an addition stays if its summed gain exceeds 1.96 standard errors at one level or more;
    if the extension gains so, its winning points are added once."""
    top, low = max(TESTED_DAYS), min(TESTED_DAYS)
    m, res = {}, levels_map(_grid_level, levels, "grid", world_fn)
    for d_l in levels:
        rows = res[d_l]
        out.extend({"section": "grid", **r} for r in rows)
        lvl = {"restricted": len(rows),
               "edge_winners": {f"{fam}_{edge}": int(sum(r["method_full"] == f"{fam}-{d}" for r in rows))
                                for fam in ("age-blind", "base-stock") for edge, d in (("top", top), ("bottom", low))},
               "methods_full": {f: int(sum(family(r["method_full"]) == f for r in rows))
                                for f in sorted({family(r["method_full"]) for r in rows})},
               "extension_winners": sorted({r["method_extended"] for r in rows if _is_extension(r["method_extended"])})}
        for name in ("A", "B", "extension"):
            g = float(sum(r[f"gain_{name}"] for r in rows))
            se = float(np.sqrt(sum(r[f"se_{name}"] ** 2 for r in rows)))
            lvl[f"gain_{name}"], lvl[f"gain_{name}_se"] = g, se
            lvl[f"gain_{name}_beyond_1_96_se"] = bool(g > 1.96 * se)
            lvl[f"changed_{name}"] = int(sum(r["method_full" if name != "extension" else "method_extended"]
                                             != r[{"A": "method_without_A", "B": "method_without_B",
                                                   "extension": "method_full"}[name]] for r in rows))
        m[f"d_L_plus_{d_l}"] = lvl
    lv = [v for k, v in m.items() if k.startswith("d_L")]
    m["rule"] = {name: bool(any(v[f"gain_{name}_beyond_1_96_se"] for v in lv)) for name in ("A", "B", "extension")}
    m["rule"]["extension_points_won"] = sorted({w for v in lv for w in v["extension_winners"]})
    return {"grid": m}


BASE_BUDGET = refdp.BUDGET  # the budget the oracle plays; restricted_5x plans at five times it


def valuation_paths(sku, key):
    """choose's fresh valuation paths for this key: it draws the choosing paths first, then these."""
    rng = np.random.default_rng([refdp.DRAWS, *key])
    rng.random((refdp.PATHS, sku.T - sku.t0))
    return rng.random((refdp.PATHS, sku.T - sku.t0))


def _restricted_5x_level(world_fn, d_l):
    """restricted_5x's rows at one level (a top-level function, so that levels_map can play it in
    another process)."""
    world = world_fn("free", ("d_L", d_l) if d_l else None)
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    rows = []
    for i, sku in enumerate(refmodel.skus(obs, env.privileged("model"), q_max=world["q_max"])):
        c = refdp.choose(sku, (i, 0), budget=BASE_BUDGET)              # the plan the oracle plays
        if c.method != "restricted":
            continue
        u = valuation_paths(sku, (i, 0))
        v, miss = refdp.simulate(sku, refdp._actor(c), u)
        row = {"d_L": d_l, "sku": i, "S": sku.S, "L": sku.L, "cap": sku.cap,
               "cap_plan": c.plan.cap_plan, "value": c.value, "se": c.se}
        del c                                   # its tables go before the larger plan is built (memory)
        t = time.process_time()
        p5 = refdp.plan(sku, budget=5 * BASE_BUDGET)
        cpu5 = time.process_time() - t
        c5 = refdp.Choice(sku, p5, False, "exact" if p5.cap_plan >= sku.cap else "restricted", p5.value0, 0.0)
        v5, miss5 = refdp.simulate(sku, refdp._actor(c5), u)
        n = np.sqrt(len(v))
        rows.append({**row, "method_5x": c5.method, "cap_plan_5x": p5.cap_plan, "value_5x": p5.value0,
                     "paths_mean": float(v.mean()), "paths_se": float(v.std(ddof=1) / n),
                     "paths_mean_5x": float(v5.mean()), "paths_se_5x": float(v5.std(ddof=1) / n),
                     "paths_diff": float((v5 - v).mean()), "paths_diff_se": float((v5 - v).std(ddof=1) / n),
                     "misses": int(miss), "misses_5x": int(miss5), "cpu_seconds_5x": cpu5})
        del p5, c5
    return rows


def sec_restricted_5x(out, levels=(2, 4, 6), world_fn=None):
    """T3.3d (prof-or T3.3 r2): at each level, from seed 0's morning, every SKU the oracle plays by its
    restricted DP (choose, the oracle's key), with refdp.plan at 5 x BUDGET beside it, as full_size does
    at nominal: both DP values (each the exact value of its policy, up to the left-out tail), and both
    policies played on choose's own valuation paths for that key, paired. Reported whatever it shows;
    it informs wording only and does not change the planner (D-0295)."""
    m, res = {}, levels_map(_restricted_5x_level, levels, "restricted_5x", world_fn)
    for d_l in levels:
        rows = res[d_l]
        out.extend({"section": "restricted_5x", **r} for r in rows)
        m[f"d_L_plus_{d_l}"] = {
            "skus": len(rows), "exact_at_5x": int(sum(r["method_5x"] == "exact" for r in rows)),
            "gain_stated": float(sum(r["value_5x"] - r["value"] for r in rows)),
            "gain_paths": float(sum(r["paths_diff"] for r in rows)),
            "gain_paths_se": float(np.sqrt(sum(r["paths_diff_se"] ** 2 for r in rows))),
            "max_gain_share": max(((r["value_5x"] - r["value"]) / max(1.0, abs(r["value"])) for r in rows), default=0.0),
            "misses": int(sum(r["misses"] for r in rows)), "misses_5x": int(sum(r["misses_5x"] for r in rows)),
            "cpu_seconds_5x": float(sum(r["cpu_seconds_5x"] for r in rows))}
    return {"restricted_5x": m}


NAIVE_SEEDS = (0, 1, 2, 3)  # mornings of the oracle-against-naive check (prof-or, prof-rl r1: SKU 28)
NAIVE_PATHS = 2000          # fresh model paths on which the oracle's plan and naive are paired in that check


def _naive_level(world_fn, d_l):
    """naive_all at one level: for each seed, (seed, the morning's stated D, the rows of the SKUs not
    planned exactly)."""
    world = world_fn("free", ("d_L", d_l) if d_l else None)
    res = []
    for seed in NAIVE_SEEDS:
        env = K.env_for(world)
        obs, _ = env.reset(seed=seed)
        D, rows = 0.0, []
        for i, sku in enumerate(refmodel.skus(obs, env.privileged("model"), q_max=world["q_max"])):
            c = refdp.choose(sku, (i, 0))
            u = np.random.default_rng([refdp.DRAWS, i, 2, seed]).random((NAIVE_PATHS, sku.T))
            nv = naive_paths(sku, u)
            D += c.value - float(nv.mean())
            if c.method == "exact":
                continue
            v, miss = refdp.simulate(sku, refdp._actor(c), u)
            d = v - nv
            se = float(d.std(ddof=1) / np.sqrt(len(d)))
            rows.append({"d_L": d_l, "seed": seed, "sku": i, "method": c.method, "S": sku.S, "L": sku.L,
                         "oracle": float(v.mean()), "naive": float(nv.mean()), "oracle_minus_naive": float(d.mean()),
                         "se": se, "misses": miss, "naive_ahead_beyond_1_96_se": bool(d.mean() + 1.96 * se < 0)})
        res.append((seed, D, rows))
    return res


def sec_naive_all(out, levels=LEVELS, world_fn=None):
    """D-0288 (event 2427 3d; prof-rl r1): at each level and from the store's own morning of each of
    seeds 0 to 3, every SKU the oracle does not plan exactly, with the plan it plays there (choose with
    the oracle's key) and protocol 4.5's naive on the same NAIVE_PATHS fresh model paths (refdp.simulate
    and naive_exact.naive_paths), so their difference is paired. The shortfall is the sum, over the SKUs
    where naive is ahead, of naive minus the oracle; it is given over that morning's stated D (every
    SKU's stated value minus naive's mean on the same kind of paths), and for the SKUs where naive is
    ahead beyond 1.96 standard errors."""
    m, res = {}, levels_map(_naive_level, levels, "naive_all", world_fn)
    for d_l in levels:
        for seed, D, rows in res[d_l]:
            out.extend({"section": "naive_all", **r} for r in rows)
            short = sum(-r["oracle_minus_naive"] for r in rows if r["oracle_minus_naive"] < 0)
            short_se = sum(-r["oracle_minus_naive"] for r in rows if r["naive_ahead_beyond_1_96_se"])
            m[f"d_L_plus_{d_l}_seed_{seed}"] = {
                "D_stated": D, "skus_not_exact": len(rows), "misses": int(sum(r["misses"] for r in rows)),
                "naive_ahead": [r["sku"] for r in rows if r["oracle_minus_naive"] < 0],
                "naive_ahead_beyond_1_96_se": [r["sku"] for r in rows if r["naive_ahead_beyond_1_96_se"]],
                "shortfall": short, "shortfall_over_D": short / D,
                "shortfall_beyond_se": short_se, "shortfall_beyond_se_over_D": short_se / D}
    return {"naive_all": m}


def _lead_level(world_fn, d_l):
    """lead_time's slow part at one level: the oracle, naive and hindsight at seed 0."""
    return episode_rows(world_fn("free", ("d_L", d_l) if d_l else None), 0, {})


def sec_lead_time(out, levels=LEVELS, world_fn=None):
    """The lead-time family (protocol 8.1) on the full-size world, seed 0, with nominal as the reference:
    the oracle, naive and hindsight SKU by SKU at d_L = 0, +2, +4, +6; by branch, D, the share of the
    naive-to-bound gap closed and the price response (protocol 8.9, T6.4); hindsight's methods, statuses
    and CPU; replans; hindsight's own looseness (bound minus incumbent); and the ceiling, hindsight's
    bound minus the oracle over D, on the SKUs not planned exactly (D-0288). The ceiling includes the
    value of perfect information: it caps the oracle's shortfall in expectation, it does not estimate
    it. Naive against the oracle on every SKU not planned exactly is section naive_all. Descriptive."""
    m, base, level_rows = {}, None, {}
    res = levels_map(_lead_level, levels, "lead_time", world_fn)
    for d_l in levels:                                  # in order, so d_L = 0 sets the nominal price base
        rows, tot = res[d_l]
        level_rows[d_l] = rows
        out.extend({"section": "lead_time", "d_L": d_l, **row} for row in rows)
        by = branch_summary(rows)
        for fam, b in by.items():
            b["mean_price_multiplier"] = float(np.mean([r["mean_price_multiplier"] for r in rows if family(r["method"]) == fam]))
        mult = float(np.mean([r["mean_price_multiplier"] for r in rows]))
        base = mult if base is None else base         # the first level, d_L = 0 in a full run
        m[f"d_L_plus_{d_l}"] = {**tot, "D": tot["J_oracle"] - tot["J_naive"],
                                "restricted_skus": int(sum(r["method"] != "exact" for r in rows)),
                                "methods": {f: sum(family(r["method"]) == f for r in rows) for f in by},
                                "mean_price_multiplier": mult, "mean_price_multiplier_vs_nominal": mult / base,
                                "by_branch": by, "misses": int(sum(r["misses"] for r in rows))}
        D = tot["J_oracle"] - tot["J_naive"]
        inc = [r["incumbent"] for r in rows if r["incumbent"] is not None]
        m[f"d_L_plus_{d_l}"]["bound_minus_incumbent"] = float(sum(r["bound"] - r["incumbent"] for r in rows
                                                                  if r["incumbent"] is not None))
        m[f"d_L_plus_{d_l}"]["bound_minus_incumbent_over_D"] = m[f"d_L_plus_{d_l}"]["bound_minus_incumbent"] / D
        m[f"d_L_plus_{d_l}"]["incumbent_missing"] = len(rows) - len(inc)
        m[f"d_L_plus_{d_l}"]["ceiling_level_set_over_D"] = float(sum(r["bound"] - r["J_oracle"] for r in rows
                                                                     if r["method"] != "exact") / D)
    # the price response on a fixed set: SKUs planned exactly at every level, so no change of branch
    first = level_rows[levels[0]]
    fixed = [i for i in range(len(first)) if all(level_rows[d][i]["method"] == "exact" for d in level_rows)]
    m["exact_at_every_level"] = {"skus": fixed, "mean_price_multiplier": {
        f"d_L_plus_{d}": float(np.mean([level_rows[d][i]["mean_price_multiplier"] for i in fixed])) if fixed else None
        for d in level_rows}}
    # the ceiling on a FIXED set (D-0288): every SKU not planned exactly at one level or more, at every level,
    # with the split by the branch each plays at that level
    union = sorted({r["sku"] for rows in level_rows.values() for r in rows if r["method"] != "exact"})
    m["fixed_set"] = {"skus": union}
    for d, rows in level_rows.items():
        D = sum(r["J_oracle"] - r["J_naive"] for r in rows)
        sel = [rows[i] for i in union]
        m["fixed_set"][f"d_L_plus_{d}"] = {
            "ceiling_over_D": float(sum(r["bound"] - r["J_oracle"] for r in sel) / D),
            "by_branch": {f: {"skus": int(sum(family(r["method"]) == f for r in sel)),
                              "ceiling_over_D": float(sum(r["bound"] - r["J_oracle"] for r in sel
                                                          if family(r["method"]) == f) / D)}
                          for f in sorted({family(r["method"]) for r in sel})}}
    return {"lead_time": m, "lead_time_pass": bool(all(v["violations"] == 0 and v["price_clips"] == 0
                                                       for k, v in m.items() if k.startswith("d_L")))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--quick", action="store_true", help="fewer seeds, and a small world for the full-size sections: a smoke run")
    p.add_argument("--sections", nargs="+", default=["expectimax", "sequences", "hindsight", "monte_carlo",
                                                     "quality", "full_size", "lead_time", "branches", "route3",
                                                     "grid", "naive_all", "restricted_5x"])
    p.add_argument("--levels", nargs="+", type=int, default=list(LEVELS),
                   help="d_L levels of lead_time, grid, naive_all and restricted_5x (one to time or size)")
    p.add_argument("--workers", type=int, default=1, help="processes for the levels of lead_time, grid, naive_all and restricted_5x")
    a = p.parse_args(argv)
    global WORKERS, full_size_world
    WORKERS = a.workers
    if a.quick:                       # full_size, route3, lead_time, grid and naive_all on a small world
        full_size_world = quick_world
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if not run_dir:
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    run_dir = Path(run_dir)
    checks, quality, metrics = [], [], {"budget": refdp.BUDGET, "tail": refdp.TAIL, "margin": refmip.MARGIN}
    seeds_mc = range(20) if a.quick else range(200)
    seeds_q = (0,) if a.quick else (0, 1, 2)
    def write(complete):
        """Every file after every section, so a run stopped early keeps what it finished (review finding 3)."""
        metrics["all_pass"] = bool(all(v for k, v in metrics.items() if k.endswith("_pass")))
        (run_dir / "checks.jsonl").write_text("".join(json.dumps(c, allow_nan=False, default=float) + "\n"
                                                      for c in checks))
        (run_dir / "quality.json").write_text(json.dumps(quality, indent=1, default=float) + "\n")
        (run_dir / "result.json").write_text(json.dumps({"metrics": metrics, "sections": a.sections, "quick": a.quick,
                                                         "complete": complete,
                                                         "harness_seed": os.environ.get("HARNESS_SEED") or None},
                                                        indent=1, default=float) + "\n")

    for name in a.sections:
        t0 = cpu()
        if name == "quality":
            metrics.update(sec_quality(quality, seeds_q))
        elif name == "monte_carlo":
            metrics.update(sec_monte_carlo(checks, seeds_mc))
        elif name in ("naive_all", "lead_time", "grid", "restricted_5x"):
            metrics.update(globals()[f"sec_{name}"](checks, levels=tuple(a.levels)))
        else:
            metrics.update(globals()[f"sec_{name}"](checks))
        metrics[f"{name}_cpu_seconds"] = cpu() - t0
        write(complete=False)
        print(name, "done", flush=True)
    write(complete=True)


if __name__ == "__main__":
    main()
