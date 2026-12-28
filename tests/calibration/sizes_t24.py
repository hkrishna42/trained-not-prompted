"""How far a fitted dispersion can be trusted, by how much an item-store sells (T2.4): simulated sets only, whose true values are known.
Not a test module: pytest does not collect it. No fit is made here and nothing is set by it.

    ./h run exec ... --inputs <the runs> -- uv run --locked --no-editable python -m tests.calibration.sizes_t24 <run folder>...

Each folder is a recovery run, which holds its set's true values, or the fit on the set full-size. That set is not kept, so its true
values are drawn again from its seed. They have a generator of their own (simulate.generate), so no sale is needed for them.
$HARNESS_RUN_DIR/result.json gives for each set the quantiles of the true and the fitted sizes. For each count family it gives, over
its sets and by the expected units a day that the fit has at list price in the middle of the dev window, the mean and the root mean
square of ln(fitted size / true size), of k and of the plain size with the same variance (analysis/fitted_dispersions.py).
"""
import argparse
import datetime as dt
import json
import os
import tempfile
from itertools import pairwise
from pathlib import Path

import numpy as np

from analysis.calibration import fit, simulate
from analysis.fitted_dispersions import plain_size

UNITS = (0, 0.5, 1, 2, 4, np.inf)  # chosen after a first look at two of these sets, unregistered; any others would do


def drawn_again(name: str) -> dict:
    """simulate.generate's true values of a set, without its prices and sales. The days enter no draw, so seven will do."""
    s = simulate.load_set(name)
    rng, change_rng = (np.random.default_rng(np.random.SeedSequence([s["seed"], k])) for k in (0, 3))
    dates = [dt.date.fromisoformat(s["start_date"]) + dt.timedelta(days=i) for i in range(s["calendar_days"])]
    stores = [(f"{simulate.MARK}{state}_{i + 1}", state) for state, n in s["stores"].items() for i in range(n)]
    items = [(f"{dept}_{i + 1:03d}", dept) for dept, n in s["items"].items() for i in range(n)]
    with tempfile.TemporaryDirectory() as folder:
        events, snap = simulate._calendar(s, dates, Path(folder))
    return simulate._truth(s, rng, change_rng, items, stores, dates[:7], events, snap)[0]


def pairs(truth: dict, fitted: dict) -> dict:
    """The true and the fitted k and plain size of each fitted item-store, and its expected units a day."""
    true = {(x["item"], x["store"]): x for x in truth["item_stores"]}
    rows = [(true[x["item"], x["store"]], x) for x in fitted["item_stores"]]
    k, pi = (np.array([[a[key], b[key]] for a, b in rows]).T for key in ("k", "zero_share"))
    return {"k": k, "plain": plain_size(k, pi), "units": np.exp([b["level"][-1] for _, b in rows]) * (1 - pi[1])}


def errors(k, plain, units) -> dict:
    out = {}
    for lo, hi in pairwise(UNITS):
        mine = (units >= lo) & (units < hi)
        ln = {name: np.log(x[1] / x[0])[mine] for name, x in (("k", k), ("plain", plain))}
        out[f"{lo} or more" if hi == np.inf else f"{lo} to {hi}"] = {
            "item_stores": int(mine.sum()), **({name: {"mean_error": e.mean(), "rms_error": np.sqrt((e**2).mean())} for name, e in ln.items()} if mine.any() else {})}
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="How far a fitted dispersion can be trusted, on simulated sets.")
    p.add_argument("runs", nargs="+", type=Path, help="the folders of recovery runs, and that of the fit on full-size")
    a = p.parse_args()
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, sets, families = fit.code_version(), {}, {}
    for run in a.runs:
        recovery = run / "true_values.json"
        file = run / ("blobs/fit/blobs" if recovery.exists() else "blobs") / "parameters.json"
        table = json.loads(file.read_text())
        if table["data_origin"] != fit.ORIGIN[True]:
            raise ValueError(f"{file}: not a fit of simulated sales")
        name = json.loads((run / "result.json").read_text()).get("set", "full-size")
        x = pairs(json.loads(recovery.read_text())["truth"] if recovery.exists() else drawn_again(name), table["fitted"])
        quantiles = lambda v: {key: fit.summary(row) for key, row in zip(("true", "fitted"), v, strict=True)}
        sets[name] = {"run": run.name, "parameters_sha256": fit.sha256(file), "k": quantiles(x["k"]), "plain": quantiles(x["plain"])}
        families.setdefault("zero-inflated" if table["fitted"]["specification"]["zero_inflated"] else "negative binomial", []).append(x)
    pooled = {family: errors(*(np.concatenate([x[key] for x in each], axis=-1) for key in ("k", "plain", "units"))) for family, each in families.items()}
    fit.write(Path(out) / "result.json", {"metrics": {"sets": len(sets)}, "data_origin": fit.ORIGIN[True], "code": code, "sets": sets, "by_units_a_day": pooled})


if __name__ == "__main__":
    main()
