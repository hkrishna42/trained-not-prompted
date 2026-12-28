"""How large the fitted dispersions are, which no open record of a fit says (event 4104; D-0438).

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <the fit's run> -- \\
      uv run --locked --no-editable python -m analysis.fitted_dispersions <the fit's run folder>

It reads the closed blobs/parameters.json and no other file of the run. The record gives, over all item-stores of the
train-and-dev stores, by department and by shelf-life class, the quantiles of k, the size that a world carries. Under the
zero-inflated form it gives them for the plain size with the same variance too. fit.published closes small groups.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

from analysis.calibration import fit
from storegym.assign import CLASSES


def plain_size(k, pi):
    """D-0287: the size of the negative binomial that has the mean and the variance of a zero-inflated one."""
    return (1 - pi) / (1 / k + pi)


def sizes(fitted: dict) -> dict:
    rows, sku = fitted["item_stores"], {x["item"]: x for x in fitted["skus"]}
    k, pi, item = (np.array([x[name] for x in rows]) for name in ("k", "zero_share", "item"))
    dept, shelf = (np.array([sku[i][name] for i in item]) for name in ("dept", "shelf_class"))

    def table(size):
        of = lambda mine: fit.summary(size[mine], len(set(item[mine])))
        return {**of(slice(None)), "by_dept": {d: of(dept == d) for d in sorted(set(dept))}, "by_class": {c: of(shelf == c) for c in CLASSES}}

    return {"k": table(k)} | ({"plain_size_with_the_same_variance": table(plain_size(k, pi))} if fitted["specification"]["zero_inflated"] else {})


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.fitted_dispersions", description="How large the fitted dispersions are.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, file = fit.code_version(), a.fit / "blobs" / "parameters.json"
    sha256, table = fit.sha256(file), json.loads(file.read_text())
    fit.refuse_stale_files(table["data_origin"])
    fitted = table["fitted"]
    Path(out, "blobs").mkdir()
    fit.write_records(out, {"metrics": {"item_stores": len(fitted["item_stores"])}, "data_origin": table["data_origin"], "code": code,
                            "fit": fit.shown(a.fit), "parameters_sha256": sha256, "specification": fitted["specification"], **sizes(fitted)})


if __name__ == "__main__":
    main(sys.argv[1:])
