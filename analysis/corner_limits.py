"""D-0534 (T2.6e): what each draw limit of protocol 3.5 would do to env_spec 5.2's corners, over the `data` SKUs.

  uv run --locked --no-editable python -m analysis.corner_limits <the fit's run folder> <one open dev world>

For each `data` SKU ln r is step 4's truncated normal at 2,001 equal midpoints of u, without the department's score: an
expected share needs the marginal only. The world gives prices, cost and allowed range; its draws are not used, and no key
or recorded sale is read. Every figure is over all `data` SKUs together. Shares, masses and gains are in per cent.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.stats import norm

from analysis.calibration import fit, rules
from analysis.calibration.worldcheck import CORNER_LIMIT, static_optimum
from storegym.world import GRID, LIST, load_world

FACTORS = (1, 0.75, 0.5, 0.4, 0.3, 0.25, 0.2, 0.15, 0.1)  # D-0534, times ln(3)/3
U = (np.arange(2001) + 0.5) / 2001
A = rules.LIMITS["elasticity"]


def optimum(beta, book, sku, lo, hi):
    """worldcheck's static_optimum for one SKU under each elasticity in `beta`. Demand's level scales the profit of every
    price alike, so it is taken as 1 with no extra zeros."""
    n = len(beta)
    b = SimpleNamespace(W=0, p_ref=np.full(n, book.p_ref[sku]), cents=np.tile(book.cents[sku], (n, 1)),
                        lo=np.full(n, lo), hi=np.full(n, hi))
    true = SimpleNamespace(beta=beta, c=np.full(n, book.c[sku]), pi=np.zeros(n), lambda_max=book.lambda_max, log_mean=np.zeros((1, n)))
    return static_optimum(SimpleNamespace(book=b, true=true))


def draws(b_hat, s, limit):
    """The 2,001 elasticities of a SKU: w = 0 and e = Phi^-1(u) put step 4's draw at u."""
    return -b_hat * np.exp(rules.log_ratio(s, 0.0, 0.0, norm.ppf(U), limit))


def at_limit(b_hat, s, book, limit) -> dict:
    """Over the SKUs, each with the same weight: corners at either end of the allowed range, gain over list, truncated mass."""
    low, high, gain = [], [], []
    for i, (b, si) in enumerate(zip(b_hat, s, strict=True)):
        best, g = optimum(draws(b, si, limit), book, i, book.lo[i], book.hi[i])
        low.append(((best != LIST) & (best == book.lo[i])).mean())  # worldcheck's corner, its two ends apart
        high.append(((best != LIST) & (best == book.hi[i])).mean())
        gain.append(g.mean())
    return {"low": np.mean(low), "high": np.mean(high), "gain": np.mean(gain), "mass": rules.truncated_mass(s, limit).mean()}


def corner_share(b_hat, s, book, factor) -> float:
    x = at_limit(b_hat, s, book, factor * A)
    return x["low"] + x["high"]


def widest_factor(b_hat, s, book):
    """The widest multiple of ln(3)/3, in thousandths up to 1, with at most CORNER_LIMIT corners; None if even 0.001 has
    more. A wider limit moves every draw further from r = 1, so the share does not fall."""
    lo, hi = 0, 1001  # lo holds (0 = none found), hi does not
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if corner_share(b_hat, s, book, mid / 1000) <= CORNER_LIMIT else (lo, mid)
    return lo / 1000 if lo else None


def whole_grid(b_hat, s, book) -> dict:
    """At the present limit, on all of P06's grid: best price outside 0.90 to 1.10 of list, and at an end of the grid."""
    outside, end = [], []
    for i, (b, si) in enumerate(zip(b_hat, s, strict=True)):
        best, _ = optimum(draws(b, si, A), book, i, 0, len(GRID) - 1)
        outside.append(((best < GRID.index(0.9)) | (best > GRID.index(1.1))).mean())
        end.append(((best == 0) | (best == len(GRID) - 1)).mean())
    return {"outside_0.90_to_1.10": pct(np.mean(outside)), "at_an_end_of_the_grid": pct(np.mean(end))}


def pct(x) -> float:
    return round(100 * float(x), 1)


def check(table: dict, world) -> dict:
    fitted = table["fitted"]["skus"]
    data = np.array([x["source"] == "data" for x in fitted])
    if data.sum() < 5:
        raise ValueError("fewer than five data SKUs: no figure may be given (D-0329)")
    if world.raw["family"] != "dev" or world.raw["shift"] or world.raw["variants"]:
        raise ValueError("not a nominal dev world")
    beta = -np.array([x["b_hat"] for x in fitted]) * world.true.draw_r
    if world.true.source != [x["source"] for x in fitted] or not np.allclose(world.true.beta, beta, rtol=1e-9):
        raise ValueError("the world's sources or elasticities are not those of the parameter file")
    w = world.book
    if not (np.all(w.lo[data] == GRID.index(0.9)) and np.all(w.hi[data] == GRID.index(1.1))):
        raise ValueError("the allowed range is not 0.90 to 1.10 of list, which the figures' names assume")
    book = SimpleNamespace(p_ref=w.p_ref[data], cents=w.cents[data], lo=w.lo[data], hi=w.hi[data], c=world.true.c[data],
                           lambda_max=world.true.lambda_max)
    b_hat, s = (np.array([x[k] for x in fitted])[data] for k in ("b_hat", "s"))
    limits = []
    for f in FACTORS:
        x = at_limit(b_hat, s, book, f * A)
        limits.append({"factor_of_ln3_over_3": f, "limit": round(f * A, 3), "corners": pct(x["low"] + x["high"]),
                       "corners_best_price_0.90": pct(x["low"]), "corners_best_price_1.10": pct(x["high"]),
                       "mean_static_gain_over_list": pct(x["gain"]), "mean_truncated_mass": pct(x["mass"])})
    f = widest_factor(b_hat, s, book)
    return {"items": int(data.sum()), "by_limit": limits,
            "widest_limit_with_at_most_10_per_cent": None if f is None else {"factor_of_ln3_over_3": f, "limit": round(f * A, 3)},
            "whole_grid_at_the_present_limit": whole_grid(b_hat, s, book)}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.corner_limits", description="D-0534's calculation.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    p.add_argument("world", type=Path, help="one nominal open dev world")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    file = a.fit / "blobs" / "parameters.json"
    code = {**fit.code_version(), "corner_limits": fit.sha256(__file__)}
    hashes = {"parameters_sha256": fit.sha256(file), "world_sha256": fit.sha256(a.world)}
    table = json.loads(file.read_text())
    fit.refuse_stale_files(table["data_origin"])
    record = check(table, load_world(json.loads(a.world.read_text())))
    (Path(out) / "result.json").write_text(json.dumps({"metrics": {"data_skus": record["items"]}, "data_origin": table["data_origin"],
                                                       "code": code, "fit": fit.shown(a.fit), "world": fit.shown(a.world), **hashes, **record}, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
