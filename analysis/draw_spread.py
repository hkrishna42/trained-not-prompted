"""D-0581 (T2.6e): what step 4 of env_spec 5.2 gives for the standard deviation over worlds of the mean log ratio of one
department's drawn SKUs, and whether the found figure lies in the range that holds 95% of such figures over 36 worlds.

  uv run --locked --no-editable python -m analysis.draw_spread <the fit's run folder> <the open check record's run folder>

No world is read. result.json has the answer, and the expected figure to three decimals only if the answer is yes; if it is
no, the figures go to blobs/. No output and no message holds a number of SKUs (event 5232). The harness records how long a
run takes, so once the closed file has been opened the program ends at a fixed time after its start, on every way out
(event 5274).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

from analysis import calibration_report as report
from analysis.calibration import fit, rules

DEPT, WORLDS, SETS, SEED = "FOODS_3", 36, 40_000, 20261229
WAIT = 300  # seconds from the start of main() to its end: far above what every SKU of the department would need


def expected(skus, sets: int = SETS) -> tuple[float, float, float]:
    """(the standard deviation that step 4 gives, the 2.5% and 97.5% points of it as found over 36 worlds)."""
    mine = [x for x in skus if x["dept"] == DEPT and x["source"] in fit.DRAWN]
    if len(mine) < fit.FEW:
        raise ValueError("too few drawn SKUs: nothing is worked out (D-0329)")
    s, w = (np.array([x[k] for x in mine], dtype=np.float64) for k in ("s", "loading"))
    rng, means = np.random.default_rng(SEED), []
    for start in range(0, sets, 1000):
        m = WORLDS * min(1000, sets - start)
        z, e = rng.standard_normal((m, 1)), rng.standard_normal((m, len(mine)))
        means.append(rules.log_ratio(s, w, z, e, rules.LIMITS["elasticity"]).mean(axis=1))
    x = np.concatenate(means).reshape(sets, WORLDS)
    low, high = np.quantile(x.std(axis=1, ddof=1), [0.025, 0.975])
    return float(np.sqrt(np.mean(x**2))), float(low), float(high)


def quietly(skus):
    """expected(), but a fault of numpy would print the shapes of its arrays, and with them a number of SKUs."""
    try:
        return expected(skus, SETS)
    except Exception as e:
        if "D-0329" in str(e):  # expected()'s own stop, which holds no number of SKUs
            raise
        raise SystemExit("the calculation stopped; nothing of the closed file is printed") from None


def answer(found: float, figures) -> dict:
    figure, low, high = figures
    within = bool(low <= found <= high)
    return {"dept": DEPT, "within": within, **({"expected": round(figure, 3)} if within else {})}


def main(argv) -> None:
    end = time.monotonic() + WAIT
    p = argparse.ArgumentParser(prog="python -m analysis.draw_spread", description="D-0581's calculation.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    p.add_argument("check", type=Path, help="the run folder of open_check.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    out = Path(out)
    code = {**fit.code_version(), "draw_spread": fit.sha256(__file__)}
    events = [json.loads(line) for line in (out.parents[1] / "harness" / "ledger" / "events.jsonl").read_text().splitlines()]
    runs = report.read([a.fit.name, a.check.name], a.fit.parent, events)
    file = a.fit / "blobs" / "parameters.json"
    try:  # the closed file is opened from here on
        report.need(set(runs) == {"fit", "check"} and runs["check"].program == "analysis.open_check" and Path(runs["check"].record["fit"]).name == a.fit.name
                    and fit.sha256(file) == runs["fit"].files["blobs/parameters.json"], "not a fit's run and the open check record on it, as the ledger has them")
        found = next(d for d in runs["check"].record["departments"] if d["dept"] == DEPT)
        report.need("drawn" in found and found["drawn"].get("sd_of_mean_log_r") is not None, "the check record has no found figure for the department")
        figures = quietly(json.loads(file.read_text())["fitted"]["skus"])
        record = answer(found["drawn"]["sd_of_mean_log_r"], figures)
        if not record["within"]:
            (out / "blobs").mkdir()
            fit.write(out / "blobs" / "spread.json", dict(zip(("expected", "low", "high"), figures, strict=True)))
        fit.write(out / "result.json", {"metrics": {"worlds": WORLDS}, "data_origin": runs["fit"].record["data_origin"], "code": code, "fit": fit.shown(a.fit),
                                        "sets": SETS, "seed": SEED, **record})
    finally:
        time.sleep(max(0.0, end - time.monotonic()))


if __name__ == "__main__":
    main(sys.argv[1:])
