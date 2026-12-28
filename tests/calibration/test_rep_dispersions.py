"""analysis/fitted_dispersions.py on constructed parameter files. The expected values are worked out by hand in
docs/review_responses/T2.4-expected.md, section 1."""
import json

import erratic_t24
import numpy as np
import pytest
import runkit
import sizes_t24

from analysis import fitted_dispersions
from analysis.calibration import fit, simulate

DROPPED, KEPT = "suspect days dropped", "suspect days kept"
QUANTILES = ("p10", "p25", "median", "p75", "p90")
SLOW, FAST, DRY = "perishable, under 2 units a day", "perishable, 2 units a day or more", "not perishable"
SHARES = ("share_of_item_stores", "share_of_expected_sales_value_at_list")


def constructed(zero_inflated=True, origin="simulated"):
    """Input A: department A has k = 1 to 10 and no extra zeros, department B k = 2 and a zero share of 0.5; five items at
    two stores each."""
    items = [("A", "short", f"a{i}") for i in range(5)] + [("B", "non_perishable", f"b{i}") for i in range(5)]
    rows = [{"item": item, "store": store, "k_hat": k, "k": k, "zero_share": 0.5 if zero_inflated and dept == "B" else 0.0, "list_price_cents": [100]}
            for i, (dept, _, item) in enumerate(items) for j, store in enumerate(("S1", "S2")) for k in [2.0 * i + j + 1 if dept == "A" else 2.0]]
    return {"data_origin": origin, "fitted": {"specification": {"zero_inflated": zero_inflated}, "item_stores": rows,
                                              "skus": [{"item": item, "dept": dept, "shelf_class": shelf} for dept, shelf, item in items]}}


def one_fit(table, units=lambda x: 1.0, size=lambda x: (x["k"], x["zero_share"])):
    """What estimates.json has of one fit. units and size: an item-store's m, and its k and zero share."""
    out = {x["dept"]: {"item_stores": [], "window_levels": []} for x in table["fitted"]["skus"]}
    dept = {x["item"]: x["dept"] for x in table["fitted"]["skus"]}
    for x in table["fitted"]["item_stores"]:
        name, (k, pi) = {"item": x["item"], "store": x["store"]}, size(x)
        out[dept[x["item"]]]["item_stores"].append(name | {"log_k": [np.log(k), 0.1], "logit_pi": [np.log(pi / (1 - pi)) if pi else -800.0, 0.1]})
        out[dept[x["item"]]]["window_levels"].append(name | {"log_expected_demand": [9.0, np.log(units(x))]})  # an earlier window, and the dev window
    return out


def input_d(price=1.0, unchanged=(), changed=()):
    """Input D of section 6, with another list price for a0 to a4. unchanged, changed: item-stores that differ from it with the days kept."""
    dropped = {"a": (1, 1.0, 0.0), "b": (4, 4.0, 0.0), "c": (0.25, 2.0, 0.5)}  # m, k, pi
    kept = {"a": (0.5, 1 / 6, 0.0), "b": (2, 2 / 3, 0.0), "c": (0.25, 2.0, 0.5)}
    at = lambda x: (kept if (x["item"], x["store"]) not in unchanged and (x["store"] == "S1" or (x["item"], x["store"]) in changed) else dropped)[x["item"][0]]
    shelf = {"a": "short", "b": "medium", "c": "non_perishable"}
    table = {"data_origin": "simulated", "fitted": {
        "specification": {"zero_inflated": True}, "skus": [{"item": f"{g}{i}", "dept": g.upper(), "shelf_class": shelf[g]} for g in "abc" for i in range(5)],
        "item_stores": [{"item": f"{g}{i}", "store": s, "k": dropped[g][1], "zero_share": dropped[g][2], "list_price_cents": [7, 100 * (price if g == "a" else 1.0)]}
                        for g in "abc" for i in range(5) for s in ("S1", "S2")]}}
    return table, {"primary": one_fit(table, lambda x: dropped[x["item"][0]][0]), "keeps_suspect_days": one_fit(table, lambda x: at(x)[0], lambda x: at(x)[1:])}


@pytest.fixture
def run(tmp_path, monkeypatch):
    """The open and the closed record that the program writes for a parameter file and the estimates of both fits: the same ones, if none are given."""
    def go(table, estimates=None):
        blobs, out = tmp_path / "fit" / "blobs", tmp_path / "out"
        blobs.mkdir(parents=True)
        out.mkdir()
        (blobs / "parameters.json").write_text(json.dumps(table))
        (blobs / "estimates.json").write_text(json.dumps(estimates or dict.fromkeys(("primary", "keeps_suspect_days"), one_fit(table))))
        (blobs / "test_store_parameters.json").write_text("no JSON: this file stays closed")
        monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
        fitted_dispersions.main([str(tmp_path / "fit")])
        return tuple(json.loads((out / name).read_text()) for name in ("result.json", f"blobs/{fit.WHOLE}"))
    return go


def shown(items, *values):
    return {"items": items, **{q: pytest.approx(v) for q, v in zip(QUANTILES, values, strict=True)}}


def test_quantiles_over_all_by_department_and_by_class(run):
    report, whole = run(constructed())
    a, two, half = shown(5, 1.9, 3.25, 5.5, 7.75, 9.1), shown(5, *[2] * 5), shown(5, *[0.5] * 5)
    groups = lambda b: {"by_dept": {"A": a, "B": b}, "by_class": {"short": a, "medium": {"items": 0}, "non_perishable": b}}
    assert report["k"] == {**shown(10, 2, 2, 2, 5.25, 8.1), **groups(two)}
    units = {**{name: {"items": 0} for name in ("below 0.5", "0.5 to 1", "2 to 4", "4 or more")}, "1 to 2": shown(10, 0.5, 0.5, 0.75, 5.25, 8.1)}
    assert report["plain_size"] == {name: {**units["1 to 2"], **groups(half), "by_units_a_day": units} for name in (DROPPED, KEPT)}
    assert report == whole and report["metrics"] == {"item_stores": 20}


def test_the_plain_size_has_the_variance_of_the_zero_inflated_form():
    """Two pairs by hand, and the variances worked out at a mean of 3 before the extra zeros."""
    assert [fitted_dispersions.plain_size(k, pi) for k, pi in ((1.0, 0.2), (0.5, 0.0))] == pytest.approx([2 / 3, 0.5])
    k, pi, lam = 1.5, 0.3, 3.0
    mean, square = (1 - pi) * lam, (1 - pi) * (lam + lam**2 / k + lam**2)
    assert mean + mean**2 / fitted_dispersions.plain_size(k, pi) == pytest.approx(square - mean**2)


def test_a_small_department_closes_every_department_and_nothing_else(run):
    table = constructed()
    table["fitted"]["skus"][-1]["dept"] = "C"
    report, whole = run(table)
    for size in (lambda r: r["k"], lambda r: r["plain_size"][DROPPED], lambda r: r["plain_size"][KEPT]):
        assert size(report)["by_dept"] == {d: {"items": n, "says": fit.TOO_FEW} for d, n in (("A", 5), ("B", 4), ("C", 1))}
        assert size(whole)["by_dept"]["A"]["median"] == 5.5
        assert {k: v for k, v in size(report).items() if k != "by_dept"} == {k: v for k, v in size(whole).items() if k != "by_dept"}


def test_the_plain_size_of_a_negative_binomial_is_k_itself(run):
    table = constructed(zero_inflated=False)
    est = one_fit(table)
    for d in est.values():
        for x in d["item_stores"]:
            del x["logit_pi"]
    report, _ = run(table, {"primary": est, "keeps_suspect_days": est})
    a, two = shown(5, 1.9, 3.25, 5.5, 7.75, 9.1), shown(5, *[2] * 5)
    for t in (report["k"], *report["plain_size"].values()):
        assert t["by_dept"] == {"A": a, "B": two} and {q: t[q] for q in ("items", *QUANTILES)} == shown(10, 2, 2, 2, 5.25, 8.1)


def test_the_size_is_the_one_that_a_world_carries(run):
    table = constructed(zero_inflated=False)
    for x in table["fitted"]["item_stores"]:
        x["k_hat"], x["k"] = 0.004, 0.01
    report, _ = run(table, dict.fromkeys(("primary", "keeps_suspect_days"), one_fit(table, size=lambda x: (0.004, 0.0))))
    assert report["k"]["median"] == 0.01 and [t["median"] for t in report["plain_size"].values()] == pytest.approx([0.01, 0.01])


# ---------------------------------------------------------------- both fits side by side (section 6)
def test_the_plain_sizes_of_both_fits(run):
    report, whole = run(*input_d())
    a, b, c = (shown(5, *v) for v in ([1] * 5, [4] * 5, [0.5] * 5))
    a_kept, b_kept = shown(5, 1 / 6, 1 / 6, 7 / 12, 1, 1), shown(5, 2 / 3, 2 / 3, 7 / 3, 4, 4)
    none = {"items": 0}
    rows = lambda a, b: {"by_dept": {"A": a, "B": b, "C": c}, "by_class": {"short": a, "medium": b, "non_perishable": c}, "by_units_a_day": {"below 0.5": c, "0.5 to 1": none, "1 to 2": a, "2 to 4": none, "4 or more": b}}
    assert report["plain_size"] == {DROPPED: {**shown(15, 0.5, 0.5, 1, 4, 4), **rows(a, b)}, KEPT: {**shown(15, 1 / 6, 0.5, 7 / 12, 1, 4), **rows(a_kept, b_kept)}}
    assert report == whole


def test_the_ratios_of_the_two_fits(run):
    report, _ = run(*input_d())
    one = shown(5, *[1] * 5)
    assert report["ratio_of_c"] == {**shown(15, 1, 1, 1, 2, 2), "by_group": {SLOW: shown(5, 1, 1, 1.5, 2, 2), FAST: shown(5, 1, 1, 1.5, 2, 2), DRY: one}}
    assert report["ratio_of_the_means"] == {**shown(15, 0.5, 0.5, 1, 1, 1), "by_group": {SLOW: shown(5, 0.5, 0.5, 0.75, 1, 1), FAST: shown(5, 0.5, 0.5, 0.75, 1, 1), DRY: one}}


def of_shares(report):
    return {name: [t.get(s) for s in SHARES] for name, t in report["ratio_of_c_1.10_or_more"].items()}


@pytest.mark.parametrize("change,slow,fires", [
    ({}, (0.25, 0.1), False), ({"price": 1.01}, (0.25, 5.05 / 50.1), True), ({"price": 0.5, "changed": [("a0", "S2")]}, (0.3, 3 / 45), True)],
    ids=["exactly a quarter and exactly 10%", "above it in value", "above it in number"])
def test_the_trigger(run, change, slow, fires):
    report, _ = run(*input_d(**change))
    value = 50 if "price" not in change else 40 + 10 * change["price"]
    assert of_shares(report) == {SLOW: pytest.approx(slow), FAST: pytest.approx([0.25, 20 / value]), DRY: [0, 0]}
    assert report["trigger"] == {"fires": fires, "the_faster_perishables_pass_a_limit_by_themselves": True, "more_of_them_sell_2_units_a_day_or_more_than_less": False}
    assert report["more_than"] == dict(zip(SHARES, (0.25, 0.1), strict=True))


def test_it_says_where_the_rule_would_look_the_wrong_way(run):
    assert run(*input_d(changed=[("b0", "S2")]))[0]["trigger"] == {"fires": False, "the_faster_perishables_pass_a_limit_by_themselves": True, "more_of_them_sell_2_units_a_day_or_more_than_less": True}


def test_the_borders_of_the_trigger_and_of_the_rows(run):
    """Five item-stores of 12 perishable ones at 1.10 and just under 2 a day; one at 1.0999, and one at 2 a day, count elsewhere. One is not perishable."""
    m = np.array([1.999] * 6 + [2.0] + [1.0] * 6)
    out = fitted_dispersions.trigger(np.array([1.1] * 5 + [1.0999, 1.1] + [1.0] * 6), m, np.ones(13), np.arange(13) < 12, np.arange(13))
    assert [out["ratio_of_c_1.10_or_more"][g]["share_of_item_stores"] for g in (SLOW, FAST)] == [5 / 12, 1 / 12]
    table = constructed()
    of = lambda x: (0.5, 1, 2, 4, 0.499)[int(x["item"][1])]
    report, _ = run(table, dict.fromkeys(("primary", "keeps_suspect_days"), one_fit(table, of)))
    assert {name: t["items"] for name, t in report["plain_size"][DROPPED]["by_units_a_day"].items()} == dict.fromkeys(("below 0.5", "0.5 to 1", "1 to 2", "2 to 4", "4 or more"), 2)


@pytest.mark.parametrize("change,fires", [({}, False), ({"price": 10.0}, True)])
def test_one_to_four_items_close_their_share_and_not_the_answer(run, change, fires):
    report, whole = run(*input_d(unchanged=[("a4", "S1")], **change))
    slow, fast = (report["ratio_of_c_1.10_or_more"][g] for g in (SLOW, FAST))
    assert not set(SHARES) & set(slow) and slow["by_kind"]["in_it"] == {"items": 4, "says": fit.TOO_FEW} and fast["share_of_item_stores"] == 0.25
    assert whole["ratio_of_c_1.10_or_more"][SLOW]["share_of_item_stores"] == 0.2 and report["trigger"] == whole["trigger"] and report["trigger"]["fires"] == fires


def test_a_share_closes_if_it_would_give_away_a_few_items(run):
    """All perishables have a ratio of 2 but a0 and b0 at S2: 1 less the two shares would be theirs."""
    report, whole = run(*input_d(changed=[(f"{g}{i}", "S2") for g in "ab" for i in range(1, 5)]))
    assert of_shares(report)[SLOW] == [0.45, pytest.approx(9 / 50)] and of_shares(report)[FAST] == [None, None]
    assert of_shares(whole)[FAST] == [0.45, pytest.approx(36 / 50)] and report["trigger"]["fires"]


def test_a_share_closes_if_a_few_items_are_outside_it(run):
    """b0 is the only perishable item left beside a0 to a4, which are all in the share at both stores: the rest of it would be b0's."""
    table, estimates = input_d(changed=[(f"a{i}", "S2") for i in range(5)])
    for x in table["fitted"]["skus"][6:10]:
        x["shelf_class"] = "non_perishable"
    report, whole = run(table, estimates)
    assert of_shares(report)[SLOW] == [None, None] and of_shares(whole)[SLOW][0] == pytest.approx(10 / 12) and report["trigger"]["fires"]


def test_a_small_row_closes_alone(run):
    """b0 is not perishable here, so four faster perishables are left; and by class every row closes."""
    table, estimates = input_d()
    next(x for x in table["fitted"]["skus"] if x["item"] == "b0")["shelf_class"] = "non_perishable"
    report, _ = run(table, estimates)
    for name in ("ratio_of_c", "ratio_of_the_means"):
        assert report[name]["by_group"][FAST] == {"items": 4, "says": fit.TOO_FEW} and "median" in report[name]["by_group"][SLOW] and "median" in report[name]["by_group"][DRY]
    assert all("says" in t for t in report["plain_size"][KEPT]["by_class"].values()) and "median" in report["plain_size"][KEPT]["by_units_a_day"]["4 or more"]


def test_no_number_of_item_stores_by_row(run):
    """With it a closed row's would follow from the open ones."""
    report, _ = run(*input_d())
    assert all(set(t) <= {"items", *QUANTILES} for name in ("ratio_of_c", "ratio_of_the_means") for t in report[name]["by_group"].values())
    assert all(set(t) <= {"items", *QUANTILES} for each in report["plain_size"].values() for by in ("by_class", "by_dept", "by_units_a_day") for t in each[by].values())


def test_the_record_says_what_it_was_made_from(run, tmp_path):
    report, _ = run(constructed())
    assert [report[f"{name}_sha256"] for name in ("parameters", "estimates")] == [fit.sha256(tmp_path / "fit" / "blobs" / f"{name}.json") for name in ("parameters", "estimates")]
    assert report["fit"] == str((tmp_path / "fit").resolve())
    assert (report["data_origin"], report["specification"], report["code"]["tree"]) == ("simulated", {"zero_inflated": True}, fit.code_version()["tree"])


def test_an_old_copy_of_storegym_stops_it_on_recorded_sales_only(run, tmp_path, monkeypatch):
    monkeypatch.setattr(fit, "stale_files", lambda: ["world.py"])
    with pytest.raises(RuntimeError, match=r"world\.py"):
        run(constructed(origin="fitted-M5"))
    assert not (tmp_path / "out" / "result.json").exists()


def test_a_runs_own_parameter_file(few, tmp_path, monkeypatch):
    """The format that fit.py writes, with departments of five, four and one items. The run on them had a higher floor (conftest.py)."""
    monkeypatch.setattr(fit, "K_MIN", runkit.FLOOR)
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    fitted_dispersions.main([str(few.out)])
    report = json.loads((tmp_path / "result.json").read_text())
    k = np.array([x["k"] for x in few.fitted["item_stores"]])
    assert report["k"]["items"] == 10 and [report["k"][q] for q in QUANTILES] == pytest.approx(np.quantile(k, (0.1, 0.25, 0.5, 0.75, 0.9)))
    assert {g["items"] for g in report["k"]["by_dept"].values()} == {5, 4, 1} and all("says" in g for g in report["k"]["by_dept"].values())
    rows, whole = few.fitted["item_stores"], json.loads((tmp_path / "blobs" / fit.WHOLE).read_text())
    k, pi, units, price = np.array([[x["k"], x["zero_share"], np.exp(x["level"][-1]) * (1 - x["zero_share"]), x["list_price_cents"][-1]] for x in rows]).T
    of = lambda t, x: [t[q] for q in QUANTILES] == pytest.approx(np.quantile(x, (0.1, 0.25, 0.5, 0.75, 0.9)))
    assert of(whole["plain_size"][DROPPED], (1 - pi) / (1 / k + pi)) and not of(whole["plain_size"][KEPT], (1 - pi) / (1 / k + pi))
    shelf = {x["item"]: x["shelf_class"] for x in few.fitted["skus"]}
    est, order = json.loads((few.out / "blobs" / "estimates.json").read_text())["keeps_suspect_days"], [(x["item"], x["store"]) for x in rows]
    m2 = {(x["item"], x["store"]): np.exp(x["log_expected_demand"][-1]) for d in est.values() for x in d["window_levels"]}
    s2 = {(x["item"], x["store"]): (1 - p) / (1 / min(max(np.exp(x["log_k"][0]), fit.K_MIN), fit.K_MAX) + p) for d in est.values() for x in d["item_stores"] for p in [1 / (1 + np.exp(-x["logit_pi"][0])) if "logit_pi" in x else 0.0]}
    ratio = np.array([np.sqrt(1 / m2[o] + 1 / s2[o]) for o in order]) / np.sqrt(1 / units + (1 / k + pi) / (1 - pi))
    fresh = np.array([shelf[x["item"]] != "non_perishable" for x in rows])
    slow = fresh & (units < 2) & (ratio >= 1.10)
    assert of(whole["ratio_of_c"], ratio) and of(whole["ratio_of_the_means"], np.array([m2[o] for o in order]) / units)
    assert of_shares(whole)[SLOW] == pytest.approx([slow.sum() / fresh.sum(), (price * units)[slow].sum() / (price * units)[fresh].sum()])


# ---------------------------------------------------------------- sizes_t24.py, the study of simulated sets behind one sentence of the report
def test_errors_of_the_sizes_by_what_an_item_store_sells():
    """Two that sell 0.1 and 0.4 a day miss by a factor e upwards and downwards, two stores of one item that sell 3 a day by nothing."""
    k = np.array([[1.0, 1.0, 2.0, 2.0], [np.e, 1 / np.e, 2.0, 2.0]])
    out = sizes_t24.errors(k, k[:, [0, 0, 2, 2]], np.array([0.1, 0.4, 3.0, 3.0]), np.array(["a", "b", "c", "c"]))
    at = lambda *x: dict(zip(("mean_error", "standard_error", "rms_error"), map(pytest.approx, x), strict=True))
    assert out["0 to 0.5"] == {"item_stores": 2, "k": at(0, 1, 1), "plain": at(1, 0, 1)}
    nothing = {"mean_error": 0, "standard_error": None, "rms_error": 0}  # one item tells nothing of the spread between items
    assert out["2 to 4"] == {"item_stores": 2, "k": nothing, "plain": nothing} and out["4 or more"] == {"item_stores": 0}


def test_an_items_stores_are_one_cluster():
    """Section 8 by hand. As four items the standard error would be the square root of 1/3."""
    e = np.array([1.0, 1.0, -1.0, -1.0])
    assert sizes_t24.standard_error(e, np.array(["a", "a", "b", "b"])) == pytest.approx(1) and sizes_t24.standard_error(e, np.arange(4)) == pytest.approx(3**-0.5)


def test_items_of_two_sets_are_two_clusters():
    """The sets give their items the same names."""
    row = {"item": "a", "store": "S1", "k": 1.0, "zero_share": 0.0}
    one, two = (sizes_t24.pairs(name, {"item_stores": [row]}, [row], {("a", "S1"): 1.0})["item"] for name in ("recovery-nb", "recovery-changes"))
    assert one[0] != two[0]


def test_the_sets_of_very_erratic_sellers(monkeypatch):
    """They differ from recovery-nb as section 8 says, and from each other in the stockouts only."""
    base, first, second = simulate.load_set("recovery-nb"), *(erratic_t24.load(name) for name in ("erratic", "erratic-stockouts"))
    differ = lambda a, b: {key for key in a.keys() | b.keys() if a.get(key) != b.get(key)} - {"use"}
    assert differ(base, first) == {"seed", "level_mean", "log_k_mean", "log_k_sd"} and differ(first, second) == {"stockout_share", "stockout_runs", "stockout_length"}
    assert not differ(second, simulate.load_set("recovery-zinb")) & {"stockout_share", "stockout_runs", "stockout_length"}
    assert first["seed"] not in {s["seed"] for s in json.loads(simulate.CONFIG.read_text())["sets"].values()}
    monkeypatch.setattr(simulate, "load_set", {"erratic": first, "erratic-stockouts": second}.get)
    truth, other = (sizes_t24.drawn_again(name)["item_stores"] for name in ("erratic", "erratic-stockouts"))
    k = np.array([x["k"] for x in truth])
    assert truth == other and 0.85 < ((k > 0.2) & (k < 0.6)).mean() < 0.95 and (k <= 0.5).mean() > 0.6


def test_a_set_of_very_erratic_sellers_is_fitted_and_compared(tmp_path, monkeypatch):
    """The two programs one after the other, on a small set with stockouts. Such a set is pooled with no other."""
    small = simulate.load_set("small") | {"items": runkit.MANY, "stockout_share": 1.0, "log_k_mean": -0.8, "log_k_sd": 0.33}  # about half of the sizes are below 0.5
    monkeypatch.setattr(erratic_t24, "load", lambda _: small)
    run, out = tmp_path / "R-1", tmp_path / "out"
    run.mkdir(), out.mkdir()
    monkeypatch.setenv("HARNESS_RUN_DIR", str(run))
    erratic_t24.main(["erratic-stockouts", "--jobs", "1"])
    told, note = (json.loads((run / f"{name}.json").read_text()) for name in ("result", "true_values"))
    assert (told["set"], told["data_origin"], told["metrics"]["stockouts"]) == ("erratic-stockouts", "simulated", 47 * 5) and len(note["truth"]["stockouts"]) == 47 * 5
    monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
    sizes_t24.main([str(run)])
    record = json.loads((out / "result.json").read_text())
    x, (table, estimates) = record["sets"]["erratic-stockouts"], (json.loads((run / "blobs" / "fit" / "blobs" / f"{name}.json").read_text()) for name in ("parameters", "estimates"))
    table = table["fitted"]["item_stores"]
    size = lambda k, pi: (1 - pi) / (1 / k + pi)
    true = {(y["item"], y["store"]): size(y["k"], y["zero_share"]) for y in note["truth"]["item_stores"]}
    few = {"true": [true[y["item"], y["store"]] for y in table], "suspect days dropped": [size(y["k"], y["zero_share"]) for y in table],
           "suspect days kept": [size(np.exp(y["log_k"][0]), 1 / (1 + np.exp(-y["logit_pi"][0])) if "logit_pi" in y else 0.0) for d in estimates["keeps_suspect_days"].values() for y in d["item_stores"]]}
    few = {name: sum(v <= 0.5 for v in values) for name, values in few.items()}
    assert x["plain_size_of_0.5_or_less"] == few and len({*few.values()}) == 3 and 0 < min(few.values()) and max(few.values()) < len(table)
    assert record["by_units_a_day"] == {} and x["stockouts"] == 47 * 5 and x["item_stores"] == len(table) == sum(b["item_stores"] for b in x["by_units_a_day"]["suspect days dropped"].values())
    assert x["by_units_a_day"]["suspect days dropped"] != x["by_units_a_day"]["suspect days kept"]
    assert x["share_of_listed_days_flagged"] == json.loads((run / "blobs" / "fit" / "result.json").read_text())["days"]["suspect"]["share"] > 0
    told["code"]["tree"] = "0" * 64
    (run / "result.json").write_text(json.dumps(told))
    with pytest.raises(ValueError, match="fitting code"):
        sizes_t24.main([str(run)])


def test_the_stockouts_of_the_set_that_is_not_kept(tmp_path, monkeypatch):
    """They come from the run that wrote it, which has to have written the files that the fit read."""
    hashes = {"calendar.csv": "a", "sales_train_evaluation.csv": "b", "sell_prices.csv": "c"}
    (tmp_path / "result.json").write_text(json.dumps({"set": "full-size", "metrics": {"stockouts": 18}, "files": {**hashes, "SIMULATED.json": "d"}}))
    assert sizes_t24.written(tmp_path, {"inputs": {"sha256": {**hashes, "operating_t25.json": "e"}}}) == 18
    with pytest.raises(ValueError, match="another set"):
        sizes_t24.written(tmp_path, {"inputs": {"sha256": {**hashes, "sell_prices.csv": "x"}}})


def test_the_true_values_drawn_again_are_those_of_the_set(done):
    """The set full-size is not kept. Here a set of the same generator is, with its note."""
    from analysis.calibration import m5
    note = json.loads((done.folder / m5.NOTE).read_text())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(simulate, "load_set", lambda _: note["set"])
        again = json.loads(json.dumps(sizes_t24.drawn_again("small")))
    assert again["item_stores"] == note["truth"]["item_stores"] and [x["elasticity"] for x in again["items"]] == [x["elasticity"] for x in note["truth"]["items"]]


def test_the_sizes_with_suspect_days_kept_are_that_fits(done):
    """Read from the primary fit's estimates in the same way, they are the parameter file's own sizes and zero shares."""
    est = json.loads((done.out / "blobs" / "estimates.json").read_text())
    own = sizes_t24.kept({"keeps_suspect_days": est["primary"]})
    of = lambda rows: {(x["item"], x["store"]): (pytest.approx(x["k"]), pytest.approx(x["zero_share"])) for x in rows}
    assert of(own) == {(x["item"], x["store"]): (min(max(x["k_hat"], fit.K_MIN), fit.K_MAX), x["zero_share"]) for x in done.fitted["item_stores"]}
    assert {(x["item"], x["store"]) for x in sizes_t24.kept(est)} == set(of(own))
