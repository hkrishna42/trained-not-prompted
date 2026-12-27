"""T3.1 round 2, prof-or's M1 and m4: the present class (a) and the amended arm (g) of compare_t31.py when every true
elasticity is protocol 8.1's s_b times its book value, and how often each changes a price. DEVELOPMENT ON ASSUMED
VALUES: small worlds built in code, no train, dev, test or shift world. docs/review_responses/T3.1-round2.md section 1
says what was expected and what the result may change; it was committed (f1955dc) before this file existed. Run from the
repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/shift_t31.py

Writes result.json, rows.jsonl (one row per level, arm, seed and SKU), tables.md and this file."""
import json
import os
import shutil
from pathlib import Path

import compare_t31 as C
import numpy as np

LEVELS = {"1/3": 1 / 3, "0.481": 3 ** (-2 / 3), "0.693": 3 ** (-1 / 3), "1": 1.0, "1.442": 3 ** (1 / 3), "2.080": 3 ** (2 / 3), "3": 3.0}
GROUPS = {"short, 1 a day or more": ("short", True), "short, under 1 a day": ("short", False), "medium, 1 a day or more": ("medium", True),
          "medium, under 1 a day": ("medium", False), "non-perishable": ("non_perishable", None), "short": ("short", None),
          "medium": ("medium", None), "all": (None, None)}
WEEKS = (C.T - 1) / 7
out = Path(os.environ["HARNESS_RUN_DIR"])
second = {(x["variant"], x["seed"], x["sku"]): x for x in map(json.loads, (out.parent / C.SECOND).read_text().splitlines())
          if x["markdowns"] == "attempt_0"}

rows = []
for level, s in LEVELS.items():
    for name in "ag":
        for seed in C.SEEDS:
            new, _, _ = C.measure(name, "attempt_0", seed, np.full(C.N, s))
            if level == "1":  # the second run again, every field it had
                for x in new:
                    old = second[name, seed, x["sku"]]
                    assert {k: x[k] for k in old} == old, ("not the second run", name, seed, x["sku"])
            rows += [{"s_b": level, **x} for x in new]
        # the simulator's own shift (env_spec 12) plays as the scaled elasticity does
        one, two = (C.play(C.arms[name], C.arms[name].THETA, 0, r, shift=shift)[0] for r, shift in (
            (np.full(C.N, s), None), (C.BOOK, {"factor": "s_b", "value": s})))
        assert all((one[k] == two[k]).all() for k in ("demand", "sales", "order_requested", "price_index")), (level, name)


def share(rs, top, bottom):
    return sum(r[top] for r in rs) / max(sum(r[bottom] for r in rs), 1)


def by_seed(rs):
    return np.array([sum(r["profit"] for r in rs if r["seed"] == s) for s in C.SEEDS])


table = {}
for level in LEVELS:
    for group, (c, fast) in GROUPS.items():
        both = {name: [r for r in rows if r["s_b"] == level and r["variant"] == name and c in (None, r["class"])
                       and fast in (None, r["mean"] >= 1)] for name in "ag"}
        gain = by_seed(both["g"]) - by_seed(both["a"])
        for name, rs in both.items():
            perishable = [r for r in rs if r["life"]]
            pay, lose = ([r for r in perishable if r["pays_at_true_rate"] == p] for p in (True, False))
            weekly = {k: {i: np.mean([r[f"{k}_changes"] for r in rs if r["sku"] == i]) / WEEKS for i in {r["sku"] for r in rs}}
                      for k in ("price", "price_in_stock", "base")}
            table[f"{level}|{name}|{group}"] = {
                "estimate_over_true": float(np.mean([r["estimate_over_true"] for r in rs])),
                "estimate_over_true_by_30_days": np.mean([r["estimate_over_true_by_30_days"] for r in rs], axis=0).tolist(),
                "spoiled_over_received": share(rs, "spoiled", "received"), "lost_over_demand": share(rs, "lost", "demand"),
                "below_list": float(np.mean([r["below_list"] for r in rs])), "marked_down_below_base": float(np.mean([r["marked_down"] for r in rs])),
                "share_of_days_sold_out": float(np.mean([r["share_of_days_sold_out"] for r in rs])),
                "empty_last_30": sum(r["empty_last_30"] for r in rs), "sku_episodes": len(rs),
                "pay_at_true_rate": len(pay), "share_of_their_days_dropped": sum(r["days_dropped"] for r in pay) / max(len(pay) * C.T, 1),
                "do_not_pay_at_true_rate": len(lose), "share_of_their_days_not_dropped": 1 - sum(r["days_dropped"] for r in lose) / max(len(lose) * C.T, 1),
                "changes_per_sku_week": {k: {"mean": float(np.mean(list(v.values()))), "highest_sku": float(max(v.values()))} for k, v in weekly.items()},
                "profit_per_episode": float(by_seed(rs).mean()),
                "profit_g_minus_a": {"mean": float(gain.mean()), "se": float(gain.std(ddof=1) / np.sqrt(len(gain))), "seeds_above_0": int((gain > 0).sum())}}

md = [f"All from `{out.name}/result.json`: means over seeds 0 to 9, development on assumed values.\n"]
for group in GROUPS:
    cells = {k: v for k, v in table.items() if k.endswith("|" + group)}
    md += [f"\n**{group[0].upper() + group[1:]}**\n", "", ("| `s_b` | | estimate / true, by 30 days | written off / received | demand lost | days below list | days sold out "
           "| paying SKU-episodes: days dropped | not paying: days kept | profit an episode | (g) minus (a) (se), seeds above 0 |"), "|" + "---|" * 11]
    for k, r in cells.items():
        level, name, _ = k.split("|")
        d = r["profit_g_minus_a"]
        case = ["", ""] if name == "a" or not r["pay_at_true_rate"] + r["do_not_pay_at_true_rate"] else [
            f"{r['pay_at_true_rate']}: {r['share_of_their_days_dropped']:.1%}",
            f"{r['do_not_pay_at_true_rate']}: {r['share_of_their_days_not_dropped']:.1%}" if r["do_not_pay_at_true_rate"] else "none"]
        md.append(f"| {level} | ({name}) | {', '.join(f'{v:.2f}' for v in r['estimate_over_true_by_30_days'])} | {r['spoiled_over_received']:.1%} | {r['lost_over_demand']:.1%} | "
                  f"{r['below_list']:.1%} | {r['share_of_days_sold_out']:.1%} | {case[0]} | {case[1]} | {r['profit_per_episode']:.0f} | "
                  + (f"{d['mean']:+.0f} ({d['se']:.0f}), {d['seeds_above_0']} of 10 |" if name == "g" else " |"))
md += ["\n**Price changes per SKU-week: mean over SKUs (highest SKU)**\n", "", "| `s_b` | | " + " | ".join(list(GROUPS)[:5]) + " |", "|" + "---|" * 7]
for level in LEVELS:
    for name, k, label in (("a", "price", "(a) price"), ("g", "price", "(g) price"), ("a", "price_in_stock", "(a) price, stock on the shelf"),
                           ("g", "price_in_stock", "(g) price, stock on the shelf"), ("g", "base", "(g) base price")):
        v = [table[f"{level}|{name}|{q}"]["changes_per_sku_week"][k] for q in list(GROUPS)[:5]]
        md.append(f"| {level} | {label} | " + " | ".join(f"{x['mean']:.2f} ({x['highest_sku']:.2f})" for x in v) + " |")
(out / "tables.md").write_text("\n".join(md).replace("\n\n\n", "\n\n") + "\n")
(out / "rows.jsonl").write_text("".join(json.dumps(r, default=float) + "\n" for r in rows))
shutil.copy(__file__, out)
(out / "result.json").write_text(json.dumps({
    "label": "DEVELOPMENT ON ASSUMED VALUES: not a train, dev, test or shift world; not a result about any store",
    "levels": LEVELS, "metrics": {"table": table}}, indent=1, default=float) + "\n")
print("s_b = 1 repeats the second run; the simulator's shift field plays the same; (a) and (g) play as the files they stand for")
print((out / "tables.md").read_text())
