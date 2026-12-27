"""The generator of simulated sales: M5's layout, the marker, repeatable bytes, and counts that follow 5.1's model
at the true values its note records. The 'small' set of configs/calibration/simulated_sets.json is used throughout."""
import hashlib
import json

import numpy as np
import pytest

from analysis.calibration import m5, simulate


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    out = tmp_path_factory.mktemp("sets") / "small"
    note = simulate.generate("small", simulate.load_set("small"), out)
    return out, note


def test_files_read_as_simulated_and_are_refused_as_m5s(small):
    out, _ = small
    d = m5.Files(out, simulated=True)
    assert d.T == 980 and len(d.dates) == 1008 and len(d.series) == 15 * 5
    assert {s[1:3] for s in d.series} == {("FOODS_1", "FOODS"), ("FOODS_2", "FOODS"), ("OTHER_1", "OTHER")}
    with pytest.raises(ValueError, match="simulated"):
        m5.Files(out, simulated=False)


def test_note_holds_the_seed_the_true_values_and_the_files_hashes(small):
    out, note = small
    on_disk = json.loads((out / "SIMULATED.json").read_text())
    assert on_disk == note and note["origin"] == "simulated" and note["set"]["seed"] == 20261226
    for name in ("calendar.csv", "sales_train_evaluation.csv", "sell_prices.csv"):
        assert note["files"][name] == hashlib.sha256((out / name).read_bytes()).hexdigest()
    t = note["truth"]
    assert len(t["items"]) == 15 and len(t["item_stores"]) == 75 and set(t["effects"]) == {"FOODS_1", "FOODS_2", "OTHER_1"}


def test_the_same_seed_writes_the_same_bytes_and_another_seed_does_not(small, tmp_path):
    _, note = small
    s = simulate.load_set("small")
    again = simulate.generate("small", s, tmp_path / "again")
    other = simulate.generate("small", {**s, "seed": 1}, tmp_path / "other")
    assert again["files"] == note["files"] and other["files"]["sales_train_evaluation.csv"] != note["files"]["sales_train_evaluation.csv"]


def test_unlisted_days_have_no_price_and_no_sales(small):
    out, note = small
    d = m5.Files(out, simulated=True)
    items, stores = sorted({s[0] for s in d.series}), sorted(d.states)
    sales, cents = d.sales(items, stores, d.T, "test"), d.prices(items, stores)
    listed = cents[:, :, d.week_of_day[:d.T]] > 0
    assert sales[~listed].sum() == 0 and 0 < (~listed).sum() < listed.sum()
    first_week = [int(np.flatnonzero(cents[i, 0])[0]) for i in range(len(items))]
    assert sum(w > 11 for w in first_week) == note["set"]["late_items"]  # the others are listed by day 84
    for r in note["truth"]["stockouts"]:
        i, s = items.index(r["item"]), stores.index(r["store"])
        assert sales[i, s, r["first_day"] - 1:r["first_day"] - 1 + r["days"]].sum() == 0
    assert note["truth"]["stockouts"]


def test_counts_have_the_models_mean_at_the_true_values(small):
    """By item-store and by calendar feature, total sales lie within sampling error of the total 5.1 expects.
    The expectation is written out here from the note, with none of the generator's or the fit's code."""
    out, note = small
    d, t = m5.Files(out, simulated=True), note["truth"]
    items, stores = [x["item"] for x in t["items"]], sorted(d.states)
    sales, cents = d.sales(items, stores, d.T, "test"), d.prices(items, stores)
    regular = np.array([x["list_cents"] for x in t["items"]])
    leads = note["set"]["spec"]["leads"]
    total = {}
    for r in t["item_stores"]:
        i, s = items.index(r["item"]), stores.index(r["store"])
        eff, beta = t["effects"][t["items"][i]["dept"]], t["items"][i]["elasticity"]
        out_days = {q for o in t["stockouts"] if (o["item"], o["store"]) == (r["item"], r["store"])
                    for q in range(o["first_day"], o["first_day"] + o["days"])}
        for day in range(1, d.T + 1):
            price = cents[i, s, d.week_of_day[day - 1]]
            if not price or day in out_days:
                continue
            date = d.dates[day - 1]
            doy, near = date.timetuple().tm_yday, {ty for q in range(day - 1, day + leads) for _, ty in d.events[q]}
            snap = d.snap[d.states[r["store"]]][day - 1]
            angle = 2 * np.pi * doy / 365.25
            log_mean = (r["level"] + r["trend"] * (day - 1) / 365.25 + eff["weekday"][date.weekday()] + eff["snap"] * snap
                        + eff["season"][0] * np.sin(angle) + eff["season"][1] * np.cos(angle) + sum(eff["events"][e] for e in near))
            mean = np.exp(log_mean) * min((price / regular[i]) ** beta, 8)
            row = (sales[i, s, day - 1] - mean, mean + mean**2 / r["k"])
            keys = [("item-store", i, s), ("weekday", date.weekday()), ("snap", snap), ("sale", price < regular[i]), *(("event", e) for e in near)]
            for key in keys:
                a = total.setdefault(key, [0.0, 0.0])
                a[0], a[1] = a[0] + row[0], a[1] + row[1]
    z = np.array([a / np.sqrt(v) for a, v in total.values()])
    assert len(z) == 75 + 7 + 2 + 2 + 4
    assert np.abs(z).max() < 4.2 and 0.75 < z.std() < 1.25  # 90 standard normal values


def test_price_rows_can_be_set_exactly(tmp_path):
    s = {**simulate.load_set("small"), "price_rows": 8000}
    simulate.generate("small", s, tmp_path / "x")
    assert len((tmp_path / "x" / "sell_prices.csv").read_text().splitlines()) == 8001
    d = m5.Files(tmp_path / "x", simulated=True)
    items = sorted({x[0] for x in d.series})
    whole = (d.prices(items, sorted(d.states)) > 0).all(axis=(1, 2))
    assert whole.sum() >= 7  # half of the items are listed everywhere from the first week, so the item rule has some to pick


def test_sizes_of_the_full_set_are_t21s_counts():
    s = simulate.load_set("full-size")
    assert (sum(s["items"].values()), sum(s["stores"].values()), len(s["stores"]), len(s["items"])) == (3049, 10, 3, 7)
    assert (s["days"], s["calendar_days"], s["price_rows"]) == (1941, 1969, 6841121)
