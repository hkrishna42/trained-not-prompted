"""T3.1 round 1, prof-or's question 1: what each change of D-0261 and D-0268 does to class H*, on the smoke configuration of
R-20261225-015733-393a61 (weak.py). DEVELOPMENT ON ASSUMED VALUES: sales rates, margins and dispersion are assumed,
not calibrated, and no train, dev or test world is used. docs/review_responses/T3.1-round1.md sections 1 and 2 say
what was expected of the first run (variants a to e) and of the second (a to g) and what each may change; both parts
were committed (6d9773b, bb7c804) before the code they speak of. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/compare_t31.py

Variants a to e come from D-0261's arm (695d48f), f and g from the arm as committed (D-0268); each has the rules it
lacks taken out by exact text replacement (OFF):
 a  the present class (4.10 as it stands): none of the changes. Checked to play every action as heuristic.py at
    5f18a9f does, with that file's own THETA
 b  B1    c  B2 and B3    d  B1, B2 and B3    e  all of D-0261
 f  as d, and g as e, with D-0268's estimate and second look; g is the committed arm
Each plays seeds 0 to 9 at attempt 0, and again with every markdown depth D = 0. Writes result.json, rows.jsonl (one
row per variant, seed and SKU), dropped.jsonl (every spell of a SKU that pays at its true rate) and this file."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

sys.path[:0] = [os.getcwd(), "tests/sim", "experiments/tests"]
import numpy as np
import simkit as K
from plain_hstar import Plain

import experiments.evaluate as ev
from storegym import assign

N, T, SEEDS, WARM = 50, 180, range(10), 28
OLD, FIRST = "5f18a9f", "695d48f"
ARM = Path("experiments/arms/heuristic.py")
EARLIER = Path("results/R-20261225-010044-761090/rows.jsonl")  # read only: the same configuration, seeds and class as (a)
OFF = {
    "B1": [('obs["sales_hist"] / lift(obs["price_hist"], b[:, None]) * days', 'obs["sales_hist"] * days')],
    "B2": [("best, earns = best_case(rate, top, obs)", "best, earns = top, np.ones(n_sku)")],
    "B3": [("np.maximum(mean, 1 / (2 * H))", "mean")],
    "M1": [('observation_space["category"].shape[1]', "n_sku"), ('obs["category"].T @ ((fresh', "np.eye(n_sku) @ ((fresh"),
           ('obs["category"].T @ (fresh', "np.eye(n_sku) @ (fresh"), ('omega = obs["category"] @ profile', "omega = profile")],
    "m2": [("(omega @ on.T)) * days", "1.0) * days")],
    "M2": [('"m_Q": (0.0, 1.0)', '"m_Q": (1.0, 1.0)')],
}
VARIANTS = {"a": (), "b": ("B1",), "c": ("B2", "B3"), "d": ("B1", "B2", "B3"), "e": tuple(OFF)}
OFF_NOW = {"M1": [('observation_space["category"].shape[1]', "n_sku"), ('(obs["category"] @ profile @ on.T)', "(profile @ on.T)"),
                  ('due = obs["category"].T @ (', "due = np.eye(n_sku) @ ("), ('obs["category"].T @ sales', "sales"),
                  ('omega = obs["category"] @ profile', "omega = profile")],
           "m2": OFF["m2"], "M2": OFF["M2"]}
VARIANTS_NOW = {"f": (), "g": tuple(OFF_NOW)}
SEE = "        up = lift(MULT[base], b)\n"     # where the arm's own values are read, without changing them


def at(commit):
    return subprocess.run(["git", "show", f"{commit}:{ARM}"], capture_output=True, text=True, check=True).stdout


def source(name):
    now = name in VARIANTS_NOW
    text, off, on = (ARM.read_text(), OFF_NOW, VARIANTS_NOW[name]) if now else (at(FIRST), OFF, VARIANTS[name])
    edits = [e for k, es in off.items() if k not in on for e in es]
    # the days behind the estimate: D-0261's arm carries the last one made from 7 days or more
    used = "np.maximum(n, 0)" if now else "np.where(fresh, n, 0)"
    ordered = "wanted" if now else "stocked"
    for old, new in [*edits, (SEE, SEE + f"        SEEN.append((rate, omega, base, (life == 0) | (earns > 0), {ordered}, {used}))\n")]:
        assert text.count(old) == 1, f"{old!r} occurs {text.count(old)} times"
        text = text.replace(old, new)
    return text


def load(text, name):
    mod = types.ModuleType(name)
    mod.SEEN = []
    exec(compile(text, name, "exec"), mod.__dict__)  # noqa: S102  (this repository's own arm)
    return mod


cls = np.array([("short", "medium", "non_perishable")[(0, 1, 2, 0, 1, 2, 0, 1, 2, 2)[i % 10]] for i in range(N)])
mean = np.exp(np.linspace(np.log(0.05), np.log(15), N))
g = np.where(cls != "non_perishable", 0.35, 0.25)
life, pack = assign.shelf_lives(mean, cls), assign.case_packs(mean, cls)
world = K.make_world(n=N, t=T, w=28, h=28, f=14, sku={
    "shelf_life": life.tolist(), "case_pack": pack.tolist(), "lead_time": assign.book_lead_times(cls).tolist(),
    "list_price": [4.0] * N, "unit_cost": [round(4 * (1 - x), 2) for x in g], "elasticity": [-1 / x for x in g],
    "price_range": [[2, 6]] * N, "dispersion": [2.0] * N, "log_base": np.tile(np.log(mean), (28 + T, 1)).tolist()})


def play(mod, theta, seed):
    env = K.env_for(world)
    act = mod.make(env.observation_space, env.action_space, 0, theta)
    mod.SEEN.clear()
    ep = K.rollout(env, lambda o, t: act(o), seed, T)
    ip = np.stack([o["on_hand"].sum(1) + o["pipeline"].sum(1) for o in ep.obs[:T]])
    first = ep.obs[0]
    return ep.record, ip, first, [np.stack(x) for x in zip(*mod.SEEN[:T], strict=True)] if mod.SEEN else None


def play_plain(theta, seed):
    env, plain = K.env_for(world), Plain(theta)
    q_max = int(env.action_space["order"].nvec[0]) - 1

    def policy(o, t):
        price, cases = plain(o)
        return {"price": np.array(price), "order": np.minimum(cases, q_max).astype(int)}
    return K.rollout(env, policy, seed, T).record


def spells(off):
    """(start, length) of each run of True in a day vector; a run that reaches the end is open."""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], off.astype(int), [0]])))
    return list(zip(edge[::2].tolist(), (edge[1::2] - edge[::2]).tolist(), strict=True))


amended = load(ARM.read_text(), "heuristic")
rows, drops, weekday = [], [], []
truth = None
stands_for = {"a": load(at(OLD), "old"), "e": load(at(FIRST), "first"), "g": amended}
for name in (*VARIANTS, *VARIANTS_NOW):
    mod = load(source(name), f"heuristic_{name}")
    for depth in ("attempt_0", "no_markdowns"):
        theta = mod.THETA if depth == "attempt_0" else {**mod.THETA, "D": (0, 0, 0)}
        for seed in SEEDS:
            rec, ip, first, (rate, omega, base, pays, stocked, used) = play(mod, theta, seed)
            for t in range(1, T):  # an estimate that was carried rests on the days it was made from
                used[t] = np.where(used[t] == 0, used[t - 1], used[t])
            if name in stands_for:  # (a), (e) and (g) play as the committed file they stand for, action for action
                its = {**stands_for[name].THETA, "D": theta["D"][:2] if name == "a" else theta["D"]}
                was, *_ = play(stands_for[name], its, seed)
                assert all((rec[k] == was[k]).all() for k in ("order_requested", "price_index")), (name, depth, seed)
            if name == "g":         # and (g) as the plain second implementation
                both = play_plain(theta, seed)
                assert all((rec[k] == both[k]).all() for k in ("order_requested", "price_index")), ("plain", depth, seed)
            if truth is None:      # the case rule at the true rates (both at list, 5.2)
                _, worth = amended.best_case(mean, np.full(N, 5), first)
                truth = (life == 0) | (worth > 0)
            profit = (rec["revenue"] - rec["cogs"] - rec["spoilage_cost"] - rec["disposal_cost"] - rec["holding_cost"]
                      - rec["order_cost"] - rec["lost_sales_penalty"] - rec["terminal_adjustment"]).sum(0)
            assert abs(profit.sum() - rec["reward"].sum()) < 1e-6
            received = rec["on_hand_initial"] + rec["arrivals"].sum(0)
            empty = ((ip == 0) & (rec["order_placed"] == 0))[-30:].all(0)
            late = slice(WARM, None)
            lift = np.minimum(amended.MULT[rec["price_index"]] ** (-1 / g), 8)    # diagnosis only: the arm never sees demand
            true_at_list, shut = rec["demand"] / lift, rec["soldout"].astype(bool)
            for i in range(N):
                rows.append({"variant": name, "markdowns": depth, "seed": seed, "sku": i, "class": cls[i], "mean": mean[i],
                             "life": int(life[i]), "pack": int(pack[i]), "pays_at_true_rate": bool(truth[i]),
                             "estimate_over_true": float(rate[late, i].mean() / mean[i]),
                             "below_list": float((rec["price_index"][late, i] < 5).mean()),
                             "marked_down": float((rec["price_index"][late, i] < base[late, i]).mean()),
                             "received": float(received[i]), "spoiled": float(rec["spoiled"][:, i].sum()),
                             "demand": float(rec["demand"][:, i].sum()), "lost": float(rec["lost"][:, i].sum()),
                             "orders": int((rec["order_placed"][:, i] > 0).sum()), "clipped": int(rec["order_clipped"][:, i].sum()),
                             "empty_last_30": bool(empty[i]), "days_dropped": int((~pays[:, i]).sum()),
                             "demand_at_list_all_days_over_true": float(true_at_list[late, i].mean() / mean[i]),
                             "demand_at_list_unsold_out_days_over_true":
                                 float(true_at_list[late, i][~shut[late, i]].mean() / mean[i]) if (~shut[late, i]).any() else None,
                             "share_of_days_sold_out": float(shut[late, i].mean()),
                             "dropped_days_on_7_days_or_fewer": int((~pays[:, i] & (used[:, i] <= 7)).sum()),
                             "days_on_second_look": int((stocked & ~pays)[:, i].sum()), "end_estimate": float(rate[-1, i]), "profit": float(profit[i])})
                if life[i] and truth[i] and depth == "attempt_0":
                    drops += [{"variant": name, "seed": seed, "sku": i, "class": cls[i], "mean": mean[i], "start": a,
                               "days": n, "open": a + n == T} for a, n in spells(~pays[:, i])]
            if depth == "attempt_0":
                weekday.append((name, omega[late]))


def pick(**f):
    return [r for r in rows if all(r[k] == v for k, v in f.items())]


def total(rs, key):
    return float(sum(r[key] for r in rs))


table = {}
for name in (*VARIANTS, *VARIANTS_NOW):
    for depth in ("attempt_0", "no_markdowns"):
        for c in (*ev.CLASSES, "all"):
            rs = [r for r in pick(variant=name, markdowns=depth) if c in (r["class"], "all")]
            ref = [r for r in pick(variant="a", markdowns="attempt_0") if c in (r["class"], "all")]
            d = np.array([total([r for r in rs if r["seed"] == s], "profit") - total([r for r in ref if r["seed"] == s], "profit")
                          for s in SEEDS])
            fast, stop = [r for r in rs if r["mean"] >= 1], [r for r in rs if r["empty_last_30"]]
            unsold = [r["demand_at_list_unsold_out_days_over_true"] for r in fast if r["demand_at_list_unsold_out_days_over_true"]]
            table[f"{name}|{depth}|{c}"] = {
                "estimate_over_true_at_1_a_day_or_more": float(np.mean([r["estimate_over_true"] for r in fast])),
                "true_demand_at_list_over_true_at_1_a_day_or_more": {
                    "all_days": float(np.mean([r["demand_at_list_all_days_over_true"] for r in fast])),
                    "days_not_sold_out": float(np.mean(unsold))},
                "share_of_days_sold_out_at_1_a_day_or_more": float(np.mean([r["share_of_days_sold_out"] for r in fast])),
                "below_list_at_1_a_day_or_more": float(np.mean([r["below_list"] for r in fast])),
                "below_list": float(np.mean([r["below_list"] for r in rs])),
                "marked_down_below_base": float(np.mean([r["marked_down"] for r in rs])),
                "spoiled_over_received": total(rs, "spoiled") / total(rs, "received"),
                "lost_over_demand": total(rs, "lost") / total(rs, "demand"),
                "orders_per_sku_episode": total(rs, "orders") / len(rs), "order_clips": int(total(rs, "clipped")),
                "empty_last_30_pays_at_true_rate": sum(r["pays_at_true_rate"] for r in stop),
                "empty_last_30_does_not_pay": sum(not r["pays_at_true_rate"] for r in stop), "sku_episodes": len(rs),
                "profit_per_episode": total(rs, "profit") / len(SEEDS),
                "profit_minus_a": {"mean": float(d.mean()), "se": float(d.std(ddof=1) / np.sqrt(len(d))),
                                   "min": float(d.min()), "max": float(d.max()), "seeds_above_0": int((d > 0).sum())}}

dropped = {}
for name in ("c", "d", "e", "f", "g"):
    for c in ("short", "medium"):
        rs = [r for r in pick(variant=name, markdowns="attempt_0", pays_at_true_rate=True) if r["class"] == c]
        sp = [x for x in drops if x["variant"] == name and x["class"] == c]
        closed = [x["days"] for x in sp if not x["open"]]
        dropped[f"{name}|{c}"] = {
            "skus_that_pay_at_true_rate": len({r["sku"] for r in rs}), "sku_episodes": len(rs),
            "share_of_sku_days_dropped": total(rs, "days_dropped") / (len(rs) * T),
            "sku_episodes_ever_dropped": sum(r["days_dropped"] > 0 for r in rs), "spells": len(sp),
            "spells_open_at_the_end": sum(x["open"] for x in sp),
            "median_days_of_a_closed_spell": float(np.median(closed)) if closed else None,
            "longest_spell_days": max((x["days"] for x in sp), default=None),
            "days_on_second_look": int(total(rs, "days_on_second_look")),
            "share_of_dropped_days_on_estimates_from_7_days_or_fewer":
                total(rs, "dropped_days_on_7_days_or_fewer") / max(total(rs, "days_dropped"), 1),
            "by_sku": {str(i): {"mean": float(mean[i]), "x": float(mean[i] * life[i] / pack[i]),
                                "share_of_days_dropped": total([r for r in rs if r["sku"] == i], "days_dropped") / (len(SEEDS) * T)}
                       for i in sorted({r["sku"] for r in rs if r["days_dropped"]})}}

bins = [(0.05, 0.25), (0.25, 1.0), (1.0, 5.0), (5.0, 15.01)]
noise = {f"{lo:g} to {hi:g} a day": {v: float(np.sqrt(np.mean([((o - 1) ** 2)[:, (mean >= lo - 1e-9) & (mean < hi)].mean()
                                                               for n, o in weekday if n == v]))) for v in "defg"}
         for lo, hi in bins}
declines = {c: {"skus": int((cls == c).sum()), "does_not_pay_at_true_rate": int((~truth & (cls == c)).sum())} for c in ("short", "medium")}
was = {(r["seed"], r["sku"]): r for r in map(json.loads, EARLIER.read_text().splitlines())}
same = [r["empty_last_30"] == (was[r["seed"], r["sku"]]["trailing_empty_days"] >= 30)
        and abs(r["end_estimate"] - was[r["seed"], r["sku"]]["end_mu"]) < 1e-9 for r in pick(variant="a", markdowns="attempt_0")]
metrics = {"rows_of_a_equal_to_the_earlier_run": [sum(same), len(was)], "table": table, "dropped_although_it_pays_at_true_rate": dropped,
           "weekday_factor_rms_error_true_value_1": {"d and f are per SKU, e and g pooled over make_world's 2 departments of 25 SKUs (i mod 2)": noise},
           "declined_at_the_true_rate": declines}
sha = {str(f): hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in (ARM, "experiments/arms/basestock.py", __file__)}
out = Path(os.environ["HARNESS_RUN_DIR"])
shutil.copy(__file__, out)
(out / "result.json").write_text(json.dumps({
    "label": "DEVELOPMENT ON ASSUMED VALUES: not a train, dev or test world; not a result about any store",
    "metrics": metrics, "configuration": "weak.py of R-20261225-015733-393a61; means log-spaced 0.05 to 15, dispersion 2, "
    "margins 0.35 and 0.25, all assumed", "old_class": OLD, "first_run_class": FIRST, "sha256": sha, "days_averaged": f"{WARM} to {T - 1} for estimates, "
    "prices and weekday factors; all days otherwise",
    "worktree_commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip(),
    "worktree_status": subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, check=True).stdout.splitlines(),
}, indent=1, default=float) + "\n")
(out / "rows.jsonl").write_text("".join(json.dumps(r, default=float) + "\n" for r in rows))
(out / "dropped.jsonl").write_text("".join(json.dumps(r, default=float) + "\n" for r in drops))
print("(a) plays as", OLD, ", (e) as", FIRST, "and (g) as the committed arm and as plain_hstar.py, action for action, on every seed")
print(json.dumps(metrics, indent=1))
