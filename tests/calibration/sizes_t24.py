"""How far a fitted dispersion can be trusted, by how much an item-store sells (T2.4): simulated sets only, whose true values are known.
Not a test module: pytest does not collect it. No fit is made here and nothing is set by it.

    ./h run exec ... --inputs <the runs> -- uv run --locked --no-editable python -m tests.calibration.sizes_t24 <run folder>... \
        --written <the run that wrote the set full-size>

Each folder is a recovery run or one of erratic_t24.py or gaps_t24.py, which hold their set's true values, or the fit on the set full-size. That set is
not kept, so its true values are drawn again from its seed. They have a generator of their own (simulate.generate), so no sale is needed
for them; its number of stockouts is in the record of the run that wrote it.
$HARNESS_RUN_DIR/result.json gives for each set the quantiles of the true and the fitted sizes, its stockouts, and how many item-stores
have a plain size of 0.5 or less. By the expected units a day that the fit has at list price in the middle of the dev window it gives the
mean, its standard error and the root mean square of ln(fitted size / true size), of k and of the plain size with the same variance
(analysis/fitted_dispersions.py): with the suspect days dropped, as in the fit that the worlds take, and for the same item-stores with
them kept (env_spec 5.3, item 2). They stand for each set, and pooled for each count family but for the sets of very erratic sellers and
those of gaps_t24.py.
For D-0477 and event 4376 it also gives each set's share of flagged days, and for a set with a note the share of these that lie in a gap,
and in both fits the errors of the elasticities, the plain size and expected demand, the departments' price responses, the SKUs of each
source and the median s_i.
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

from analysis.calibration import fit, m5, recovery, rules, simulate
from analysis.erratic_short_life import ERRATIC
from analysis.fitted_dispersions import FITS, plain_size
from storegym.params import elasticity_source
from tests.calibration import gaps_t24

UNITS = (0, 0.5, 1, 2, 4, np.inf)  # chosen after a first look at three of these sets, unregistered; they set nothing
WITH_GAPS = json.loads(gaps_t24.SETS.read_text())["sets"]
SETS_APART = {*json.loads(Path(__file__).with_name("erratic_sets_t24.json").read_text())["sets"], *WITH_GAPS}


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


def of_errors(e, item) -> dict:
    return {"mean_error": e.mean(), "standard_error": standard_error(e, item), "rms_error": np.sqrt((e**2).mean())}


def of_elasticities(fitted: dict, true: dict) -> dict:
    """The errors by item. A fitted elasticity of 0 or more has no logarithm, so only the plain ones are over all SKUs (event 4367, 2a)."""
    item, b, t = np.array([*fitted]), np.array([*fitted.values()]), np.array([true[i] for i in fitted])
    return {name: {"n": int(mine.sum()), **(of_errors(e, item[mine]) if mine.any() else {})} for name, mine in (("fitted_minus_true", b < np.inf), ("log_of_fitted_over_true", b < 0))
            for e in [np.log(b[mine] / t[mine]) if name.startswith("log") else b - t]}


def of_prices(note: dict, table: dict, estimates: dict, counts: dict, x: dict) -> dict:
    """Both fits beside the truth. table, estimates: the fit's closed files. counts: its open source counts. x: pairs() of both fits."""
    truth, fitted = recovery.Truth(note), table["fitted"]
    source = lambda i, shelf: elasticity_source(truth.items[i]["elasticity"], 0.0, rules.band_of(shelf, table["classification_band"]))
    cents, of = {(y["item"], y["store"]): y["list_price_cents"] for y in fitted["item_stores"]}, {y["item"]: source(y["item"], y["shelf_class"]) for y in fitted["skus"]}
    departments, true = truth.values["effects"], {i: truth.items[i]["elasticity"] for i in of}
    out = {"the truth": {"departments": {d: {"beta_d": truth.values["elasticity_mean"][d], "rho": departments[d].get("reference")} for d in estimates["primary"]},
                         "sources": {s: [*of.values()].count(s) for s in fit.SOURCES}}}
    for how, kind in FITS.items():
        depts = estimates[kind].values()
        beta = {i: pair for e in depts for i, pair in e["elasticity"].items()}
        item, demand = zip(*((y["item"], got - truth.level(y["item"], y["store"], w["first_day"] + fit.MIDDLE, c) - np.log(1 - truth.item_stores[y["item"], y["store"]]["zero_share"]))
                             for e in depts for y in e["window_levels"] for got, w, c in zip(y["log_expected_demand"], fitted["windows"], cents[y["item"], y["store"]], strict=True)), strict=True)
        size = x[how]["plain"]
        out[how] = {"elasticity": of_elasticities({i: b for i, (b, _) in beta.items()}, true), "median_s": np.median([se / abs(b) if b else np.inf for b, se in beta.values()]),
                    "departments": {d: {"beta_d": e["department"][0], "rho": e["reference"][0]} for d, e in estimates[kind].items()}, "sources": {s: counts[kind][s] for s in fit.SOURCES},
                    "plain_size": {"n": size.shape[1], **of_errors(np.log(size[1] / size[0]), x[how]["item"])}, "expected_demand": {"n": len(demand), **of_errors(np.array(demand), np.array(item))}}
    return out


def in_a_gap(note: dict) -> float:
    """The share of the flagged days of a set that lie in one of its stockouts. The set is written once more, from its note."""
    if not note["truth"]["stockouts"]:
        return 0.0
    with tempfile.TemporaryDirectory() as folder:
        if simulate.generate(note["name"], note["set"], folder)["files"] != note["files"]:
            raise ValueError(f"{note['name']}: its note gives another set than the one that was fitted")
        return gaps_t24.flagged(m5.Files(folder, simulated=True), note["truth"]["stockouts"])["share_of_these_in_a_gap"]


def shared_skus(betas: dict) -> dict:
    """Of the two sets with gaps: how many SKUs their fits share, and if not all, the errors over these. betas: {set: {fit: {item: (fitted, true)}}}."""
    both = set.intersection(*({*x} for each in betas.values() for x in each.values()))
    out = {"skus": len(both)}
    if any({*x} != both for each in betas.values() for x in each.values()):
        out["elasticity_over_these"] = {name: {how: of_elasticities({i: x[i][0] for i in x if i in both}, {i: x[i][1] for i in both}) for how, x in each.items()} for name, each in betas.items()}
    return out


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
            "item_stores": int(mine.sum()), **({name: of_errors(e, item[mine]) for name, e in ln.items()} if mine.any() else {})}
    return out


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="How far a fitted dispersion can be trusted, on simulated sets.")
    p.add_argument("runs", nargs="+", type=Path, help="the folders of recovery runs and of those of erratic_t24.py and gaps_t24.py, and that of the fit on full-size")
    p.add_argument("--written", type=Path, help="the folder of the run that wrote the set full-size")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, sets, families, betas = fit.code_version(), {}, {}, {}
    for run in a.runs:
        true_values = run / "true_values.json"
        file = run / ("blobs/fit/blobs" if true_values.exists() else "blobs") / "parameters.json"
        table, estimates = (json.loads(f.read_text()) for f in (file, file.with_name("estimates.json")))
        if table["data_origin"] != fit.ORIGIN[True]:
            raise ValueError(f"{file}: not a fit of simulated sales")
        record, rows = json.loads((run / "result.json").read_text()), table["fitted"]["item_stores"]
        if record["code"]["tree"] != code["tree"]:
            raise ValueError(f"{run}: made with other fitting code than this checkout's")
        name, note = record.get("set", "full-size"), json.loads(true_values.read_text()) if true_values.exists() else None
        truth, open_record = note["truth"] if note else drawn_again(name), json.loads((file.parents[1] / "result.json").read_text())
        units = {(x["item"], x["store"]): np.exp(x["level"][-1]) * (1 - x["zero_share"]) for x in rows}
        x = {"suspect days dropped": pairs(name, truth, rows, units), "suspect days kept": pairs(name, truth, kept(estimates), units)}
        quantiles = lambda v: {key: fit.summary(row) for key, row in zip(("true", "fitted"), v, strict=True)}
        few = lambda sizes: int((sizes <= ERRATIC).sum())
        family = "zero-inflated" if table["fitted"]["specification"]["zero_inflated"] else "negative binomial"
        sets[name] = {"run": run.name, "parameters_sha256": fit.sha256(file), "family": family, "stockouts": len(truth["stockouts"]) if note else written(a.written, record), "item_stores": len(rows),
                      "share_of_listed_days_flagged": open_record["days"]["suspect"]["share"],
                      "plain_size_of_0.5_or_less": {"true": few(x["suspect days dropped"]["plain"][0]), **{how: few(v["plain"][1]) for how, v in x.items()}},
                      **{size: quantiles(x["suspect days dropped"][size]) for size in ("k", "plain")}, "by_units_a_day": {how: errors(**v) for how, v in x.items()}}
        if note:
            sets[name] |= {"share_of_these_in_a_gap": record["share_of_these_in_a_gap"] if name in WITH_GAPS else in_a_gap(note), "price": of_prices(note, table, estimates, open_record["source_counts"], x)}
        if name in WITH_GAPS:
            sets[name]["gaps"] = record["placed"] | {"gaps_per_series": record["gaps_per_series"]}
            true = {y["item"]: y["elasticity"] for y in truth["items"]}
            betas[name] = {how: {i: (pair[0], true[i]) for e in estimates[kind].values() for i, pair in e["elasticity"].items()} for how, kind in FITS.items()}
        if name not in SETS_APART:
            families.setdefault(family, []).append(x)
    pooled = {family: {how: errors(**{key: np.concatenate([x[how][key] for x in each], axis=-1) for key in each[0][how]}) for how in each[0]} for family, each in families.items()}
    fit.write(Path(out) / "result.json", {"metrics": {"sets": len(sets)}, "data_origin": fit.ORIGIN[True], "code": code, "sets": sets, "by_units_a_day": pooled,
                                          **({"skus_in_both_sets_with_gaps": shared_skus(betas)} if betas.keys() == WITH_GAPS.keys() else {})})


if __name__ == "__main__":
    main()
