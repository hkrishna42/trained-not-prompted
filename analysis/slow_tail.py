"""The slowest group's light tail in T2.10a's count: does "within the limit" follow the calibration's own error from set to set?

  ./h run exec --actor run-operator --arm calibration --kind analysis --task T2.10 --inputs <the count's run> -- \\
      uv run --locked --no-editable python -m analysis.slow_tail <the count's run folder>

ADDED AFTER THE COUNT, and exploratory: prof-stats had recounted these quarters by hand in round 3 of T2.10a before this was written
(docs/ops/merge_day/brief_T2.10.md, section 3). It sets no limit, mark or verdict and reads no recorded sale, only the count's tables.
For each kind of simulated set it takes the fitted simulator whose tail is too light by exactly the limit in volume group 5 of the high
days. The sets are ordered by sizes.csv's `right_fitted`: how far the right simulator is off once it is fitted, in limits, below zero where
that goes against the fault. Then it counts "within the limit" in each quarter of the sets, the first being the one furthest against it.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

from analysis.calibration import fit
from analysis.realism import rates, report
from analysis.realism.sides import need

FAULT, TIMES, COMPARISON, ROW = "tail too light", "the limit", "high_days", "volume group 5"
COLUMNS = ("kind", "quarter", "sets", "within_the_limit", "own_error_from", "own_error_to")
TABLES = ("sizes", "verdicts", "rates")


def quarters(sizes, verdicts, counted) -> list[dict]:
    fault = {"simulator": TIMES, "values": "fitted", "fault": FAULT}
    only = lambda rows, **want: [r for r in rows if all(r[k] == v for k, v in want.items())]
    own = {(r["kind"], r["seed"]): float(r["right_fitted"]) for r in only(sizes, fault=FAULT, times=TIMES, row=ROW)}
    passed = {(r["kind"], r["seed"]): r[f"{COMPARISON}, {ROW}"].startswith("within the limit") for r in only(verdicts, **fault)}
    need(own.keys() == passed.keys(), "sizes.csv and verdicts.csv do not have the same sets")
    out = []
    for line in only(counted, **fault, comparison=COMPARISON, row=ROW):
        sets = sorted((s for s in own if s[0] == line["kind"]), key=lambda s: (own[s], s))
        need(sets and len(sets) % 4 == 0, f"{len(sets)} sets of {line['kind']} cannot be cut into quarters")
        need((len(sets), sum(passed[s] for s in sets)) == (int(line["sets"]), int(line["within the limit"])), f"the sets of {line['kind']} do not add up to the line of rates.csv")
        n = len(sets) // 4
        for q in range(4):
            mine = sets[q * n:(q + 1) * n]
            out.append(dict(zip(COLUMNS, (line["kind"], q + 1, n, sum(passed[s] for s in mine), f"{own[mine[0]]:.3f}", f"{own[mine[-1]]:.3f}"), strict=True)))
    need(4 * sum(q["sets"] for q in out if q["quarter"] == 1) == len(own), "rates.csv does not have every kind once")
    return out


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.slow_tail", description="The slowest group's light tail, by the calibration's own error.")
    p.add_argument("count", type=Path, help="the run folder of analysis.realism.rates")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    files = report.registered(a.count.resolve(), [f"tables/{name}.csv" for name in TABLES], "analysis.realism.rates")
    tables = [list(csv.DictReader((a.count / "tables" / f"{name}.csv").read_text().splitlines())) for name in TABLES]
    found = quarters(*tables)
    rates.write_csv(Path(out, "tables", "exploratory_slow_tail.csv"), COLUMNS, found)
    fit.write(f"{out}/claims.json", {f"{q['kind']}_quarter_{q['quarter']}": f"{q['within_the_limit']} of {q['sets']}" for q in found})
    fit.write(f"{out}/result.json", {
        "metrics": {"kinds": len(found) // 4, "sets": sum(q["sets"] for q in found)}, "data_origin": "simulated",
        "note": "Exploratory, added after the count. Simulated sales only. Quarter 1 has the sets whose own error goes furthest against the fault.",
        "fault": f"{FAULT}, by exactly {TIMES}, fitted; high days, {ROW}", "quarters": found, "count": {"run": a.count.resolve().name, "sha256": files},
        "code": {**fit.code_version(), "slow_tail": fit.sha256(__file__)}})


if __name__ == "__main__":
    main(sys.argv[1:])
