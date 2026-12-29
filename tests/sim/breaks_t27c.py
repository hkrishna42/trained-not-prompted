"""Deliberate breaks of storegym.text for T2.7c's band limits (test-engineer). Not a test module. Run from the
repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t27c.py

Each break is one exact replacement in a copy of src/storegym/text.py, made and run with T2.3b's helpers (an edit
whose text does not occur exactly once stops the driver, and every run checks that storegym imports from the copy).
A break is caught when the unchanged copy passes and the broken one has a red case. Writes breaks.json and
result.json into $HARNESS_RUN_DIR (or the folder given as argv[1]). Exit 1 unless the unchanged copy passes and
every break is caught.
"""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from breaks_t23b import _copy, _pytest

SELECT = ["tests/sim/test_text_wrapper.py"]
BREAKS = [(name, [("text.py", old, new)]) for name, old, new in (
    ("none-up-to-one", '"none" if count == 0', '"none" if count <= 1'),
    ("all-from-one-below", '"all" if count == of', '"all" if count >= of - 1'),
    ("tenth-exclusive", "10 * count <= of", "10 * count < of"),
    ("tenth-too-wide", "10 * count <= of", "10 * count <= of + 9"),
    ("half-exclusive", "2 * count <= of", "2 * count < of"),
    ("half-too-wide", "2 * count <= of", "2 * count <= of + 1"),
    ("sku-fields-over-sku-days", "(days, 2 * n * days, ", "(days, n * days, "),
    ("price-clips-over-days", "n * days, n * days, days)))", "days, n * days, days)))"),
    ("order-clips-over-days", "n * days, n * days, days)))", "n * days, days, days)))"),
    ("count-above-denominator-accepted", "if any(out[k] > of for k, of in self._denominators().items()):", "if False:"),
    ("counts-printed-as-numbers", 'f"{k}: {_band(v[k], of[k])}"', 'f"{k}: {v[k]}"'),
)]


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t27c_"))
    base = _pytest(_copy(work, "base", []), SELECT)
    print(json.dumps({"base": "checkout", **base}), flush=True)

    def one(spec):
        r = _pytest(_copy(work, *spec), SELECT)
        return {"name": spec[0], "caught": base["exit"] == 0 and bool(r["failed"]), **r}

    res = [one(spec) for spec in BREAKS]  # one process at a time
    for x in res:
        print(json.dumps(x), flush=True)
    metrics = {"breaks": len(res), "caught": sum(x["caught"] for x in res),
               "not_caught": [x["name"] for x in res if not x["caught"]], "base_summary": base["summary"],
               "red": {x["name"]: len(x["failed"]) for x in res}}
    (out / "breaks.json").write_text(json.dumps([{"base": "checkout", **base}] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))
    return int(base["exit"] != 0 or bool(metrics["not_caught"]))


if __name__ == "__main__":
    sys.exit(main())
