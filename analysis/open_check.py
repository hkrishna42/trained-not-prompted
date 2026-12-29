"""D-0535 (T2.6e): the open record of env_spec 5.2's check, made from the closed run's.

  uv run --locked --no-editable python -m analysis.open_check <the fit's run folder> <the check's run folder>

Every field is copied, except that the signed estimates stand over all SKUs together and not by shelf-life class (event 4894),
and that the truncated mass has no smallest and no largest, each one SKU's figure. No message of this program holds a figure.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from analysis import calibration_report as report
from analysis.calibration import fit
from storegym.assign import CLASSES


def signed(rows) -> dict:
    v = [x["beta_tilde"] for x in rows]
    return {**fit.summary(v), "wrong_sign": sum(b >= 0 for b in v)}


def open_record(check: dict, table: dict) -> dict:
    skus = table["fitted"]["skus"]
    by_class = {c: signed([x for x in skus if x["shelf_class"] == c]) for c in CLASSES}
    report.need(json.loads(json.dumps(by_class, default=fit.plain)) == check["beta_tilde"]["by_class"], "the estimates are not those that the check read")
    mass = {k: v for k, v in check["truncated_mass"].items() if k not in ("smallest", "largest")}
    return {**check, "beta_tilde": signed(skus), "truncated_mass": mass}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.open_check", description="D-0535's open record.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    p.add_argument("check", type=Path, help="the run folder of worldcheck.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    out = Path(out)
    made_by = {**fit.code_version(), "open_check": fit.sha256(__file__)}
    events = [json.loads(line) for line in (out.parents[1] / "harness" / "ledger" / "events.jsonl").read_text().splitlines()]
    runs = report.read([a.fit.name, a.check.name], a.fit.parent, events)
    file = a.fit / "blobs" / "parameters.json"
    report.need(set(runs) == {"fit", "check"} and runs["check"].program == "analysis.calibration.worldcheck" and Path(runs["check"].record["fit"]).name == a.fit.name
                and fit.sha256(file) == runs["fit"].files["blobs/parameters.json"], "not a fit's run and the check on it, as the ledger has them")
    record = open_record(runs["check"].record, json.loads(file.read_text()))
    fit.write(out / "result.json", record | {"made_from": {a.check.name: runs["check"].files["result.json"]}, "made_by": made_by})


if __name__ == "__main__":
    main(sys.argv[1:])
