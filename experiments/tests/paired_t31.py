"""T3.1 round 1, the sales correction's error, paired. DEVELOPMENT ON ASSUMED VALUES. Written after the third run was read:
its bands of r hold few and different SKUs, so comparing them mixes the error with chance. No episode is played here.
 - error: demand corrected at the book lift minus demand corrected at the true lift, over the same days of the third run
 - on_minus_off: the arm's estimate at attempt 0 minus the same with every D = 0, both in the third run
 - estimate: the arm's estimate in the third run minus in the second, for the same SKU, seed and shocks
all as shares of the SKU's true mean, from day 28; and each variant's gain over (a), third run minus second, by seed.

    uv run --locked --no-editable python experiments/tests/paired_t31.py <second run id> <third run id>"""
import json
import os
import sys
from pathlib import Path

import numpy as np

BANDS = {"r below 0.833": (0, 1 / 1.2), "r 0.833 to 1.2": (1 / 1.2, 1.2), "r above 1.2": (1.2, 9)}
out = Path(os.environ["HARNESS_RUN_DIR"])
book, drawn, off = ({(x["variant"], x["seed"], x["sku"]): x for x in map(json.loads, (out.parent / run / "rows.jsonl").read_text().splitlines())
                     if x["markdowns"] == depth} for run, depth in zip(
                         (*sys.argv[1:3], sys.argv[2]), ("attempt_0", "attempt_0", "no_markdowns"), strict=True))
assert book.keys() == drawn.keys() == off.keys()
assert len(book) == 7 * 10 * 50


def spread(v):
    return {"mean": float(np.mean(v)), "min": float(np.min(v)), "max": float(np.max(v))}


errors, gains = {}, {}
for name in "abcdefg":
    for c in ("short", "medium"):
        for speed, fast in (("1 a day or more", True), ("under 1 a day", False)):
            for band, (lo, hi) in BANDS.items():
                keys = [k for k, x in drawn.items() if k[0] == name and x["class"] == c and (x["mean"] >= 1) == fast and lo <= x["r"] < hi]
                errors[f"{name}|{c}|{speed}|{band}"] = {
                    "sku_episodes": len(keys), "below_list": float(np.mean([drawn[k]["below_list"] for k in keys])),
                    "error": spread([drawn[k]["demand_corrected_at_book_all_days_over_true"] - drawn[k]["demand_at_list_all_days_over_true"] for k in keys]),
                    "on_minus_off": float(np.mean([drawn[k]["estimate_over_true"] - off[k]["estimate_over_true"] for k in keys])),
                    "estimate": spread([drawn[k]["estimate_over_true"] - book[k]["estimate_over_true"] for k in keys])}
    for c in ("short", "medium", "non_perishable", "all"):
        gain = [np.array([sum(x["profit"] - run["a", s, k[2]]["profit"] for k, x in run.items() if k[:2] == (name, s) and c in (x["class"], "all"))
                          for s in range(10)]) for run in (book, drawn)]
        d = gain[1] - gain[0]
        gains[f"{name}|{c}"] = {"second": float(gain[0].mean()), "third": float(gain[1].mean()), "change": float(d.mean()),
                                "se": float(d.std(ddof=1) / np.sqrt(10)), "seeds_with_a_larger_gain": int((d > 0).sum())}
(out / "result.json").write_text(json.dumps({"label": "DEVELOPMENT ON ASSUMED VALUES", "inputs": sys.argv[1:3],
                                             "metrics": {"errors": errors, "gains": gains}}, indent=1) + "\n")
for k, v in {**errors, **gains}.items():
    print(k, {a: ({m: round(n, 3) for m, n in b.items()} if isinstance(b, dict) else round(b, 3)) for a, b in v.items()})
