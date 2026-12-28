"""env_spec 5.2's check before G2: the elasticities of the nominal train and dev worlds, beside the fit they come from.
It runs with T2.4's frozen code once T2.6 has written the worlds (D-0304, E10), and it simulates nothing.

  uv run --locked --no-editable python -m analysis.calibration.worldcheck <the fit's run folder> <world file or folder>...

The worlds go through storegym's loader, which refuses sealed ones. The check stops unless they are the nominal train
and dev worlds of the fit's parameter file, one for each train-and-dev store and window, with none given twice.
$HARNESS_RUN_DIR/result.json, where a group of fewer than five SKUs gives its count only (fit.FEW;
blobs/result_with_small_groups.json has the rest):
- from the fit: the classification band and the holdout criterion, each with the decisions that fixed it; the selected
  specification; the quantiles of the signed beta_tilde by shelf-life class, and how many have the wrong sign; the
  source counts under every specification and fit; s, the loadings, how many of them were floored at 0, and the
  truncated masses of the SKUs that are drawn; and the mean pairwise correlation of the level estimates;
- from the worlds: by department, the standard deviation over the train worlds of the mean ln r of its drawn SKUs,
  beside s_d; by source, the corners and the static gain over list. A corner is a SKU-world whose best allowed grid
  price, with stock not limiting, is the lowest or the highest allowed and is not list.
"too_many_corners" says whether more than a tenth of the `data` SKU-worlds are corners. The lever is then the draw
limit of protocol 3.5, by decision before G2.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

from analysis.calibration import fit, rules
from analysis.calibration.fit import summary
from storegym.assign import CLASSES
from storegym.env import static_profit
from storegym.world import LIST, SOURCES, World, load_world

CORNER_LIMIT = 0.10
DRAWN = ("data", "weak")


def static_optimum(w: World) -> tuple[np.ndarray, np.ndarray]:
    """By SKU: the index of the best allowed grid price with stock not limiting, and its gain over list."""
    profit = static_profit(w.book, w.true, np.exp(w.true.log_mean))
    best = np.nanargmax(profit, axis=1)
    return best, np.take_along_axis(profit, best[:, None], axis=1)[:, 0] / profit[:, LIST] - 1


def read_worlds(paths, fitted: dict) -> dict[Path, World]:
    files = sorted(f for p in map(Path, paths) for f in (p.glob("*.json") if p.is_dir() else [p]))
    worlds = {f: load_world(json.loads(f.read_text())) for f in files}
    stores = len({x["store"] for x in fitted["item_stores"]})
    want = {split: stores * sum(x["split"] == split for x in fitted["windows"]) for split in ("train", "dev")}
    first = {}
    for f, w in worlds.items():
        if (same := first.setdefault(w.raw["world_id"], f)) != f:
            raise ValueError(f"{f}: the same world as {same}")
        if w.raw["family"] not in want or w.raw["shift"] or w.raw["variants"]:
            raise ValueError(f"{f}: not a nominal train or dev world")
        beta = -np.array([x["b_hat"] for x in fitted["skus"]]) * w.true.draw_r
        if w.true.source != [x["source"] for x in fitted["skus"]] or not np.allclose(w.true.beta, beta, rtol=1e-9):
            raise ValueError(f"{f}: its sources or elasticities are not those of the parameter file")
    have = {split: sum(w.raw["family"] == split for w in worlds.values()) for split in want}
    if have != want:
        raise ValueError(f"{len(worlds)} worlds, {have}; the parameter file has {want}")
    return worlds


def check(fit_folder, paths, few: int = fit.FEW) -> dict:
    result, table = (json.loads((Path(fit_folder) / f"{name}.json").read_text()) for name in ("result", "blobs/parameters"))
    fitted = table["fitted"]
    skus, worlds = fitted["skus"], read_worlds(paths, fitted)
    source, drawn = np.array([x["source"] for x in skus]), np.array([x["source"] in DRAWN for x in skus])
    log_r = np.log([w.true.draw_r for w in worlds.values() if w.raw["family"] == "train"])
    best, gain = (np.array(v) for v in zip(*map(static_optimum, worlds.values()), strict=True))  # worlds x SKUs
    lo, hi = (np.array([getattr(w.book, end) for w in worlds.values()]) for end in ("lo", "hi"))
    corner = (best != LIST) & ((best == lo) | (best == hi))
    corners = {s: {"sku_worlds": int(corner[:, source == s].size), "corners": int(corner[:, source == s].sum())} for s in SOURCES if (source == s).any()}
    for x in corners.values():
        x["share"] = x["corners"] / x["sku_worlds"]
    departments = []
    for g in fitted["departments"]:
        mine = drawn & np.array([x["dept"] == g["dept"] for x in skus])
        departments.append({"dept": g["dept"], "drawn_skus": int(mine.sum()), "s_d": g["s_d"], "sd_of_mean_log_r": log_r[:, mine].mean(axis=1).std(ddof=1) if mine.sum() >= few else None})
    data = corners.get("data", {"share": None})["share"]
    mass = rules.truncated_mass([x["s"] for x in skus if x["source"] in DRAWN], rules.LIMITS["elasticity"])
    return {
        "metrics": {"worlds": len(worlds), "data_corner_share": data},
        "data_origin": table["data_origin"], "code": fit.code_version(), "fit": fit.shown(fit_folder),
        **{k: result[k] for k in ("classification_band", "criterion", "selected", "source_counts", "loadings_floored_at_0", "level_correlation")},
        "beta_tilde": {c: {**summary(v, few=few), "wrong_sign": sum(b >= 0 for b in v)} for c in CLASSES for v in [[x["beta_tilde"] for x in skus if x["shelf_class"] == c]]},
        "s": summary([x["s"] for x in skus], few=few), "loading": summary([x["loading"] for x in skus], few=few),
        "truncated_mass": summary(mass, few=few) | ({"smallest": mass.min(), "largest": mass.max()} if len(mass) >= few else {}),
        "departments": departments, "corners": corners, "too_many_corners": data is not None and data > CORNER_LIMIT,
        "static_gain_over_list": {s: summary(gain[:, source == s].ravel(), (source == s).sum(), few) for s in corners},
        "worlds": {**{split: sum(w.raw["family"] == split for w in worlds.values()) for split in ("train", "dev")}, "sha256": {fit.shown(f): fit.sha256(f) for f in worlds}}}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.calibration.worldcheck", description="env_spec 5.2's check before G2.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    p.add_argument("worlds", nargs="+", type=Path, help="the nominal train and dev worlds, as files or as folders of files")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    Path(out, "blobs").mkdir()
    for name, few in (("result.json", fit.FEW), ("blobs/result_with_small_groups.json", 1)):
        Path(out, name).write_text(json.dumps(check(a.fit, a.worlds, few), indent=1, allow_nan=False, default=fit.plain) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
