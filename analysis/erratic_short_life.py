"""D-0287's count: the SKUs with both very erratic demand and a short life, on which pto missed its bar, among the nominal train and
dev worlds. calibration-analyst or run-operator runs it once T2.6 has written the worlds, before attempt 0 of pto plays a dev world.
The author of pto gets the two shares and nothing else.

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <the fit's run>,<T2.6's run> -- \\
      uv run --locked --no-editable python -m analysis.erratic_short_life <the fit's run folder> <world file or folder>...

THE CLASS: plain size with the same variance 0.5 or less, and book life 1 to 5 days. THE SHARES: of all SKUs, and of the expected sales
value at list, each the mean over the worlds of the world's own share (D-0439). THE TRIGGER: more than 5% or more than 2%. Then the rule
of D-0278 against a third round on pto is argued again, in a new decision. If one to four SKUs are in the class in some world, or outside
it, fit.published closes both shares, and the record still says whether the trigger fires.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

from analysis.calibration import fit, worldcheck
from analysis.fitted_dispersions import plain_size

ERRATIC, SHORT = 0.5, 5
MORE_THAN = {"share_of_skus": 0.05, "share_of_expected_sales_value_at_list": 0.02}
# D-0445, point 7: in every record whatever the count is. The errors it speaks of are those of tests/calibration/sizes_t24.py
NOT_SHOWN_BY_IT = ("These are the worlds' sizes, the ones that the arms play against. On simulated sales the fit behind them made the sizes of slow sellers too large, mostly through the "
                   "dropped suspect days, so the recorded store can have more of these SKUs than the worlds, and a trigger that does not fire does not show that it has few.")


def in_class(w) -> np.ndarray:
    return (plain_size(w.true.k, w.true.pi) <= ERRATIC) & (w.book.shelf >= 1) & (w.book.shelf <= SHORT)


def value(w) -> np.ndarray:
    """By SKU: list price times expected demand at list over the episode, without the prehistory."""
    return w.book.p_ref * (1 - w.true.pi) * np.exp(w.true.log_mean[w.book.W:]).sum(axis=0)


def count(worlds) -> dict:
    mine, worth = np.array([in_class(w) for w in worlds]), np.array([value(w) for w in worlds])  # worlds x SKUs
    # every world has the same SKUs, so the first mean over the worlds is one over all SKU-worlds, and exact at its limit
    shares = dict(zip(MORE_THAN, (mine.mean(), ((worth * mine).sum(axis=1) / worth.sum(axis=1)).mean()), strict=True))
    kinds = {name: {"items": int(such.any(axis=0).sum())} for name, such in (("in_the_class", mine), ("outside_it", ~mine))}
    return {"erratic_and_short_lived": {"items": mine.shape[1], **shares, "by_kind": kinds}, "more_than": MORE_THAN,
            "trigger_fires": any(shares[name] > limit for name, limit in MORE_THAN.items()), "what_it_does_not_show": NOT_SHOWN_BY_IT}


def begin(argv, module: str, what: str) -> tuple:
    """The run's folder, the fit's, the head of the record, what was fitted, and the fit's nominal train and dev worlds, all of them."""
    p = argparse.ArgumentParser(prog=f"python -m analysis.{module}", description=what)
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    p.add_argument("worlds", nargs="+", type=Path, help="the nominal train and dev worlds, as files or as folders of files")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    files = sorted(f for path in a.worlds for f in (path.glob("*.json") if path.is_dir() else [path]))
    code, table = fit.code_version(), json.loads((a.fit / "blobs" / "parameters.json").read_text())
    fit.refuse_stale_files(table["data_origin"])
    worlds = worldcheck.read_worlds(files, table["fitted"])
    Path(out, "blobs").mkdir()
    head = {"metrics": {"worlds": len(worlds)}, "data_origin": table["data_origin"], "code": code, "fit": fit.shown(a.fit), "worlds": {fit.shown(f): fit.sha256(f) for f in worlds}}
    return out, a.fit, head, table["fitted"], [*worlds.values()]


def main(argv) -> None:
    out, _, head, _, worlds = begin(argv, "erratic_short_life", "D-0287's count on the nominal train and dev worlds.")
    fit.write_records(out, {**head, **count(worlds)})


if __name__ == "__main__":
    main(sys.argv[1:])
