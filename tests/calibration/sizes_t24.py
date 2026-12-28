"""How far a fitted dispersion can be trusted, by how much an item-store sells (T2.4): simulated sets only, whose true values are known.
Not a test module: pytest does not collect it. No fit is made here and nothing is set by it.

    ./h run exec ... --inputs <the runs> -- uv run --locked --no-editable python -m tests.calibration.sizes_t24 <run folder>... \
        --written <the run that wrote the set full-size>

Each folder is a recovery run or one of erratic_t24.py, which hold their set's true values, or the fit on the set full-size. That set is
not kept, so its true values are drawn again from its seed. They have a generator of their own (simulate.generate), so no sale is needed
for them; its number of stockouts is in the record of the run that wrote it.
$HARNESS_RUN_DIR/result.json gives for each set the quantiles of the true and the fitted sizes, its stockouts, and how many item-stores
have a plain size of 0.5 or less. By the expected units a day that the fit has at list price in the middle of the dev window it gives the
mean, its standard error and the root mean square of ln(fitted size / true size), of k and of the plain size with the same variance
(analysis/fitted_dispersions.py): with the suspect days dropped, as in the fit that the worlds take, and for the same item-stores with
them kept (env_spec 5.3, item 2). They stand for each set, and pooled for each count family but for the sets of very erratic sellers.
"""
import argparse
import datetime as dt
import json
import os
import tempfile
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.special import expit

from analysis.calibration import fit, m5, simulate
from analysis.erratic_short_life import ERRATIC
from analysis.fitted_dispersions import plain_size

UNITS = (0, 0.5, 1, 2, 4, np.inf)  # chosen after a first look at three of these sets, unregistered; they set nothing
SETS_APART = json.loads(Path(__file__).with_name("erratic_sets_t24.json").read_text())["sets"]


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


def kept(estimates: dict) -> list[dict]:
    """The item-stores' sizes and zero shares in the fit that keeps suspect days."""
    return [{"item": x["item"], "store": x["store"], "k": np.exp(x["log_k"][0]), "zero_share": expit(x["logit_pi"][0]) if "logit_pi" in x else 0.0}
            for dept in estimates["keeps_suspect_days"].values() for x in dept["item_stores"]]


def pairs(name: str, truth: dict, rows: list[dict], units: dict) -> dict:
    """The true and the fitted k and plain size of each fitted item-store of a set, its expected units a day, and its item."""
    true = {(x["item"], x["store"]): x for x in truth["item_stores"]}
    both = [(true[x["item"], x["store"]], x) for x in rows]
    k, pi = (np.array([[a[key], b[key]] for a, b in both]).T for key in ("k", "zero_share"))
    return {"k": k, "plain": plain_size(k, pi), "units": np.array([units[x["item"], x["store"]] for x in rows]), "item": np.array([f"{name} {x['item']}" for x in rows])}


def standard_error(e, item) -> float | None:
    """Of the mean of e, with an item's stores as one cluster: they share its elasticity and sell about as much. None for one item."""
    sums = np.bincount(np.unique(item, return_inverse=True)[1], e - e.mean())
    return float(np.sqrt(len(sums) / (len(sums) - 1) * (sums**2).sum()) / len(e)) if len(sums) > 1 else None


def written(run: Path, fitted: dict) -> int:
    """The stockouts of the set that simulate.py wrote in this run, if it is the one that the fit of this record read."""
    record = json.loads((run / "result.json").read_text())
    if any(record["files"][name] != fitted["inputs"]["sha256"][name] for name in (m5.CALENDAR, m5.SALES, m5.PRICES)):
        raise ValueError(f"{run}: wrote another set than the one that the fit read")
    return record["metrics"]["stockouts"]


def errors(k, plain, units, item) -> dict:
    out = {}
    for lo, hi in pairwise(UNITS):
        mine = (units >= lo) & (units < hi)
        ln = {name: np.log(x[1] / x[0])[mine] for name, x in (("k", k), ("plain", plain))}
        out[f"{lo} or more" if hi == np.inf else f"{lo} to {hi}"] = {
            "item_stores": int(mine.sum()), **({name: {"mean_error": e.mean(), "standard_error": standard_error(e, item[mine]), "rms_error": np.sqrt((e**2).mean())} for name, e in ln.items()} if mine.any() else {})}
    return out


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="How far a fitted dispersion can be trusted, on simulated sets.")
    p.add_argument("runs", nargs="+", type=Path, help="the folders of recovery runs and of erratic_t24.py's, and that of the fit on full-size")
    p.add_argument("--written", type=Path, help="the folder of the run that wrote the set full-size")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, sets, families = fit.code_version(), {}, {}
    for run in a.runs:
        recovery = run / "true_values.json"
        file = run / ("blobs/fit/blobs" if recovery.exists() else "blobs") / "parameters.json"
        table, estimates = (json.loads(f.read_text()) for f in (file, file.with_name("estimates.json")))
        if table["data_origin"] != fit.ORIGIN[True]:
            raise ValueError(f"{file}: not a fit of simulated sales")
        record, rows = json.loads((run / "result.json").read_text()), table["fitted"]["item_stores"]
        name = record.get("set", "full-size")
        truth = json.loads(recovery.read_text())["truth"] if recovery.exists() else drawn_again(name)
        units = {(x["item"], x["store"]): np.exp(x["level"][-1]) * (1 - x["zero_share"]) for x in rows}
        x = {"suspect days dropped": pairs(name, truth, rows, units), "suspect days kept": pairs(name, truth, kept(estimates), units)}
        quantiles = lambda v: {key: fit.summary(row) for key, row in zip(("true", "fitted"), v, strict=True)}
        few = lambda sizes: int((sizes <= ERRATIC).sum())
        family = "zero-inflated" if table["fitted"]["specification"]["zero_inflated"] else "negative binomial"
        sets[name] = {"run": run.name, "parameters_sha256": fit.sha256(file), "family": family, "stockouts": len(truth["stockouts"]) if recovery.exists() else written(a.written, record), "item_stores": len(rows),
                      "plain_size_of_0.5_or_less": {"true": few(x["suspect days dropped"]["plain"][0]), **{how: few(v["plain"][1]) for how, v in x.items()}},
                      **{size: quantiles(x["suspect days dropped"][size]) for size in ("k", "plain")}, "by_units_a_day": {how: errors(**v) for how, v in x.items()}}
        if name not in SETS_APART:
            families.setdefault(family, []).append(x)
    pooled = {family: {how: errors(**{key: np.concatenate([x[how][key] for x in each], axis=-1) for key in each[0][how]}) for how in each[0]} for family, each in families.items()}
    fit.write(Path(out) / "result.json", {"metrics": {"sets": len(sets)}, "data_origin": fit.ORIGIN[True], "code": code, "sets": sets, "by_units_a_day": pooled})


if __name__ == "__main__":
    main()
