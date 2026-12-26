"""T3.3c: the lean exact route's hindsight episodes against T3.3's, level by level (run folders of
experiments.hindsight_episode). Every SKU's output must be exactly equal; the peak memory footprint and
the time come from each run's /usr/bin/time -l lines in stdout.log. Writes result.json and
tables/compare.md in $HARNESS_RUN_DIR. Every run it reads must be one of the run's --inputs.

    ./h run exec ... --kind analysis --inputs <the eight ids> -- uv run --locked --no-editable \\
        python -m experiments.hindsight_compare --lean R-.. R-.. R-.. R-.. --t33 R-.. R-.. R-.. R-..
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

KEYS = ("bound", "dual", "incumbent", "method", "status", "message", "prices", "orders")
LIMIT = 3e9     # the acceptance's 3 GB of footprint per episode


def time_l(log):
    """/usr/bin/time -l's peak memory footprint (bytes) and user + sys seconds, from a run's log."""
    foot = re.search(r"^\s*(\d+)\s+peak memory footprint\s*$", log, re.MULTILINE)
    t = re.search(r"^\s*([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys\s*$", log, re.MULTILINE)
    return (int(foot.group(1)) if foot else None,
            (float(t.group(2)) + float(t.group(3))) if t else None, float(t.group(1)) if t else None)


def load(rid, root):
    d = root / rid
    m = json.loads((d / "result.json").read_text())["metrics"]
    foot, cpu, wall = time_l((d / "stdout.log").read_text())
    return {"id": rid, "metrics": m, "skus": json.loads((d / "skus.json").read_text()),
            "footprint": foot, "process_cpu": cpu, "wall": wall}


def compare(a, b):
    """Per field, the SKUs whose values differ (== on the JSON values: floats round-trip exactly)."""
    assert len(a) == len(b), "different numbers of SKUs"
    return {k: [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x[k] != y[k]] for k in KEYS}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--lean", nargs="+", required=True)
    p.add_argument("--t33", nargs="+", required=True)
    a = p.parse_args(argv)
    run_dir = os.environ.get("HARNESS_RUN_DIR")
    if not run_dir:
        sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)")
    declared = set(filter(None, os.environ.get("HARNESS_INPUTS", "").split(",")))
    missing = sorted(set(a.lean + a.t33) - declared)
    if missing:
        sys.exit(f"not among --inputs: {missing}")
    root = Path(run_dir).parent                     # the input runs sit beside this run's own folder
    lean = {r["metrics"]["level"]: r for r in (load(x, root) for x in a.lean)}
    old = {r["metrics"]["level"]: r for r in (load(x, root) for x in a.t33)}
    assert set(lean) == set(old), "the same levels on both sides"
    m, rows = {}, []
    for d in sorted(lean):
        x, y = lean[d], old[d]
        assert x["metrics"]["route"] == "lean" and y["metrics"]["route"] == "t33"
        assert x["metrics"]["seed"] == y["metrics"]["seed"]
        diff = compare(x["skus"], y["skus"])
        same_totals = all(x["metrics"][k] == y["metrics"][k] for k in ("J", "bound", "dual", "incumbent", "methods"))
        m[f"d_L_plus_{d}"] = {
            "skus": len(x["skus"]), "skus_differing": sorted({i for v in diff.values() for i in v}),
            "fields_differing": {k: v for k, v in diff.items() if v}, "totals_equal": same_totals,
            "footprint_lean": x["footprint"], "footprint_t33": y["footprint"],
            "cpu_lean": x["metrics"]["cpu_seconds"], "cpu_t33": y["metrics"]["cpu_seconds"],
            "process_cpu_lean": x["process_cpu"], "process_cpu_t33": y["process_cpu"],
            "cpu_ratio": x["metrics"]["cpu_seconds"] / y["metrics"]["cpu_seconds"],
            "runs": [x["id"], y["id"]]}
        v = m[f"d_L_plus_{d}"]
        rows.append(f"| +{d} | {v['skus']} | {len(v['skus_differing'])} | {same_totals} | "
                    f"{x['footprint'] / 1e9:.2f} GB | {y['footprint'] / 1e9:.2f} GB | {v['cpu_lean']:.0f} s | "
                    f"{v['cpu_t33']:.0f} s | {v['cpu_ratio']:.3f} |")
    lv = [v for k, v in m.items() if k.startswith("d_L")]
    m["all_equal"] = all(not v["skus_differing"] and v["totals_equal"] for v in lv)
    m["all_under_3GB"] = all(v["footprint_lean"] is not None and v["footprint_lean"] <= LIMIT for v in lv)
    m["max_cpu_ratio"] = max(v["cpu_ratio"] for v in lv)
    out = Path(run_dir)
    (out / "tables").mkdir(exist_ok=True)
    (out / "tables" / "compare.md").write_text(
        "| d_L | SKUs | SKUs with any output differing | totals equal | footprint, lean | footprint, T3.3 | "
        "CPU, lean | CPU, T3.3 | CPU ratio |\n|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": m}, indent=1) + "\n")
    print("all_equal", m["all_equal"], "all_under_3GB", m["all_under_3GB"], "max_cpu_ratio", round(m["max_cpu_ratio"], 3))


if __name__ == "__main__":
    main()
