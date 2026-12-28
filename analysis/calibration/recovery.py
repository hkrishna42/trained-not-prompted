"""Does the fit give back the true values of a simulated set? (T2.4a)

  uv run --locked --no-editable python -m analysis.calibration.recovery <folder> [--jobs N]

The folder holds a set that simulate.py wrote. This runs fit.py on it and judges the estimates against the set's true
values, by the tolerances that configs/calibration/simulated_sets.json gives the set. It refuses to start while that file
has uncommitted changes, so no tolerance can be younger than the run. The output goes to $HARNESS_RUN_DIR:
- result.json: the seed, the errors, and each check with its value, its limit and whether it holds;
- true_values.json: the set's note, with the seed and every true value;
- blobs/fit/: what fit.py wrote. Git ignores a blobs folder only where it lies directly in a run's folder.
A check that does not hold is a finding, not a fault of the program: the exit status is 0 and result.json says so. When
the fit selects another specification than the true one, a limit on something that then has no true value or no
estimate (an event effect of the other coding, say) does not hold either, and its value is null.

What each error is, beside the notes in the tolerances' file:
- "keep" is the fit that keeps suspect days, "primary" the one that drops them, "test_stores" the test stores' fit.
- level is the log level on the fit's reference day at that day's reference price. window_level is the log of expected
  demand at the middle of each window at the world's list price: with zero inflation the level plus ln(1 - zero share),
  since that is what the parameter file's standard error belongs to.
- zero_share's error is on the scale of a share, log_dispersion's on ln k's.
- elasticity also has median_abs_log_ratio, the median of |ln(estimate / truth)|.
- from_the_truth and log_elasticity come from the pooled fits made again (made_again).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit, logit

from analysis.calibration import fit, m5, model, rules
from analysis.calibration.simulate import CONFIG
from storegym.params import elasticity_source

FITS = {"keep": "keeps_suspect_days", "primary": "primary"}


class Truth:
    """A set's true values, by the names the fit gives its estimates."""

    def __init__(self, note: dict):
        self.set, self.values = note["set"], note["truth"]
        self.items = {x["item"]: x for x in self.values["items"]}
        self.item_stores = {(x["item"], x["store"]): x for x in self.values["item_stores"]}

    def level(self, item: str, store: str, day: int, cents: int) -> float:
        """The log level on a day (the first is 1) at a reference price."""
        x, sku = self.item_stores[item, store], self.items[item]
        rho = self.values["effects"][sku["dept"]].get("reference", 0.0)
        return x["level"] + x["trend"] * (day - 1) / 365.25 + rho * math.log(cents / sku["list_cents"])

    def effect(self, dept: str, column: str) -> float | None:
        """0 for a harmonic or a run-up that the true model leaves out; None for an event of the other coding."""
        e, spec, (kind, _, name) = self.values["effects"][dept], self.set["spec"], column.partition(" ")
        if kind in ("sin", "cos"):
            return e["season"][2 * int(name) - 2 + (kind == "cos")] if int(name) <= spec["harmonics"] else 0.0
        if kind == "run-up":
            return e.get("run_ups", e["events"]).get(name) if spec["leads"] else 0.0
        return {"weekday": lambda: e["weekday"][int(name)], "snap": lambda: e["snap"], "event": lambda: e["events"].get(name)}[kind]()

    def start(self, s: fit.Sample, p: model.Problem) -> np.ndarray:
        """The true values in the order of a fit's parameters. An effect without a true value starts at 0, and a zero share
        at one in a thousand or more."""
        rows, theta = [self.item_stores[x] for x in s.names()], np.zeros(p.size)
        value = {"level": [self.level(i, store, s.mid, int(s.reference[j, s.mid - 1])) for j, (i, store) in enumerate(s.names())],
                 "trend": [x["trend"] for x in rows], "log_k": [math.log(x["k"]) for x in rows], "logit_pi": logit([max(x["zero_share"], 0.001) for x in rows]),
                 "effects": [self.effect(s.dept, c) or 0.0 for c in s.data.columns], "reference": self.values["effects"][s.dept].get("reference", 0.0),
                 "elasticity": [self.items[i]["elasticity"] for i in s.items], "department": self.values["elasticity_mean"][s.dept]}
        for name, at in p.at.items():
            theta[at] = value[name]
        return theta


def compared(estimates, truth) -> dict:
    """estimates: (value, standard error) rows."""
    (value, se), truth = np.asarray(estimates, dtype=float).T, np.asarray(truth, dtype=float)
    error = value - truth
    z = error / se
    return {"n": len(truth), "mean_error": float(error.mean()), "median_abs_error": float(np.median(np.abs(error))), "max_abs_error": float(np.abs(error).max()),
            "coverage95": float((np.abs(z) <= rules.Z95).mean()), "rms_z": float(math.sqrt((z**2).mean())), "max_abs_z": float(np.abs(z).max())}


def of_fit(estimates: dict, truth: Truth, windows, list_cents: dict) -> dict:
    """The errors of one fit by group. estimates: by department, as estimates.json has them."""
    pairs = {g: [] for g in ("level", "window_level", "trend", "log_dispersion", "zero_share", "effects", "run_ups", "reference", "elasticity")}
    for dept, e in estimates.items():
        for x in e["item_stores"]:
            own = truth.item_stores[x["item"], x["store"]]
            pairs["level"].append((x["level"], truth.level(x["item"], x["store"], e["reference_day"], x["reference_cents"])))
            pairs["trend"].append((x["trend"], own["trend"]))
            pairs["log_dispersion"].append((x["log_k"], math.log(own["k"])))
            if "logit_pi" in x:
                share, se = expit(x["logit_pi"][0]), x["logit_pi"][1]
                pairs["zero_share"].append(((share, se * share * (1 - share)), own["zero_share"]))
        for x in e["window_levels"]:
            share = truth.item_stores[x["item"], x["store"]]["zero_share"]
            for demand, se, w, cents in zip(x["log_expected_demand"], x["se"], windows, list_cents[x["item"], x["store"]], strict=True):
                pairs["window_level"].append(((demand, se), truth.level(x["item"], x["store"], w["first_day"] + fit.MIDDLE, cents) + math.log(1 - share)))
        pairs["effects"] += [(pair, truth.effect(dept, c)) for c, pair in e["effects"].items()]
        pairs["run_ups"] += [(pair, truth.effect(dept, c)) for c, pair in e["effects"].items() if c.startswith("run-up ")]
        if "reference" in truth.values["effects"][dept]:
            pairs["reference"].append((e["reference"], truth.values["effects"][dept]["reference"]))
        pairs["elasticity"] += [(pair, truth.items[i]["elasticity"]) for i, pair in e.get("elasticity", {}).items()]
    out = {g: compared(*zip(*v, strict=True)) for g, v in pairs.items() if v and all(true is not None for _, true in v)}
    if pairs["elasticity"]:
        ratio = [rules.log_ratio_to(pair[0], beta) for pair, beta in pairs["elasticity"]]
        out["elasticity"]["median_abs_log_ratio"] = float(np.median(np.abs(ratio)))
    return out


def errors(folder, out) -> dict:
    """Every error of the fit whose files lie in `out`, made on the simulated set in `folder`."""
    read = lambda name: json.loads((Path(out) / f"{name}.json").read_text())
    note = json.loads((Path(folder) / m5.NOTE).read_text())
    truth, result, estimates, table, tests = Truth(note), read("result"), *(read(f"blobs/{name}") for name in ("estimates", "parameters", "test_store_parameters"))
    fitted, prices = table["fitted"], lambda t: {(x["item"], x["store"]): x["list_price_cents"] for x in t["item_stores"]}
    e = {name: of_fit(estimates[kind], truth, fitted["windows"], prices(fitted)) for name, kind in FITS.items()}
    e["test_stores"] = of_fit(tests["report"]["estimates"], truth, tests["windows"], prices(tests))
    both = [(d, x) for kind in FITS.values() for d, x in estimates[kind].items()]
    e["department_elasticity_max_abs_z"] = max(abs(x["department"][0] - truth.values["elasticity_mean"][d]) / x["department"][1] for d, x in both)
    e["between_item_sd_max_abs_error"] = max(abs(x["omega"] - truth.values["elasticity_sd"]) for _, x in both)
    band = table["classification_band"]
    e["source_agreement"] = float(np.mean([x["source"] == elasticity_source(truth.items[x["item"]]["elasticity"], x["s"], rules.band_of(x["shelf_class"], band)) for x in fitted["skus"]]))
    chosen = model.Spec(**result["selected"]["spec"])
    e["selected_specification"] = "the true one" if chosen == model.Spec(**truth.set["spec"]) else str(chosen)
    e["holdout_coverage"] = result["holdout_checks"]["coverage_by_pit"]
    return e | of_days(folder, truth, result, estimates)


def samples(folder, spec: model.Spec) -> list[fit.Sample]:
    """By department, the days of the train-and-dev stores up to the last dev day, as fit.run takes them."""
    files = m5.Files(folder, simulated=True)
    win, stores = m5.windows(files.T), m5.split_stores(files.states)
    panel = fit.panel_of(files, fit.choose(files, stores, win), stores["train_dev"], win["last_dev_day"], "recovery check")
    return [fit.Sample(panel, files.calendar, dept, spec, win["last_dev_day"]) for dept in sorted(set(panel.depts))]


def log_elasticities(s: fit.Sample, f: model.Fit, truth: Truth) -> dict:
    """ln|beta_i|, whose standard error is s_i (env_spec 5.2, step 1), and the true one, as `compared` takes them. "own" are
    the items whose own prices have at least half the weight in their estimate; the others rest on their "department". An
    estimate with the wrong sign has no logarithm and is left out."""
    out, e = {"own": [], "department": []}, fit.elasticities(f)
    for i, beta, se, weight in zip(s.items, e["beta"], e["s"], e["own_weight"], strict=True):
        if beta < 0:
            out["own" if weight >= 0.5 else "department"].append(((math.log(-beta), se), math.log(-truth.items[i]["elasticity"])))
    return out


def made_again(folder, out) -> dict:
    """What the files in `out` cannot tell, from the run's pooled fits made again:
    - from_the_truth: D-0312's sign of error. The same fits, started from the true values: by how much one ends higher than
      the reported fit, as the penalised log-likelihood at the reported omega, and how far from it, in standard errors.
    - log_elasticity: the errors of ln|beta_i| in s_i, by what the item's estimate rests on."""
    spec = model.Spec(**json.loads((Path(out) / "result.json").read_text())["selected"]["spec"])
    truth = Truth(json.loads((Path(folder) / m5.NOTE).read_text()))
    gains, differences, logs = [], [], {name: {"own": [], "department": []} for name in FITS}
    for s in samples(folder, spec):
        for name, kind in FITS.items():
            mask = s.mask(keep_suspect=kind == "keeps_suspect_days")
            p = model.Problem(s.data, mask, spec.zero_inflated)
            ours, other = (model.fit(s.data, mask, spec.zero_inflated, start=x) for x in (None, truth.start(s, p)))
            gains.append(p.value(other.theta, ours.omega) - p.value(ours.theta, ours.omega))
            differences.append(float(np.abs((other.theta - ours.theta) / np.sqrt(np.diag(ours.cov))).max()))
            for rests_on, pairs in log_elasticities(s, ours, truth).items():
                logs[name][rests_on] += pairs
    return {"from_the_truth": {"largest_gain": max(gains), "largest_difference": max(differences)},
            "log_elasticity": {name: {k: compared(*zip(*v, strict=True)) for k, v in parts.items() if v} for name, parts in logs.items()}}


def of_days(folder, truth: Truth, result: dict, estimates: dict) -> dict:
    """What became of the days that the set spoils: stockouts, and weeks priced outside 0.50 to 1.20."""
    files = m5.Files(folder, simulated=True)
    items, stores = [i for e in estimates["primary"].values() for i in e["elasticity"]], result["stores"]["train_dev"]
    last, out = m5.windows(files.T)["last_dev_day"], {}
    at = {(i, s): (a, b) for a, i in enumerate(items) for b, s in enumerate(stores)}
    week = files.calendar.week[:last]
    y, cents = (read(items, stores, 1, last, "recovery check") for read in (files.sales, files.prices))
    cents = cents[:, :, :week[-1] + 1]
    listed = cents[:, :, week] > 0
    odd = np.zeros(cents.shape, dtype=bool)
    for x in truth.values.get("odd_weeks", []):
        if (x["item"], x["store"]) in at:
            odd[at[x["item"], x["store"]]][[w for w in x["weeks"] if w <= week[-1]]] = True
    outside = (cents > 0) & ~rules.chargeable(cents, rules.reference_price(cents))
    kept = sum(e["days"] for e in estimates["keeps_suspect_days"].values())
    out["days_set_aside_are_the_odd_weeks"] = bool(np.array_equal(outside, odd) and kept == listed.sum() - (odd[:, :, week] & listed).sum())
    stockouts = [x for x in truth.values["stockouts"] if (x["item"], x["store"]) in at]
    if stockouts:
        flat = lambda a: a.reshape(-1, last)
        suspect = rules.suspect_days(flat(y), flat(listed), rules.mean_listed(flat(y), flat(listed))).reshape(y.shape)
        flags = np.concatenate([suspect[at[x["item"], x["store"]]][x["first_day"] - 1:x["first_day"] - 1 + x["days"]] for x in stockouts])
        out["stockout_days_flagged"] = float(flags.mean())
        hit = {(x["item"], x["store"]) for x in stockouts}
        median = lambda kind: np.median([abs(x["level"][0] - truth.level(x["item"], x["store"], e["reference_day"], x["reference_cents"]))
                                         for e in estimates[kind].values() for x in e["item_stores"] if (x["item"], x["store"]) in hit])
        out["primary_level_error_below_keep_where_stockouts"] = bool(median("primary") < median("keeps_suspect_days"))
    return out


def judge(values: dict, tolerances: dict, wrong: bool = False, path: str = "") -> list[dict]:
    """Each tolerance against the value it limits: "x_min" and "x_max" limit x from one side, a pair is a range, any
    other number is an upper limit, and a word or a truth value has to be met. A value that is missing stops the run,
    unless the specification is the wrong one."""
    checks = []
    for name, limit in tolerances.items():
        key = name.removesuffix("_min").removesuffix("_max")
        value = values.get(key) if wrong else values[key]
        if isinstance(limit, dict):
            checks += judge(value or {}, limit, wrong, f"{path}{name}.")
            continue
        if value is None:
            holds = False
        elif isinstance(limit, list):
            holds = limit[0] <= value <= limit[1]
        elif isinstance(limit, (bool, str)):
            holds = value == limit
        else:
            holds = value >= limit if name.endswith("_min") else value <= limit
        checks.append({"check": path + name, "value": value, "limit": limit, "holds": bool(holds)})
    return checks


def last_commit(path: Path) -> str:
    """The commit that last changed a file. Stops when the file has changes that are not committed."""
    git = lambda *a: subprocess.run(["git", *a, "--", path.name], cwd=path.parent, capture_output=True, text=True, check=True).stdout.strip()
    if git("status", "--porcelain"):
        sys.exit(f"{path} has uncommitted changes: tolerances are committed before a recovery run")
    return git("log", "-1", "--format=%H")


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.calibration.recovery", description="Fit a simulated set and judge the estimates against its true values.")
    p.add_argument("folder", type=Path, help="the folder that holds the simulated set")
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=4, help="processes")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    commit, code, config = last_commit(CONFIG), fit.code_version(), json.loads(CONFIG.read_text())  # as they are before the run
    note = json.loads((a.folder / m5.NOTE).read_text())
    name = note["name"]
    if config["sets"].get(name) != note["set"] or name not in config["tolerances"]:
        sys.exit(f"{a.folder} is not the set {name!r} of {CONFIG}, or that set has no tolerances")
    if changed := [f for f, digest in note["files"].items() if fit.sha256(a.folder / f) != digest]:
        sys.exit(f"{a.folder}: {changed} are not the files the note was written for")
    out = Path(out)
    fit.run(a.folder, fit.OPERATING, out / "blobs" / "fit", simulated=True, jobs=a.jobs)
    values = errors(a.folder, out / "blobs" / "fit") | made_again(a.folder, out / "blobs" / "fit")
    checks = judge(values, config["tolerances"][name], wrong=values["selected_specification"] != "the true one")
    result = {"metrics": {"checks": len(checks), "failed": sum(not c["holds"] for c in checks)}, "data_origin": "simulated", "set": name, "seed": note["set"]["seed"],
              "tolerances_commit": commit, "code": code, "checks": checks, "errors": values}
    for file, content in (("result", result), ("true_values", note)):
        (out / f"{file}.json").write_text(json.dumps(content, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
