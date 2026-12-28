"""Two counts of SKUs that no open record of a fit gives, asked for after the first read of recorded sales (T2.4; events 4334 and 4339, point 4).

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <the fit's run> -- \\
      uv run --locked --no-editable python -m analysis.source_counts <the fit's run folder>

It reads the closed blobs/parameters.json and blobs/estimates.json, and the source counts of the open record. The record gives numbers of
SKUs and nothing else:
- by source, how many have a standard error s_i of the log of their elasticity of 0.5 or less, env_spec 5.2's limit for `data`;
- how many are `data` in both fits, the one that drops suspect days, from which the worlds are made, and the one that keeps them.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

from analysis.calibration import fit, rules

S_MAX = 0.5  # as in storegym.params.elasticity_source


def count(table: dict, estimates: dict, open_counts: dict) -> dict:
    skus, band = table["fitted"]["skus"], table["classification_band"]
    of = lambda kind: {i: pair for e in estimates[kind].values() for i, pair in e["elasticity"].items()}
    source = {kind: {x["item"]: rules.source_of(b, se / abs(b) if b else float("inf"), rules.band_of(x["shelf_class"], band))["source"] for pairs in [of(kind)] for x in skus for b, se in [pairs[x["item"]]]}
              for kind in ("primary", "keeps_suspect_days")}
    told = source | {"primary": {x["item"]: x["source"] for x in skus}}
    for kind, mine in source.items():
        if mine != told[kind] or any(Counter(mine.values())[s] != open_counts[kind][s] for s in fit.SOURCES):
            raise ValueError(f"the sources of the fit {kind} are not those of its open record")
    precise = Counter(x["source"] for x in skus if x["s"] <= S_MAX)
    return {"s_of_0.5_or_less": {"items": len(skus), **{s: precise[s] for s in fit.SOURCES}},
            "data_in_both_fits": sum(all(source[kind][x["item"]] == "data" for kind in source) for x in skus)}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.source_counts", description="Two counts of SKUs by the source of their elasticity.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, files = fit.code_version(), {name: a.fit / "blobs" / f"{name}.json" for name in ("parameters", "estimates")}
    table, estimates = (json.loads(f.read_text()) for f in files.values())
    fit.refuse_stale_files(table["data_origin"])
    found = count(table, estimates, json.loads((a.fit / "result.json").read_text())["source_counts"])
    fit.write(Path(out) / "result.json", {"metrics": {"skus": len(table["fitted"]["skus"])}, "data_origin": table["data_origin"], "code": code, "fit": fit.shown(a.fit),
                                          **{f"{name}_sha256": fit.sha256(f) for name, f in files.items()}, **found})


if __name__ == "__main__":
    main(sys.argv[1:])
