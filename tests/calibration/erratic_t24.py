"""Fits a simulated set of very erratic sellers with the frozen fit (T2.4; D-0445, point 8). Not a test module: pytest does not collect it.

    ./h run exec ... -- uv run --locked --no-editable python -m tests.calibration.erratic_t24 <set>

The sets stand in erratic_sets_t24.json beside this file, as changes to a frozen one. A set is written to a temporary folder and not kept.
$HARNESS_RUN_DIR gets what a recovery run leaves there: result.json, true_values.json with the files' hashes, and blobs/fit/.
tests/calibration/sizes_t24.py compares them. Nothing is set by it.
"""
import argparse
import json
import os
import tempfile
from pathlib import Path

from analysis.calibration import fit, simulate

SETS = Path(__file__).with_name("erratic_sets_t24.json")


def load(name: str) -> dict:
    config = json.loads(SETS.read_text())
    return simulate.load_set(config["like"]) | config["sets"][name]


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Fit a simulated set of very erratic sellers.")
    p.add_argument("set", choices=json.loads(SETS.read_text())["sets"])
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=2, help="processes")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    out, code, s = Path(out), fit.code_version(), load(a.set)
    with tempfile.TemporaryDirectory() as folder:
        note = simulate.generate(a.set, s, folder)
        fit.run(folder, fit.OPERATING, out / "blobs" / "fit", simulated=True, jobs=a.jobs)
    selected = json.loads((out / "blobs" / "fit" / "result.json").read_text())["selected"]["spec"]
    fit.write(out / "true_values.json", note)
    fit.write(out / "result.json", {"metrics": {"stockouts": len(note["truth"]["stockouts"])}, "data_origin": fit.ORIGIN[True], "set": a.set, "seed": s["seed"], "code": code,
                                    "sets_sha256": fit.sha256(SETS), "selected_specification": selected})


if __name__ == "__main__":
    main()
