"""The P42 share check (T2.5a; protocol 10.10, env_spec 7.1, D-0114, D-0115): how many perishable SKUs cannot be stocked at a profit at list price.

  ./h run exec --actor <you> --arm calibration --kind analysis --task T2.5a --inputs <the fit's run> -- \\
      uv run --locked --no-editable python -m analysis.p42_share <the fit's run folder>

It reads the closed blobs/parameters.json and no other file of the run, before T2.6 writes the first world (protocol 3.5). Case
packs and shelf lives are storegym.assign's, as in scripts/worlds.py. Above 20% in the nominal cell, P42's perishable value is
revisited by decision; the other cells and reports change nothing. docs/review_responses/T2.5a-expected.md has an input worked by
hand, and the readings of D-0453. fit.published closes small groups. Covers and ratios are printed no more finely than the comparison
with the sources needs (D-0490); the 20% rule reads exact numbers.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from analysis.calibration import fit
from storegym import assign
from storegym.params import assign_params

LIMIT = 0.2
COVERS = (*range(1, 11), 15, 20, 25, 30, 40, 60, 100)  # days; the last also stands for all that is longer (D-0490)
SOURCES = {  # as read for T2.5 (ledger events 565 and 566; D-0114, D-0115)
    "vandonselaar2007ordering": {
        "what": "dry grocery, Table 3; a week has six sales days", "case_pack": {"median": 12, "mean": 11.86, "sd": 6.06},
        "weeks_of_cover": {"median": 1.28, "mean": 1.99, "sd": 2.17, "largest": 23}, "days_of_cover_at_six_sales_days_a_week": {"median": 6 * 1.28}},
    "broekmeulen2019quantifying": {
        "what": "fresh items, medians of Table 1; Table 2's ratios are normalised, and what is on file does not say how",
        "medians": {"convenience": {"case_pack": 4, "shelf_life": 14, "sales_a_day": 0.71}, "fresh meat": {"case_pack": 4, "shelf_life": 9, "sales_a_day": 1.04},
                    "fruit and vegetables": {"case_pack": 6, "shelf_life": 7, "sales_a_day": 2.18}, "all fresh": {"case_pack": 4, "shelf_life": 8, "sales_a_day": 1.07}},
        "top_half_to_bottom_half": {"case_pack": 1.47, "shelf_life": 0.60}}}


def nearest(cover) -> int:
    return min(COVERS, key=lambda days: abs(days - cover))


def quartiles(values) -> dict:
    """The median and the quartiles, or of five values the median only (fit.summary)."""
    return {k: v for k, v in fit.summary(values).items() if k in ("items", "p25", "median", "p75")}


def check(table: dict) -> dict:
    skus, assigned = table["fitted"]["skus"], assign_params({r["id"]: r for r in table["parameters"]})
    mu, margin, shelf = (np.array([x[k] for x in skus]) for k in ("mu_bar", "margin", "shelf_class"))
    fresh, nominal = shelf != "non_perishable", ("sales rate", assigned["pack_min"]["perishable"])
    lives = {by: assign.shelf_lives(order, shelf, assigned) for by, order in (("sales rate", mu), ("SKU position", range(len(skus))))}
    packs = {least: assign.case_packs(mu, shelf, {**assigned, "pack_min": {**assigned["pack_min"], "perishable": least}}) for least in (nominal[1], 1)}
    fails = {(by, least): int((fresh & (np.minimum(1, mu * life / pack) <= 1 - margin)).sum()) for by, life in lives.items() for least, pack in packs.items()}

    pack, by_rate = packs[nominal[1]], sorted(np.flatnonzero(fresh), key=lambda k: (mu[k], k))
    half, groups = len(by_rate) // 2, Counter((x["shelf_class"], x["volume_group"]) for x in skus)
    ratio = lambda x: x[by_rate[-half:]].mean() / x[by_rate[:half]].mean()
    return {
        "perishable_skus": len(by_rate), "limit": LIMIT, "P42_is_revisited": bool(fails[nominal] / len(by_rate) > LIMIT),
        "cells": [{"shelf_life_by": by, "smallest_perishable_case": least, "nominal": (by, least) == nominal, "cannot_be_stocked_at_a_profit_at_list": n, "share": n / len(by_rate)}
                  for (by, least), n in fails.items()],
        "by_class": {c: {"items": int(mine.sum()), "case_pack": quartiles(pack[mine]),
                         "days_of_cover": {k: v if k == "items" else nearest(v) for k, v in quartiles(pack[mine] / mu[mine]).items()}} for c in assign.CLASSES for mine in [shelf == c]},
        "top_half_to_bottom_half": {"items": half, "case_pack": round(ratio(pack), 2), "shelf_life": round(ratio(lives["sales rate"]), 2)},
        "skus_by_class_and_volume_group": {c: {str(g): groups[c, g] for g in range(1, 6)} for c in assign.CLASSES}}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.p42_share", description="The P42 share check.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, file = {**fit.code_version(), "p42_share": fit.sha256(__file__)}, a.fit / "blobs" / "parameters.json"
    sha256, table = fit.sha256(file), json.loads(file.read_text())
    fit.refuse_stale_files(table["data_origin"])
    record = check(table)
    Path(out, "blobs").mkdir()
    fit.write_records(out, {"metrics": {"perishable_skus": record["perishable_skus"]}, "data_origin": table["data_origin"], "code": code,
                            "fit": fit.shown(a.fit), "parameters_sha256": sha256, **record, "sources": SOURCES})


if __name__ == "__main__":
    main(sys.argv[1:])
