"""One run of T2.4's program on simulated sales, for the tests that look at what it wrote: the 'small' set with more items
and with what D-0304 asks the fit to handle (calkit.CHANGES)."""
import json
import math
from pathlib import Path

import calkit
import numpy as np

from analysis.calibration import fit, m5, model, rules, simulate
from storegym import assign, params
from storegym.world import GRID

OPERATING = Path(__file__).resolve().parents[2] / "configs" / "params" / "operating_t25.json"
T, LAST_DEV = 980, 592  # protocol 3.3 at T = 980, by hand


def hide(folder, split):
    """Put '?' where the run may not look: every day of the reserve store, and every day after the last dev day in
    the train-and-dev stores. Code that parsed one of them would stop (protocol 3.5, L1, L2, L4)."""
    path = folder / "sales_train_evaluation.csv"
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines[1:], 1):
        cells = line.split(",")
        if cells[4] == split["reserve"]:
            cells[6:] = ["?"] * len(cells[6:])
        elif cells[4] in split["train_dev"]:
            cells[6 + LAST_DEV:] = ["?"] * len(cells[6 + LAST_DEV:])
        lines[i] = ",".join(cells)
    path.write_text("\n".join(lines) + "\n")


class Done:
    """What the run wrote, and the simulated files as the tests read them on their own."""

    def __init__(self, base):
        s = {**simulate.load_set("small"), **calkit.CHANGES, "items": {"FOODS_1": 24, "FOODS_2": 22, "OTHER_1": 1}}
        simulate.generate("small, with changes", s, base / "files")
        self.folder, self.out = base / "files", base / "out"
        self.files = m5.Files(self.folder, simulated=True)
        self.split = m5.split_stores(self.files.states)
        hide(self.folder, self.split)
        fit.run(self.folder, OPERATING, self.out, simulated=True, jobs=1)
        read = lambda name: json.loads((self.out / name).read_text())
        self.result, self.parameters, self.estimates = read("result.json"), read("parameters.json"), read("estimates.json")
        self.test_stores, self.fitted = read("test_store_parameters.json"), self.parameters["fitted"]
        self.skus = self.fitted["skus"]
        self.items = [x["item"] for x in self.skus]
        self.dept = np.array([x["dept"] for x in self.skus])
        self.week = self.files.week_of_day

    def prices(self, stores):
        """(price, reference price) in cents by item, store and day, on days 1 to T."""
        cents = self.files.prices(self.items, stores)
        return tuple(a[:, :, self.week[:T]] for a in (cents, rules.reference_price(cents)))


def world_log_mean(done, table, row, w, days):
    """The docstring's formula: a world's log mean at list price on the given days of the data (counted from 1)."""
    f, spec = done.files, model.Spec(**table["specification"])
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
    f, table, rows = done.files, done.fitted, params.load(done.out / "parameters.json")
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
