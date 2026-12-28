"""T2.4's run, end to end, on simulated sales (runkit.Done, the fixture `done`). Expected values are recomputed here
from the simulated files, from the files the run wrote and from the rules' words, not taken from the code. Whether the
estimates are near the true values is not asked here: that is the recovery run's question."""
import ast
import dataclasses
import datetime as dt
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import runkit
from runkit import EXTRA, LAST_DEV, OPERATING, T, groups, numbers, run_fit, world
from scipy.stats import nbinom

import storegym
from analysis.calibration import fit, m5, model, rules, worldcheck
from scripts import check_param_file
from storegym import params
from storegym.world import SOURCES

ROOT = Path(__file__).resolve().parents[2]
CLASSES = ("short", "medium", "non_perishable")
KINDS = ("primary", "keeps_suspect_days", "unpooled")
FIRST, LAST_TRAIN = 205, 384  # the train window at T = 980 (protocol 3.3), by hand
GRID = (50, 60, 70, 80, 90, 100, 110, 120)


# ---------------------------------------------------------------- what was read
def test_the_reads_follow_the_leakage_rules(done):
    """Protocol 3.5's assertions 3 to 5: no reserve store; a test store in no chain-wide quantity but the question which
    items are listed; no train-and-dev row after the last dev day; P19, P20 and P22 on train windows only (E5). A
    reference price reads the 26 weeks before its day."""
    ours, theirs = done.split["train_dev"], done.split["test"]
    want = [("sku_rule", "prices", sorted(ours + theirs), FIRST - 182, T), ("sku_rule", "sales", ours, FIRST, LAST_TRAIN), ("P22", "sales", ours, FIRST, LAST_TRAIN),
            ("P19_P20", "prices", ours, FIRST - 182, LAST_TRAIN), *(("fit", t, ours, 1, LAST_DEV) for t in ("sales", "prices")),
            *(("test_fit", t, theirs, 1, T) for t in ("sales", "prices")), ("an extra read", "sales", ours[:1], 2, 3)]
    for reads in (done.fitted["inputs"] + done.test_stores["inputs"], done.result["inputs"]["reads"]):
        assert sorted(tuple(r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")) for r in reads) == sorted(want)
    assert done.result["stores"] == done.split


def test_the_parameter_files_list_the_reads_that_were_made(done):
    """T2.6's split test reads these lists. A list built from the plan would lack the read that the test run was made to
    make beside it (runkit.Done), and the test could never fail."""
    n, ours, theirs = len(done.items), done.fitted["inputs"], done.test_stores["inputs"]
    assert {**EXTRA, "stores": done.split["train_dev"][:1]} in ours and {r["purpose"] for r in theirs} == {"test_fit"} and "test_fit" not in {r["purpose"] for r in ours}
    assert {(r["purpose"], r["items"], r["rows"]) for r in ours + theirs if r["table"] == "sales" and r["purpose"] in ("P22", "fit", "test_fit")} == {(k, n, 2 * n) for k in ("P22", "fit", "test_fit")}


def test_the_parameter_file_names_every_store_and_the_calendar_it_was_fitted_with(done):
    """For T2.6, which writes the assignment of protocol 3.2 and must use the same calendar (T2.6c, 2.4)."""
    assert done.fitted["stores"] == done.files.states and done.split["reserve"] in done.fitted["stores"]
    assert list(done.fitted["stores"]) == sorted(done.files.states)
    assert done.fitted["calendar_sha256"] == hashlib.sha256((done.folder / "calendar.csv").read_bytes()).hexdigest()


def test_items_are_the_protocols(done):
    """Fewer than 50 are eligible here, so every eligible item is used, in hash order, and the shortfall is recorded."""
    stores = done.split["train_dev"] + done.split["test"]
    foods = sorted({s[0] for s in done.files.series if s[2] == "FOODS"})
    listed = done.files.listed(foods, stores, 1, T, "test")
    whole = listed[:, :, np.unique((np.arange(FIRST - 182, T + 1) - 1) // 7)].all(axis=(1, 2))
    foods = [x for x, w in zip(foods, whole, strict=True) if w]
    y = done.files.sales(foods, done.split["train_dev"], FIRST, LAST_TRAIN, "test")
    volume = {x: v.sum() for x, v in zip(foods, y, strict=True) if (v > 0).mean() >= 0.1}
    assert done.items == sorted(volume, key=lambda x: m5.prereg_hash("sku", x)) and len(done.items) > 10
    assert done.result["items"]["shortfall"] == 50 - len(volume)
    ranked = sorted(volume, key=lambda x: (-volume[x], m5.prereg_hash("sku", x)))
    group = {x: g + 1 for g, part in enumerate(np.array_split(ranked, 5)) for x in part}
    assert [x["volume_group"] for x in done.skus] == [group[x] for x in done.items]
    assert [x["shelf_class"] for x in done.skus] == rules.shelf_classes(done.items)


def test_one_unit_on_a_tenth_of_the_item_store_days_is_enough_and_less_is_not():
    """Protocol 3.4 item 3, with the stores pooled: 'a' sells one unit on exactly a tenth of its item-store-days, all of
    them at one store, and 'b' more units on one day fewer."""
    win, week = m5.windows(T), np.arange(T) // 7
    days = win["train"][-1][1] - win["train"][0][0] + 1
    assert 2 * days % 10 == 0

    def sales(items, stores, first, last, purpose):
        y = np.zeros((len(items), len(stores), last - first + 1), dtype=int)
        for i, item in enumerate(items):
            y[i, 0, :2 * days // 10 - (item == "b")] = {"a": 1, "b": 9}[item]
        return y

    files = SimpleNamespace(series=[("a", "D", "FOODS"), ("b", "D", "FOODS")], T=T, calendar=SimpleNamespace(week=week), sales=sales,
                            listed=lambda foods, stores, *_: np.ones((len(foods), len(stores), week[-1] + 1), dtype=bool))
    assert fit.choose(files, {"train_dev": ["s", "t"], "test": ["u"]}, win).items == ["a"]


# ---------------------------------------------------------------- where each value is written
def of_single_items(run) -> set:
    """Every number that a closed file of the run gives for one item or one item-store. In skus.json each item also has its
    department's elasticity, which is not its own."""
    report = [{k: v for k, v in x.items() if k != "beta_department"} for x in run.sku_report]
    by_item = [e[k] for fits in (*run.estimates.values(), run.test_stores["report"]["estimates"]) for e in fits.values() for k in ("item_stores", "window_levels", "elasticity") if k in e]
    return numbers([by_item, report, run.skus, run.fitted["item_stores"], run.test_stores["item_stores"]])


def without_quantiles(x):
    """A record without its quantiles and ends over the items of a group. Such a number is one item's by nature, and may
    be published if at least five stand behind it (event 2914)."""
    if isinstance(x, list):
        return [without_quantiles(v) for v in x]
    return {k: without_quantiles(v) for k, v in x.items() if k not in ("envelope", "by_rests_on", "price_variation", "median_lift", "largest_lift")} if isinstance(x, dict) else x


OF_DAYS = ("share_off_reference", "lasting_share_at_level", "price_variation")  # of a department (D-0409; test_cal_days.py)


def test_no_value_of_an_item_and_no_table_by_item_is_in_the_open_record(done):
    """The repository is public. Hari's answer to Q-020 (event 701) allows no file of fitted parameters, and D-0307 keeps
    every table or count by item out of git. They lie under the run's blobs folder, which git ignores."""
    closed = ("parameters", "test_store_parameters", "estimates", "skus", "weak_estimates", "result_with_small_groups")
    assert {f.relative_to(done.out).as_posix() for f in done.out.rglob("*") if f.is_file()} == {"result.json", *(f"blobs/{name}.json" for name in closed)}
    text = (done.out / "result.json").read_text()
    assert not [i for i in {x[0] for x in done.files.series} if i in text]
    beta_d = {e["department"][0] for kind in KINDS[:2] for e in done.estimates[kind].values()}  # also the estimate of an item whose price never moved
    assert len(of_single_items(done)) > 1000 and of_single_items(done) & numbers(without_quantiles(done.result)) <= beta_d


def test_no_number_of_a_group_of_fewer_than_five_items_is_in_the_open_record(few):
    """D-0329, on the integrity-auditor's case: the elasticity of a department with one item is that item's. The closed
    record has all numbers, and the open one those of the department with five items and of all ten."""
    assert Counter(few.dept.tolist()) == {"FOODS_1": 5, "FOODS_2": 4, "FOODS_3": 1}
    small = [g for g in groups(few.whole) if 0 < g["items"] < 5]
    of_small_departments = [e for fits in few.estimates.values() for d, e in fits.items() if d != "FOODS_1"]
    for closed in (of_single_items(few), numbers(small), numbers(of_small_departments)):
        assert len(closed) > 100 and not closed & numbers(without_quantiles(few.result))
    shown = [g for g in groups(few.result) if 0 < g["items"] < 5]
    assert shown and all(set(g) - {"dept"} == {"items", "says"} for g in shown)


def test_a_group_of_five_items_is_shown_and_a_smaller_one_keeps_its_name_and_number(few):
    whole, record, says = few.whole, few.result, {"says": fit.TOO_FEW}
    assert [x["items"] for x in whole["departments"]] == [5, 4, 1] and all("beta_d" in x for x in whole["departments"])
    unnumbered = lambda v: {k: unnumbered(w) for k, w in v.items() if k != "items"} if isinstance(v, dict) else v
    first = {k: unnumbered(fit.published(v)) if k in OF_DAYS else v for k, v in whole["departments"][0].items()}
    assert record["departments"] == [first, {"dept": "FOODS_2", "items": 4, **says}, {"dept": "FOODS_3", "items": 1, **says}]
    tables = lambda r: [*r["fits"].values(), *(c["fits"] for c in r["candidates"]), r["level_correlation"]]
    for a, b in zip(tables(whole), tables(record), strict=True):
        assert set(a["FOODS_1"]) > {"items"} and b == {"FOODS_1": a["FOODS_1"], "FOODS_2": {"items": 4, **says}, "FOODS_3": {"items": 1, **says}}
    of_source = Counter(x["source"] for x in few.skus)
    assert {k: x["items"] for k, x in record["lift_above_8"].items()} == {k: of_source[k] for k in SOURCES} and max(of_source.values()) >= 5 > min(of_source.values())
    assert all(record["lift_above_8"][k] == ({"items": n, **says} if 0 < n < 5 else whole["lift_above_8"][k]) for k, n in of_source.items())
    same = ("metrics", "selected", "holdout_checks", "items", "stores", "questions_for_hari")
    assert {k: record[k] for k in same} == {k: whole[k] for k in same} and set(record) == set(whole) | {"jobs", "seconds", "memory_bytes"}


def test_tables_that_add_up_to_a_printed_total_show_no_group_beside_a_small_one(few):
    """D-0329: nothing that is left out may be found by subtraction. The days, the sources and the share that is not `data`
    stand over all items too, and how many items a class or a source has is always printed. Here the perishable SKUs and
    FOODS_1 have five items or more, and would give away the non-perishable SKUs and the other departments."""
    whole, record = few.whole, few.result
    closed = lambda sizes: {k: {"items": n, "says": fit.TOO_FEW} for k, n in sizes.items()}
    of_class = {c: sum(x["shelf_class"] == c for x in few.skus) for c in CLASSES}
    parts = {"perishable": of_class["short"] + of_class["medium"], "non_perishable": of_class["non_perishable"]}
    assert max(of_class.values()) < 5 <= parts["perishable"] and 0 < parts["non_perishable"] < 5
    counts = lambda r: [*r["source_counts"]["candidates"], *(r["source_counts"][k] for k in (*KINDS, "primary_clustered"))]
    days = {k: fit.published(v) if k != "by_class" else v for k, v in whole["days"].items()}  # D-0409's form, and nothing else is another
    pairs = [(days, record["days"], of_class), (whole["not_data_share"], record["not_data_share"], parts), *((a, b, of_class) for a, b in zip(counts(whole), counts(record), strict=True))]
    assert len(pairs) == 2 + 24 + 4
    for a, b, sizes in pairs:
        assert b == {**a, "by_class": closed(sizes)} and {k: v["items"] for k, v in a["by_class"].items()} == sizes and all(len(v) > 1 for v in a["by_class"].values())
    assert set(whole["perishables_without_a_markdown"]["by_dept"]["FOODS_3"]) == {"items", "perishable_skus", "without_a_markdown"}
    assert record["perishables_without_a_markdown"] == {"by_dept": closed({"FOODS_1": 5, "FOODS_2": 4, "FOODS_3": 1})}


def test_what_is_published_of_a_group():
    """D-0329's rule. A group of no item has nothing to hide, and its note stays."""
    says, table = {"says": fit.TOO_FEW}, lambda n: {"dept": "D", "items": n, "beta_d": -2.0, "fit": {"omega": 0.7}}
    assert "fewer than five" in fit.TOO_FEW and f"blobs/{fit.WHOLE}" in fit.TOO_FEW
    assert fit.published([table(n) for n in (0, 1, 4, 5)]) == [table(0), {"dept": "D", "items": 1, **says}, {"dept": "D", "items": 4, **says}, table(5)]
    assert fit.published({"a": {"items": 5, "of one": {"items": 1, "lift": 3.0}}, "items": {"foods": 3}}) == {"a": {"items": 5, "of one": {"items": 1, **says}}, "items": {"foods": 3}}


def test_what_is_left_out_cannot_be_found_by_subtraction():
    """D-0329. A class or a department that is left out could be found from the sum over all of them and the others. So if
    one is too small, a table that adds up gives none. The drawn SKUs are given by source instead of their sum, since a
    fixed sentence of 5.2 needs the number of the `data` SKUs (event 3188). In a list of departments only the numbers of
    items inside them add up, as those of the drawn SKUs do to the number of all drawn SKUs, and those of the SKUs whose
    price moved to all SKUs but the ones with no estimate of their own. A group inside each class, as its `data` SKUs are,
    adds up as the classes do."""
    says = {"says": fit.TOO_FEW}
    assert "of a group of fewer than five items" in fit.TOO_FEW  # below, a group of seven and a sum of twelve are told it too, so it may not be said of them
    for by in ("by_class", "by_dept", "by_rests_on"):
        days = lambda *n: {"listed": 60, by: {c: {"items": k, "listed": 5 * k} for c, k in zip("ABC", n, strict=True)}}  # noqa: B023
        assert fit.published(days(5, 7, 0)) == days(5, 7, 0)
        assert fit.published(days(2, 7, 5)) == {"listed": 60, by: {c: {"items": k, **says} for c, k in zip("ABC", (2, 7, 5), strict=True)}}
    drawn = lambda n, weak: {"items": n + weak, "rest": 4, "by_source": {"data": {"items": n, "rest": 3}, "weak": {"items": weak, "rest": 1}}}
    assert fit.published([drawn(9, 5), drawn(9, 0)]) == [drawn(9, 5), drawn(9, 0)]  # here it is the sum that is left out
    assert fit.published(drawn(9, 3)) == {"items": 12, **says, "by_source": {"data": {"items": 9, "rest": 3}, "weak": {"items": 3, **says}}}
    # how many rest on their department is the sum again, so the split by it goes with the sum
    split = {"by_rests_on": {"own": {"items": 7, "up": 1.2}, "department": {"items": 5, "up": 1.4}}}
    assert fit.published(drawn(7, 5) | split) == drawn(7, 5) | split and fit.published(drawn(9, 3) | split) == fit.published(drawn(9, 3))
    data = lambda n: {"items": n, "rest": 1}
    shares = lambda p, n: {"items": 20, "share": 0.4, "data": data(p + n), "by_class": {"P": {"items": 12, "share": 0.3, "data": data(p)}, "N": {"items": 8, "share": 0.5, "data": data(n)}}}
    assert fit.published([shares(7, 5), shares(7, 0)]) == [shares(7, 5), shares(7, 0)]
    beside = fit.published(shares(8, 3))
    assert beside == shares(8, 3) | {"by_class": {"P": {"items": 12, "share": 0.3, "data": {"items": 8, **says}}, "N": {"items": 8, "share": 0.5, "data": {"items": 3, **says}}}}
    dept = lambda n, drawn: {"dept": "D", "items": n, "s_d": 0.1, "drawn": {"items": drawn, "sd": 0.2}, "price_variation": {"sd": {"items": drawn, "median": 0.3}}}
    assert fit.published([dept(9, 7), dept(6, 5), dept(8, 4)]) == [dept(9, 7), dept(6, 5), dept(8, 4) | {"drawn": {"items": 4, **says}, "price_variation": {"sd": {"items": 4, **says}}}]
    assert fit.published([dept(9, 7), dept(1, 1), dept(8, 4)]) == [
        dept(9, 7) | {"drawn": {"sd": 0.2}, "price_variation": {"sd": {"median": 0.3}}}, {"dept": "D", "items": 1, **says}, dept(8, 4) | {"drawn": says, "price_variation": {"sd": says}}]


def test_no_count_that_is_left_out_can_be_worked_out_from_the_open_record():
    """D-0329, for how many SKUs rest on their department: every mix of 0, 3 or 5 SKUs by class and source, each with every
    number of them that do. Mixes with the same open record are put together, and they must differ in each count that it
    leaves out. Only if none or all of five `data` SKUs or more do, which is printed, is it said of each class. The yes-or-no
    answers are not looked at here: at their limit they can tell (docs/review_responses/T2.4a-round1.md, What stays open)."""
    behind = defaultdict(set)
    for p, n, weak, other in product((0, 3, 5), repeat=4):
        for x, y, z in product(range(p + 1), range(n + 1), range(weak + 1)):
            cells = ((p, x, "short", "data"), (n, y, "non_perishable", "data"), (weak, z, "short", "weak"), (other, 0, "short", "edge_elastic"), (other, 0, "non_perishable", "edge_elastic"))
            rows = [{"dept": "A", "shelf_class": shelf, "source": source, "rests_on": "department" if k < on else "own"} for size, on, shelf, source in cells for k in range(size)]
            apart = {"own": {"items": p + n + weak - x - y - z}, "department": {"items": x + y + z}}
            counts = fit.count_sources([r["shelf_class"] for r in rows], [r["source"] for r in rows])
            shown = json.dumps(fit.published({"source_counts": counts, "not_data_share": fit.not_data_share(counts, rows),
                                              **fit.drawn_report(["A"], [{"told": {"items": len(rows), "omega_at_floor": False}}], rows, apart)}))
            none_or_all = p + n >= 5 and x + y in (0, p + n)
            for name, on, size in (("a class", x, p), ("the other class", y, n), ("data", x + y, p + n), ("weak", z, weak), ("drawn", x + y + z, p + n + weak)):
                if 0 < size < 5 and not (none_or_all and "class" in name):
                    behind[shown, name].add(on)
    assert len(behind) > 500 and min(map(len, behind.values())) > 1


def test_with_fewer_than_five_items_in_all_there_is_no_record(done, tmp_path, monkeypatch):
    """Then every number would be a small group's, the scores of the candidates too."""
    choose = fit.choose

    def first(n):
        def few_items(files, split, win):
            c = choose(files, split, win)
            return fit.Choice(c.items[:n], c.depts[:n], c.groups[:n], c.mu_bar[:n], c.counts)
        return few_items

    monkeypatch.setattr(fit, "choose", first(4))
    with pytest.raises(ValueError, match="4 items .*D-0329"):
        fit.run(done.folder, OPERATING, tmp_path, simulated=True, jobs=1)
    assert not (tmp_path / "result.json").exists()


def test_no_number_of_a_test_store_is_in_the_open_record(done):
    """V6 of docs/review_responses/T2.6c-words.md: the open record names the test stores and their windows, and says that
    their fit passed. How many dispersions the floor and the ceiling set is in their own file (E7; event 2929)."""
    r = done.result
    assert len(numbers(done.test_stores["report"])) > 300 and numbers([done.test_stores[k] for k in ("departments", "item_stores", "report")]) & numbers(r) == set()
    assert r["test_stores_fit"] == "passed" and set(r["dispersion_limits"]) == {"train_and_dev", "holdout"}
    assert all(set(x) == {"purpose", "table", "stores", "first_day", "last_day"} for x in r["inputs"]["reads"])
    assert done.test_stores["report"]["dispersion_limits"] == limits(done.test_stores["item_stores"]) and len(done.test_stores["item_stores"]) == 2 * len(done.items)


def test_a_failed_fit_of_the_test_stores_is_reported_without_a_number(one_department, monkeypatch):
    """V6: which fit and which rule. Of the other fits the message says how far they were from the end."""
    panel, cal = one_department
    monkeypatch.setattr(model, "MAX_ITERATIONS", 2)
    said = {}
    for kind, given in (("primary", None), ("test stores", np.full(4, -2.0))):
        with pytest.raises(RuntimeError) as e:
            fit.refit(panel, cal, [{"first_day": 300}], model.Spec(False, 0, "event_type", 0), 500, kind, "D", elasticity=given)
        said[kind] = str(e.value)
        assert f"'{kind}' of D" in said[kind] and "did not converge" in said[kind] and (e.value.__context__ is None or e.value.__suppress_context__)
    assert "nats" in said["primary"] and not re.search(r"\d\.\d*e?|nats", said["test stores"])


def test_nothing_of_the_fit_is_printed():
    """What a program prints goes into the run's log, which is committed. simulate.py prints a simulated set's record."""
    for f in (ROOT / "analysis" / "calibration").glob("*.py"):
        calls = [n for n in ast.walk(ast.parse(f.read_text())) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print"]
        assert not calls or f.name == "simulate.py", f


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


def test_a_candidates_score_is_the_mean_over_the_days_of_all_departments():
    """5.3 item 4: each day of an item-store counts once, so a department with more holdout days weighs more."""
    of = lambda days, total, items: {"days": days, "sum": total, "fit": SimpleNamespace(n_parameters=7), "told": {}, "weak": [], "items": items, "beta": [-2.0], "s": [0.1]}
    parts = [of(10, -10.0, ["a"]), of(30, -60.0, ["b"])] * 24
    rows = fit.compare(lambda *_: iter(parts), SimpleNamespace(items=["a", "b"]), None, ["D", "E"], 0, ["short", "short"], [[1.5, 4.0]] * 2)
    assert len(rows) == 24 and all((r["score"], r["holdout_days"], r["parameters"]) == (-70 / 40, 40, 14) for r in rows)


@pytest.mark.parametrize("scores,parameters,want", [
    ([-1.0, -1.0009, -1.0011, -2.0], [9, 5, 3, 1], 1),   # the third lies more than 0.001 below the best
    ([-1.0005, -1.0002, -1.0], [5, 5, 9], 1),            # equal counts: the higher score (E8)
    ([-1.0, -1.0], [7, 7], 0)])
def test_tie_rule(scores, parameters, want):
    rows = [{"score": s, "parameters": p} for s, p in zip(scores, parameters, strict=True)]
    assert fit.select(rows) is rows[want]


@pytest.fixture
def one_department():
    """Four items at one store over 500 days; days 401 to 500 are the holdout."""
    rng = np.random.default_rng(0)
    y = rng.poisson(2.0, (4, 1, 500))
    y[0, 0, 390:404] = y[3, 0, 396:410] = 0                           # runs across day 401, ten days and four, four and ten
    y[1, 0, 420:450] = 0
    y[0, 0, [389, 404]] = y[3, 0, [395, 410]] = y[1, 0, [419, 450]] = 3  # the days beside them have sales
    reference = np.full(y.shape, 500)
    cents = np.where(rng.random(y.shape) < 0.1, 400, reference)
    cents[2, 0, 380:384] = cents[2, 0, 460:464] = 200                 # 0.40 of the reference price, and
    y[2, 0, 380:384] = y[2, 0, 460:464] = 90                          # sales no constant elasticity explains
    dates = [dt.date(2012, 1, 1) + dt.timedelta(days=i) for i in range(500)]
    cal = m5.Calendar(dates, [[] for _ in dates], {"CA": np.array([d.day < 9 for d in dates], dtype=int)}, np.arange(500) // 7, [str(w) for w in range(72)])
    return fit.Panel(["a", "b", "c", "d"], ["D"] * 4, ["s"], ["CA"], y, cents, reference), cal


def test_the_score_is_the_mean_log_probability_of_the_holdout_days_that_count(one_department):
    """A run across day 401 has its whole length in the score, and in the fit only the part before (E11): of the fit's days
    item a loses ten and item d none. Mean sales are those of the fit's days. Prices outside 0.50 to 1.20 leave both (E5)."""
    panel, cal = one_department
    spec = model.Spec(False, 0, "event_type", 0)
    a = fit.score_candidate(panel, cal, "D", spec, last_fit_day=400)
    counts = np.ones((4, 500), dtype=bool)
    counts[0, 390:404] = counts[3, 396:410] = counts[1, 420:450] = counts[2, 460:464] = False
    assert a["days"] == int(counts[:, 400:].sum())
    f, at = a["fit"], slice(400, 500)
    x = model.shared_columns(cal.dates, cal.events, cal.snap["CA"], spec)[1]
    years = (np.arange(1, 501) - 200) / 365.25  # the reference date is day (400 + 1) // 2 (E3)
    q = np.log(panel.cents[:, 0] / 500)
    eta = f.theta[f.at["level"]][:, None] + f.theta[f.at["trend"]][:, None] * years + (x @ f.theta[f.at["effects"]])[None] + f.elasticity[:, None] * q
    k = np.exp(f.theta[f.at["log_k"]])[:, None]
    logp = nbinom.logpmf(panel.y[:, 0], k, k / (k + np.exp(eta)))[:, at]
    assert a["sum"] == pytest.approx(logp[counts[:, at]].sum(), rel=1e-9)
    assert f.n_days == 4 * 400 - 10 - 4  # item a's ten days, and the four priced at 0.40
    assert fit.Sample(panel, cal, "D", spec, 400).mu_bar == pytest.approx(panel.y[:, 0, :400].mean(axis=1), rel=1e-12)


def test_a_floored_item_store_is_scored_at_the_floor_and_at_its_estimate(one_department):
    """E7. Six units on each of two days in 400, and no other sale, put k_hat far below 0.01."""
    panel, cal = one_department
    panel.y[3], panel.y[3, 0, [140, 280, 420]] = 0, 6
    spec = model.Spec(False, 0, "event_type", 0)
    s = fit.Sample(panel, cal, "D", spec, 400)
    f, on = fit.make_fit(s, s.mask(), "a fit"), s.holdout()[3]
    mu, k_hat = np.exp(fit.predict(s, f)[0][3]), math.exp(f.theta[f.at["log_k"]][3])
    at = lambda k: pytest.approx(nbinom.logpmf(panel.y[3, 0][on], k, k / (k + mu[on])).mean(), rel=1e-9)
    got = fit.holdout_checks([fit.holdout_sums(panel, cal, "D", spec, 400)])[1]
    assert k_hat < 0.005 and got == {"items": 1, "item_stores": 1, "score_at_k_min": at(0.01), "score_at_k_hat": at(k_hat)}


def test_an_item_store_that_never_sells_is_counted_and_has_no_suspect_day(one_department):
    """E11."""
    panel, cal = one_department
    panel.y[3] = 0
    r = fit.refit(panel, cal, [{"first_day": 300}], model.Spec(False, 0, "event_type", 0), 500, "primary", "D")
    assert r["suspect"][3] == 0 and fit.day_counts(panel.items, ["short"] * 4, [r])["item_stores_with_no_sale"] == 1


def test_a_deep_discount_is_a_day_that_is_not_suspect_in_one_of_two_ranges(one_department):
    """E11 (P25). 0.70 and 0.50 of the reference price are in the upper range, 0.49 in the lower and 0.71 in neither. Ten
    days without sales, which may be a stockout, say nothing of a lift."""
    panel, cal = one_department
    panel.cents[:] = 500
    panel.cents[:, 0, 100:130] = np.array([[350], [355], [250], [245]])
    panel.y[0, 0, 100:110], panel.y[0, 0, [99, 110]] = 0, 3
    s = fit.Sample(panel, cal, "D", model.Spec(False, 0, "event_type", 0), 500)
    got = fit.deep_discounts(s, fit.make_fit(s, s.mask(), "a fit"))
    assert {name: d["days"].tolist() for name, d in got.items()} == {"0.50 to 0.70": [20, 0, 30, 0], "below 0.50": [0, 0, 0, 30]}
    assert got["0.50 to 0.70"]["units"].tolist() == [panel.y[0, 0, 100:130].sum(), 0, panel.y[2, 0, 100:130].sum(), 0]


def test_an_event_after_the_last_day_has_its_run_up_and_a_column_on_no_fitted_day_is_named(one_department):
    """E8. The event is on day 502, and the fit's last day is day 500."""
    panel, old = one_department
    dates = [old.dates[0] + dt.timedelta(days=i) for i in range(510)]
    events = [[("x", "t")] if i == 501 else [] for i in range(510)]
    cal = m5.Calendar(dates, events, {"CA": np.array([d.day < 9 for d in dates], dtype=int)}, np.arange(510) // 7, [str(w) for w in range(73)])
    s = fit.Sample(panel, cal, "D", model.Spec(False, 0, "event_type", 3), 500)
    assert np.flatnonzero(s.data.x[0][:, s.data.columns.index("run-up t")]).tolist() == [498, 499]
    assert fit.told(s, fit.make_fit(s, s.mask(), "a fit"))["columns_on_no_fitted_day"] == ["event t", "reference price"]  # no reference price moves here


def test_mean_sales_and_suspect_runs_come_before_days_are_set_aside_for_their_price():
    """E5. a: a clearance price begins inside a run of eight days without sales, and the whole run is suspect. b: with its
    clearance days it sells 5.6 a day, so that its run needs seven days; without them 0.5 a day, and it would need ten."""
    y, cents = np.full((2, 1, 200), 5), np.full((2, 1, 200), 500)
    y[1, 0] = np.arange(200) % 2
    y[1, 0, [49, 58]], y[1, 0, 150:170] = 1, 50
    y[:, 0, 50:58] = 0
    cents[0, 0, 54:58] = cents[1, 0, 150:170] = 150
    dates = [dt.date(2012, 1, 1) + dt.timedelta(days=i) for i in range(200)]
    cal = m5.Calendar(dates, [[] for _ in dates], {"CA": np.array([d.day < 9 for d in dates], dtype=int)}, np.arange(200) // 7, [str(w) for w in range(29)])
    s = fit.Sample(fit.Panel(["a", "b"], ["D"] * 2, ["s"], ["CA"], y, cents, np.full(y.shape, 500)), cal, "D", model.Spec(False, 0, "event_type", 0), 200)
    assert s.mu_bar.tolist() == y[:, 0].mean(axis=1).tolist() == [4.8, 5.435]
    assert s.suspect.sum(axis=1).tolist() == [8, 8] and s.mask().sum(axis=1).tolist() == [200 - 8, 200 - 8 - 20]


def test_the_fit_never_sees_the_holdout(one_department):
    panel, cal = one_department
    spec = model.Spec(False, 0, "event_type", 0)
    a = fit.score_candidate(panel, cal, "D", spec, last_fit_day=400)
    y = panel.y.copy()
    y[:, :, 400:] = np.random.default_rng(1).poisson(6.0, (4, 1, 100))
    b = fit.score_candidate(fit.Panel(panel.items, panel.depts, panel.stores, panel.states, y, panel.cents, panel.reference), cal, "D", spec, last_fit_day=400)
    assert np.array_equal(a["fit"].theta, b["fit"].theta) and a["sum"] != b["sum"]


def test_a_department_whose_prices_never_move_stops_the_run(one_department):
    """Nothing then says anything about its elasticity, and no rule says what to do. A fit that is given the
    elasticities, as the test stores' is (E7), needs no movement."""
    panel, cal = one_department
    flat, spec = dataclasses.replace(panel, cents=panel.reference), model.Spec(False, 0, "event_type", 0)
    with pytest.raises(ValueError, match="no price of D"):
        fit.score_candidate(flat, cal, "D", spec, last_fit_day=400)
    assert fit.refit(flat, cal, [{"first_day": 300}], spec, 500, "test stores", "D", elasticity=np.full(4, -2.0))["moved"].sum() == 0


def test_no_item_that_passes_the_rule_stops_the_run(done, monkeypatch):
    monkeypatch.setattr(m5, "listed_throughout", lambda listed, *_: np.zeros(len(listed), dtype=bool))
    with pytest.raises(ValueError, match="no item"):
        fit.choose(done.files, done.split, m5.windows(T))


# ---------------------------------------------------------------- 5.2's records
def test_every_sku_has_the_source_the_rule_gives_its_estimate(done):
    band = done.parameters["classification_band"]
    for x in done.skus:
        b = band["non_perishable" if x["shelf_class"] == "non_perishable" else "perishable"]
        assert x["source"] == params.elasticity_source(x["beta_tilde"], x["s"], b)
        assert x["b_hat"] == pytest.approx(min(max(-x["beta_tilde"], 1 / b[1]), 1 / b[0])) and x["margin"] == pytest.approx(1 / x["b_hat"])
        assert 0 <= x["loading"] <= 1
    assert [x["truncated_mass"] for x in done.sku_report] == pytest.approx([float(rules.truncated_mass(x["s"], math.log(3) / 3)) for x in done.skus])


def test_loadings_floored_at_0_are_added_up_over_the_departments(done, tmp_path, monkeypatch):
    """In each department the item whose prices say most now sells more the dearer it is. Its estimate is positive and its
    department's negative, and the fit holds the two together, so the logs of their sizes move against each other: the
    floor at 0 (5.2, step 1). Only the selected specification is tried."""
    folder, (cents, reference) = shutil.copytree(done.folder, tmp_path / "files"), done.prices("train_dev")
    ratio = np.divide(cents, reference, out=np.ones(cents.shape), where=cents > 0)
    y = done.files.sales(done.items, done.split["train_dev"], 1, LAST_DEV, "the test")
    says = (y * np.log(ratio) ** 2).sum(axis=(1, 2))
    odd = [done.items[max(np.flatnonzero(done.dept == d), key=lambda i: says[i])] for d in ("FOODS_1", "FOODS_2")]
    lines = (folder / m5.SALES).read_text().splitlines()
    for n, line in enumerate(lines):
        cells = line.split(",")
        if cells[1] in odd and cells[4] in done.split["train_dev"]:
            i, j = done.items.index(cells[1]), done.split["train_dev"].index(cells[4])
            cells[6:6 + LAST_DEV] = np.rint(y[i, j] * ratio[i, j] ** 8).astype(int).astype(str)
            lines[n] = ",".join(cells)
    (folder / m5.SALES).write_text("\n".join(lines) + "\n")
    monkeypatch.setattr(model, "candidates", lambda: [model.Spec(**done.result["selected"]["spec"])])
    fit.run(folder, OPERATING, tmp_path / "out", simulated=True, jobs=1)
    skus = json.loads((tmp_path / "out" / "blobs" / "parameters.json").read_text())["fitted"]["skus"]
    assert sorted(x["item"] for x in skus if x["loading"] == 0) == sorted(odd) and all(x["beta_tilde"] > 0 for x in skus if x["item"] in odd)
    assert json.loads((tmp_path / "out" / "result.json").read_text())["loadings_floored_at_0"] == 2
    assert done.result["loadings_floored_at_0"] == 0 < min(x["loading"] for x in done.skus)


def test_source_counts_are_given_under_every_specification_and_fit(done):
    c = done.whole["source_counts"]
    n = {k: sum(x["shelf_class"] == k for x in done.skus) for k in CLASSES}
    assert len(c["candidates"]) == 24 and set(c) == {"candidates", *KINDS, "primary_clustered"}
    for table in [*c["candidates"], *(c[k] for k in (*KINDS, "primary_clustered"))]:
        assert {k: table["by_class"][k]["items"] for k in CLASSES} == n and table["items"] == len(done.skus)
        for of in (table, *table["by_class"].values()):
            assert sum(v for k, v in of.items() if k not in ("items", "by_class")) == of["items"]
    want = lambda skus: {"items": len(skus), **{s: sum(x["source"] == s for x in skus) for s in SOURCES}}
    by_class = {k: want([x for x in done.skus if x["shelf_class"] == k]) for k in CLASSES}
    assert c["primary"] == {**want(done.skus), "by_class": by_class}
    n_p, not_data = n["short"] + n["medium"], done.whole["not_data_share"]
    assert (not_data["items"], not_data["share"]) == (len(done.skus), pytest.approx(1 - c["primary"]["data"] / len(done.skus)))
    seen = {"perishable": {"items": n_p, "share": pytest.approx(1 - (by_class["short"]["data"] + by_class["medium"]["data"]) / n_p)},
            "non_perishable": {"items": n["non_perishable"], "share": pytest.approx(1 - by_class["non_perishable"]["data"] / n["non_perishable"])}}
    assert {c: {k: v for k, v in x.items() if k != "data_skus"} for c, x in not_data["by_class"].items()} == seen
    assert done.result["questions_for_hari"]["sources"] == (max(x["share"] for x in (not_data, *not_data["by_class"].values())) > 0.5)


def test_the_fifty_percent_test_is_counted_again_with_the_data_skus_on_their_department_as_not_data(done):
    """Event 3349, point 4. A SKU that rests on its department and is not `data` counts once. These `data` SKUs are a group of
    their own, so that a class with fewer than five of them does not tell what single ones do."""
    row = lambda n, shelf, source, rests_on: [{"shelf_class": shelf, "source": source, "rests_on": rests_on}] * n
    rows = [*row(3, "short", "data", "own"), *row(2, "short", "data", "department"), *row(1, "short", "weak", "department"), *row(2, "medium", "data", "own"), *row(2, "medium", "edge_elastic", "own"),
            *row(6, "non_perishable", "data", "own"), *row(1, "non_perishable", "data", "department"), *row(3, "non_perishable", "wrong_sign", "department")]
    group = lambda n, share, data, on, again: {"items": n, "share": pytest.approx(share), "data_skus": {"items": data, "rest_on_the_department": on, "share_if_these_count_too": pytest.approx(again)}}
    counts = fit.count_sources([x["shelf_class"] for x in rows], [x["source"] for x in rows])
    assert fit.not_data_share(counts, rows) == {**group(20, 0.3, 14, 3, 0.45), "by_class": {"perishable": group(10, 0.3, 7, 2, 0.5), "non_perishable": group(10, 0.3, 7, 1, 0.4)}}
    none = fit.not_data_share(fit.count_sources(["short"], ["weak"]), row(1, "short", "weak", "own"))["by_class"]["non_perishable"]
    assert none == {"items": 0, "share": None, "data_skus": {"items": 0, "rest_on_the_department": 0, "share_if_these_count_too": None}}
    mine = [x for x in done.sku_report if x["source"] == "data"]
    on = sum(x["rests_on"] == "department" for x in mine)
    assert done.whole["not_data_share"]["data_skus"] == {"items": len(mine), "rest_on_the_department": on, "share_if_these_count_too": pytest.approx(1 - (len(mine) - on) / len(done.skus))}


def test_each_standard_error_has_a_clustered_one_beside_it_with_the_counts_it_would_give(done):
    """E2: clustered by item and price week. It sets nothing: the sources it would lead to are counted beside the rule's
    (events 2871 and 2877)."""
    band, want = done.parameters["classification_band"], {k: {"items": 0, **dict.fromkeys(SOURCES, 0)} for k in CLASSES}
    for x, r in zip(done.skus, done.sku_report, strict=True):
        assert r["item"] == x["item"] and r["s"] == x["s"] and r["s_clustered"] > 0 and r["s_clustered"] != r["s"]
        b = band["non_perishable" if x["shelf_class"] == "non_perishable" else "perishable"]
        for key in ("items", params.elasticity_source(x["beta_tilde"], r["s_clustered"], b)):
            want[x["shelf_class"]][key] += 1
    assert done.whole["source_counts"]["primary_clustered"]["by_class"] == want


def test_the_clustered_errors_have_a_count_of_their_own_and_an_item_without_an_estimate_is_counted_apart():
    """Two elasticities of -3, inside the band, are data with a standard error of 0.1 and weak with the clustered 0.6
    (5.2 step 2). In the unpooled fit the second item has no estimate."""
    part = lambda **more: [{"items": ["a", "b"], "beta": np.full(2, -3.0), "s": np.full(2, 0.1), **more}]
    fits = {"primary": part(s_clustered=np.full(2, 0.6)), "keeps_suspect_days": part(), "unpooled": part()}
    got = fit.fits_sources(["a", "b"], ["short", "short"], [[0.2, 0.45]] * 2, fits, [{"beta_own_item": -3.0}, {"beta_own_item": None}])
    assert {k: {x: n for x, n in v["by_class"]["short"].items() if n} for k, v in got.items()} == {
        "primary": {"items": 2, "data": 2}, "keeps_suspect_days": {"items": 2, "data": 2}, "unpooled": {"items": 2, "data": 1, "no_estimate": 1}, "primary_clustered": {"items": 2, "weak": 2}}


def made_records(beta, s, own_weights=(0.5, 0.5, 0.5)):
    """The SKU records of made fits: three items of one department, shelf classes and bands as the run has them."""
    items, n = ["a", "b", "c"], len(beta)
    each = {"loading": np.full(n, 0.5), "own_weight": np.array(own_weights), "s_clustered": np.array(s), "outside_span": np.zeros(n, int), "lift_above_cap": np.zeros(n, int),
            "moved": np.full(n, 9), "sd_log_price_ratio": np.full(n, 0.1), "deep": {name: {k: np.ones(n) for k in ("days", "units", "expected")} for name in fit.DEEP}}
    fits = {k: [{"items": items, "beta": np.array(beta) * f}] for k, f in (("primary", 1.0), ("keeps_suspect_days", 1.1), ("unpooled", 0.9))}
    fits["primary"][0] |= {"s": np.array(s), "beta_d": -2.0, **each}
    choice = fit.Choice(items, ["D"] * n, [1] * n, [1.0] * n, {})
    return fit.sku_records(choice, fits, ["short"] * n, [[0.2, 0.45]] * n)


def test_without_a_drawn_sku_the_elasticity_has_no_envelope_and_says_so():
    """Protocol 8.2 with N1 of event 2813: an envelope is read over the drawn SKUs."""
    skus, _, envelope, _ = made_records([-1.0, 0.5, -9.0], [0.1, 0.4, 0.1])
    assert [x["source"] for x in skus] == ["edge_inelastic", "wrong_sign", "edge_elastic"]
    assert envelope["items"] == 0 and envelope["up"] == envelope["down"] == {"median": None, "p80": None, "max": None}
    assert envelope["label"] == "no statistical calibration envelope: no SKU's elasticity is drawn"
    assert "label" not in made_records([-3.0, 0.5, -9.0], [0.1, 0.4, 0.1])[2]


def test_each_alternative_estimate_can_be_the_end_of_an_items_envelope():
    """Protocol 8.2, parts 2 and 3. Here the fit that keeps suspect days is a tenth steeper, the item's own estimate a tenth
    flatter and the department's -2, and part 1 is narrow."""
    _, report, _, _ = made_records([-3.0, -2.0, -1.9], [0.01] * 3)
    assert [x["envelope"]["up"] for x in report] == pytest.approx([1.1] * 3)              # the fit that keeps suspect days
    assert [x["envelope"]["down"] for x in report] == pytest.approx([2 / 3, 0.9, 0.9])    # the department's, then the item's own
    assert [x["envelope_set_by"] for x in report] == [{"up": "suspect days", "down": "pooling"}] * 3


def test_an_estimate_next_to_0_can_be_written():
    """The standard error of its log is huge, and e to that power is no number any more."""
    _, report, _, _ = made_records([-0.0001, -3.0, -3.0], [9000.0, 0.1, 0.1])
    assert report[0]["envelope"]["up"] > 1e300 and report[0]["envelope"]["down"] == 0
    json.dumps(report, allow_nan=False, default=fit.plain)


def test_the_band_and_its_decision_are_recorded(done):
    band = json.loads(OPERATING.read_text())["classification_band"]
    assert done.result["classification_band"] == band == done.parameters["classification_band"]


# ---------------------------------------------------------------- the parameter file
def test_storegym_loads_the_parameter_file(done):
    rows = params.load(done.out / "blobs" / "parameters.json")
    data = {k: r for k, r in rows.items() if r["label"] == "DATA"}
    assert len(rows) == 48 and len(data) == 14
    for r in data.values():
        assert Path(r["source"]["registered_data_file"]).resolve().parent == done.folder.resolve() and r["source"]["field"]
    before = {r["id"]: r for r in json.loads(OPERATING.read_text())["parameters"]}
    assert all(rows[k] == before[k] for k in rows if k not in data)  # T2.5's rows are carried unchanged
    assert done.parameters["data_origin"] == done.test_stores["data_origin"] == done.result["data_origin"] == "simulated"


def test_what_the_operating_parameters_rest_on_has_a_key_of_its_own(done):
    """T2.5's file names its task and the texts its rows were copied from. At the top of the fitted file they would seem
    to speak for the fit."""
    before, names = json.loads(OPERATING.read_text()), ("task", "spec", "protocol")
    assert set(done.parameters) == set(before) - set(names) | {"operating_parameters_from", "data_origin", "fitted"}
    assert done.parameters["operating_parameters_from"] == {"path": "configs/params/operating_t25.json", "sha256": hashlib.sha256(OPERATING.read_bytes()).hexdigest(),
                                                            **{k: before[k] for k in names}}


FILES = ("calendar.csv", "sales_train_evaluation.csv", "sell_prices.csv")


@pytest.fixture
def check_file(monkeypatch, capsys):
    """scripts/check_param_file.py on a parameter file, with the given {path: sha256} in the ledger's place: (its exit
    status, its report)."""
    def run(path, registered=None):
        monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)  # it writes a result.json there
        if registered is not None:
            monkeypatch.setattr(check_param_file, "registered_files", lambda: registered)
        return check_param_file.main(str(path)), json.loads(capsys.readouterr().out)
    return run


def test_the_parameter_file_passes_the_registered_check(done, check_file):
    """The script compares the rows with the texts that the file names (env_spec 0), and the files behind the DATA rows with
    those that the ledger has registered (D-0145)."""
    registered = {str(done.folder / f): fit.sha256(done.folder / f) for f in FILES}
    status, report = check_file(done.out / "blobs" / "parameters.json", registered)
    assert (status, report["pending_data_rows"], report["problem_list"], report["data_files"]) == (0, [], [], registered)


@pytest.mark.parametrize("what", ["not registered", "changed", "gone"])
def test_a_data_row_whose_file_is_not_registered_or_has_changed_does_not_pass(done, check_file, tmp_path, what):
    """D-0145. The price file is behind P11, P12, P19 and P20."""
    folder, table = shutil.copytree(done.folder, tmp_path / "files"), (done.out / "blobs" / "parameters.json").read_text()
    (tmp_path / "parameters.json").write_text(table.replace(str(done.folder), str(folder)))
    registered, prices = {str(folder / f): fit.sha256(folder / f) for f in FILES}, folder / m5.PRICES
    if what == "not registered":
        del registered[str(prices)]
    elif what == "changed":
        prices.write_text(prices.read_text() + "SIM_CA_1,FOODS_1_001,10001,1.00\n")
    else:
        prices.unlink()
    status, report = check_file(tmp_path / "parameters.json", registered)
    assert status == 1 and [x.split(":")[0] for x in report["problem_list"]] == ["P11", "P12", "P19", "P20"]
    assert all(str(prices) in x and "D-0145" in x and ("is not registered" in x) == (what == "not registered") for x in report["problem_list"])


def test_the_operating_parameters_wait_for_their_files(check_file):
    """Until T2.4 has filled them in the DATA rows count as pending, and nothing is asked of the ledger."""
    status, report = check_file(OPERATING, {})
    assert status == 0 and report["pending_data_rows"] == sorted(fit.DATA_ROWS) and report["data_files"] == {}


def test_the_ledgers_last_record_of_a_file_counts(monkeypatch, tmp_path):
    """And the simulated sets of this task are registered, so the check can be tried on what is fitted to them."""
    path = "data/simulated/t24a/recovery-nb/calendar.csv"
    assert check_param_file.registered_files()[path] == fit.sha256(ROOT / path)
    ledger = tmp_path / "harness" / "ledger"
    ledger.mkdir(parents=True)
    rows = [("data_add", {"path": "a", "sha": "1"}), ("note", {"text": "x"}), ("data_add", {"path": "b", "sha": "2"}), ("data_add", {"path": "a", "sha": "3"})]
    (ledger / "events.jsonl").write_text("".join(json.dumps({"type": kind, "data": data}) + "\n" for kind, data in rows))
    monkeypatch.setattr(check_param_file, "ROOT", tmp_path)
    assert check_param_file.registered_files() == {"a": "3", "b": "2"}


def test_the_files_have_the_documented_form(done):
    """The docstring of fit.py is what T2.6's generator is written against."""
    assert set(done.test_stores) == {"data_origin", "parameters_sha256", "specification", "windows", "departments", "item_stores", "inputs", "report"}
    assert set(done.fitted) == {"specification", "stores", "windows", "skus", "departments", "item_stores", "envelope", "inputs", "calendar_sha256"}
    assert done.fitted["windows"] == [{"split": "train", "first_day": 205, "last_day": 384, "start_date": "2011-08-21"},
                                      {"split": "dev", "first_day": 413, "last_day": 592, "start_date": "2012-03-16"}]
    assert [(w["split"], w["first_day"], w["last_day"]) for w in done.test_stores["windows"]] == [("test", 621, 800), ("test", 801, 980)]
    assert all(set(x) == {"item", "dept", "shelf_class", "volume_group", "beta_tilde", "s", "loading", "source", "b_hat", "margin", "mu_bar"} for x in done.skus)
    depts = [g["dept"] for g in done.fitted["departments"]]
    assert depts == sorted(set(done.dept)) == [g["dept"] for g in done.test_stores["departments"]]
    assert all(set(g) == {"dept", "beta_d", "s_d", "m_lo", "m_hi", "price_range", "effects"} for g in done.fitted["departments"])
    for g in done.fitted["departments"]:
        beta_d, se = done.estimates["primary"][g["dept"]]["department"]
        assert g["beta_d"] == beta_d and g["s_d"] == pytest.approx(se / abs(beta_d))
    assert all(set(g) == {"dept", "effects"} for g in done.test_stores["departments"])
    count = Counter(x["source"] for x in done.skus)
    score = next(c["score"] for c in done.result["candidates"] if c["spec"] == done.result["selected"]["spec"])
    assert done.result["metrics"] == {"skus": len(done.skus), "data_skus": count["data"], "drawn_skus": count["data"] + count["weak"], "selected_score": score}
    spec, cal = done.fitted["specification"], done.files.calendar
    columns = model.shared_columns(cal.dates, cal.events, cal.snap["CA"], model.Spec(**spec))[0]
    for g in done.fitted["departments"] + done.test_stores["departments"]:
        e = g["effects"]
        assert list(e["events"]) == [c for c in columns if c.startswith(("event ", "run-up "))]  # the whole calendar's, in this order
        assert set(e) == {"weekday", "snap", "season", "events"}
        assert len(e["weekday"]) == 7 and sum(e["weekday"]) == pytest.approx(0, abs=1e-12) and np.shape(e["season"])[0] == spec["harmonics"]
        assert len(e["events"]) == (4 if spec["events"] == "event_type" else 12) * (2 if spec["leads"] else 1)
    for table, stores, windows in ((done.fitted, "train_dev", 2), (done.test_stores, "test", 2)):
        rows = table["item_stores"]
        assert {(x["item"], x["store"]) for x in rows} == {(i, s) for i in done.items for s in done.split[stores]} and len(rows) == 2 * len(done.items)
        for x in rows:
            assert set(x) == {"item", "store", "state", "trend", "k_hat", "k", "zero_share", "list_price_cents", "level", "level_se"}
            assert len(x["list_price_cents"]) == len(x["level"]) == len(x["level_se"]) == windows and x["state"] == done.files.states[x["store"]]
            assert x["k"] == min(max(x["k_hat"], 0.01), 1e6) and (x["zero_share"] > 0) == spec["zero_inflated"] and min(x["level_se"]) > 0


def test_the_test_stores_file_names_the_parameter_file_it_belongs_to(done):
    """The world generator is given the two files by name. If T2.4 ran twice, the test stores' file of one run could be
    paired with the main file of the other, and nothing else would tell (T2.6c-gaps.md, 2.4)."""
    assert done.test_stores["parameters_sha256"] == hashlib.sha256((done.out / "blobs" / "parameters.json").read_bytes()).hexdigest()


def limits(rows, floor=0.01):
    return {"item_stores": len(rows), "floored": sum(x["k_hat"] < floor for x in rows), "capped": sum(x["k_hat"] > 1_000_000 for x in rows)}


def test_dispersions_at_a_limit_are_counted(done):
    d = done.result["dispersion_limits"]
    assert d["train_and_dev"] == limits(done.fitted["item_stores"]) and d["train_and_dev"]["item_stores"] == 2 * len(done.items)
    assert set(d["holdout"]) == {"items", "item_stores", "score_at_k_min", "score_at_k_hat"}


def test_only_the_train_and_dev_stores_count_can_ask_the_dispersion_question(few):
    """E7. The integrity-auditor put the test stores' count in its place, and no test saw it: the two counts were equal."""
    ours, theirs = (limits(rows, runkit.FLOOR) for rows in (few.fitted["item_stores"], few.test_stores["item_stores"]))
    asks = lambda count: count["floored"] > 0.05 * count["item_stores"]
    assert ours["floored"] > 0 and not asks(ours) and asks(theirs)
    assert few.result["dispersion_limits"]["train_and_dev"] == ours and few.test_stores["report"]["dispersion_limits"] == theirs
    assert few.result["questions_for_hari"]["dispersion"] is False


def test_the_score_of_the_floored_item_stores_stays_closed_if_few_items_are_behind_it(few):
    """They are a group too: with one of them the score is that item-store's own."""
    whole = few.whole["dispersion_limits"]["holdout"]
    assert 0 < whole["items"] <= whole["item_stores"] < 5 and whole["score_at_k_hat"] != whole["score_at_k_min"]
    assert few.result["dispersion_limits"]["holdout"] == {"items": whole["items"], "says": fit.TOO_FEW}


def test_what_hari_is_asked_and_from_which_share_on(done):
    """5.2, E6 and E7. The rule sees the record with its small groups and nothing else. No count of a test store is in it, so
    none can trigger a question (V6). And event 3349: the 50% test has another answer, over all or in a class, if the `data`
    SKUs on their department count as not `data`; or the drawn SKUs show the case that it names. With one to four of them
    D-0334 asks Hari anyway."""
    record = lambda not_data=0.5, floored=5, listed_only=2, overall=0.1, again=None, drawn=9, more=False, at_floor=0: {
        "not_data_share": {"items": 9, "share": overall, "data_skus": {"items": 5, "share_if_these_count_too": (again or (overall, not_data))[0]}, "by_class": {
            "perishable": {"items": 9, "share": not_data, "data_skus": {"items": 5, "share_if_these_count_too": (again or (overall, not_data))[1]}},
            "non_perishable": {"items": 0, "share": None, "data_skus": {"items": 0, "share_if_these_count_too": None}}}},
        "envelope": {"elasticity": {"items": drawn, "more_than_half_rest_on_the_department": more}},
        "drawn_skus_by_omega": {"by_dept": {"at_its_floor": {"items": 9, "drawn_skus": at_floor}, "elsewhere": {"items": 9, "drawn_skus": 9}}},
        "perishables_without_a_markdown": {"by_dept": {"A": {"items": 9, "perishable_skus": 3, "without_a_markdown": listed_only}, "B": {"items": 9, "perishable_skus": 1, "without_a_markdown": 0}}},
        "dispersion_limits": {"train_and_dev": {"item_stores": 100, "floored": floored, "capped": 100}}}
    asked = lambda r: [k for k, v in fit.questions(r).items() if v]
    assert asked(record()) == [] and asked(record(not_data=0.51)) == asked(record(overall=0.51)) == ["sources"]
    assert asked(record(floored=6)) == ["dispersion"] and asked(record(listed_only=3)) == ["markdowns"]
    assert asked(record(again=(0.5, 0.5))) == [] and asked(record(again=(0.51, 0.5))) == asked(record(again=(0.5, 0.51))) == ["sources_counted_again"]
    assert asked(record(not_data=0.51, again=(0.5, 0.6))) == ["sources"]  # the class's answer is yes both times
    assert asked(record(not_data=0.51, again=(0.51, 0.6))) == ["sources", "sources_counted_again"]  # whatever the first count says
    assert asked(record(more=True)) == asked(record(at_floor=1)) == asked(record(drawn=1)) == asked(record(drawn=4)) == ["drawn_skus"]
    assert asked(record(drawn=0)) == asked(record(drawn=5)) == []
    assert done.result["questions_for_hari"] == fit.questions(done.whole)


def test_a_perishable_sku_has_no_markdown_if_its_department_allows_no_level_below_list():
    prices = {"A": {"price_range": [5, 7]}, "B": {"price_range": [4, 5]}}
    assert fit.without_a_markdown(["short", "medium", "non_perishable", "medium"], ["A", "B", "A", "A"], prices) == {
        "by_dept": {"A": {"items": 3, "perishable_skus": 2, "without_a_markdown": 2}, "B": {"items": 1, "perishable_skus": 1, "without_a_markdown": 0}}}


def test_the_test_stores_fit_holds_each_items_elasticity_and_drops_suspect_days(done):
    """E7. Its log likelihood, written out from the reported estimates and beta_tilde on the days that are to count."""
    spec, stores, cal = model.Spec(**done.test_stores["specification"]), done.split["test"], done.files.calendar
    (cents, ref), beta = done.prices("test"), {x["item"]: x["beta_tilde"] for x in done.skus}
    y = done.files.sales(done.items, stores, 1, T, "the tests")
    assert not spec.zero_inflated
    for dept, e in done.test_stores["report"]["estimates"].items():
        total, days, mid = 0.0, 0, e["reference_day"]
        for x in e["item_stores"]:
            i, k = done.items.index(x["item"]), stores.index(x["store"])
            sales, p, r, listed = y[i, k], cents[i, k], ref[i, k], cents[i, k] > 0
            on = listed & ~rules.suspect_days(sales[None], listed[None], [sales[listed].mean()])[0]
            on &= (rules.hundredths(p, r) >= 50) & (rules.hundredths(p, r) <= 120)
            columns = model.shared_columns(cal.dates, cal.events, cal.snap[done.files.states[x["store"]]], spec)[1][:T][on]
            q, moved = np.log(p[on] / r[on]), np.log(r[on] / r[mid - 1])
            eta = x["level"][0] + x["trend"][0] * (np.arange(1, T + 1)[on] - mid) / 365.25 + columns @ [v[0] for v in e["effects"].values()] + e["reference"][0] * moved + beta[x["item"]] * q
            size = math.exp(x["log_k"][0])
            total, days = total + nbinom.logpmf(sales[on], size, size / (size + np.exp(eta))).sum(), days + int(on.sum())
        assert days == e["days"] < int((cents[np.array(done.dept) == dept] > 0).sum()) and total == pytest.approx(e["log_likelihood"], rel=1e-9) and "elasticity" not in e


def test_the_dispersion_a_world_gets_is_held_between_the_floor_and_the_ceiling():
    """env_spec 5.1, with the ceiling of prof-stats (event 2929, point 4). k_hat stays beside it as it was estimated."""
    k_hat = np.array([0.001, 0.01, 3.0, 1e6, 1.5e6, 1e13])
    panel = fit.Panel(list("abcdef"), ["D"] * 6, ["s"], ["CA"], None, None, None)
    rows = fit.item_stores(panel, [{"items": panel.items, "trend": np.zeros(6), "k_hat": k_hat, "zero_share": np.zeros(6), "levels": []}])
    assert [x["k"] for x in rows] == [0.01, 0.01, 3.0, 1e6, 1e6, 1e6] and [x["k_hat"] for x in rows] == k_hat.tolist()
    assert fit.dispersion_limits(rows) == limits(rows) == {"item_stores": 6, "floored": 1, "capped": 2}
    assert getattr(storegym.world, "K_MAX", fit.K_MAX) == fit.K_MAX  # the loader's own limit, once it has one


def test_a_file_fitted_to_m5_says_so_and_does_not_take_the_raw_files_label(done):
    """The harness calls the raw files "public-real". A parameter file, or a world, is made from them."""
    assert fit.ORIGIN == {True: "simulated", False: "fitted-M5"} and done.result["data_origin"] == fit.ORIGIN[True]


def test_mean_sales_and_price_bounds_use_the_train_windows_only(done):
    cents, ref = done.prices("train_dev")
    days = np.arange(FIRST, LAST_TRAIN + 1) - 1
    y = done.files.sales(done.items, done.split["train_dev"], FIRST, LAST_TRAIN, "test")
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
        perishable = sum(x["dept"] == g["dept"] and x["shelf_class"] != "non_perishable" for x in done.skus)
        assert done.result["perishables_without_a_markdown"]["by_dept"][g["dept"]] == {"items": len(mine), "perishable_skus": perishable, "without_a_markdown": perishable * (allowed[0] == 100)}
        below += perishable * (allowed[0] == 100)
    assert done.result["questions_for_hari"]["markdowns"] == (below > sum(x["shelf_class"] != "non_perishable" for x in done.skus) / 2)


# ---------------------------------------------------------------- levels (E3)
def test_list_prices_are_the_reference_on_each_windows_first_day(done):
    for table, stores, starts in ((done.fitted, "train_dev", (205, 413)), (done.test_stores, "test", (621, 801))):
        _, ref = done.prices(stores)
        for x in table["item_stores"]:
            i, s = done.items.index(x["item"]), done.split[stores].index(x["store"])
            assert x["list_price_cents"] == [int(ref[i, s, d - 1]) for d in starts]


def test_a_world_at_its_list_price_has_the_mean_the_fit_predicts_there(done):
    """On the days of a window when the reference price is the world's list price, the parameter file's formula and the
    fit's own estimates, written out from the reference date, give the same log mean. Test stores alike."""
    seen_elsewhere, cal = 0, done.files.calendar
    for table, stores, estimates, last in ((done.fitted, "train_dev", done.estimates["primary"], LAST_DEV),
                                           (done.test_stores, "test", done.test_stores["report"]["estimates"], T)):
        _, ref = done.prices(stores)
        mid = (last + 1) // 2
        spec = model.Spec(**table["specification"])
        for row in table["item_stores"]:
            i, s = done.items.index(row["item"]), done.split[stores].index(row["store"])
            e = estimates[done.dept[i]]
            own = next(x for x in e["item_stores"] if (x["item"], x["store"]) == (row["item"], row["store"]))
            names, x = model.shared_columns(cal.dates, cal.events, cal.snap[row["state"]], spec)
            assert names == list(e["effects"])
            for w, window in enumerate(table["windows"]):
                days = np.arange(window["first_day"], window["last_day"] + 1)
                days = days[ref[i, s, days - 1] == row["list_price_cents"][w]]
                assert len(days)
                r = math.log(row["list_price_cents"][w] / ref[i, s, mid - 1])
                seen_elsewhere += r != 0
                want = (own["level"][0] + own["trend"][0] * (days - mid) / 365.25 + x[days - 1] @ [v[0] for v in e["effects"].values()] + e["reference"][0] * r)
                assert runkit.world_log_mean(done, table, row, w, days) == pytest.approx(want, abs=1e-9)
    assert seen_elsewhere > 5  # the reference-price term was at work


def test_the_correlation_of_the_level_estimates_is_reported_and_no_loading_is_given(done):
    r = done.result["level_correlation"]
    assert {g: x["items"] for g, x in r.items()} == Counter(done.dept.tolist())
    for x in r.values():
        assert list(x["mean_pairwise"]) == done.split["train_dev"] and all(len(v) == 2 and all(-1 <= c <= 1 for c in v) for v in x["mean_pairwise"].values())
        assert x["largest"] == max(c for v in x["mean_pairwise"].values() for c in v)


def test_the_file_holds_what_a_world_needs(done):
    """One train world at r = 1, built from the parameter file and the calendar by the docstring's words, loads in
    storegym and plays 20 days. T2.6's generator is another program; this one only shows that nothing is missing."""
    w, n = world(done, done.split["train_dev"][0], 0), len(done.items)
    env = storegym.StoreEnv(world=w)
    env.reset(seed=0)
    for _ in range(20):
        obs, *_ = env.step({"price": np.full(n, 5), "order": np.ones(n, dtype=int)})
    assert obs["sales_hist"].sum() > 0 and all(0 < c < p for c, p in zip(w["skus"]["unit_cost"], w["skus"]["list_price"], strict=True))


# ---------------------------------------------------------------- the other records of 5.3 item 6, 8.2, 10.10 and D-0304
def kinds_of_days(done, stores, last):
    """Written out from the files, for the stores of one kind and the days to `last`: which are listed; which are suspect, or
    else set aside for their price (E5); and which are priced outside 0.50 to 1.20."""
    (cents, ref), y = done.prices(stores), done.files.sales(done.items, done.split[stores], 1, last, "the tests")
    listed, h, flat = cents > 0, 100 * cents / np.maximum(ref, 1), lambda a: a.reshape(-1, last)
    outside = listed & ((h < 49.5) | (h >= 120.5))
    suspect = rules.suspect_days(flat(y), flat(listed), rules.mean_listed(flat(y), flat(listed))).reshape(y.shape)
    return {"listed": listed, "suspect": suspect, "outside_span": outside & ~suspect}, outside


def tables_of_days(done, days):
    """What a closed file says of them (D-0409): over all items and by class, how many items have such days, the days, and
    their share of the listed ones."""
    by_item, shelf = {k: a.sum(axis=(1, 2)) for k, a in days.items()}, np.array([x["shelf_class"] for x in done.skus])
    of = lambda mine: {k: {"items": np.count_nonzero(v[mine]), "days": v[mine].sum(), "share": pytest.approx(v[mine].sum() / by_item["listed"][mine].sum())} for k, v in by_item.items() if k != "listed"}
    return of(slice(None)) | {"by_class": {c: {"items": (shelf == c).sum(), **of(shelf == c)} for c in CLASSES}, "item_stores_with_no_sale": 0}


def test_days_listed_suspect_and_set_aside_add_up(done):
    """E5: suspect runs are found first; then the days priced outside 0.50 to 1.20 are set aside, and the fit keeps the rest."""
    days, outside = kinds_of_days(done, "train_dev", LAST_DEV)
    listed, suspect, aside = days.values()
    fitted = listed & ~suspect & ~aside
    assert [x["days_set_aside_by_price"] for x in done.sku_report] == aside.sum(axis=(1, 2)).tolist()
    for kind, on in (("primary", fitted), ("unpooled", fitted), ("keeps_suspect_days", listed & ~outside)):  # E4: the unpooled fit has the refit's days
        assert {g: e["days"] for g, e in done.estimates[kind].items()} == {g: on[done.dept == g].sum() for g in set(done.dept)}
    r, shown = done.whole["days"], done.result["days"]
    assert r == tables_of_days(done, days) | {"items_with_an_unscored_holdout_day": r["items_with_an_unscored_holdout_day"]}  # asked in test_cal_days.py
    assert len({x["suspect"]["share"] for x in r["by_class"].values()}) == 3 and all(5 <= r[k]["items"] and 0 < r[k]["share"] < 0.5 for k in ("suspect", "outside_span"))
    assert all(shown[k] == {"items": r[k]["items"], "share": round(r[k]["share"], 3)} for k in ("suspect", "outside_span"))


def test_the_test_stores_file_says_of_its_days_how_many_items_have_them(done):
    """D-0409, for whoever may open it one day (protocol 3.5, L3)."""
    days = done.test_stores["report"]["days"]
    assert days == tables_of_days(done, kinds_of_days(done, "test", T)[0]) and all(days[k]["days"] > days[k]["items"] > 0 for k in ("suspect", "outside_span"))


def lasting_weeks(cents, ref):
    """E1, written out run by run: a week off the reference price is lasting if the run of weeks at its price ends in a week
    whose reference price it is."""
    out = np.zeros(cents.shape, dtype=bool)
    for at in np.argwhere((cents > 0) & (cents != ref)):
        c, p, w = cents[tuple(at[:-1])], ref[tuple(at[:-1])], at[-1]
        v = w
        while v + 1 < len(c) and c[v + 1] == c[w] and c[v + 1] != p[v + 1]:
            v += 1
        out[tuple(at)] = v + 1 < len(c) and c[v + 1] == c[w]
    return out


def test_the_share_of_days_off_the_reference_price_is_split_in_two(done):
    cents = done.files.prices(done.items, done.split["train_dev"], 1, LAST_DEV, "test")[:, :, :done.week[LAST_DEV - 1] + 1]
    ref = rules.reference_price(cents)
    off, lasting, days = (cents > 0) & (cents != ref), lasting_weeks(cents, ref), np.bincount(done.week[:LAST_DEV])
    for r in done.whole["departments"]:
        mine = done.dept == r["dept"]
        listed, *kinds = ((x[mine] * days).sum(axis=(1, 2)) for x in (cents > 0, lasting, off & ~lasting))
        assert r["share_off_reference"] == {name: {"items": (a > 0).sum(), "days": a.sum(), "share": pytest.approx(a.sum() / listed.sum())} for name, a in zip(("lasting", "other"), kinds, strict=True)}
        assert all(a.any() for a in kinds)


def test_how_much_of_each_allowed_level_rests_on_lasting_changes(done):
    """prof-or on E6: a level can pass the 1% rule through lasting changes alone. The share is that of the train windows'
    days at or beyond the level. With it stand the items that have such a day, a lasting one and another one (D-0409)."""
    cents, ref = done.prices("train_dev")
    weekly = done.files.prices(done.items, done.split["train_dev"], 1, LAST_DEV, "test")[:, :, :done.week[LAST_DEV - 1] + 1]
    lasting, train = lasting_weeks(weekly, rules.reference_price(weekly))[:, :, done.week[:LAST_DEV]], slice(FIRST - 1, LAST_TRAIN)
    h, seen = np.floor(100 * cents / np.maximum(ref, 1) + 0.5 + 1e-9), []
    items = lambda a: int(a.any(axis=(1, 2)).sum())
    for r in done.whole["departments"]:
        mine = done.dept == r["dept"]
        x, own, got = h[mine][:, :, train], lasting[mine][:, :, train], r["lasting_share_at_level"]
        assert [float(m) for m in got] == [m for m in r["allowed_multipliers"] if m != 1]
        for m, table in got.items():
            beyond = (x > 0) & (x <= 100 * float(m) + 1e-9) if float(m) < 1 else x >= 100 * float(m) - 1e-9
            assert table == {"items": items(beyond), "days": (own & beyond).sum(), "share": pytest.approx(own[beyond].mean()), "by_kind": {"lasting": {"items": items(own & beyond)}, "other": {"items": items(~own & beyond)}}}
            seen.append(table["share"])
    assert any(0 < v < 1 for v in seen)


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
    """E2 and E8: departments at the floor of omega, estimates with a standard error above 5, columns on no fitted day. The
    open record names a department's estimates and counts the items'; weak_estimates.json names them all, for the 24
    selection fits too."""
    weak = json.loads((done.out / "blobs" / "weak_estimates.json").read_text())
    assert set(weak) == {"candidates", *KINDS} and [set(x) for x in weak["candidates"]] == [set(done.dept)] * 24
    seen = 0
    for kind in KINDS:
        for dept, e in done.estimates[kind].items():
            told = done.result["fits"][kind][dept]
            assert told["items"] == int((done.dept == dept).sum()) and told["omega_at_floor"] == (e.get("omega") == 0.01) and told["half_decrement"] < 0.01
            assert told["spread_gap"] is None if kind == "unpooled" else abs(told["spread_gap"]) < 1e-3  # how far omega's equation is from holding
            wide = {f"{part} {x['item']} {x['store']}" for x in e["item_stores"] for part, v in x.items() if isinstance(v, list) and v[1] > 5}
            wide |= {f"elasticity {k}" for k, v in e["elasticity"].items() if v[1] > 5}
            common = {k for k, v in e["effects"].items() if v[1] > 5 and k not in told["columns_on_no_fitted_day"]}
            assert set(weak[kind][dept]) == wide | common
            assert told["standard_error_above_5"] == {"of_the_department": [k for k in weak[kind][dept] if k in common], "of_items": Counter(k.split()[0] for k in wide)}
            assert all(e["effects"][k] == [0.0, pytest.approx(10.0)] for k in told["columns_on_no_fitted_day"])
            seen += len(wide)
    assert seen  # the unpooled fit has an item whose price never moved
    assert set(done.test_stores["report"]["weak_estimates"]) == set(done.dept)


def test_envelopes_come_from_the_three_parts_and_the_drawn_skus(done):
    """Protocol 8.2 as E4 reads it. Widths are factors here; a down factor of 0 is an infinite width."""
    cents, ref = done.prices("train_dev")
    h = 100 * cents / np.maximum(ref, 1)
    moved = ((cents > 0) & (cents != ref) & (h >= 49.5) & (h < 120.5)).any(axis=(1, 2))
    ups, downs, parts = [], [], []
    for x, w, has_own in zip(done.skus, done.sku_report, moved, strict=True):
        beta, kept, own = x["beta_tilde"], done.estimates["keeps_suspect_days"], done.estimates["unpooled"]
        assert w["beta_keeps_suspect_days"] == kept[x["dept"]]["elasticity"][x["item"]][0] and (w["beta_own_item"] is not None) == has_own
        assert not has_own or w["beta_own_item"] == own[x["dept"]]["elasticity"][x["item"]][0]
        others = [w["beta_keeps_suspect_days"], w["beta_own_item"], w["beta_department"]]
        logs = [math.log(o / beta) if o / beta > 0 else -math.inf for o in others if o is not None]
        up, down = max(1.96 * x["s"], *logs), max(1.96 * x["s"], *(-v for v in logs))
        assert w["envelope"] == {"up": pytest.approx(math.exp(up)), "down": pytest.approx(math.exp(-down))}
        assert w["rests_on"] in ("own", "department") and (w["rests_on"] == "own") == (w["own_weight"] >= 0.5)
        widths = lambda sign: {"1.96 s": 1.96 * x["s"], "suspect days": sign * logs[0], "pooling": max(sign * v for v in logs[1:])}  # noqa: B023
        part = {side: max(widths(sign), key=widths(sign).get) for side, sign in (("up", 1), ("down", -1))}
        assert w["envelope_set_by"] == part
        if x["source"] in ("data", "weak"):
            ups.append(up)
            downs.append(down)
            parts.append(part)
    e = done.result["envelope"]
    assert e["elasticity"]["items"] == len(ups) >= 5
    assert e["elasticity"]["up"]["median"] == pytest.approx(math.exp(np.median(ups))) and e["elasticity"]["down"]["median"] == pytest.approx(math.exp(-np.median(downs)))
    assert e["level"]["up"]["max"] >= e["level"]["up"]["p80"] >= e["level"]["up"]["median"] > 1 > e["level"]["down"]["median"] >= e["level"]["down"]["max"]
    assert done.fitted["envelope"] == {"elasticity": {"drawn_skus": len(ups), "up": e["elasticity"]["up"]["median"], "down": e["elasticity"]["down"]["median"]},
                                       "level": {"up": e["level"]["up"]["median"], "down": e["level"]["down"]["median"]}}
    assert done.result["items_with_no_own_estimate"] == int((~moved).sum())
    rest = [w["rests_on"] == "department" for x, w in zip(done.skus, done.sku_report, strict=True) if x["source"] in ("data", "weak")]
    assert (done.whole["drawn_skus"]["items"], done.whole["drawn_skus"]["rest_on_the_department"]) == (len(ups), sum(rest))
    counted = lambda mine: {side: {p: sum(parts[k][side] == p for k in mine) for p in ("1.96 s", "suspect days", "pooling")} for side in ("up", "down")}
    assert e["elasticity"]["set_by"] == counted(range(len(ups)))
    for name, mine in (("own", [k for k, on in enumerate(rest) if not on]), ("department", [k for k, on in enumerate(rest) if on])):
        got = done.whole["drawn_skus"]["by_rests_on"][name]
        assert got["items"] == len(mine) == (len(ups) if name == "own" else 0) and got["set_by"] == counted(mine)  # none of the drawn SKUs of this run rests on its department
        assert (got["up"]["median"], got["down"]["median"]) == ((e["elasticity"]["up"]["median"], e["elasticity"]["down"]["median"]) if mine else (None, None))
    assert done.whole["drawn_skus_by_omega"] == {"by_dept": {"at_its_floor": {"items": 0, "drawn_skus": 0}, "elsewhere": {"items": len(done.skus), "drawn_skus": len(ups)}}}
    assert not any(x["omega_at_floor"] for x in done.result["fits"]["primary"].values())


def test_the_drawn_skus_that_rest_on_their_department_are_counted():
    """Protocol 8.2 with event 3188: over both drawn sources and for each. Beside them those whose department has omega at
    its floor, if it has five items or more: C here does not say that its one item is at the floor."""
    row = lambda dept, source, rests_on: {"dept": dept, "source": source, "rests_on": rests_on}
    rows = [row("A", "data", "own")] * 3 + [row("A", "data", "department")] * 2 + [row("B", "weak", "department")] * 3 + [row("B", "edge_elastic", "department")] * 2 + [row("C", "data", "own")]
    parts = [{"told": {"items": n, "omega_at_floor": floor}} for n, floor in ((5, False), (5, True), (1, True))]
    assert fit.drawn_report(["A", "B", "C"], parts, rows, "the ends") == {
        "drawn_skus": {"items": 9, "rest_on_the_department": 5, "by_source": {"data": {"items": 6, "rest_on_the_department": 2}, "weak": {"items": 3, "rest_on_the_department": 3}}, "by_rests_on": "the ends"},
        "drawn_skus_by_omega": {"by_dept": {"at_its_floor": {"items": 5, "drawn_skus": 3}, "elsewhere": {"items": 6, "drawn_skus": 6}}}}


@pytest.mark.parametrize("own_weights,more", [([0.5, 0.49, 0.1], False), ([0.49, 0.49, 0.5], True)])
def test_the_envelope_says_if_more_than_half_of_its_skus_rest_on_their_department(own_weights, more):
    """8.2's sentence beside the envelope (event 3188). The third item is at an edge, so it is not drawn: 1 of 2 is no more
    than half, and 2 of 2 is."""
    envelope = made_records([-3.0, -3.0, -9.0], [0.1, 0.6, 0.1], own_weights)[2]
    assert envelope["items"] == 2 and envelope["more_than_half_rest_on_the_department"] is more


def test_the_envelopes_ends_are_given_apart_for_the_skus_that_rest_on_their_department():
    """Event 3349, point 5: the ends without those SKUs, for which s is probably too small, and how many widths each part
    sets. The first SKU rests on its own prices, the second and third on the department; the third's 1.96 s is the widest."""
    _, report, envelope, split = made_records([-3.0, -2.5, -4.0], [0.01, 0.01, 1.0], [0.5, 0.49, 0.1])
    ends = lambda up, down: {"up": pytest.approx({"median": math.exp(np.median(up)), "p80": math.exp(np.quantile(up, 0.8)), "max": math.exp(max(up))}),
                             "down": pytest.approx({"median": math.exp(-np.median(down)), "p80": math.exp(-np.quantile(down, 0.8)), "max": math.exp(-max(down))})}
    up, down = [math.log(1.1), math.log(1.1), 1.96], [math.log(3 / 2), math.log(2.5 / 2), 1.96]
    says = lambda s, suspect, pooling: {"1.96 s": s, "suspect days": suspect, "pooling": pooling}
    assert [x["envelope_set_by"] for x in report] == [{"up": "suspect days", "down": "pooling"}] * 2 + [{"up": "1.96 s", "down": "1.96 s"}]
    assert split == {"own": {"items": 1, **ends(up[:1], down[:1]), "set_by": {"up": says(0, 1, 0), "down": says(0, 0, 1)}},
                     "department": {"items": 2, **ends(up[1:], down[1:]), "set_by": {"up": says(1, 1, 0), "down": says(1, 0, 1)}}}
    assert envelope == {"items": 3, **ends(up, down), "set_by": {"up": says(1, 2, 0), "down": says(1, 0, 2)}, "more_than_half_rest_on_the_department": True}


def test_the_level_envelope_can_be_recomputed_from_the_three_fits(done):
    """E4: each train-and-dev item-store at the middle of the dev window; the fit that keeps suspect days and the unpooled
    fit are the alternatives; the end is the median over the item-stores."""
    levels = lambda fits: {(x["item"], x["store"]): x for e in fits.values() for x in e["window_levels"]}
    primary, *others = (levels(done.estimates[k]) for k in KINDS)
    for table, own in ((done.fitted, primary), (done.test_stores, levels(done.test_stores["report"]["estimates"]))):
        for x in table["item_stores"]:
            e = own[x["item"], x["store"]]
            assert (e["level"], e["se"]) == (x["level"], x["level_se"])
            assert e["log_expected_demand"] == pytest.approx([v + math.log(1 - x["zero_share"]) for v in x["level"]], abs=1e-12)
    dev = [w["split"] for w in done.fitted["windows"]].index("dev")
    for side, sign in (("up", 1), ("down", -1)):
        width = [max(1.96 * v["se"][dev], *(sign * (o[k]["log_expected_demand"][dev] - v["log_expected_demand"][dev]) for o in others)) for k, v in primary.items()]
        want = {"median": np.median(width), "p80": np.quantile(width, 0.8), "max": max(width)}
        assert done.result["envelope"]["level"][side] == {k: pytest.approx(math.exp(sign * v)) for k, v in want.items()}


def test_each_of_the_other_two_fits_can_be_the_end_of_the_level_envelope():
    """E4: part 2 is the fit that keeps suspect days, part 3 the unpooled one. Part 1 is narrow here."""
    part = lambda demand, **more: [{"levels": [{"log_expected_demand": np.array(demand), **more}]}]
    fits = {"primary": part([0.0, 1.0, 2.0], se=np.full(3, 0.01)), "keeps_suspect_days": part([-0.2, 0.8, 1.8]), "unpooled": part([0.1, 1.1, 2.1])}
    got = fit.level_envelope(fits, 0)
    assert got["down"]["median"] == pytest.approx(math.exp(-0.2)) and got["up"]["median"] == pytest.approx(math.exp(0.1))


@pytest.fixture(scope="module")
def much_out_of_stock():
    """Four items at two stores over 700 days: a mean of 6, a tenth of the days without demand, and stockouts of 25 days."""
    rng = np.random.default_rng(5)
    y = rng.negative_binomial(4, 0.4, (4, 2, 700)) * (rng.random((4, 2, 700)) >= 0.1)
    for i in range(4):
        for j in range(2):
            for start in range(20 + 13 * (2 * i + j), 675, 120):
                y[i, j, start:start + 25] = 0
    reference, dates = np.full(y.shape, 500), [dt.date(2012, 1, 1) + dt.timedelta(days=i) for i in range(700)]
    cal = m5.Calendar(dates, [[] for _ in dates], {"CA": np.array([d.day < 9 for d in dates], dtype=int)}, np.arange(700) // 7, [str(w) for w in range(100)])
    return fit.Panel(["a", "b", "c", "d"], ["D"] * 4, ["s", "t"], ["CA", "CA"], y, np.where(rng.random(y.shape) < 0.1, 400, reference), reference), cal


def test_under_zero_inflation_the_level_envelope_is_that_of_expected_demand(much_out_of_stock):
    """Zeros of suspect days that a fit keeps go into the zero share and hardly move the level. What the rule asks for is
    the width of expected demand, (1 - zero share) times the mean, and that one shows them (events 2871 and 2877)."""
    panel, cal = much_out_of_stock
    fits = {kind: [fit.refit(panel, cal, [{"first_day": 500}], model.Spec(True, 0, "event_type", 0), 700, kind, "D")] for kind in KINDS}

    def middle(kind):
        """(level, ln(1 - zero share)) of each item-store on day 89 of the window, from the coefficients."""
        e = fits[kind][0]["estimates"]
        return np.array([(x["level"][0] + x["trend"][0] * (589 - e["reference_day"]) / 365.25, -math.log1p(math.exp(x["logit_pi"][0]))) for x in e["item_stores"]]).T

    (level, share), (level_kept, share_kept), (level_own, share_own) = map(middle, KINDS)
    assert np.abs(level_kept - level).max() < 0.05 and (share_kept - share).max() < -0.15
    se = fits["primary"][0]["levels"][0]["se"]
    down = np.max([1.96 * se, level + share - level_kept - share_kept, level + share - level_own - share_own], axis=0)
    got = fit.level_envelope(fits, 0)["down"]
    assert got["median"] == pytest.approx(math.exp(-np.median(down))) and got["median"] < 0.87


def test_the_mean_correlation_is_that_of_two_items_expected_demand_at_one_store(much_out_of_stock):
    """E3 with event 2877: over the pairs of items at one store, on day 89 of the window, the zero share included."""
    panel, cal = much_out_of_stock
    s = fit.Sample(panel, cal, "D", model.Spec(True, 0, "event_type", 0), 700)
    f = fit.make_fit(s, s.mask(), "a fit")
    slope = np.zeros((8, len(f.theta)))
    for n in range(8):  # item-stores in the order a-s, a-t, b-s, ...
        slope[n, f.at["level"][n]], slope[n, f.at["trend"][n]] = 1.0, (589 - 350) / 365.25
        slope[n, f.at["logit_pi"][n]] = -1 / (1 + math.exp(-f.theta[f.at["logit_pi"][n]]))
    cov = slope @ f.cov @ slope.T
    pairs = lambda store: [cov[a, b] / math.sqrt(cov[a, a] * cov[b, b]) for a in range(store, 8, 2) for b in range(a + 2, 8, 2)]
    got = fit.window_levels(s, f, [{"first_day": 500}])[0]
    assert len(pairs(0)) == 6 and got["mean_pairwise"] == pytest.approx([np.mean(pairs(0)), np.mean(pairs(1))], rel=1e-9)
    assert abs(got["mean_pairwise"][0] - got["mean_pairwise"][1]) > 1e-6 and got["se"] == pytest.approx(np.sqrt(np.diag(cov)))
    for n in (1, 2):  # one item has no pair, and two have one
        few = dataclasses.replace(panel, items=panel.items[:n], depts=["D"] * n, y=panel.y[:n], cents=panel.cents[:n], reference=panel.reference[:n])
        s = fit.Sample(few, cal, "D", s.spec, 700)
        mean = fit.window_levels(s, fit.make_fit(s, s.mask(), "a fit"), [{"first_day": 500}])[0]["mean_pairwise"]
        assert mean == [None, None] if n == 1 else all(-1 < v < 1 for v in mean)


def test_every_standard_error_of_an_elasticity_is_relative_to_the_estimate(much_out_of_stock):
    """5.2 step 1: s is that of the estimate's log. The clustered one and the unpooled fit's are read against the same bands."""
    panel, cal = much_out_of_stock
    spec = model.Spec(False, 0, "event_type", 0)
    s = fit.Sample(panel, cal, "D", spec, 700)
    f, got = fit.make_fit(s, s.mask(), "a fit"), fit.refit(panel, cal, [{"first_day": 500}], spec, 700, "primary", "D")
    var = np.diag(model.clustered(s.data, s.mask(), f, s.week))[f.at["elasticity"]]
    assert got["s_clustered"] == pytest.approx(np.sqrt(var) / np.abs(f.elasticity)) and got["s"] == pytest.approx(f.se("elasticity") / np.abs(f.elasticity))
    own = fit.make_fit(s, s.mask(), "a fit", pooled=False)
    assert fit.refit(panel, cal, [{"first_day": 500}], spec, 700, "unpooled", "D")["s"] == pytest.approx(own.se("elasticity") / np.abs(own.elasticity))


@pytest.mark.parametrize("last,mid,at_mid", [(685, 343, 450), (687, 344, 500)])
def test_a_day_that_begins_or_ends_a_week_has_that_weeks_reference_price(much_out_of_stock, last, mid, at_mid):
    """Prices change with the week, so a day too early or too late is seen only where a week begins: here on day 344,
    which is or follows the fit's reference date, and on day 498, which is or follows a window's first day."""
    panel, cal = much_out_of_stock
    reference = np.select([np.arange(1, 701) < 344, np.arange(1, 701) < 498], [450, 500], 600) + 0 * panel.reference
    s = fit.Sample(dataclasses.replace(panel, reference=reference), cal, "D", model.Spec(False, 0, "event_type", 0), last)
    f = fit.make_fit(s, s.mask(), "a fit")
    assert s.mid == mid and {x["reference_cents"] for x in fit.estimates(s, f)["item_stores"]} == {at_mid}
    assert (s.data.r[:, mid - 1] == 0).all() and s.data.years[mid - 1] == 0  # what the fit takes the level to be
    level, trend, (rho,) = (f.theta[f.at[name]] for name in ("level", "trend", "reference"))
    for day, price in ((497, 500), (498, 600)):
        w = fit.window_levels(s, f, [{"first_day": day}])[0]
        assert set(w["list_price_cents"]) == {price} and w["level"] == pytest.approx(level + trend * (day + 89 - mid) / 365.25 + rho * math.log(price / at_mid))


def test_a_level_is_given_with_the_price_it_holds_at(done):
    """The level of estimates.json is the one on the fit's reference day at that day's reference price."""
    for table, stores in ((done.estimates["primary"], "train_dev"), (done.test_stores["report"]["estimates"], "test")):
        _, ref = done.prices(stores)
        for e in table.values():
            for x in e["item_stores"]:
                assert x["reference_cents"] == ref[done.items.index(x["item"]), done.split[stores].index(x["store"]), e["reference_day"] - 1]


def test_deep_discounts_are_compared_with_the_cap_in_two_ranges(done):
    """E11 (P25): units sold over units the refit expects at the reference price, by item with 28 such days or more. The
    set's odd weeks sell 1.5 times the reference mean at 0.30 and 0.40, so the lower range has something to show. The largest
    comes with its days and units (E11.2). They are one item's, so the open record says where they are."""
    d, whole = done.result["deep_discounts"], done.whole["deep_discounts"]
    assert set(d) == {"0.50 to 0.70", "below 0.50"}
    for name, x in whole.items():
        lifts = {e["item"]: r["units"] / r["expected"] for e in done.sku_report for r in [e["deep_discounts"][name]] if r["days"] >= 28}
        top = max(lifts, key=lifts.get)
        own = next(e["deep_discounts"][name] for e in done.sku_report if e["item"] == top)
        assert len(lifts) >= 5 and x == {"items": len(lifts), "median_lift": pytest.approx(np.median(list(lifts.values()))), "largest_lift": pytest.approx(lifts[top]),
                                         "the_largest": {"items": 1, "item": top, **own}} and set(own) == {"days", "units", "expected"}
        assert d[name] == x | {"the_largest": {"items": 1, "says": fit.TOO_FEW}}
    assert 1.0 < d["below 0.50"]["median_lift"] < 2.2
    for x, e in zip(done.skus, done.sku_report, strict=True):
        assert e["days_with_a_lift_above_8"] == 0 or -x["beta_tilde"] > 3  # below that not even 0.50 lifts by 8


def test_an_item_with_too_few_deep_discount_days_is_left_out():
    """E11: fewer than 28. With no item left the record says that the data hold no comparison."""
    report = lambda n: fit.deep_report([{"item": f"i{k}", "deep_discounts": {name: {"days": 28 if k < n else 27, "units": 2.0 + k, "expected": 1.0} for name in fit.DEEP}} for k in range(7)])["below 0.50"]
    assert report(5) == {"items": 5, "median_lift": 4.0, "largest_lift": 6.0, "the_largest": {"items": 1, "item": "i4", "days": 28, "units": 6.0, "expected": 1.0}}
    assert report(0) == fit.published(report(0)) == {"items": 0, "says": "the data hold no comparison"}


@pytest.mark.parametrize("zero_inflated", [False, True])
def test_the_units_expected_of_a_deep_discount_are_the_fits_mean_at_the_reference_price(much_out_of_stock, zero_inflated):
    """E11, day by day. Under zero inflation the mean is (1 - pi) times the count's."""
    panel, cal = much_out_of_stock
    s = fit.Sample(dataclasses.replace(panel, cents=np.where(panel.cents == 400, 300, 500)), cal, "D", model.Spec(zero_inflated, 0, "event_type", 0), 700)
    f = fit.make_fit(s, s.mask(), "a fit")
    (eta, _, logit_pi), want = fit.predict(s, f), np.zeros(4)
    for n in range(8):  # item-stores in the order a-s, a-t, b-s, ...
        sold = 1 / (1 + math.exp(logit_pi[n])) if zero_inflated else 1
        want[n // 2] += sum(sold * math.exp(eta[n, day] - f.elasticity[n // 2] * math.log(0.6)) for day in np.flatnonzero((s.cents[n] == 300) & ~s.suspect[n]))
    assert fit.deep_discounts(s, f)["0.50 to 0.70"]["expected"] == pytest.approx(want)


def test_lifts_above_the_cap_are_counted_by_source(done):
    rows = [{"source": source, "days_with_a_lift_above_8": n} for source, n in (("data", 0), ("data", 1), ("data", 4), ("weak", 5), ("edge_elastic", 0))]
    want = {"data": (3, 2), "weak": (1, 1), "edge_elastic": (1, 0)}
    assert fit.lifts_above_the_cap(rows) == {k: dict(zip(("items", "skus_with_such_days"), want.get(k, (0, 0)), strict=True)) for k in SOURCES}
    assert done.whole["lift_above_8"] == fit.lifts_above_the_cap(done.sku_report)


def test_price_variation_is_reported_per_sku(done):
    """Protocol 8.2: the fitted days off the reference price, and the standard deviation of log(price / reference price)
    over all fitted days, both stores together. The open record has their distribution over a department's items that have
    such days (D-0409), and of five such items the median only (event 3917)."""
    (cents, ref), flat = done.prices("train_dev"), lambda a: a.reshape(-1, LAST_DEV)
    y = flat(done.files.sales(done.items, done.split["train_dev"], 1, LAST_DEV, "the tests"))
    suspect = rules.suspect_days(y, flat(cents > 0), rules.mean_listed(y, flat(cents > 0))).reshape(cents.shape)
    used = rules.chargeable(cents, ref) & ~suspect
    for i, r in enumerate(done.sku_report):
        assert r["fitted_days_off_reference"] == (used[i] & (cents[i] != ref[i])).sum()
        assert r["sd_log_price_ratio"] == pytest.approx(np.log(cents[i][used[i]] / ref[i][used[i]]).std(), abs=1e-9)
    assert len({r["sd_log_price_ratio"] for r in done.sku_report}) > 10
    moved, quantiles = Counter(), {"p10": 0.1, "p25": 0.25, "median": 0.5, "p75": 0.75, "p90": 0.9}
    for g in done.result["departments"]:
        for key, x in g["price_variation"].items():
            each = [r[key] for r, dept in zip(done.sku_report, done.dept, strict=True) if dept == g["dept"] and r["fitted_days_off_reference"]]
            moved[len(each)] += 1
            assert x == {"items": len(each), **{k: pytest.approx(np.quantile(each, q)) for k, q in quantiles.items() if len(each) > 5 or k == "median"}}  # no smallest and no largest
        assert set(g["price_variation"]) == {"fitted_days_off_reference", "sd_log_price_ratio"}
    assert min(moved) == 5 < max(moved) and sum(moved.values()) == 2 * len(done.result["departments"]) and not all(r["fitted_days_off_reference"] for r in done.sku_report)


def test_holdout_checks_are_reported(done):
    h = done.result["holdout_checks"]
    for key in ("coverage_by_pit", "coverage_by_interval", "coverage_by_interval_expected"):
        assert set(h[key]) == {"0.5", "0.8"} and all(0 < v < 1 for v in h[key].values())
    assert len(h["pit_histogram"]) == 10 and sum(h["pit_histogram"]) == pytest.approx(1)
    assert h["pearson_dispersion"] > 0 and set(h["residual_autocorrelation"]) == {"1", "7", "28"}
    assert h["days"] == done.result["candidates"][0]["holdout_days"]


@pytest.mark.parametrize("zero_inflated", [False, True])
def test_holdout_checks_are_those_of_the_predicted_distribution(much_out_of_stock, zero_inflated):
    """5.3 item 6, written out from a table of P(sales <= v) for every scored day: how often sales lie in the central 50% and
    80% intervals, the PIT's histogram, the dispersion, and the correlation of the residuals 1, 7 and 28 days apart."""
    panel, cal = much_out_of_stock
    s = fit.Sample(panel, cal, "D", model.Spec(zero_inflated, 0, "event_type", 0), 450)
    f, on = fit.make_fit(s, s.mask(), "a fit"), s.holdout()
    eta, log_k, logit_pi = fit.predict(s, f)
    v, e, tables, sales = np.arange(400), np.full(on.shape, np.nan), [], []
    for j, days in enumerate(map(np.flatnonzero, on)):
        k, pi, mu = math.exp(log_k[j]), 0.0 if logit_pi is None else 1 / (1 + math.exp(-logit_pi[j])), np.exp(eta[j, days])[:, None]
        table, y = pi + (1 - pi) * nbinom.cdf(v, k, k / (k + mu)), s.data.y[j, days]
        p = np.diff(table, prepend=0)
        mean = p @ v
        e[j, days] = (y - mean) / np.sqrt(p @ v**2 - mean**2)
        tables.append(table)
        sales.append(y)
    table, y, row = np.concatenate(tables), np.concatenate(sales), np.arange(on.sum())
    upto = lambda x: np.where(x < 0, 0, table[row, np.maximum(x, 0)])  # P(sales <= x) on each day
    pit = lambda u: np.clip((u - upto(y - 1)) / (upto(y) - upto(y - 1)), 0, 1).mean()
    quantile = lambda u: (table >= u).argmax(axis=1)
    h, _ = fit.holdout_checks([fit.holdout_sums(panel, cal, "D", s.spec, 450)])
    for name, a, b in (("0.5", 0.25, 0.75), ("0.8", 0.1, 0.9)):
        assert h["coverage_by_pit"][name] == pytest.approx(pit(b) - pit(a))
        assert h["coverage_by_interval"][name] == ((quantile(a) <= y) & (y <= quantile(b))).mean()
        assert h["coverage_by_interval_expected"][name] == pytest.approx((upto(quantile(b)) - upto(quantile(a) - 1)).mean())
    assert h["pit_histogram"] == pytest.approx([pit((i + 1) / 10) - pit(i / 10) for i in range(10)])
    assert h["days"] == len(y) and h["mean_pearson_residual"] == pytest.approx(np.nanmean(e)) and h["pearson_dispersion"] == pytest.approx(np.nanmean(e**2))
    e -= np.nanmean(e, axis=1, keepdims=True)
    for lag in (1, 7, 28):
        now, then = e[:, lag:], e[:, :-lag]
        both = ~np.isnan(now + then)
        assert h["residual_autocorrelation"][str(lag)] == pytest.approx((now * then)[both].sum() / math.sqrt((now[both]**2).sum() * (then[both]**2).sum()))


def test_versions_and_inputs_are_recorded(done):
    r = done.result
    assert set(r["inputs"]["sha256"]) == {"calendar.csv", "sales_train_evaluation.csv", "sell_prices.csv", "SIMULATED.json", "operating_t25.json"}
    assert re.fullmatch(r"[0-9a-f]{64}", r["code"]["tree"]) and r["code"]["files"] >= 5 and r["code"]["path"] == "analysis/calibration"
    used = [*(f"src/storegym/{m}.py" for m in ("assign", "env", "params", "world")), "uv.lock"]  # event 2888, point 7
    assert r["code"]["rests_on"] == {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in used}
    price_rows = len((done.folder / "sell_prices.csv").read_text().splitlines()) - 1
    assert r["inputs"]["counts"] == {"series": 47 * 5, "items": 47, "stores": 5, "days": T, "calendar_days": 1008, "price_rows": price_rows}


def test_the_code_is_hashed_before_it_runs(done):
    """A file edited while a run goes on must not pass for the one that ran (T2.10a's author). runkit.run_fit says of the
    code that it was edited once the run has begun to read."""
    assert done.result["code"]["edited"] is False


def test_time_and_memory_are_recorded(done):
    """The time and memory run is this program on a set of M5's size. With one process there is no worker to measure."""
    r = done.result
    assert r["jobs"] == 1 and r["memory_bytes"] == {"main_process": r["memory_bytes"]["main_process"], "largest_worker": 0} and r["memory_bytes"]["main_process"] > 10**7
    assert set(r["seconds"]) == {"reading", "candidates", "refits", "total", "cpu"}
    parts = [r["seconds"][k] for k in ("reading", "candidates", "refits")]
    assert min(parts) > 0 and sum(parts) <= r["seconds"]["total"] < 3600 and r["seconds"]["cpu"] > 0


def test_a_program_that_ran_before_is_no_worker():
    """The system counts every program that a process ever started. With one process there is no worker, whatever ran before."""
    subprocess.run([sys.executable, "-c", "b'x' * 60_000_000"], check=True)
    (with_workers, both), (alone, cpu) = fit.usage(2), fit.usage(1)
    assert alone["largest_worker"] == 0 and with_workers["largest_worker"] > 60_000_000
    assert 0 < cpu < both  # though measured later


def test_a_run_needs_the_marker_flag(tmp_path, done):
    with pytest.raises(ValueError, match="simulated"):
        fit.run(done.folder, OPERATING, tmp_path, simulated=False, jobs=1)


def test_the_simulators_modules_named_in_the_record_are_those_the_code_imports():
    trees = [ast.parse(f.read_text()) for f in (ROOT / "analysis" / "calibration").glob("*.py")]
    modules = {n.module for t in trees for n in ast.walk(t) if isinstance(n, ast.ImportFrom) and (n.module or "").startswith("storegym")}
    assert {f"src/{m.replace('.', '/')}.py" for m in modules} == {name for name in fit.RESTS_ON if name.startswith("src/")}


def test_nothing_runs_on_real_data_if_the_installed_simulator_is_not_the_one_in_src(tmp_path, monkeypatch):
    """The record gives the hashes of src/storegym. What runs is the installed copy, and a command that skips uv's sync can
    leave an old one there. With simulated sales the record names the files that differ."""
    assert fit.stale_files() == []
    copy = shutil.copytree(ROOT / "src" / "storegym", tmp_path / "storegym")
    (copy / "env.py").write_text((copy / "env.py").read_text().replace("import", "import ", 1))
    (copy / "world.py").rename(copy / "worlds.py")
    monkeypatch.setattr(storegym, "__file__", str(copy / "__init__.py"))
    assert fit.stale_files() == fit.code_version()["stale_files"] == ["env.py", "world.py", "worlds.py"]
    fit.refuse_stale_files("simulated")
    (tmp_path / "fit" / "blobs").mkdir(parents=True)
    for name in (fit.WHOLE, "parameters.json"):
        (tmp_path / "fit" / "blobs" / name).write_text('{"data_origin": "fitted-M5", "fitted": {"skus": []}}')
    for program in (lambda: fit.run(tmp_path, OPERATING, tmp_path / "out", simulated=False, jobs=1), lambda: worldcheck.check(tmp_path / "fit", [])):
        with pytest.raises(RuntimeError, match=r"src/storegym.*env\.py, world\.py, worlds\.py"):
            program()
    assert not (tmp_path / "out").exists()


def test_the_same_files_give_the_same_bytes(done, tmp_path, monkeypatch):
    """With two processes instead of one, and as another run. If the simulator's code changes after the freeze, equal
    parameter files show that the change does not matter (event 2888, point 7)."""
    monkeypatch.setenv("HARNESS_RUN_ID", "another run")
    run_fit(done.folder, tmp_path / "again", jobs=2)
    for f in sorted((done.out / "blobs").iterdir()):
        assert (tmp_path / "again" / "blobs" / f.name).read_bytes() == f.read_bytes(), f.name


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
