"""D-0536 (T2.6e): the static gain over list in money, for a whole store, over the open train and dev worlds.

  uv run --locked --no-editable python -m analysis.static_gain <the fit's run folder> worlds/open/train worlds/open/dev

A world's figure is the sum over its SKUs of the static profit at the best allowed price less that at list, divided by
the sum of the static profit at list (storegym's static_profit, true values, stock not limiting). result.json has the
mean, median, smallest and largest of it over the worlds, in per cent, and no figure by SKU, source, department or world.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

from analysis.calibration import fit
from analysis.calibration.worldcheck import read_worlds
from storegym.env import static_profit
from storegym.world import LIST


def store_gain(w) -> float:
    profit = static_profit(w.book, w.true, np.exp(w.true.log_mean))  # SKUs x grid, NaN outside the allowed range
    return float((np.nanmax(profit, axis=1) - profit[:, LIST]).sum() / profit[:, LIST].sum())


def figures(worlds) -> dict:
    g = 100 * np.array([store_gain(w) for w in worlds])
    return {"worlds": len(g), **{k: round(float(f(g)), 2) for k, f in (("mean", np.mean), ("median", np.median), ("smallest", np.min), ("largest", np.max))}}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.static_gain", description="D-0536's calculation.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    p.add_argument("worlds", nargs="+", type=Path, help="the folders of the nominal train and dev worlds")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    files = sorted(f for folder in a.worlds for f in folder.glob("*.json"))
    file = a.fit / "blobs" / "parameters.json"
    code = {**fit.code_version(), "static_gain": fit.sha256(__file__)}  # as they are before the worlds are read
    hashes = {"parameters_sha256": fit.sha256(file),
              "worlds_sha256": hashlib.sha256("\n".join(sorted(map(fit.sha256, files))).encode()).hexdigest()}
    table = json.loads(file.read_text())
    fit.refuse_stale_files(table["data_origin"])
    record = figures(read_worlds(files, table["fitted"]).values())
    (Path(out) / "result.json").write_text(json.dumps({"metrics": record, "data_origin": table["data_origin"], "code": code,
                                                       "fit": fit.shown(a.fit), **hashes}, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
