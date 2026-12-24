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
  lead_time    the oracle against naive SKU by SKU at d_L = +2, +4, +6, seed 0 (descriptive)

Writes under $HARNESS_RUN_DIR (it refuses to run without one):
  result.json   {"metrics": {...}}: counts, pass flags and summaries
  checks.jsonl  one object per comparison
  quality.json  the quality report, one row per instance and seed
"""
import argparse
import json
import os
import sys
import time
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
from experiments.naive_exact import naive_value

LIST = refmodel.LIST
EXACT_WORK = 100_000_000  # work per price-day above which the quality report does not attempt the exact DP
EXACT_STATES = 300_000    # states at which its enumeration gives up (it would not fit EXACT_WORK)


def cpu():
    return time.process_time()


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
            "quality_max_gap_oracle_share_of_D": max((r["gap_oracle_share_of_D"] for r in solved
                                                      if r["gap_oracle_share_of_D"] is not None), default=None),
            "quality_max_gap_oracle_list_share_of_D": max((r["gap_oracle_list_share_of_D"] for r in solved
                                                           if r["gap_oracle_list_share_of_D"] is not None), default=None),
            "quality_restricted_rows": int(sum(r["method_free"] != "exact" for r in rows)),
            "quality_age_blind_rows": int(sum(r["method_free"].startswith("age") or r["method_list"].startswith("age")
                                              for r in rows)),
            # an estimated value (age-blind) may sit above V* by sampling error; beyond 4 standard errors is a finding
            "quality_negative_gaps": int(sum(r["gap_oracle"] < -4 * r["se_free"] - 1e-6
                                             or r["gap_oracle_list"] < -4 * r["se_list"] - 1e-6 for r in solved))}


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
    by = {}
    for row in per:
        b = by.setdefault("age-blind" if row["method"].startswith("age") else row["method"],
                          {"sku_seeds": 0, "naive_above_oracle": 0, "J_oracle": 0.0, "J_naive": 0.0})
        b["sku_seeds"] += 1
        b["naive_above_oracle"] += row["J_naive"] > row["J_oracle"]
        b["J_oracle"] += row["J_oracle"] / 4
        b["J_naive"] += row["J_naive"] / 4
    m["oracle_vs_naive_seeds_0_3"] = by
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
    return {"full_size": m, "full_size_pass": bool(ok)}


def _by_method(rows):
    by = {}
    for row in rows:
        b = by.setdefault(row["method"].rsplit("-", 1)[0] if row["method"][-1].isdigit() else row["method"],
                          {"skus": 0, "naive_above_oracle": 0, "J_oracle": 0.0, "J_naive": 0.0})
        b["skus"] += 1
        b["naive_above_oracle"] += row["J_naive"] > row["J_oracle"]
        b["J_oracle"] += row["J_oracle"]
        b["J_naive"] += row["J_naive"]
    return by


def sec_lead_time(out):
    """The lead-time family (protocol 8.1, d_L = +2, +4, +6 on the full-size world, seed 0): the oracle
    and protocol 4.5's naive, SKU by SKU, beside each SKU's method; descriptive, no threshold (the lead's
    review of 92dc11e: the oracle is the normaliser at every shifted level, protocol 8.4)."""
    m = {}
    for d_l in (2, 4, 6):
        world = full_size_world("free", ("d_L", d_l))
        rec, rep, sec = play(world, 0, "oracle")
        nrec = K.rollout(K.env_for(world), K.naive_policy(q_max=world["q_max"]), 0, world["T"]).record
        o, nv = sku_profit(rec), sku_profit(nrec)
        rows = [{"sku": i, "method": s["method"], "J_oracle": float(o[i]), "J_naive": float(nv[i]),
                 "value": s["value"], "se": s["se"]} for i, s in enumerate(rep["skus"])]
        out.extend({"section": "lead_time", "d_L": d_l, **row} for row in rows)
        m[f"d_L_plus_{d_l}"] = {"cpu_seconds": sec, "J_oracle": float(o.sum()), "J_naive": float(nv.sum()),
                                "expected_profit": rep["expected_profit"], "expected_profit_se": rep["expected_profit_se"],
                                "restricted_skus": rep["restricted_skus"], "replans": rep["replans"],
                                "price_clips": int(rec["price_clipped"].sum()), "by_method": _by_method(rows)}
    return {"lead_time": m, "lead_time_pass": bool(all(v["price_clips"] == 0 for v in m.values()))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--quick", action="store_true", help="fewer seeds and sections, for a smoke run")
    p.add_argument("--sections", nargs="+", default=["expectimax", "sequences", "hindsight", "monte_carlo",
                                                     "quality", "full_size", "lead_time"])
    a = p.parse_args(argv)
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
        else:
            metrics.update(globals()[f"sec_{name}"](checks))
        metrics[f"{name}_cpu_seconds"] = cpu() - t0
        write(complete=False)
        print(name, "done", flush=True)
    write(complete=True)


if __name__ == "__main__":
    main()
