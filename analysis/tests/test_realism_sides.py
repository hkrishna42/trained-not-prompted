"""T2.10a: the recorded sales and the two simulated sides, made from files (analysis/realism/sides.py), on one run of T2.4's
program on simulated sales. "1.4" is a section of docs/review_responses/T2.10a-definitions.md."""
import csv
import inspect
import json
import math
import re
from dataclasses import replace
from importlib import import_module
from operator import attrgetter
from pathlib import Path

import numpy as np
import pytest
from realism_kit import LAST_DEV, LAST_FIT, WINDOW, finished, runkit, write_worlds
from scipy.special import expit

from analysis import realism
from analysis.calibration import fit, m5, model, recovery, rules
from analysis.realism import compare, sides
from storegym import world as storegym_world


@pytest.fixture(scope="module")
def run():
    return finished()


def read(run, files=None):
    return sides.read(files or m5.Files(run.folder, simulated=True), run.items, [x["dept"] for x in run.skus], run.stores, LAST_FIT, LAST_DEV)


@pytest.fixture(scope="module")
def sales(run):
    return read(run)


def bands(run):
    return {x["item"]: rules.band_of(x["shelf_class"], run.parameters["classification_band"]) for x in run.skus}


@pytest.fixture(scope="module")
def held(run, sales):
    return sides.held_out(sales, model.Spec(**run.fitted["specification"]), bands(run), 8.0)


def t24_fits(run, sales):
    """By department, T2.4's own sample and selection fit."""
    return [(s, fit.make_fit(s, s.mask(), "a test")) for dept in ("FOODS_1", "FOODS_2", "FOODS_3")
            for s in [fit.Sample(sales.panel, sales.calendar, dept, model.Spec(**run.fitted["specification"]), LAST_FIT)]]


def rows_of(run, s):
    """The places of a department's item-stores among all of them."""
    return [run.items.index(i) * len(run.stores) + k for i in s.items for k in range(len(run.stores))]


# ---------------------------------------------------------------- what the report relies on
def test_the_code_that_it_relies_on():
    """realism.RELIES_ON has the arguments of every function of T2.4's code that the report calls, and no other function is
    called. A merge that moves one of them stops here."""
    for name, arguments in realism.RELIES_ON["code"].items():
        module, _, rest = name.partition(".")
        found = attrgetter(rest)(import_module(f"analysis.calibration.{module}"))
        assert arguments is None or list(inspect.signature(found).parameters) == arguments.split(), name
    source = "\n".join(f.read_text() for f in Path(realism.__file__).parent.glob("*.py") if f.name != "__init__.py")
    called = {".".join(x) for x in re.findall(r"\b(fit|m5|model|recovery|rules|simulate)\.([A-Za-z]\w*)", source)}
    assert called == {".".join(name.split(".")[:2]) for name in realism.RELIES_ON["code"]}


def test_the_fields_that_it_relies_on(run, sales):
    """The same for what T2.4's objects hold and for the fields of its two files."""
    s, f = t24_fits(run, sales)[0]
    e, files = fit.elasticities(f), m5.Files(run.folder, simulated=True)
    files.sales(run.items[:1], run.stores[:1], 1, 2, "a test")
    truth = recovery.Truth(run.note)
    for thing, fields in (("fit.code_version", lambda x: fit.code_version()[x]), ("recovery.Truth", lambda x: attrgetter(x)(truth)), ("fit.Sample", lambda x: attrgetter(x)(s)), ("fit.make_fit", lambda x: attrgetter(x)(f)), ("fit.elasticities", lambda x: e[x]),
                          ("m5.Files", lambda x: attrgetter(x)(files)), ("m5.read", lambda x: files.reads[0][x])):
        for x in realism.RELIES_ON["held by"][thing].split():
            fields(x)
    for paths, file in ((realism.RELIES_ON["truth"], run.note["truth"]), *((realism.RELIES_ON["files"][name], file) for name, file in (("result.json", run.result), ("blobs/parameters.json", run.parameters)))):
        for path in paths.split():
            at = file
            for key in path.split("."):
                at = at[int(key) if isinstance(at, list) else key]


def test_an_old_simulator_in_the_environment_stops_both_programs(monkeypatch):
    """The record has the hashes of src/storegym, and what runs is the installed copy. Both programs ask for the code's version
    before they start (test_the_code_is_hashed_before_it_runs), so a count of an hour does not end with verdicts of another simulator."""
    assert sides.code_version()["calibration"]["stale_files"] == []
    monkeypatch.setattr(fit, "stale_files", lambda: ["env.py", "world.py"])
    with pytest.raises(sides.Refused, match=r"src/storegym.*env\.py, world\.py"):
        sides.code_version()


def test_the_bounds_on_k(monkeypatch):
    """The report prints both pairs and stops if they are not env_spec 5.1's (event 3156, point 1)."""
    assert sides.bounds_on_k() == {"the fitting code": [0.01, 1_000_000], "storegym": [0.01, 1_000_000]}
    for module, name, value in ((storegym_world, "K_MAX", 100_000), (storegym_world, "K_MIN", 0.02), (fit, "K_MAX", 100_000.0)):
        with monkeypatch.context() as patch:
            patch.setattr(module, name, value)
            with pytest.raises(sides.Refused, match="bounds on k"):
                sides.bounds_on_k()


# ---------------------------------------------------------------- reading, and what may be read
def test_the_panel_is_t24s_own(run, sales):
    choice = fit.Choice(run.items, [x["dept"] for x in run.skus], [], [], {})
    theirs = fit.panel_of(m5.Files(run.folder, simulated=True), choice, run.stores, LAST_DEV, "a test")
    for name in ("items", "depts", "stores", "states"):
        assert getattr(sales.panel, name) == getattr(theirs, name)
    for name in ("y", "cents", "reference"):
        assert np.array_equal(getattr(sales.panel, name), getattr(theirs, name))


@pytest.mark.parametrize("change", [{"stores": ["SIM_CA_2"]}, {"last_day": LAST_DEV + 1}, {"first_day": 2}, {"purpose": "another"}, None])
def test_a_read_that_was_not_asked_for_stops_the_program(run, change, monkeypatch):
    """It is the reader's own list that is asked, before anything is computed from the rows (event 3132, point 14)."""
    files = m5.Files(run.folder, simulated=True)
    prices = files.prices

    def with_a_change(*a):
        out = prices(*a)
        files.reads[-1] |= change or {}
        files.reads += [] if change else [files.reads[0]]
        return out
    monkeypatch.setattr(files, "prices", with_a_change)
    monkeypatch.setattr(rules, "reference_price", lambda cents: pytest.fail("computed before the reads were checked"))
    with pytest.raises(sides.Refused, match="reads"):
        read(run, files)


# ---------------------------------------------------------------- the recorded sales
def test_the_record(run, sales):
    r = sides.record(sales)
    with open(run.folder / "calendar.csv") as f:
        calendar = list(csv.DictReader(f))[LAST_FIT:LAST_DEV]
    assert [int(w) for w in r.weekday] == [("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday").index(d["weekday"]) for d in calendar]
    assert r.event.tolist() == [d["event_name_1"] != "" for d in calendar] and 0 < r.event.sum() < WINDOW
    assert [f"{10001 + LAST_FIT // 7 + w}" for w in r.week] == [d["wm_yr_wk"] for d in calendar]
    with open(run.folder / "sales_train_evaluation.csv") as f:
        sold = {(x["item_id"], x["store_id"]): x for x in csv.DictReader(f)}
    for j in (0, 7, len(r.y) - 1):
        item, store = run.items[j // 6], run.stores[j % 6]
        assert r.item[j] == j // 6 and r.y[j].tolist() == [int(sold[item, store][f"d_{d}"]) for d in range(1, LAST_DEV + 1)]
    assert r.y.shape == (25 * 6, LAST_DEV) and r.listed[:, 100:].all()


def test_the_scored_days_are_those_of_t24s_holdout(run, sales):
    """1.4: listed days in the window, at a price that can be charged, that are not suspect; a run keeps the length that it had
    before the window, and the run length comes from days 1 to the last fit day."""
    r, inside = sides.record(sales), rules.chargeable(sales.panel.cents, sales.panel.reference).reshape(150, -1)
    days = np.arange(1, LAST_DEV + 1) > LAST_FIT
    for s, _ in t24_fits(run, sales):
        mine = rows_of(run, s)
        assert np.array_equal((r.listed & inside & ~r.suspect & days)[mine], s.holdout())
        assert r.run[mine].tolist() == [max(7, math.ceil(math.log(100) / mu)) for mu in s.mu_bar]
    assert r.suspect[:, -WINDOW:].any()
    busy = sales.panel.y.copy()
    busy[:, :, LAST_FIT:] += 5
    assert np.array_equal(sides.record(replace(sales, panel=replace(sales.panel, y=busy))).run, r.run) and (r.run > 7).any()


# ---------------------------------------------------------------- 1.4: one set of days for both sides
def side_of(inside):
    """A side of which only its days matter."""
    a = np.array(inside, dtype=bool)
    return compare.Side(log_mean=np.zeros(a.shape), q=np.zeros(a.shape), b=np.ones((len(a), 1)), cap=8.0, k=np.ones((len(a), 1)), pi=np.zeros((len(a), 1)), inside=a)


def test_a_day_counts_on_both_sides_or_on_neither():
    """T2.10a-expected.md, section 7, by hand. The held-out side has two days more, before the worlds' first, and they stay as they
    are: 1.4 looks for long runs in all the days that a side has."""
    held, worlds = side_of([[1, 1, 1, 1, 0, 1, 1], [0, 1, 1, 1, 1, 1, 1]]), side_of([[1, 1, 0, 0, 0], [1, 1, 1, 1, 0]])
    a, b = sides.same_days(held, worlds, 5)
    assert a.inside[:, -5:].astype(int).tolist() == b.inside.astype(int).tolist() == [[1, 1, 0, 0, 0], [1, 1, 1, 1, 0]]
    assert a.inside[:, :2].astype(int).tolist() == [[1, 1], [0, 1]] and held.inside.sum() == 12  # the wider side is left as it was
    assert a.log_mean is held.log_mean and b.log_mean is worlds.log_mean
    longer = side_of([[1, 0, 1, 1, 0, 0, 0], [0, 1, 1, 1, 1, 1, 0]])  # a world begins 28 days before the window
    a, b = sides.same_days(held, longer, 5)
    assert a.inside.astype(int).tolist() == [[1, 1, 1, 1, 0, 0, 0], [0, 1, 1, 1, 1, 1, 0]] and b.inside.astype(int).tolist() == [[1, 0, 1, 1, 0, 0, 0], [0, 1, 1, 1, 1, 1, 0]]


def test_both_sides_have_the_same_recorded_figures(run, sales, held, tmp_path):
    """The auditor's first finding (event 3514): two sets of days gave one item's sales by subtraction. An item whose list price in
    the worlds is 1.7 times the data's loses most of its days, on both sides; and what was sold on a day that only one side
    would have counted moves nothing."""
    values = world_values(run, sales)
    for w in values.values():
        w["skus"]["list_price"][4] = round(1.7 * w["skus"]["list_price"][4], 2)
    worlds = sides.in_sample(sales, worlds_of(run, write_worlds(tmp_path / "set", values, run.out / "blobs" / "parameters.json")), 8.0)
    ours, theirs = sides.same_days(held.side, worlds, WINDOW)
    one_side_only = held.side.inside[:, -WINDOW:] ^ worlds.inside[:, -WINDOW:]
    assert set(np.flatnonzero(one_side_only.any(axis=1)) // 6) == {4} and np.array_equal(ours.inside[:, -WINDOW:], theirs.inside[:, -WINDOW:])
    r, groups = sides.record(sales), sides.groups([x["volume_group"] for x in run.skus], sales.panel.depts, [x["source"] for x in held.items], 6)
    draws = compare.draws(len(np.unique(r.week)))
    few = draws._replace(weeks=draws.weeks[:100], items=lambda n: draws.items(n)[:100])

    def table(record):
        return compare.compare(record, ours, groups, few), compare.compare(record, theirs, groups, few, standard=ours)
    recorded = lambda x: [x["items"], x["verdict"] is None, x.get("limit"), x.get("curve", x).get("recorded"), x.get("curve", {}).get("printed_at"), x.get("mean_units_a_day", {}).get("recorded"),
                          *(x.get(k, {}).get("recorded") for k in ("after_the_rule", "over_all_days", "share_in_long_runs"))]
    a, b = table(r)
    for x, y in zip(a, b, strict=True):
        assert x["comparison"] == "prices" or recorded(x) == recorded(y), x["row"]
    assert any(x["verdict"] is not None and x["simulated"] != y["simulated"] for x, y in zip(a, b, strict=True) if x["comparison"] == "daily_sales")
    more = r.y.copy()
    more[:, -WINDOW:] += 3 * (one_side_only & (more[:, -WINDOW:] > 0))
    assert (more != r.y).any() and table(replace(r, y=more)) == (a, b)


# ---------------------------------------------------------------- 1.2: the held-out side
def test_the_held_out_side_is_t24s_selection_fit(run, held):
    assert held.days == run.result["holdout_checks"]["days"]
    assert held.score == pytest.approx(run.result["selected"]["score"], abs=1e-9)


def test_the_held_out_side_has_the_simulators_values(run, sales, held):
    """k_hat held between the bounds; b_hat of env_spec 5.2; the cap. The swap from beta_tilde to b_hat turns about the
    reference price (event 3132, point 3)."""
    found = set()
    for s, f in t24_fits(run, sales):
        mine, (eta, log_k, logit_pi) = rows_of(run, s), fit.predict(s, f)
        side, e = held.side, fit.elasticities(f)
        assert logit_pi is None and not side.pi.any() and side.cap == 8.0
        assert side.k[mine, 0] == pytest.approx(np.clip(np.exp(log_k), 0.01, 1e6)) and np.array_equal(side.inside[mine], s.inside)
        at_reference = s.data.q == 0
        assert (side.log_mean - side.b * side.q)[mine][at_reference] == pytest.approx(eta[at_reference])
        for n, item in enumerate(s.items):
            sku, own = rules.source_of(e["beta"][n], e["s"][n], bands(run)[item]), slice(6 * n, 6 * n + 6)
            row = held.items[run.items.index(item)]
            assert (row["item"], row["source"], row["b_hat"], row["beta_tilde"], row["s"]) == (item, sku["source"], sku["b_hat"], e["beta"][n], e["s"][n])
            assert (side.b[mine][own] == sku["b_hat"]).all()
            whole = (side.log_mean - side.b * side.q)[mine][own]
            assert (whole == pytest.approx(eta[own])) == (sku["source"] in ("data", "weak"))
            found.add(sku["source"])
    assert {"data", "edge_inelastic", "edge_elastic"} <= found


def test_k_is_held_between_the_bounds(run, sales, monkeypatch):
    monkeypatch.setattr(fit, "K_MIN", 1.5)
    monkeypatch.setattr(fit, "K_MAX", 2.5)
    side = sides.held_out(sales, model.Spec(**run.fitted["specification"]), bands(run), 8.0).side
    assert (side.k.min(), side.k.max()) == (1.5, 2.5) and ((1.5 < side.k) & (side.k < 2.5)).any()


def test_a_zero_share_goes_into_the_side(run, sales):
    spec = model.Spec(True, 1, "event_type", 3)
    side = sides.held_out(sales, spec, bands(run), 8.0).side
    s = fit.Sample(sales.panel, sales.calendar, "FOODS_1", spec, LAST_FIT)
    _, _, logit_pi = fit.predict(s, fit.make_fit(s, s.mask(), "a test"))
    assert side.pi[rows_of(run, s), 0] == pytest.approx(expit(logit_pi)) and side.pi.max() > 0.01


# ---------------------------------------------------------------- 1.2: the in-sample side
def world_values(run, sales, fitted=None, first=LAST_FIT + 1):
    """The dev worlds without draws, by store, made by T2.4a's kit from the parameter file, or from other fitted values in its
    form."""
    done = run if fitted is None else type("Other", (), {**vars(run), "fitted": fitted, "skus": fitted["skus"]})()
    w = next(k for k, x in enumerate(done.fitted["windows"]) if x["split"] == "dev" and x["first_day"] == first)
    return {store: runkit.world(done, store, w) for store in run.stores}


def worlds_of(run, folder):
    return sides.read_worlds(folder, run.out / "blobs" / "parameters.json", run.stores, LAST_FIT + 1)


def test_a_world_without_draws_from_the_same_fit_gives_the_held_out_table(run, sales, held, tmp_path):
    """The selection fit written in the parameter file's form, made into worlds and read back. The set's list prices never
    moved, so they are the reference prices of the whole window. A world begins 28 days before the window, so the held-out side
    is cut to the same days: 1.4 looks for long runs in the days that a side has."""
    spec, depts = model.Spec(**run.fitted["specification"]), ("FOODS_1", "FOODS_2", "FOODS_3")
    fits = [fit.refit(sales.panel, sales.calendar, run.fitted["windows"], spec, LAST_FIT, "primary", d) for d in depts]
    fitted = {**run.fitted, "item_stores": fit.item_stores(sales.panel, fits),
              "departments": [{**d, "effects": f["effects"]} for d, f in zip(run.fitted["departments"], fits, strict=True)],
              "skus": [{**x, "b_hat": y["b_hat"], "source": y["source"]} for x, y in zip(run.skus, held.items, strict=True)]}
    folder = write_worlds(tmp_path / "set", world_values(run, sales, fitted), run.out / "blobs" / "parameters.json")
    side = sides.in_sample(sales, worlds_of(run, folder), 8.0)
    short = replace(held.side, **{x: getattr(held.side, x)[:, -(28 + WINDOW):] for x in ("log_mean", "q", "inside")})
    assert side.log_mean == pytest.approx(short.log_mean, abs=1e-9) and side.q == pytest.approx(short.q, abs=1e-12)
    assert np.array_equal(side.inside, short.inside)
    r, groups = sides.record(sales), sides.groups([x["volume_group"] for x in run.skus], sales.panel.depts, [x["source"] for x in held.items], 6)
    draws = compare.draws(len(np.unique(r.week)))
    few = draws._replace(weeks=draws.weeks[:300], items=lambda n: draws.items(n)[:300])
    ours, theirs = (compare.compare(r, x, groups, few) for x in (side, short))
    assert len(ours) == 21 and [(x["row"], x["verdict"]) for x in ours] == [(x["row"], x["verdict"]) for x in theirs]
    for a, b in zip(ours, theirs, strict=True):
        for look in (a, b) if a["comparison"] != "zero_days" else ():
            assert look.get("estimate") == pytest.approx(b.get("estimate"), abs=1e-8) and look.get("margin") == pytest.approx(b.get("margin"), abs=1e-8)
        if a["comparison"] == "zero_days":
            for look in ("after_the_rule", "over_all_days"):
                for name in a[look]:  # its links between weeks too, and the values behind them
                    assert a[look][name] == pytest.approx(b[look][name], abs=1e-6)
    assert sum(x["verdict"] is not None for x in ours) >= 19


def test_a_world_with_draws_and_another_list_price(run, sales, tmp_path):
    """1.3: the elasticity draw, the level draw and the list price are the world's. The price charged stays the data's, and which
    days count is asked around the world's list price."""
    values = world_values(run, sales)
    w, rng = values[run.stores[1]], np.random.default_rng(8)
    draw = np.where([x["source"] in ("data", "weak") for x in run.skus], np.exp(rng.uniform(-0.3, 0.3, 25)), 1.0)  # an edge has no draw
    w["skus"]["elasticity"], w["skus"]["draw_r"] = (np.array(w["skus"]["elasticity"]) * draw).tolist(), draw.tolist()
    dearer = round(1.7 * w["skus"]["list_price"][4], 2)
    w["skus"]["list_price"][4] = dearer
    side = sides.in_sample(sales, worlds_of(run, write_worlds(tmp_path / "set", values, run.out / "blobs" / "parameters.json")), 8.0)
    cents = sales.panel.cents[4, 1, -(28 + WINDOW):]
    j = 4 * 6 + 1
    assert side.q[j] == pytest.approx(np.log(cents / round(100 * dearer))) and side.q[j].max() < -0.4
    assert np.array_equal(side.inside[j], rules.chargeable(cents, np.full_like(cents, round(100 * dearer)))) and 0 < side.inside[j].sum() < 28 + WINDOW
    assert side.b[1::6, 0] == pytest.approx([x["b_hat"] * d for x, d in zip(run.skus, draw, strict=True)])
    assert side.b[::6, 0] == pytest.approx([x["b_hat"] for x in run.skus])
    assert side.log_mean[j] == pytest.approx(np.array(w["skus"]["log_base"])[:, 4]) and side.log_mean.shape == (150, 28 + WINDOW)


def spoil(folder, how, run):
    index = json.loads((folder / "index.json").read_text())
    dev = [e for e in index["worlds"] if e["family"] == "dev"]
    if how == "another parameter file":
        index["inputs"]["params"] = "0" * 64
    elif how == "a store is missing":
        index["worlds"].remove(dev[0])
    elif how == "two worlds of a store":
        index["worlds"].append({**dev[0], "draw": 2})
    elif how == "another window":
        dev[0]["first_day"] = 265
    elif how == "a changed world":
        with open(folder / dev[0]["path"], "a") as f:
            f.write("\n")
    elif how == "a sealed place":
        dev[0]["path"] = "sealed/test/x.json"
    elif how == "a train world":
        path = folder / dev[0]["path"]
        path.write_text(json.dumps(json.loads(path.read_text()) | {"family": "train"}))
        dev[0]["sha256"] = fit.sha256(path)
    elif how == "another start":
        path = folder / dev[0]["path"]
        path.write_text(json.dumps(json.loads(path.read_text()) | {"start_date": "2012-05-14"}))
        dev[0]["sha256"] = fit.sha256(path)
    (folder / "index.json").write_text(json.dumps(index))


@pytest.mark.parametrize("how", ["another parameter file", "a store is missing", "two worlds of a store", "another window", "a changed world", "a sealed place", "a train world", "another start"])
def test_other_worlds_are_refused(run, sales, tmp_path, how):
    """Any world but the six dev worlds made from that run's parameter file (section 5)."""
    folder = write_worlds(tmp_path / "set", world_values(run, sales), run.out / "blobs" / "parameters.json")
    assert len(worlds_of(run, folder)) == 6
    spoil(folder, how, run)
    with pytest.raises(sides.Refused, match="world"):
        sides.in_sample(sales, worlds_of(run, folder), 8.0)


def test_another_cap_is_refused(run, sales, tmp_path):
    folder = write_worlds(tmp_path / "set", world_values(run, sales), run.out / "blobs" / "parameters.json")
    with pytest.raises(sides.Refused, match="P25"):
        sides.in_sample(sales, worlds_of(run, folder), 6.0)


# ---------------------------------------------------------------- the groups
def test_the_groups():
    """Section 2: volume groups; departments; the elasticities' sources, `weak` with `data` and `wrong_sign` at the low edge."""
    sources = ["data", "weak", "edge_inelastic", "wrong_sign", "edge_elastic", "data"]
    found = sides.groups([1, 2, 3, 4, 5, 1], ["B", "A", "A", "B", "A", "C"], sources, stores=2)
    assert list(found) == list(compare.COMPARISONS)
    for name in ("daily_sales", "zero_days", "high_days"):
        assert {k: v.tolist() for k, v in found[name].items()} == {"volume group 1": [0, 1, 10, 11], "volume group 2": [2, 3], "volume group 3": [4, 5], "volume group 4": [6, 7], "volume group 5": [8, 9]}
    assert {k: v.tolist() for k, v in found["weekdays"].items()} == {"A": [2, 3, 4, 5, 8, 9], "B": [0, 1, 6, 7], "C": [10, 11]}
    assert {k: v.tolist() for k, v in found["prices"].items()} == {"drawn from the data": [0, 1, 2, 3, 10, 11], "set at the low edge": [4, 5, 6, 7], "set at the high edge": [8, 9]}
    assert sum(map(len, sides.groups([1] * 6, ["A", "B", "C"] * 2, sources, stores=1).values())) == 21  # a row without items is still a comparison
