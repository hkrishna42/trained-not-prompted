"""Counts of SKUs that no open record of a fit gives, asked for after the first read of recorded sales (T2.4; events 4334, 4339, point 4, and 4488).

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <the fit's run> -- \\
      uv run --locked --no-editable python -m analysis.source_counts <the fit's run folder>

It reads the closed blobs/parameters.json, estimates.json and skus.json, and the source counts of the open record. The record gives numbers
of SKUs and nothing else (D-0480, D-0493, D-0497). A SKU is precise here if the standard error s_i of the log of its elasticity is 0.5 or less,
env_spec 5.2's limit for `data`:
- how many SKUs outside the band are precise, over all and by source;
- how many of the precise ones at the inelastic edge rest on their department;
- whether more than half of the `data` SKUs are `data` in both fits, the one that drops suspect days, from which the worlds are made, and the one that keeps them.
Of a group of one to four SKUs it gives the number of SKUs and nothing else, and nothing from which more would follow (D-0329, event 4544).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

from analysis.calibration import fit, rules
from storegym.world import EDGE

S_MAX = 0.5  # as in storegym.params.elasticity_source
PRECISE = f"with_s_of_{S_MAX}_or_less"
CLOSED = "not given, so that of a group of one to four SKUs nothing but their number can be read or worked out (D-0329)"


def shown(n: Counter, precise: Counter, on_dept: int, in_both: int) -> dict:
    """What the record may give. n, precise: the SKUs of each source, and the precise ones; on_dept: of the precise ones at the inelastic
    edge, those that rest on their department; in_both: the `data` SKUs that are `data` in both fits."""
    group = lambda items, what, count: {"items": items, **({"says": CLOSED} if items in range(1, fit.FEW) else {what: count})}
    over = lambda sources: (sum(n[s] for s in sources), sum(precise[s] for s in sources))
    by_source, all_of_them = {s: group(n[s], PRECISE, precise[s]) for s in EDGE}, group(over(EDGE)[0], PRECISE, over(EDGE)[1])
    rest, k = over([s for s in EDGE if "says" in by_source[s]])  # what the open sources leave of the sum
    if rest and (rest < fit.FEW or k in (0, rest)):
        all_of_them = {"items": all_of_them["items"], "says": CLOSED}
    there = {"says": CLOSED} if "says" in by_source["edge_inelastic"] else group(precise["edge_inelastic"], "rest_on_the_department", on_dept)
    return {"outside_the_band": all_of_them, "by_source": by_source, "precise_at_the_inelastic_edge": there, "data_in_both_fits": group(n["data"], "more_than_half", 2 * in_both > n["data"])}


def count(table: dict, estimates: dict, told_of: list[dict], open_counts: dict) -> dict:
    skus, band = table["fitted"]["skus"], table["classification_band"]
    of = lambda kind: {i: pair for e in estimates[kind].values() for i, pair in e["elasticity"].items()}
    source = {kind: {x["item"]: rules.source_of(b, se / abs(b) if b else float("inf"), rules.band_of(x["shelf_class"], band))["source"] for pairs in [of(kind)] for x in skus for b, se in [pairs[x["item"]]]}
              for kind in ("primary", "keeps_suspect_days")}
    told = source | {"primary": {x["item"]: x["source"] for x in skus}}
    for kind, mine in source.items():
        if mine != told[kind] or any(Counter(mine.values())[s] != open_counts[kind][s] for s in fit.SOURCES):
            raise ValueError(f"the sources of the fit {kind} are not those of its open record")
    if {x["item"]: (x["source"], x["s"]) for x in told_of} != {x["item"]: (x["source"], x["s"]) for x in skus}:
        raise ValueError("the SKUs of skus.json are not those of parameters.json")
    return shown(Counter(x["source"] for x in skus), Counter(x["source"] for x in skus if x["s"] <= S_MAX),
                 sum(x["source"] == "edge_inelastic" and x["s"] <= S_MAX and x["rests_on"] == "department" for x in told_of),
                 sum(all(source[kind][x["item"]] == "data" for kind in source) for x in skus))


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.source_counts", description="Counts of SKUs by the source of their elasticity.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, files = fit.code_version(), {name: a.fit / "blobs" / f"{name}.json" for name in ("parameters", "estimates", "skus")}
    table, estimates, told_of = (json.loads(f.read_text()) for f in files.values())
    fit.refuse_stale_files(table["data_origin"])
    found = count(table, estimates, told_of, json.loads((a.fit / "result.json").read_text())["source_counts"])
    fit.write(Path(out) / "result.json", {"metrics": {"skus": len(table["fitted"]["skus"])}, "data_origin": table["data_origin"], "code": code, "fit": fit.shown(a.fit),
                                          **{f"{name}_sha256": fit.sha256(f) for name, f in files.items()}, **found})


if __name__ == "__main__":
    main(sys.argv[1:])
