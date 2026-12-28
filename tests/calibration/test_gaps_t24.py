"""The two simulated sets with many gaps (tests/calibration/gaps_t24.py; D-0477) and what sizes_t24.py says of their prices. The cases by
hand are section 10 of docs/review_responses/T2.4-expected.md."""
import json
import math
from types import SimpleNamespace

import erratic_t24
import gaps_t24
import numpy as np
import pytest
import runkit
import sizes_t24

from analysis.calibration import fit, m5, recovery, rules, simulate

RANDOM, LOW = "gaps-random", "gaps-low-price"


def days(*which, n=20):
    return np.isin(np.arange(1, n + 1), which)


@pytest.mark.parametrize("gap,low,u,first", [((), (6, 7, 13), 0.5, 7), ((7, 8, 9, 10), (6, 7, 13), 0.99, 13), ((7, 8, 9, 10, 13, 14, 15, 16), (6, 7, 13), 0.5, None),
                                             ((6, 7, 8, 9), (6,), 0.5, 13), ((), None, 0.5, 11)])
def test_where_the_next_gap_begins(gap, low, u, first):
    listed = days(*range(5, 21))
    assert gaps_t24.next_gap(days(*gap), listed, listed if low is None else days(*low), 4, u) == (None if first is None else first - 1)


def test_a_series_that_is_shorter_than_its_gap_gets_none():
    assert gaps_t24.next_gap(days(n=4), days(1, 2, 3, 4, n=4), days(n=4), 6, 0.5) is None


def test_how_strongly_the_gaps_lean_on_low_prices():
    one = lambda *which: days(*which, n=10)[None, None]
    stockouts = [{"item": "a", "store": "S", "first_day": 3, "days": 4, "at_a_low_price": False}]
    assert gaps_t24.leaning(one(3, 4, 5, 6), one(*range(1, 11)), one(5, 6, 7, 8), stockouts) == {
        "gaps": 1, "share_that_begin_at_a_low_price": 0.0, "share_of_gap_days_with_a_low_price": 0.5, "share_of_low_price_days_in_a_gap": 0.5, "share_of_series_with_more_than_half_of_the_days_in_gaps": 0.0}


def test_the_sets_differ_from_the_frozen_ones_as_the_decision_says():
    config, s = gaps_t24.load()
    changes, zinb = simulate.load_set("recovery-changes"), simulate.load_set("recovery-zinb")
    assert {k for k in s if s[k] != changes.get(k)} == {"seed", "zero_share", "spec", "stockout_length"}
    assert s["zero_share"] == zinb["zero_share"] and s["stockout_length"] == 2.0 and s["spec"] == changes["spec"] | {"zero_inflated": True}
    assert s["seed"] == 20270102 and config["share_of_listed_days_flagged"] == 0.217
    assert {name: x["at_low_prices"] for name, x in config["sets"].items()} == {RANDOM: False, LOW: True}
    assert s["seed"] not in {x["seed"] for x in json.loads(simulate.CONFIG.read_text())["sets"].values()} | {x["seed"] for x in json.loads(erratic_t24.SETS.read_text())["sets"].values()}


SMALL = simulate.load_set("recovery-changes") | {k: v for k, v in simulate.load_set("small").items() if k in ("days", "calendar_days", "stores", "late_items")} | {
    "items": runkit.MANY, "seed": 20279902, "zero_share": [0.15, 0.35], "stockout_length": 2.0, "spec": simulate.load_set("recovery-changes")["spec"] | {"zero_inflated": True},
    "list_changes": simulate.load_set("recovery-changes")["list_changes"] | {"per_item": [1, 2]}}  # three do not fit into 144 weeks


@pytest.fixture(scope="module")
def pair(tmp_path_factory):
    """Both sets at a small scale, and the same without a gap."""
    folder = tmp_path_factory.mktemp("gaps")
    config = gaps_t24.load()[0] | {"share_of_listed_days_flagged": 0.15}
    made = {name: gaps_t24.write(config, SMALL, name, folder / name) for name in (RANDOM, LOW)}
    simulate.generate("no gap", SMALL, folder / "none")
    read = lambda name: m5.Files(folder / name, simulated=True)
    whole = lambda f, how: getattr(f, how)([x["item"] for x in made[LOW][0]["truth"]["items"]], [*f.states], 1, f.T, "the tests")
    return SimpleNamespace(folder=folder, notes={name: x[0] for name, x in made.items()}, counted={name: x[1] for name, x in made.items()},
                           sales={name: whole(read(name), "sales") for name in (RANDOM, LOW, "none")}, prices={name: whole(read(name), "prices") for name in (RANDOM, LOW, "none")})


def in_gaps(pair, name):
    out, items, stores = np.zeros(pair.sales[name].shape, dtype=bool), [x["item"] for x in pair.notes[name]["truth"]["items"]], [*dict.fromkeys(x["store"] for x in pair.notes[name]["truth"]["item_stores"])]
    for x in pair.notes[name]["truth"]["stockouts"]:
        mine = out[items.index(x["item"]), stores.index(x["store"])][x["first_day"] - 1:x["first_day"] - 1 + x["days"]]
        assert len(mine) == x["days"] and not mine.any()  # it fits whole and meets no other
        mine[:] = True
    return out


def test_only_the_place_of_the_gaps_differs(pair):
    gaps = {name: in_gaps(pair, name) for name in (RANDOM, LOW)}
    for name, gap in gaps.items():
        assert (pair.sales[name] == np.where(gap, 0, pair.sales["none"])).all() and (pair.prices[name] == pair.prices["none"]).all()
    lengths = [{(x["item"], x["store"]): x["days"] for x in pair.notes[name]["truth"]["stockouts"]} for name in gaps]
    truths = [{k: v for k, v in pair.notes[name]["truth"].items() if k != "stockouts"} for name in gaps]
    assert lengths[0] == lengths[1] and truths[0] == truths[1] and (gaps[RANDOM] != gaps[LOW]).any()
    once = simulate.generate("lengths", SMALL | {"stockout_share": 1.0, "stockout_runs": 1}, pair.folder / "once")["truth"]["stockouts"]
    assert {(x["item"], x["store"]): x["days"] for x in once} == lengths[0]
    a, b = (np.unique([f"{x['item']} {x['store']}" for x in pair.notes[name]["truth"]["stockouts"]], return_counts=True)[1] for name in gaps)
    assert a.max() == b.max() == pair.counted[LOW]["gaps_per_series"] and np.median(a) == np.median(b) == a.max()
    for name in gaps:
        assert pair.notes[name]["files"] == {f: simulate.sha256(pair.folder / name / f) for f in pair.notes[name]["files"]}
        assert json.loads((pair.folder / name / m5.NOTE).read_text()) == pair.notes[name]


def test_both_sets_are_drawn_with_the_same_numbers(tmp_path):
    """So two sets that ask for the same days are the same set."""
    config = gaps_t24.load()[0] | {"share_of_listed_days_flagged": 0.09, "sets": {name: {"at_low_prices": False} for name in ("one", "two")}}
    one, two = (gaps_t24.write(config, SMALL, name, tmp_path / name)[0] for name in ("one", "two"))
    assert one["truth"] == two["truth"] and one["files"] == two["files"]


def test_the_number_of_gaps_is_the_smallest_that_reaches_the_share_in_both(pair):
    one, two = (pair.counted[name] for name in (RANDOM, LOW))
    tried = one["share_of_listed_days_flagged_by_gaps_per_series"]
    assert tried == two["share_of_listed_days_flagged_by_gaps_per_series"] and one["gaps_per_series"] == two["gaps_per_series"] == len(tried) > 2
    assert all(min(x.values()) < 0.15 for x in tried[:-1]) and min(tried[-1].values()) >= 0.15 and all(x.keys() == {RANDOM, LOW} for x in tried)


def test_what_is_counted_of_the_gaps_is_what_the_files_show(pair):
    low_days, week = {}, m5.Files(pair.folder / LOW, simulated=True).calendar.week[:pair.sales[LOW].shape[-1]]
    for name in (RANDOM, LOW):
        gap, cents = in_gaps(pair, name), pair.prices[name]
        low, listed = ((cents > 0) & (cents < rules.reference_price(cents)))[:, :, week], (cents > 0)[:, :, week]
        got = pair.counted[name]["placed"]
        assert got["share_of_gap_days_with_a_low_price"] == pytest.approx(low[gap].mean()) and got["share_of_low_price_days_in_a_gap"] == pytest.approx(gap[low].mean())
        assert got["share_of_series_with_more_than_half_of_the_days_in_gaps"] == pytest.approx((gap.sum(-1) > listed.sum(-1) / 2).mean()) and got["gaps"] == len(pair.notes[name]["truth"]["stockouts"])
        low_days[name] = got["share_that_begin_at_a_low_price"]
    assert 0 < low_days[RANDOM] < 0.3 < low_days[LOW] < 1


def test_a_share_that_cannot_be_reached_stops_it(tmp_path):
    with pytest.raises(ValueError, match="room"):
        gaps_t24.write(gaps_t24.load()[0] | {"share_of_listed_days_flagged": 1.1}, SMALL | {"items": {"FOODS_1": 24, "FOODS_2": 22}, "stockout_length": 40.0}, LOW, tmp_path)


# ---------------------------------------------------------------- the errors that sizes_t24.py gives of the prices
def test_the_errors_of_an_elasticity():
    fitted, true = {"a": -1.0, "b": 1.0, "c": -4.0}, {"a": -2.0, "b": -2.0, "c": -4.0}
    x = sizes_t24.of_elasticities(fitted, true)
    near = lambda n, *v: {"n": n, **{k: pytest.approx(y, abs=5e-4) for k, y in zip(("mean_error", "standard_error", "rms_error"), v, strict=True)}}
    assert x == {"fitted_minus_true": near(3, 1.333, 0.882, 1.826), "log_of_fitted_over_true": near(2, -0.347, 0.347, 0.490)}
    assert sizes_t24.of_elasticities({"b": 1.0, "c": 2.0}, true)["log_of_fitted_over_true"] == {"n": 0}


def test_a_set_with_gaps_is_fitted_and_compared(tmp_path, monkeypatch):
    """Both programs on both small sets. The share counted before a fit is the one that the fit gives, and the errors are recovery.py's."""
    config = gaps_t24.load()[0] | {"share_of_listed_days_flagged": 0.12}
    monkeypatch.setattr(gaps_t24, "load", lambda: (config, SMALL))
    runs = [tmp_path / "R-1", tmp_path / "R-2"]
    for run, name in zip(runs, (RANDOM, LOW), strict=True):
        run.mkdir()
        monkeypatch.setenv("HARNESS_RUN_DIR", str(run))
        gaps_t24.main([name, "--jobs", "1"])
    out = tmp_path / "out"
    out.mkdir()
    monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
    sizes_t24.main([*map(str, runs)])
    record = json.loads((out / "result.json").read_text())
    assert record["by_units_a_day"] == {}  # pooled with no other set
    chosen = []
    for run, name in zip(runs, (RANDOM, LOW), strict=True):
        told, open_record, table, estimates, note = (json.loads((run / f).read_text()) for f in ("result.json", "blobs/fit/result.json", "blobs/fit/blobs/parameters.json", "blobs/fit/blobs/estimates.json", "true_values.json"))
        x, truth = record["sets"][name], recovery.Truth(note)
        assert round(told["share_of_listed_days_flagged"], 3) == open_record["days"]["suspect"]["share"] == x["share_of_listed_days_flagged"] >= 0.12
        assert x["share_of_these_in_a_gap"] == told["share_of_these_in_a_gap"] and 0.3 < x["share_of_these_in_a_gap"] < 1 and x["gaps"] == told["placed"] | {"gaps_per_series": told["gaps_per_series"]}
        for how, kind in (("suspect days dropped", "primary"), ("suspect days kept", "keeps_suspect_days")):
            mine = x["price"][how]
            theirs = recovery.of_fit(estimates[kind], truth, table["fitted"]["windows"], {(y["item"], y["store"]): y["list_price_cents"] for y in table["fitted"]["item_stores"]})
            assert mine["elasticity"]["fitted_minus_true"]["mean_error"] == pytest.approx(theirs["elasticity"]["mean_error"]) and mine["elasticity"]["fitted_minus_true"]["n"] == len(table["fitted"]["skus"])
            assert mine["expected_demand"]["mean_error"] == pytest.approx(theirs["window_level"]["mean_error"]) and mine["expected_demand"]["n"] == theirs["window_level"]["n"]
            assert mine["sources"] == {s: open_record["source_counts"][kind][s] for s in fit.SOURCES} and mine["median_s"] == pytest.approx(np.median([se / abs(beta) for e in estimates[kind].values() for beta, se in e["elasticity"].values()]))
            assert mine["departments"] == {d: {"beta_d": e["department"][0], "rho": e["reference"][0]} for d, e in estimates[kind].items()}
        assert x["price"]["the truth"]["departments"]["FOODS_1"] == {"beta_d": -3.0, "rho": -3.0} and sum(x["price"]["the truth"]["sources"].values()) == len(table["fitted"]["skus"]) and x["price"]["the truth"]["sources"]["wrong_sign"] == 0
        assert math.isfinite(x["price"]["suspect days kept"]["plain_size"]["rms_error"])
        chosen.append({y["item"] for y in table["fitted"]["skus"]})
    common = record["skus_in_both_sets_with_gaps"]
    assert common["skus"] == len(chosen[0] & chosen[1]) and (common["skus"] == len(chosen[0])) == ("elasticity_over_these" not in common)


def test_the_stockouts_of_a_set_are_found_again_from_its_note(tmp_path, monkeypatch):
    s = simulate.load_set("small") | {"items": runkit.MANY, "stockout_share": 0.5, "stockout_runs": 2, "stockout_length": 2.0}
    note = simulate.generate("small", s, tmp_path)
    x = sizes_t24.in_a_gap(note)
    assert x == gaps_t24.flagged(m5.Files(tmp_path, simulated=True), note["truth"]["stockouts"])["share_of_these_in_a_gap"] and 0 < x < 1
    assert sizes_t24.in_a_gap(note | {"truth": note["truth"] | {"stockouts": []}}) == 0
    note["files"][m5.SALES] = "0" * 64
    with pytest.raises(ValueError, match="another set"):
        sizes_t24.in_a_gap(note)
