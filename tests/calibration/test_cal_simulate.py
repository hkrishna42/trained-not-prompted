"""The generator of simulated sales: M5's layout, the marker, repeatable bytes, and counts that follow 5.1's model
at the true values its note records. The 'small' set of configs/calibration/simulated_sets.json is used throughout,
as it stands and with D-0304's price changes, run-ups and odd weeks added (calkit.CHANGES)."""
import hashlib
import json
from collections import Counter

import calkit
import numpy as np
import pytest

from analysis.calibration import m5, rules, simulate


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    out = tmp_path_factory.mktemp("sets") / "small"
    note = simulate.generate("small", simulate.load_set("small"), out)
    return out, note


@pytest.fixture(scope="module")
def changing(tmp_path_factory):
    out = tmp_path_factory.mktemp("sets") / "changing"
    note = simulate.generate("small, with changes", {**simulate.load_set("small"), **calkit.CHANGES}, out)
    return out, note


def test_files_read_as_simulated_and_are_refused_as_m5s(small):
    out, _ = small
    d = m5.Files(out, simulated=True)
    assert d.T == 980 and len(d.calendar.dates) == 1008 and len(d.series) == 15 * 5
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


def test_a_set_committed_before_d0304_still_gives_the_same_files(small):
    """The hashes are those of the generator at commit 4583778: the additions of D-0304 changed no set that was there."""
    assert {k: v[:16] for k, v in small[1]["files"].items()} == {
        "calendar.csv": "fcd29b039958a48c", "sales_train_evaluation.csv": "e79b7a3e846e3645", "sell_prices.csv": "3591e6067c86fc83"}


def test_the_sets_file_is_hashed_before_the_set_is_written(tmp_path, monkeypatch):
    """The record of a set names the file as it was when the set was read from it."""
    config = tmp_path / "sets.json"
    config.write_text(simulate.CONFIG.read_text())
    then, generate = simulate.sha256(config), simulate.generate

    def edit(*a):
        config.write_text(config.read_text() + " ")
        return generate(*a)
    monkeypatch.setattr(simulate, "CONFIG", config)
    monkeypatch.setattr(simulate, "generate", edit)
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    simulate.main(["small", str(tmp_path / "small")])
    assert json.loads((tmp_path / "result.json").read_text())["config_sha256"] == then != simulate.sha256(config)


def test_unlisted_days_have_no_price_and_no_sales(small):
    out, note = small
    d = m5.Files(out, simulated=True)
    items, stores = sorted({s[0] for s in d.series}), sorted(d.states)
    sales, cents = (read(items, stores, 1, d.T, "test") for read in (d.sales, d.prices))
    listed = cents[:, :, d.calendar.week[:d.T]] > 0
    assert sales[~listed].sum() == 0 and 0 < (~listed).sum() < listed.sum()
    first_week = [int(np.flatnonzero(cents[i, 0])[0]) for i in range(len(items))]
    assert sum(w > 11 for w in first_week) == note["set"]["late_items"]  # the others are listed by day 84
    for r in note["truth"]["stockouts"]:
        i, s = items.index(r["item"]), stores.index(r["store"])
        assert sales[i, s, r["first_day"] - 1:r["first_day"] - 1 + r["days"]].sum() == 0
    assert note["truth"]["stockouts"]


def reference(cents):
    """P12 for one series, written out: the most frequent of the last 26 weeks' prices, the latest among ties."""
    out = []
    for w, own in enumerate(cents):
        back = [c for c in cents[max(0, w - 26):w] if c]
        most = max(Counter(back).values(), default=0)
        out.append(next((c for c in reversed(back) if back.count(c) == most), own))
    return out


@pytest.mark.parametrize("which", ["small", "changing"])
def test_counts_have_the_models_mean_at_the_true_values(which, request):
    """By item-store and by feature, total sales lie within sampling error of the total 5.1 expects at the true
    values. The expectation is written out here from the note, with none of the generator's or the fit's code."""
    out, note = request.getfixturevalue(which)
    d, t = m5.Files(out, simulated=True), note["truth"]
    items, stores = [x["item"] for x in t["items"]], sorted(d.states)
    sales, cents = (read(items, stores, 1, d.T, "test") for read in (d.sales, d.prices))
    odd = {(o["item"], o["store"], w) for o in t.get("odd_weeks", []) for w in o["weeks"]}
    leads = note["set"]["spec"]["leads"]
    total = {}
    for r in t["item_stores"]:
        i, s = items.index(r["item"]), stores.index(r["store"])
        sku = t["items"][i]
        eff, ref = t["effects"][sku["dept"]], reference(cents[i, s].tolist())
        out_days = {q for o in t["stockouts"] if (o["item"], o["store"]) == (r["item"], r["store"])
                    for q in range(o["first_day"], o["first_day"] + o["days"])}
        for day in range(1, d.T + 1):
            week = d.calendar.week[day - 1]
            price = cents[i, s, week]
            if not price or day in out_days:
                continue
            date = d.calendar.dates[day - 1]
            today, soon = {ty for _, ty in d.calendar.events[day - 1]}, {ty for q in range(day, day + leads) for _, ty in d.calendar.events[q]}
            snap = d.calendar.snap[d.states[r["store"]]][day - 1]
            angle = 2 * np.pi * date.timetuple().tm_yday / 365.25
            log_mean = (r["level"] + r["trend"] * (day - 1) / 365.25 + eff["weekday"][date.weekday()] + eff["snap"] * snap
                        + eff["season"][0] * np.sin(angle) + eff["season"][1] * np.cos(angle) + sum(eff["events"][e] for e in today)
                        + sum(eff.get("run_ups", eff["events"])[e] for e in soon)
                        + eff.get("reference", 0.0) * np.log(ref[week] / sku["list_cents"]))
            is_odd = (r["item"], r["store"], week) in odd
            mean = np.exp(log_mean) * (note["set"]["odd_weeks"]["lift"] if is_odd else min((price / ref[week]) ** sku["elasticity"], 8))
            row = (sales[i, s, day - 1] - mean, mean + mean**2 / r["k"])
            keys = [("item-store", i, s), ("weekday", date.weekday()), ("snap", snap), ("off", price != ref[week], is_odd),
                    ("list", bool(ref[week] > sku["list_cents"]), bool(ref[week] < sku["list_cents"])),
                    *(("event", e) for e in today), *(("run-up", e) for e in soon)]
            for key in keys:
                a = total.setdefault(key, [0.0, 0.0])
                a[0], a[1] = a[0] + row[0], a[1] + row[1]
    z = np.array([a / np.sqrt(v) for a, v in total.values()])
    assert len(z) == 75 + 7 + 2 + 4 + 4 + (2 + 1 if which == "small" else 3 + 3)
    assert np.abs(z).max() < 4.2 and 0.75 < z.std() < 1.25  # 95 or 98 values that are nearly standard normal


# ---------------------------------------------------------------- what D-0304 added
def test_run_ups_have_a_sign_of_their_own(changing):
    note = changing[1]
    lo, hi = note["set"]["run_up_effect"]
    for eff in note["truth"]["effects"].values():
        assert set(eff["run_ups"]) == set(eff["events"])
        assert all(lo <= abs(v) <= hi and v * eff["events"][k] < 0 for k, v in eff["run_ups"].items())


def test_list_prices_change_for_good_and_become_the_reference(changing):
    out, note = changing
    d = m5.Files(out, simulated=True)
    c = d.prices([x["item"] for x in note["truth"]["items"]], sorted(d.states), 1, len(d.calendar.dates), "test")
    ref = rules.reference_price(c)
    assert ref[:, 0].tolist() == [reference(x) for x in c[:, 0].tolist()]  # two ways to compute P12
    lasting, other = rules.off_reference(c, ref)
    n = [len(x["list_changes"]) for x in note["truth"]["items"]]
    lo, hi = note["set"]["list_changes"]["per_item"]
    assert min(n) >= lo and max(n) <= hi and sum(n) > 0
    for i, x in enumerate(note["truth"]["items"]):
        for week, cents in x["list_changes"]:
            assert cents != x["list_cents"] and (ref[i, :, week + 20:week + 25] == cents).all()  # 13 weeks, and one more for each promotion week since
    after = [{w for week, _ in x["list_changes"] for w in range(week, week + 20)} for x in note["truth"]["items"]]
    assert lasting.any() and other.any() and all(w in after[i] for i, _, w in np.argwhere(lasting))


def test_odd_weeks_lie_outside_the_span_a_fit_may_use(changing):
    out, note = changing
    d = m5.Files(out, simulated=True)
    items, stores = [x["item"] for x in note["truth"]["items"]], sorted(d.states)
    c = d.prices(items, stores, 1, len(d.calendar.dates), "test")
    outside = (c > 0) & ~rules.chargeable(c, rules.reference_price(c))
    got = {(items[i], stores[s], int(w)) for i, s, w in np.argwhere(outside)}
    assert got == {(o["item"], o["store"], w) for o in note["truth"]["odd_weeks"] for w in o["weeks"]} and len(got) > 20


def test_price_rows_can_be_set_exactly(tmp_path):
    s = {**simulate.load_set("small"), "price_rows": 8000}
    simulate.generate("small", s, tmp_path / "x")
    assert len((tmp_path / "x" / "sell_prices.csv").read_text().splitlines()) == 8001
    d = m5.Files(tmp_path / "x", simulated=True)
    items = sorted({x[0] for x in d.series})
    whole = d.listed(items, sorted(d.states), 1, len(d.calendar.dates), "test").all(axis=(1, 2))
    assert whole.sum() >= 7  # half of the items are listed everywhere from the first week, so the item rule has some to pick


def test_sizes_of_the_full_set_are_t21s_counts():
    s = simulate.load_set("full-size")
    assert (sum(s["items"].values()), sum(s["stores"].values()), len(s["stores"]), len(s["items"])) == (3049, 10, 3, 7)
    assert (s["days"], s["calendar_days"], s["price_rows"]) == (1941, 1969, 6841121)
