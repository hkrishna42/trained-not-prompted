"""One run of T2.4's program on simulated sales, for the tests that look at what it wrote: the 'small' set with more items
and with what D-0304 asks the fit to handle (calkit.CHANGES)."""
import json
import math
from pathlib import Path

import calkit
import numpy as np
import pytest

from analysis.calibration import fit, m5, model, rules, simulate
from storegym import assign, params
from storegym.world import GRID

OPERATING = Path(__file__).resolve().parents[2] / "configs" / "params" / "operating_t25.json"
MANY = {"FOODS_1": 24, "FOODS_2": 22, "OTHER_1": 1}
FEW = {"FOODS_1": 21, "FOODS_2": 11, "FOODS_3": 2, "OTHER_1": 1}  # listed early enough to be chosen: 5, 4 and 1
FLOOR = 1.0  # of the dispersions in the run on FEW, to have some below it
T, LAST_DEV = 980, 592  # protocol 3.3 at T = 980, by hand
EXTRA = {"purpose": "an extra read", "table": "sales", "items": 1, "rows": 1, "first_day": 2, "last_day": 3}


def hide(folder, split, calendar):
    """Put '?' where the run may not look: every sales value and price of the reserve store, and in the train-and-dev
    stores the sales after the last dev day and the prices of the weeks after its week. Code that parsed one of them
    would stop (protocol 3.5, L1, L2, L4)."""
    late = set(calendar.weeks[calendar.week[LAST_DEV - 1] + 1:])
    for name, store_at in (("sales_train_evaluation.csv", 4), ("sell_prices.csv", 0)):
        lines = (folder / name).read_text().splitlines()
        for i, line in enumerate(lines[1:], 1):
            cells = line.split(",")
            store, sales = cells[store_at], store_at == 4
            if store == split["reserve"]:
                first = 6 if sales else 3
            elif store in split["train_dev"]:
                first = 6 + LAST_DEV if sales else 3 if cells[2] in late else 4
            else:
                continue
            cells[first:] = ["?"] * len(cells[first:])
            lines[i] = ",".join(cells)
        (folder / name).write_text("\n".join(lines) + "\n")


def run_fit(folder, out, jobs):
    """T2.4's program, made to read one thing more than it needs (EXTRA), so that a list of the reads that were made can
    be told from a list of those that were planned; and with the code edited, for the record, once it has begun to read."""
    choose, version, edited = fit.choose, fit.code_version, []

    def begin(files, split, win):
        edited.append(True)
        files.sales([files.series[0][0]], split["train_dev"][:1], 2, 3, "an extra read")
        return choose(files, split, win)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(fit, "choose", begin)
        patch.setattr(fit, "code_version", lambda: version() | {"edited": bool(edited)})
        fit.run(folder, OPERATING, out, simulated=True, jobs=jobs)


def edited_by(patch, owner, name):
    """The code is another one as soon as owner.name is called: what fit.code_version gives says so."""
    run, code = getattr(owner, name), ["as it ran"]

    def edit(*a, **how):
        code[0] = "edited"
        return run(*a, **how)
    patch.setattr(owner, name, edit)
    patch.setattr(fit, "code_version", lambda: code[0])


def numbers(x) -> set:
    """Every number in a tree that is not round, so that two of them are equal by copy and not by chance."""
    if isinstance(x, (dict, list)):
        return set().union(*map(numbers, x.values() if isinstance(x, dict) else x))
    return {x} if isinstance(x, float) and x != round(x, 3) else set()


def groups(x) -> list[dict]:
    """Every table of a record that is about a number of items."""
    inner = x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()
    return [x] * (isinstance(x, dict) and isinstance(x.get("items"), int)) + [g for v in inner for g in groups(v)]


class Done:
    """What the run wrote, and the simulated files as the tests read them on their own. `items` is how many each department
    has; one that the 'small' set does not name gets the true values of FOODS_2."""

    def __init__(self, base, items=MANY):
        s = {**simulate.load_set("small"), **calkit.CHANGES, "items": items}
        for key in ("elasticity_mean", "weekday_scale", "snap", "season", "reference_effect"):
            s[key] = {d: s[key].get(d, s[key]["FOODS_2"]) for d in items}
        simulate.generate("small, with changes", s, base / "files")
        self.folder, self.out = base / "files", base / "out"
        self.files = m5.Files(self.folder, simulated=True)
        self.split = m5.split_stores(self.files.states)
        hide(self.folder, self.split, self.files.calendar)
        run_fit(self.folder, self.out, jobs=1)
        read = lambda name: json.loads((self.out / name).read_text())
        self.result, self.whole = read("result.json"), read("blobs/result_with_small_groups.json")
        self.parameters, self.estimates = read("blobs/parameters.json"), read("blobs/estimates.json")
        self.test_stores, self.sku_report, self.fitted = read("blobs/test_store_parameters.json"), read("blobs/skus.json"), self.parameters["fitted"]
        self.skus = self.fitted["skus"]
        self.items = [x["item"] for x in self.skus]
        self.dept = np.array([x["dept"] for x in self.skus])
        self.week = self.files.calendar.week

    def prices(self, kind):
        """(price, reference price) in cents by item, store and day: of the train_dev stores to the last dev day, of
        the test stores to day T."""
        last = {"train_dev": LAST_DEV, "test": T}[kind]
        cents = self.files.prices(self.items, self.split[kind], 1, last, "the tests")
        return tuple(a[:, :, self.week[:last]] for a in (cents, rules.reference_price(cents)))


def world_log_mean(done, table, row, w, days):
    """The docstring's formula: a world's log mean at list price on the given days of the data (counted from 1)."""
    f, spec = done.files.calendar, model.Spec(**table["specification"])
    e = next(g["effects"] for g in table["departments"] if g["dept"] == next(x["dept"] for x in done.skus if x["item"] == row["item"]))
    names, x = model.shared_columns(f.dates, f.events, f.snap[row["state"]], spec)
    out = []
    for day in days:
        date, t = f.dates[day - 1], day - table["windows"][w]["first_day"]
        angle = 2 * math.pi * date.timetuple().tm_yday / 365.25
        out.append(row["level"][w] + row["trend"] * (t - 89) / 365.25 + e["weekday"][date.weekday()] + e["snap"] * f.snap[row["state"]][day - 1]
                   + sum(a * math.sin(k * angle) + b * math.cos(k * angle) for k, (a, b) in enumerate(e["season"], 1))
                   + sum(v * x[day - 1, names.index(name)] for name, v in e["events"].items()))
    return np.array(out)


def world(done, store, w, r=None):
    """The nominal world of a train-and-dev store and window w, as the docstring of fit.py says to build it. r is the
    draw of each SKU's elasticity ratio (1 without it); levels are at their estimates."""
    f, table, rows = done.files.calendar, done.fitted, params.load(done.out / "blobs" / "parameters.json")
    window, n = table["windows"][w], len(done.items)
    first, r = window["first_day"], np.ones(n) if r is None else np.asarray(r)
    mine = [next(x for x in table["item_stores"] if (x["item"], x["store"]) == (i, store)) for i in done.items]
    band, depts = done.parameters["classification_band"], [g["dept"] for g in table["departments"]]
    classes, mu = [x["shelf_class"] for x in done.skus], [x["mu_bar"] for x in done.skus]
    spec, snap = model.Spec(**table["specification"]), f.snap[mine[0]["state"]]
    names, x = model.shared_columns(f.dates, f.events, snap, spec)
    columns = [names.index(k) for k in table["departments"][0]["effects"]["events"]]
    shown = np.arange(first - 1, first - 1 + 180 + 14)
    cost = [rules.unit_cost_cents(m["list_price_cents"][w], s, rules.band_of(s["shelf_class"], band)) for m, s in zip(mine, done.skus, strict=True)]
    a = params.assign_params(rows)
    return {"family": window["split"], "world_id": f"{store}, window {w}", "base_world_id": None, "world_key": 1 + w, "N": n, "T": 180, "W": 28, "H": 28, "F": 14,
            "age_bins": 61, "pipeline_bins": 12, "start_date": window["start_date"], "season_k": spec.harmonics, "n_dept": len(depts),
            "price_grid": list(GRID), "q_max": 10**9, "lambda_max": 8.0, "holding_rate": 0.25, "order_fee": 0.25, "lost_sale_penalty": 0.0,
            "disposal_rate": 0.0, "terminal_value": 1.0, "picking_share": 0.0, "pricing_regime": "free", "d_cap": 21, "n_min": 2, "j_init": 3,
            "calendar": {"events": x[shown][:, columns].astype(int).tolist(), "snap": snap[shown].tolist()}, "shift": None, "variants": [],
            "skus": {"dept": [depts.index(s["dept"]) for s in done.skus], "list_price": [m["list_price_cents"][w] / 100 for m in mine],
                     "unit_cost": [c / 100 for c in cost], "case_pack": assign.case_packs(mu, classes, a).tolist(),
                     "lead_time": assign.book_lead_times(classes, a).tolist(), "shelf_life": assign.shelf_lives(mu, classes, a).tolist(),
                     "price_range": [table["departments"][depts.index(s["dept"])]["price_range"] for s in done.skus],
                     "log_base": np.column_stack([world_log_mean(done, table, m, w, range(first - 28, first + 180)) for m in mine]).tolist(),
                     "elasticity": [-s["b_hat"] * x for s, x in zip(done.skus, r, strict=True)], "dispersion": [m["k"] for m in mine],
                     "zero_share": [m["zero_share"] for m in mine], "source": [s["source"] for s in done.skus], "draw_r": r.tolist()}}
