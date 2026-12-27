"""T2.4's run, end to end, on simulated sales: the 'small' set with more items and with what D-0304 asks the fit to
handle (calkit.CHANGES). Expected values are recomputed here from the simulated files, from the files the run wrote
and from the rules' words, not taken from the code. Whether the estimates are near the true values is not asked
here: that is the recovery run's question."""
import ast
import datetime as dt
import json
import math
import re
from pathlib import Path

import calkit
import numpy as np
import pytest
from scipy.stats import nbinom

import storegym
from analysis.calibration import fit, m5, model, rules, simulate
from storegym import assign, params
from storegym.world import SOURCES

ROOT = Path(__file__).resolve().parents[2]
OPERATING = ROOT / "configs" / "params" / "operating_t25.json"
CLASSES = ("short", "medium", "non_perishable")
KINDS = ("primary", "keeps_suspect_days", "unpooled")
T, FIRST, LAST_TRAIN, LAST_FIT, LAST_DEV = 980, 205, 384, 412, 592  # protocol 3.3 at T = 980, by hand
GRID = (50, 60, 70, 80, 90, 100, 110, 120)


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


@pytest.fixture(scope="module")
def done(tmp_path_factory):
    return Done(tmp_path_factory.mktemp("run"))


# ---------------------------------------------------------------- what was read
def test_reads_follow_the_leakage_rules(done):
    reads = done.result["inputs"]["sales_reads"]
    assert [r["last_day"] for r in reads] == [LAST_TRAIN, LAST_DEV, T]
    assert [set(r["stores"]) for r in reads] == [set(done.split["train_dev"])] * 2 + [set(done.split["test"])]
    assert done.result["stores"] == done.split


def test_the_rows_behind_each_quantity_are_recorded_for_the_split_test(done):
    """Protocol 3.5's assertions 3 to 5: no reserve store; train-and-dev rows up to the last dev day for every chain-wide
    quantity; P19, P20 and P22 on train windows only (E5); the SKU rule reads no sales of a test store."""
    rows, stores = done.fitted["inputs"], done.split["train_dev"]
    for r in rows:
        listing = "listed throughout" in r["quantity"]
        assert set(r["stores"]) == (set(stores + done.split["test"]) if listing else set(stores)), r
        assert (r["table"] == "prices" and r["last_day"] == T) if listing else r["last_day"] <= LAST_DEV
        if re.search(r"P19|P20|P22|SKU rule", r["quantity"]) and not listing:
            assert r["last_day"] == LAST_TRAIN
    text = " ".join(r["quantity"] for r in rows)
    assert all(x in text for x in ("P19", "P20", "P22", "SKU rule", "elasticit", "levels"))
    assert {(r["table"], r["last_day"], *r["stores"]) for r in done.test_stores["inputs"]} == {(t, T, *done.split["test"]) for t in ("sales", "prices")}


def test_items_are_the_protocols(done):
    """Fewer than 50 are eligible here, so every eligible item is used, in hash order, and the shortfall is recorded."""
    stores = done.split["train_dev"] + done.split["test"]
    foods = sorted({s[0] for s in done.files.series if s[2] == "FOODS"})
    listed = done.files.prices(foods, stores) > 0
    whole = listed[:, :, np.unique((np.arange(FIRST - 182, T + 1) - 1) // 7)].all(axis=(1, 2))
    foods = [x for x, w in zip(foods, whole, strict=True) if w]
    y = done.files.sales(foods, done.split["train_dev"], LAST_TRAIN, "test")[:, :, FIRST - 1:]
    volume = {x: v.sum() for x, v in zip(foods, y, strict=True) if (v > 0).mean() >= 0.1}
    assert done.items == sorted(volume, key=lambda x: m5.prereg_hash("sku", x)) and len(done.items) > 10
    assert done.result["items"]["shortfall"] == 50 - len(volume)
    ranked = sorted(volume, key=lambda x: (-volume[x], m5.prereg_hash("sku", x)))
    group = {x: g + 1 for g, part in enumerate(np.array_split(ranked, 5)) for x in part}
    assert [x["volume_group"] for x in done.skus] == [group[x] for x in done.items]
    assert [x["shelf_class"] for x in done.skus] == rules.shelf_classes(done.items)


# ---------------------------------------------------------------- the 24 candidates and the criterion
def test_all_candidates_are_scored_and_the_criterion_picks_the_smallest_near_the_best(done):
    rows = done.result["candidates"]
    assert [r["spec"] for r in rows] == [vars(c) for c in model.candidates()]
    assert len({r["holdout_days"] for r in rows}) == 1 and all(math.isfinite(r["score"]) for r in rows)
    near = [r for r in rows if r["score"] >= max(r["score"] for r in rows) - 0.001]
    fewest = min(r["parameters"] for r in near)
    want = max((r for r in near if r["parameters"] == fewest), key=lambda r: r["score"])
    assert done.result["selected"]["spec"] == want["spec"] == done.fitted["specification"] == done.test_stores["specification"]
    for r in rows:
        assert all(c["half_decrement"] < 0.01 and (c["spread_moved"] < 0.001 or c["omega"] == 0.01) for c in r["fits"].values())


@pytest.mark.parametrize("scores,parameters,want", [
    ([-1.0, -1.0009, -1.0011, -2.0], [9, 5, 3, 1], 1),   # the third lies more than 0.001 below the best
    ([-1.0005, -1.0002, -1.0], [5, 5, 9], 1),            # equal counts: the higher score (E8)
    ([-1.0, -1.0], [7, 7], 0)])
def test_tie_rule(scores, parameters, want):
    rows = [{"score": s, "parameters": p} for s, p in zip(scores, parameters, strict=True)]
    assert fit.select(rows) is rows[want]


@pytest.fixture(scope="module")
def one_department():
    """Four items at one store over 500 days; days 401 to 500 are the holdout."""
    rng = np.random.default_rng(0)
    y = rng.poisson(2.0, (4, 1, 500))
    y[0, 0, 390:420] = 0    # a run that crosses the holdout's first day, day 401
    y[1, 0, 420:450] = 0
    y[0, 0, [389, 420]] = y[1, 0, [419, 450]] = 3                     # the days beside them have sales
    reference = np.full(y.shape, 500)
    cents = np.where(rng.random(y.shape) < 0.1, 400, reference)
    cents[2, 0, 380:384] = cents[2, 0, 460:464] = 200                 # 0.40 of the reference price, and
    y[2, 0, 380:384] = y[2, 0, 460:464] = 90                          # sales no constant elasticity explains
    dates = [dt.date(2012, 1, 1) + dt.timedelta(days=i) for i in range(500)]
    cal = fit.Calendar(dates, [[] for _ in dates], {"CA": np.array([d.day < 9 for d in dates], dtype=int)}, np.arange(500) // 7)
    return fit.Panel(["a", "b", "c", "d"], ["D"] * 4, ["s"], ["CA"], y, cents, reference), cal


def test_the_score_is_the_mean_log_probability_of_the_holdout_days_that_count(one_department):
    """The run keeps the length it had before day 401 (E11), and days outside 0.50 to 1.20 leave the score (E5)."""
    panel, cal = one_department
    spec = model.Spec(False, 0, "event_type", 0)
    a = fit.score_candidate(panel, cal, "D", spec, last_fit_day=400)
    counts = np.ones((4, 500), dtype=bool)
    counts[0, 390:420] = counts[1, 420:450] = counts[2, 460:464] = False
    assert a["days"] == int(counts[:, 400:].sum())
    f, at = a["fit"], slice(400, 500)
    x = model.shared_columns(cal.dates, cal.events, cal.snap["CA"], spec)[1]
    years = (np.arange(1, 501) - 200) / 365.25  # the reference date is day (400 + 1) // 2 (E3)
    q = np.log(panel.cents[:, 0] / 500)
    eta = f.theta[f.at["level"]][:, None] + f.theta[f.at["trend"]][:, None] * years + (x @ f.theta[f.at["effects"]])[None] + f.elasticity[:, None] * q
    k = np.exp(f.theta[f.at["log_k"]])[:, None]
    logp = nbinom.logpmf(panel.y[:, 0], k, k / (k + np.exp(eta)))[:, at]
    assert a["sum"] == pytest.approx(logp[counts[:, at]].sum(), rel=1e-9)
    assert f.n_days == 4 * 400 - 10 - 4  # the fit drops the run's ten days before day 401 and the four priced at 0.40


def test_the_fit_never_sees_the_holdout(one_department):
    panel, cal = one_department
    spec = model.Spec(False, 0, "event_type", 0)
    a = fit.score_candidate(panel, cal, "D", spec, last_fit_day=400)
    y = panel.y.copy()
    y[:, :, 400:] = np.random.default_rng(1).poisson(6.0, (4, 1, 100))
    b = fit.score_candidate(fit.Panel(panel.items, panel.depts, panel.stores, panel.states, y, panel.cents, panel.reference), cal, "D", spec, last_fit_day=400)
    assert np.array_equal(a["fit"].theta, b["fit"].theta) and a["sum"] != b["sum"]


# ---------------------------------------------------------------- 5.2's records
def test_every_sku_has_the_source_the_rule_gives_its_estimate(done):
    band = done.parameters["classification_band"]
    for x in done.skus:
        b = band["non_perishable" if x["shelf_class"] == "non_perishable" else "perishable"]
        assert x["source"] == params.elasticity_source(x["beta_tilde"], x["s"], b)
        assert x["b_hat"] == pytest.approx(min(max(-x["beta_tilde"], 1 / b[1]), 1 / b[0])) and x["margin"] == pytest.approx(1 / x["b_hat"])
        assert 0 <= x["loading"] <= 1
    assert [x["truncated_mass"] for x in done.result["skus"]] == pytest.approx([float(rules.truncated_mass(x["s"], math.log(3) / 3)) for x in done.skus])


def test_source_counts_are_given_under_every_specification_and_fit(done):
    c = done.result["source_counts"]
    n = {k: sum(x["shelf_class"] == k for x in done.skus) for k in CLASSES}
    assert len(c["candidates"]) == 24 and set(c) == {"candidates", *KINDS}
    for table in [*c["candidates"], *(c[k] for k in KINDS)]:
        assert {k: sum(table[k].values()) for k in CLASSES} == n
    want = {k: dict.fromkeys(SOURCES, 0) for k in CLASSES}
    for x in done.skus:
        want[x["shelf_class"]][x["source"]] += 1
    assert c["primary"] == want
    data = {k: want[k]["data"] for k in CLASSES}
    n_p, not_data = n["short"] + n["medium"], done.result["not_data_share"]
    assert not_data["overall"] == pytest.approx(1 - sum(data.values()) / len(done.skus))
    assert not_data["perishable"] == pytest.approx(1 - (data["short"] + data["medium"]) / n_p)
    assert not_data["non_perishable"] == pytest.approx(1 - data["non_perishable"] / n["non_perishable"])
    assert done.result["questions_for_hari"]["sources"] == (max(not_data[k] for k in ("overall", "perishable", "non_perishable")) > 0.5)


def test_each_standard_error_has_a_clustered_one_beside_it(done):
    """E2: clustered by item and price week, for the report only."""
    for x, r in zip(done.skus, done.result["skus"], strict=True):
        assert r["item"] == x["item"] and r["s"] == x["s"] and r["s_clustered"] > 0 and r["s_clustered"] != r["s"]


def test_the_band_and_its_decision_are_recorded(done):
    band = json.loads(OPERATING.read_text())["classification_band"]
    assert done.result["classification_band"] == band == done.parameters["classification_band"]


# ---------------------------------------------------------------- the parameter file
def test_storegym_loads_the_parameter_file(done):
    rows = params.load(done.out / "parameters.json")
    data = {k: r for k, r in rows.items() if r["label"] == "DATA"}
    assert len(rows) == 48 and len(data) == 14
    for r in data.values():
        assert Path(r["source"]["registered_data_file"]).resolve().parent == done.folder.resolve() and r["source"]["field"]
    before = {r["id"]: r for r in json.loads(OPERATING.read_text())["parameters"]}
    assert all(rows[k] == before[k] for k in rows if k not in data)  # T2.5's rows are carried unchanged
    assert done.parameters["data_origin"] == done.test_stores["data_origin"] == done.result["data_origin"] == "simulated"


def test_the_files_have_the_documented_form(done):
    """The docstring of fit.py is what T2.6's generator is written against."""
    assert set(done.test_stores) == {"data_origin", "specification", "windows", "departments", "item_stores", "inputs", "report"}
    assert set(done.fitted) == {"specification", "windows", "skus", "departments", "item_stores", "envelope", "inputs"}
    assert done.fitted["windows"] == [{"split": "train", "first_day": 205, "last_day": 384, "start_date": "2011-08-21"},
                                      {"split": "dev", "first_day": 413, "last_day": 592, "start_date": "2012-03-16"}]
    assert [(w["split"], w["first_day"], w["last_day"]) for w in done.test_stores["windows"]] == [("test", 621, 800), ("test", 801, 980)]
    assert all(set(x) == {"item", "dept", "shelf_class", "volume_group", "beta_tilde", "s", "loading", "source", "b_hat", "margin", "mu_bar"} for x in done.skus)
    depts = [g["dept"] for g in done.fitted["departments"]]
    assert depts == sorted(set(done.dept)) == [g["dept"] for g in done.test_stores["departments"]]
    assert all(set(g) == {"dept", "beta_d", "s_d", "m_lo", "m_hi", "price_range", "effects"} for g in done.fitted["departments"])
    assert all(set(g) == {"dept", "effects"} for g in done.test_stores["departments"])
    spec = done.fitted["specification"]
    for g in done.fitted["departments"] + done.test_stores["departments"]:
        e = g["effects"]
        assert set(e) == {"weekday", "snap", "season", "events"}
        assert len(e["weekday"]) == 7 and sum(e["weekday"]) == pytest.approx(0, abs=1e-12) and np.shape(e["season"])[0] == spec["harmonics"]
        assert len(e["events"]) == (4 if spec["events"] == "event_type" else 12) * (2 if spec["leads"] else 1)
    for table, stores, windows in ((done.fitted, "train_dev", 2), (done.test_stores, "test", 2)):
        rows = table["item_stores"]
        assert {(x["item"], x["store"]) for x in rows} == {(i, s) for i in done.items for s in done.split[stores]} and len(rows) == 2 * len(done.items)
        for x in rows:
            assert set(x) == {"item", "store", "state", "trend", "k_hat", "k", "zero_share", "list_price_cents", "level", "level_se"}
            assert len(x["list_price_cents"]) == len(x["level"]) == len(x["level_se"]) == windows and x["state"] == done.files.states[x["store"]]
            assert x["k"] == max(x["k_hat"], 0.01) and (x["zero_share"] > 0) == spec["zero_inflated"] and min(x["level_se"]) > 0


def test_a_low_dispersion_is_floored_and_only_the_train_and_dev_count_asks_a_question(done):
    d, n = done.result["dispersion_floor"], 2 * len(done.items)
    for key, table in (("train_and_dev", done.fitted), ("test", done.test_stores)):
        assert d[key] == {"item_stores": n, "floored": sum(x["k_hat"] < 0.01 for x in table["item_stores"])}
    assert set(d["holdout"]) == {"item_stores", "days", "score_at_k_min", "score_at_k_hat"}
    assert done.result["questions_for_hari"]["dispersion"] == (d["train_and_dev"]["floored"] > 0.05 * n)


def test_mean_sales_and_price_bounds_use_the_train_windows_only(done):
    cents, ref = done.prices(done.split["train_dev"])
    days = np.arange(FIRST, LAST_TRAIN + 1) - 1
    y = done.files.sales(done.items, done.split["train_dev"], LAST_TRAIN, "test")[:, :, days]
    assert [x["mu_bar"] for x in done.skus] == pytest.approx(y.mean(axis=(1, 2)).tolist())
    h = np.floor(100 * cents[:, :, days] / ref[:, :, days] + 0.5 + 1e-9).astype(int)
    below = 0
    for g, r in zip(done.fitted["departments"], done.result["departments"], strict=True):
        mine = h[done.dept == g["dept"]]
        lo = min(v for v in np.unique(mine) if 100 * (mine <= v).sum() >= mine.size)
        hi = max(v for v in np.unique(mine) if 100 * (mine >= v).sum() >= mine.size)
        allowed = [m for m in GRID if lo <= m <= hi or m == 100]
        assert [g["m_lo"], g["m_hi"]] == [lo, hi] and g["price_range"] == [GRID.index(allowed[0]), GRID.index(allowed[-1])]
        assert r["allowed_multipliers"] == [m / 100 for m in allowed]
        assert r["items_at_or_beyond"] == {"m_lo": int((mine.min(axis=(1, 2)) <= lo).sum()), "m_hi": int((mine.max(axis=(1, 2)) >= hi).sum())}
        below += sum(x["dept"] == g["dept"] and x["shelf_class"] != "non_perishable" for x in done.skus) * (allowed[0] == 100)
    m, perishable = done.result["perishables_without_a_markdown"], sum(x["shelf_class"] != "non_perishable" for x in done.skus)
    assert m == {"skus": below, "perishable_skus": perishable} and done.result["questions_for_hari"]["markdowns"] == (below > perishable / 2)


# ---------------------------------------------------------------- levels (E3)
def test_list_prices_are_the_reference_on_each_windows_first_day(done):
    for table, stores, starts in ((done.fitted, "train_dev", (205, 413)), (done.test_stores, "test", (621, 801))):
        _, ref = done.prices(done.split[stores])
        for x in table["item_stores"]:
            i, s = done.items.index(x["item"]), done.split[stores].index(x["store"])
            assert x["list_price_cents"] == [int(ref[i, s, d - 1]) for d in starts]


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


def test_a_world_at_its_list_price_has_the_mean_the_fit_predicts_there(done):
    """On the days of a window when the reference price is the world's list price, the parameter file's formula and the
    fit's own estimates, written out from the reference date, give the same log mean. Test stores alike."""
    seen_elsewhere = 0
    for table, stores, estimates, last in ((done.fitted, "train_dev", done.estimates["primary"], LAST_DEV),
                                           (done.test_stores, "test", done.test_stores["report"]["estimates"], T)):
        _, ref = done.prices(done.split[stores])
        mid = (last + 1) // 2
        spec = model.Spec(**table["specification"])
        for row in table["item_stores"]:
            i, s = done.items.index(row["item"]), done.split[stores].index(row["store"])
            e = estimates[done.dept[i]]
            own = next(x for x in e["item_stores"] if (x["item"], x["store"]) == (row["item"], row["store"]))
            names, x = model.shared_columns(done.files.dates, done.files.events, done.files.snap[row["state"]], spec)
            assert names == list(e["effects"])
            for w, window in enumerate(table["windows"]):
                days = np.arange(window["first_day"], window["last_day"] + 1)
                days = days[ref[i, s, days - 1] == row["list_price_cents"][w]]
                assert len(days)
                r = math.log(row["list_price_cents"][w] / ref[i, s, mid - 1])
                seen_elsewhere += r != 0
                want = (own["level"][0] + own["trend"][0] * (days - mid) / 365.25 + x[days - 1] @ [v[0] for v in e["effects"].values()] + e["reference"][0] * r)
                assert world_log_mean(done, table, row, w, days) == pytest.approx(want, abs=1e-9)
    assert seen_elsewhere > 5  # the reference-price term was at work


def test_the_correlation_of_the_level_estimates_is_reported_and_no_loading_is_given(done):
    r = done.result["level_correlation"]
    pairs = {(g, s) for g in set(done.dept) for s in done.split["train_dev"]}
    assert {(x["dept"], x["store"]) for x in r["by_store_and_department"]} == pairs
    for x in r["by_store_and_department"]:
        assert len(x["mean_pairwise"]) == 2 and all(-1 <= c <= 1 for c in x["mean_pairwise"])
    assert r["largest"] == max(c for x in r["by_store_and_department"] for c in x["mean_pairwise"])


def test_the_file_holds_what_a_world_needs(done):
    """One train world at r = 1, built from the parameter file and the calendar by the docstring's words, loads in
    storegym and plays 20 days. T2.6's generator is another program; this one only shows that nothing is missing."""
    f, table, rows = done.files, done.fitted, params.load(done.out / "parameters.json")
    store, w, first = done.split["train_dev"][0], 0, table["windows"][0]["first_day"]
    mine = [next(x for x in table["item_stores"] if (x["item"], x["store"]) == (i, store)) for i in done.items]
    band, depts = done.parameters["classification_band"], [g["dept"] for g in table["departments"]]
    classes, mu = [x["shelf_class"] for x in done.skus], [x["mu_bar"] for x in done.skus]
    spec, n = model.Spec(**table["specification"]), len(done.items)
    names, x = model.shared_columns(f.dates, f.events, f.snap[mine[0]["state"]], spec)
    columns = [names.index(k) for k in table["departments"][0]["effects"]["events"]]
    shown = np.arange(first - 1, first - 1 + 180 + 14)
    cost = [rules.unit_cost_cents(m["list_price_cents"][w], s, rules.band_of(s["shelf_class"], band)) for m, s in zip(mine, done.skus, strict=True)]
    a = params.assign_params(rows)
    world = {"family": "train", "world_id": "made-up", "base_world_id": None, "world_key": 1, "N": n, "T": 180, "W": 28, "H": 28, "F": 14,
             "age_bins": 61, "pipeline_bins": 12, "start_date": table["windows"][w]["start_date"], "season_k": spec.harmonics, "n_dept": len(depts),
             "price_grid": [m / 100 for m in GRID], "q_max": 10**9, "lambda_max": 8.0, "holding_rate": 0.25, "order_fee": 0.25, "lost_sale_penalty": 0.0,
             "disposal_rate": 0.0, "terminal_value": 1.0, "picking_share": 0.0, "pricing_regime": "free", "d_cap": 21, "n_min": 2, "j_init": 3,
             "calendar": {"events": x[shown][:, columns].astype(int).tolist(), "snap": f.snap[mine[0]["state"]][shown].tolist()}, "shift": None, "variants": [],
             "skus": {"dept": [depts.index(s["dept"]) for s in done.skus], "list_price": [m["list_price_cents"][w] / 100 for m in mine],
                      "unit_cost": [c / 100 for c in cost], "case_pack": assign.case_packs(mu, classes, a).tolist(),
                      "lead_time": assign.book_lead_times(classes, a).tolist(), "shelf_life": assign.shelf_lives(mu, classes, a).tolist(),
                      "price_range": [table["departments"][depts.index(s["dept"])]["price_range"] for s in done.skus],
                      "log_base": np.column_stack([world_log_mean(done, table, m, w, range(first - 28, first + 180)) for m in mine]).tolist(),
                      "elasticity": [-s["b_hat"] for s in done.skus], "dispersion": [m["k"] for m in mine], "zero_share": [m["zero_share"] for m in mine],
                      "source": [s["source"] for s in done.skus], "draw_r": [1.0] * n}}
    env = storegym.StoreEnv(world=world)
    env.reset(seed=0)
    for _ in range(20):
        obs, *_ = env.step({"price": np.full(n, 5), "order": np.ones(n, dtype=int)})
    assert obs["sales_hist"].sum() > 0 and all(c < m["list_price_cents"][w] for c, m in zip(cost, mine, strict=True))


# ---------------------------------------------------------------- the other records of 5.3 item 6, 8.2, 10.10 and D-0304
def test_days_listed_suspect_and_set_aside_add_up(done):
    """E5: suspect runs are found first; then the days priced outside 0.50 to 1.20 are set aside."""
    r = done.result["days"]
    assert set(r["by_class"]) == set(CLASSES) and 0 < r["suspect_share"] < 0.5 and r["suspect_share"] == pytest.approx(r["suspect"] / r["listed"])
    for key in ("listed", "suspect", "outside_span", "fitted"):
        assert sum(v[key] for v in r["by_class"].values()) == r[key]
    assert r["fitted"] == r["listed"] - r["suspect"] - r["outside_span"] == sum(e["days"] for e in done.estimates["primary"].values())
    cents, ref = (a[:, :, :LAST_DEV] for a in done.prices(done.split["train_dev"]))
    h = 100 * cents / np.maximum(ref, 1)
    outside = (cents > 0) & ((h < 49.5) | (h >= 120.5))
    assert sum(e["days"] for e in done.estimates["keeps_suspect_days"].values()) == int(((cents > 0) & ~outside).sum())
    removed = [x["days_set_aside_by_price"] for x in done.result["skus"]]
    assert 0 < sum(removed) == r["outside_span"] and all(a <= b for a, b in zip(removed, outside.sum(axis=(1, 2)).tolist(), strict=True))
    assert r["item_stores_with_no_sale"] == 0


def test_the_share_of_days_off_the_reference_price_is_split_in_two(done):
    """E1, written out by run of weeks: lasting if the next week's price is the same and is the reference price."""
    cents = done.files.prices(done.items, done.split["train_dev"])[:, :, :done.week[LAST_DEV - 1] + 1]
    ref = rules.reference_price(cents)
    days = np.bincount(done.week[:LAST_DEV])
    for r in done.result["departments"]:
        lasting = other = listed = 0
        for i in np.flatnonzero(done.dept == r["dept"]):
            for c, p in zip(cents[i], ref[i], strict=True):
                listed += days[c > 0].sum()
                for w in np.flatnonzero((c > 0) & (c != p)):
                    v = w
                    while v + 1 < len(c) and c[v + 1] == c[w] and c[v + 1] != p[v + 1]:
                        v += 1
                    if v + 1 < len(c) and c[v + 1] == c[w]:
                        lasting += days[w]
                    else:
                        other += days[w]
        assert r["share_off_reference"] == pytest.approx({"lasting": lasting / listed, "other": other / listed}) and lasting and other


def test_the_reference_price_effect_is_reported_beside_the_departments_elasticity(done):
    """E1: rho_g and its standard error, in every fit; the test stores' own stays in the test stores' file."""
    for r in done.result["departments"]:
        assert set(r["reference_effect"]) == set(KINDS)
        for kind in KINDS:
            e = done.estimates[kind][r["dept"]]
            assert r["reference_effect"][kind] == {"rho": e["reference"][0], "se": e["reference"][1], "beta_d": e["department"][0] if kind != "unpooled" else None}
    assert all("reference" in e for e in done.test_stores["report"]["estimates"].values())
    assert "elasticity" not in next(iter(done.test_stores["report"]["estimates"].values()))  # held at beta_tilde, not estimated (E7)


def test_what_the_data_say_little_about_is_named(done):
    """E2 and E8: departments at the floor of omega, estimates with a standard error above 5, columns on no fitted day."""
    for kind in KINDS:
        for dept, e in done.estimates[kind].items():
            told = done.result["fits"][kind][dept]
            assert told["omega_at_floor"] == (e.get("omega") == 0.01) and told["half_decrement"] < 0.01
            wide = {f"{part} {x['item']} {x['store']}" for x in e["item_stores"] for part, v in x.items() if isinstance(v, list) and v[1] > 5}
            wide |= {k for k, v in e["effects"].items() if v[1] > 5 and k not in told["columns_on_no_fitted_day"]}
            wide |= {f"elasticity {k}" for k, v in e["elasticity"].items() if v[1] > 5}
            assert set(told["standard_error_above_5"]) == wide
            assert all(e["effects"][k] == [0.0, pytest.approx(10.0)] for k in told["columns_on_no_fitted_day"])


def test_envelopes_come_from_the_three_parts_and_the_drawn_skus(done):
    """Protocol 8.2 as E4 reads it. Widths are factors here; a down factor of 0 is an infinite width."""
    cents, ref = (a[:, :, :LAST_DEV] for a in done.prices(done.split["train_dev"]))
    h = 100 * cents / np.maximum(ref, 1)
    moved = ((cents > 0) & (cents != ref) & (h >= 49.5) & (h < 120.5)).any(axis=(1, 2))
    ups, downs = [], []
    for x, w, has_own in zip(done.skus, done.result["skus"], moved, strict=True):
        beta, kept, own = x["beta_tilde"], done.estimates["keeps_suspect_days"], done.estimates["unpooled"]
        assert w["beta_keeps_suspect_days"] == kept[x["dept"]]["elasticity"][x["item"]][0] and (w["beta_own_item"] is not None) == has_own
        assert not has_own or w["beta_own_item"] == own[x["dept"]]["elasticity"][x["item"]][0]
        others = [w["beta_keeps_suspect_days"], w["beta_own_item"], w["beta_department"]]
        logs = [math.log(o / beta) if o / beta > 0 else -math.inf for o in others if o is not None]
        up, down = max(1.96 * x["s"], *logs), max(1.96 * x["s"], *(-v for v in logs))
        assert w["envelope"] == {"up": pytest.approx(math.exp(up)), "down": pytest.approx(math.exp(-down))}
        assert w["rests_on"] in ("own", "department") and (w["rests_on"] == "own") == (w["own_weight"] >= 0.5)
        if x["source"] in ("data", "weak"):
            ups.append(up)
            downs.append(down)
    e = done.result["envelope"]
    assert e["elasticity"]["drawn_skus"] == len(ups) > 0
    assert e["elasticity"]["up"]["median"] == pytest.approx(math.exp(np.median(ups))) and e["elasticity"]["down"]["median"] == pytest.approx(math.exp(-np.median(downs)))
    assert e["level"]["up"]["max"] >= e["level"]["up"]["p80"] >= e["level"]["up"]["median"] > 1 > e["level"]["down"]["median"] >= e["level"]["down"]["max"]
    assert done.fitted["envelope"] == {"elasticity": {"drawn_skus": len(ups), "up": e["elasticity"]["up"]["median"], "down": e["elasticity"]["down"]["median"]},
                                       "level": {"up": e["level"]["up"]["median"], "down": e["level"]["down"]["median"]}}
    assert done.result["items_with_no_own_estimate"] == int((~moved).sum())
    rest = [w for x, w in zip(done.skus, done.result["skus"], strict=True) if x["source"] == "data" and w["rests_on"] == "department"]
    assert done.result["data_skus"] == {"count": sum(x["source"] == "data" for x in done.skus), "rest_on_the_department": len(rest)}


def test_deep_discounts_are_compared_with_the_cap_in_two_ranges(done):
    """E11 (P25): units sold over units the refit expects at the reference price, by item with 28 such days or more. The
    set's odd weeks sell 1.5 times the reference mean at 0.30 and 0.40, so the lower range has something to show."""
    d = done.result["deep_discounts"]
    assert set(d) == {"0.50 to 0.70", "below 0.50"}
    for x in d.values():
        assert (x["items"] == 0) == (x["largest"] is None) == (x["median_lift"] is None) == (x.get("says") == "the data hold no comparison")
    low = d["below 0.50"]
    assert low["items"] > 0 and 1.0 < low["median_lift"] < 2.2 and set(low["largest"]) == {"item", "lift", "days", "units_expected"}
    assert low["largest"]["days"] >= 28 and low["largest"]["lift"] >= low["median_lift"]
    for x, e in zip(done.skus, done.result["skus"], strict=True):
        assert e["days_with_a_lift_above_8"] == 0 or -x["beta_tilde"] > 3  # below that not even 0.50 lifts by 8


def test_price_variation_is_reported_per_sku(done):
    cents, ref = (a[:, :, :LAST_DEV] for a in done.prices(done.split["train_dev"]))
    for i, r in enumerate(done.result["skus"]):
        off = int(((cents[i] > 0) & (cents[i] != ref[i])).sum())
        assert 0 <= r["fitted_days_off_reference"] <= off and (r["sd_log_price_ratio"] > 0) == (r["fitted_days_off_reference"] > 0)


def test_holdout_checks_are_reported(done):
    h = done.result["holdout_checks"]
    for key in ("coverage_by_pit", "coverage_by_interval", "coverage_by_interval_expected"):
        assert set(h[key]) == {"0.5", "0.8"} and all(0 < v < 1 for v in h[key].values())
    assert len(h["pit_histogram"]) == 10 and sum(h["pit_histogram"]) == pytest.approx(1)
    assert h["pearson_dispersion"] > 0 and set(h["residual_autocorrelation"]) == {"1", "7", "28"}
    assert h["days"] == done.result["candidates"][0]["holdout_days"]


def test_versions_and_inputs_are_recorded(done):
    r = done.result
    assert set(r["inputs"]["sha256"]) == {"calendar.csv", "sales_train_evaluation.csv", "sell_prices.csv", "SIMULATED.json", "operating_t25.json"}
    assert re.fullmatch(r"[0-9a-f]{64}", r["code"]["tree"]) and r["code"]["files"] >= 5 and r["code"]["path"] == "analysis/calibration"
    assert r["seconds"]["total"] > 0 and r["memory_bytes"]["largest_process"] > 0


def test_a_run_needs_the_marker_flag(tmp_path, done):
    with pytest.raises(ValueError, match="simulated"):
        fit.run(done.folder, OPERATING, tmp_path, simulated=False, jobs=1)


# ---------------------------------------------------------------- D-0151: the folder is passed in
def test_the_data_folder_is_an_argument_without_a_default(capsys):
    for argv in ([], ["--simulated"]):
        with pytest.raises(SystemExit) as stop:
            fit.main(argv)
        assert stop.value.code == 2 and "folder" in capsys.readouterr().err


def test_no_file_of_this_task_names_the_raw_data_folder():
    """The name is put together here from its parts, so that this file does not hold it either."""
    raw = (Path("data") / "raw").as_posix()
    files = [*(ROOT / "analysis" / "calibration").rglob("*.py"), *(ROOT / "tests" / "calibration").rglob("*.py"),
             *(ROOT / "configs" / "calibration").rglob("*.json")]
    assert len(files) >= 10
    assert [str(f) for f in files if raw in f.read_text()] == []
    for f in files:  # nor is it built from parts, except in this test
        if f.suffix == ".py" and f.name != Path(__file__).name:
            strings = {n.value for n in ast.walk(ast.parse(f.read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
            assert "raw" not in strings, f
