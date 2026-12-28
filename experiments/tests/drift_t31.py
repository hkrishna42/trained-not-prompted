"""Why the estimate of slow perishables falls over the episode: prof-or's split (ledger note of 2026-12-25T03:24:32Z, point 3),
computed again from the filed rows of the elasticity-shift run. DEVELOPMENT ON ASSUMED VALUES. No episode is played here.
Slow is under 1 a day. (g) is split by whether its case rule dropped the SKU at least once in the episode; (a) drops
nothing, so it is split by whether its estimate is exactly 0 at the end. Then the note's three pieces of arithmetic.

    uv run --locked --no-editable python experiments/tests/drift_t31.py <shift run id>"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
import numpy as np

from experiments.arms.basestock import critical_ratio
from experiments.arms.heuristic import MULT

out = Path(os.environ["HARNESS_RUN_DIR"])
shift = out.parent / sys.argv[1]
rows = [json.loads(x) for x in (shift / "rows.jsonl").read_text().splitlines()]
filed = json.loads((shift / "result.json").read_text())["metrics"]["table"]
SPLIT = {"g": ("dropped at least once", "never dropped", lambda r: r["days_dropped"] > 0),
         "a": ("ends at exactly 0", "does not", lambda r: r["end_estimate"] == 0)}


def blocks(rs):
    return np.mean([r["estimate_over_true_by_30_days"] for r in rs], axis=0).tolist() if rs else None


def change(rs, first):
    """Block 6 minus an earlier block, by SKU-episode: mean and standard error."""
    d = np.array([r["estimate_over_true_by_30_days"][5] - r["estimate_over_true_by_30_days"][first - 1] for r in rs])
    return {"mean": float(d.mean()), "se": float(d.std(ddof=1) / np.sqrt(len(d)))} if len(d) > 1 else None


split, fall = {}, {}
for level in dict.fromkeys(r["s_b"] for r in rows):
    for c in ("short", "medium"):
        for name, (yes, no, hit) in SPLIT.items():
            group = f"{c}, under 1 a day"
            rs = [r for r in rows if (r["s_b"], r["class"], r["variant"]) == (level, c, name) and r["mean"] < 1]
            parts = {yes: [r for r in rs if hit(r)], no: [r for r in rs if not hit(r)]}
            whole = blocks(rs)
            assert np.allclose(whole, filed[f"{level}|{name}|{group}"]["estimate_over_true_by_30_days"], atol=1e-12)
            assert np.allclose(sum(len(p) * np.array(blocks(p)) for p in parts.values() if p) / len(rs), whole, atol=1e-12)
            fall[f"{level}|{name}|{group}"] = whole[5] - whole[2]
            for label, p in parts.items():
                split[f"{level}|{name}|{group}|{label}"] = {
                    "sku_episodes": len(p), "skus": sorted({r["sku"] for r in p}), "estimate_over_true_by_30_days": blocks(p),
                    "block_6_minus_1": change(p, 1), "block_6_minus_3": change(p, 3),
                    "true_demand_at_list_over_its_mean": float(np.mean([r["demand_at_list_all_days_over_true"] for r in p])) if p else None}

skus = {}
for i in sorted({r["sku"] for r in rows if r["life"] and r["mean"] < 1}):
    rs = [r for r in rows if (r["s_b"], r["variant"], r["sku"]) == ("1", "g", i)]
    hit, miss = ([r for r in rs if (r["days_dropped"] > 0) == k] for k in (True, False))
    skus[i] = {"class": rs[0]["class"], "mean": rs[0]["mean"], "x": rs[0]["mean"] * rs[0]["life"] / rs[0]["pack"], "pays": rs[0]["pays_at_true_rate"],
               "share_of_days_dropped": sum(r["days_dropped"] for r in rs) / 180 / len(rs), "episodes_dropped": len(hit),
               "last_block": blocks(rs)[5], "last_block_dropped": blocks(hit)[5] if hit else None,
               "last_block_never_dropped": blocks(miss)[5] if miss else None, "profit_per_episode": float(np.mean([r["profit"] for r in rs]))}

g = 0.35
static = {f"{m:.1f}": float((m - (1 - g)) * min(m ** (-3 / g), 8)) for m in MULT[2:7]}   # per unit of list demand, in list price
arithmetic = {"gross_profit_a_day_at_s_b_3_by_price": static, "best_price_over_list_price": max(static.values()) / static["1.0"],
              "critical_ratio_margin_0.25_life_3": float(critical_ratio(4.0, 3.0, 0.25, 0.0, 3)),
              "critical_ratio_margin_0.15_life_2": float(critical_ratio(4.0, 3.4, 0.25, 0.0, 2)),
              "variance_over_mean": {"SKU 43, 7.46 a day, size 2": 1 + 7.46 / 2, "scaled to a third, 2.49 a day, size 4.3": 1 + 2.49 / 4.3}}


def show(v):
    return ", ".join(f"{x:.2f}" for x in v) if v else ""


md = [f"From the rows of {sys.argv[1]}: development on assumed values. Estimate over true mean by 30-day block.\n",
      "**Slow perishables at `s_b` = 1**\n", "| | | SKU-episodes | SKUs | blocks 1 to 6 | 6 minus 1 (se) | 6 minus 3 (se) | true demand over its mean |", "|" + "---|" * 8]
md += [f"| ({k.split('|')[1]}), {k.split('|')[2].split(',')[0]} life | {k.split('|')[3]} | {v['sku_episodes']} | {len(v['skus'])} | "
       f"{show(v['estimate_over_true_by_30_days'])} | " + " | ".join(f"{v[k]['mean']:+.2f} ({v[k]['se']:.2f})" for k in ("block_6_minus_1", "block_6_minus_3"))
       + f" | {v['true_demand_at_list_over_its_mean'] or 0:.2f} |" for k, v in split.items() if k.startswith("1|")]
levels = list(dict.fromkeys(k.split("|")[0] for k in fall))
md += ["\n**Block 6 minus block 3, slow perishables**\n", "| | " + " | ".join(levels) + " |", "|" + "---|" * (len(levels) + 1)]
md += [f"| ({n}), {c} life | " + " | ".join(f"{fall[f'{s}|{n}|{c}, under 1 a day']:+.3f}" for s in levels) + " |" for n in "ga" for c in ("short", "medium")]
md += ["\n**(g) by SKU at `s_b` = 1**\n", "| SKU | class | a day | `x` | pays | days dropped | episodes with a drop, of 10 | block 6 | with a drop | without | profit an episode |",
       "|" + "---|" * 11]
md += [f"| {i} | {v['class']} | {v['mean']:.2f} | {v['x']:.2f} | {'yes' if v['pays'] else 'no'} | {v['share_of_days_dropped']:.0%} | {v['episodes_dropped']} | "
       f"{v['last_block']:.2f} | {show([v['last_block_dropped']] if v['last_block_dropped'] is not None else None)} | "
       f"{show([v['last_block_never_dropped']] if v['last_block_never_dropped'] is not None else None)} | {v['profit_per_episode']:.0f} |" for i, v in skus.items()]
(out / "tables.md").write_text("\n".join(md) + "\n")
(out / "result.json").write_text(json.dumps({"label": "DEVELOPMENT ON ASSUMED VALUES, from filed rows; not a result about any store", "from": sys.argv[1],
                                             "metrics": {"split": split, "block_6_minus_block_3": fall, "skus": skus, "arithmetic": arithmetic}}, indent=1) + "\n")
print("the parts add up to the shift run's own table at every level")
print("\n".join(md), json.dumps(arithmetic, indent=1), sep="\n")
