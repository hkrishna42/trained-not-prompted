"""analysis/calibration/recovery.py: a run's estimates against the true values of its simulated set. The numbers here test
the arithmetic. No test asks whether the fit recovers anything: the recovery runs do, under tolerances committed first."""
import copy
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import breaks_t24a
import numpy as np
import pytest
import seldom_t24a
from runkit import edited_by

from analysis.calibration import fit, m5, model, recovery

NOTE = {"set": {"spec": {"zero_inflated": False, "harmonics": 1, "events": "event_type", "leads": 3}},
        "truth": {"items": [{"item": "a", "dept": "F", "elasticity": -2.5, "list_cents": 500}],
                  "item_stores": [{"item": "a", "store": "s", "level": 1.0, "trend": 0.1, "k": 2.0, "zero_share": 0.2}],
                  "effects": {"F": {"weekday": [-0.2, -0.1, 0.0, 0.0, 0.1, 0.1, 0.1], "snap": 0.15, "season": [0.3, -0.25],
                                    "events": {"x": 0.4}, "run_ups": {"x": -0.35}, "reference": -2.0}}}}


# ---------------------------------------------------------------- the arithmetic
def test_errors_are_measured_as_they_are_and_in_standard_errors():
    e = recovery.compared([[1.0, 0.5], [2.0, 0.5], [3.0, 0.5], [0.0, 1.0]], [1.0, 1.0, 1.0, 3.0])  # errors 0, 1, 2, -3; z 0, 2, 4, -3
    assert e == {"n": 4, "mean_error": 0.0, "median_abs_error": 1.5, "max_abs_error": 3.0, "coverage95": 0.25,
                 "rms_z": pytest.approx(math.sqrt(29 / 4)), "max_abs_z": 4.0}


def test_the_true_level_follows_the_trend_and_the_list_price():
    """Day 1 is the trend's zero (the set's trend_zero); rho counts from the item's first list price."""
    assert recovery.Truth(NOTE).level("a", "s", day=366, cents=450) == pytest.approx(1.0 + 0.1 * 365 / 365.25 - 2.0 * math.log(0.9))


def test_true_effects_are_found_by_column_name():
    truth, columns = recovery.Truth(NOTE), ("weekday 1", "sin 1", "cos 1", "event x", "run-up x", "snap")
    assert [truth.effect("F", c) for c in columns] == [-0.1, 0.3, -0.25, 0.4, -0.35, 0.15]
    old = copy.deepcopy(NOTE)
    del old["truth"]["effects"]["F"]["run_ups"]  # a set made before D-0304: the run-up has the event's own effect
    assert recovery.Truth(old).effect("F", "run-up x") == 0.4


def test_true_effects_of_columns_that_only_a_wrong_specification_has():
    """A harmonic or a run-up that the true model leaves out has effect 0. An event of the other coding has no true
    value: its days mix several true effects."""
    note = copy.deepcopy(NOTE)
    note["truth"]["effects"]["F"]["season"] = [0.3, -0.25, 0.7, 0.7]  # the generator uses the first 2 K_s of them
    assert recovery.Truth(note).effect("F", "sin 2") == recovery.Truth(note).effect("F", "cos 2") == 0
    assert recovery.Truth(note).effect("F", "event other") is None and recovery.Truth(note).effect("F", "run-up other") is None
    note["set"]["spec"]["leads"] = 0
    assert recovery.Truth(note).effect("F", "run-up x") == 0 and recovery.Truth(note).effect("F", "event x") == 0.4


def test_the_level_in_a_window_is_judged_as_expected_demand():
    """Level plus ln(1 - zero share): the quantity whose standard error the parameter file gives (event 2877)."""
    truth = recovery.Truth(NOTE)
    true = truth.level("a", "s", day=11 + 89, cents=450) + math.log(0.8)
    e = {"F": {"item_stores": [], "effects": {}, "reference": [0.0, 1.0],
               "window_levels": [{"item": "a", "store": "s", "level": [9.0], "log_expected_demand": [true + 0.3], "se": [0.1]}]}}
    got = recovery.of_fit(e, truth, [{"first_day": 11}], {("a", "s"): [450]})["window_level"]
    assert got["n"] == 1 and got["mean_error"] == pytest.approx(0.3) and got["rms_z"] == pytest.approx(3.0)


@pytest.mark.parametrize("name,value,limit,holds", [
    ("coverage95_min", 0.90, 0.90, True), ("coverage95_min", 0.89, 0.90, False),
    ("median_abs_error_max", 0.10, 0.10, True), ("median_abs_error_max", 0.11, 0.10, False),
    ("max_abs_z", 3.4, 3.5, True), ("max_abs_z", 3.6, 3.5, False),
    ("rms_z", 1.2, [0.7, 1.2], True), ("rms_z", 0.6, [0.7, 1.2], False), ("rms_z", 1.3, [0.7, 1.2], False),
    ("flag", True, True, True), ("flag", False, True, False),
    ("selected_specification", "the true one", "the true one", True), ("selected_specification", "nb K0 event_type E0", "the true one", False)])
def test_a_check_holds_inside_its_limit(name, value, limit, holds):
    stat = name.removesuffix("_min").removesuffix("_max")
    assert recovery.judge({"keep": {"level": {stat: value}}}, {"keep": {"level": {name: limit}}}) == [
        {"check": f"keep.level.{name}", "value": value, "limit": limit, "holds": holds}]


def test_a_limit_on_something_that_was_not_measured_stops_the_run():
    for values in ({"keep": {"level": {}}}, {"keep": {}}):
        with pytest.raises(KeyError):
            recovery.judge(values, {"keep": {"level": {"median_abs_error_max": 0.1}}})


def test_under_a_wrong_specification_a_limit_on_something_not_measured_does_not_hold():
    limits = {"keep": {"run_ups": {"max_abs_z": 4.0, "rms_z": [0.7, 1.2]}, "level": {"median_abs_error_max": 0.1}}}
    assert recovery.judge({"keep": {"level": {"median_abs_error": 0.05}}}, limits, wrong=True) == [
        {"check": "keep.run_ups.max_abs_z", "value": None, "limit": 4.0, "holds": False},
        {"check": "keep.run_ups.rms_z", "value": None, "limit": [0.7, 1.2], "holds": False},
        {"check": "keep.level.median_abs_error_max", "value": 0.05, "limit": 0.1, "holds": True}]


# ---------------------------------------------------------------- on a run's files
@pytest.fixture(scope="module")
def measured(done):
    return recovery.errors(done.folder, done.out) | recovery.made_again(done.folder, done.out)


def test_every_committed_tolerance_has_a_value_to_judge(measured):
    for tolerances in json.loads(recovery.CONFIG.read_text())["tolerances"].values():
        if isinstance(tolerances, dict):
            limits = {k: v for k, v in tolerances.items() if k != "primary_level_error_below_keep_where_stockouts"}
            limits["primary"] = {k: v for k, v in limits["primary"].items() if k != "zero_share"}  # this set's fit has no zero share
            assert all(set(c) == {"check", "value", "limit", "holds"} for c in recovery.judge(measured, limits))


@pytest.fixture(scope="module")
def sample(done):
    files = m5.Files(done.folder, simulated=True)
    c = fit.choose(files, done.split, m5.windows(files.T))
    return fit.Sample(fit.panel_of(files, c, done.split["train_dev"], 592, "the tests"), files.calendar, "FOODS_1", model.Spec(True, 2, "event_name", 3), 592)


def test_the_true_values_are_a_start_in_the_fits_own_order(done, sample):
    """For a specification that is not the true one: a second harmonic has effect 0, and so has an event of the other
    coding, which has no true value. A zero share of 0 starts at one in a thousand, since its logit would be infinite."""
    truth = recovery.Truth(json.loads((done.folder / "SIMULATED.json").read_text()))
    p = model.Problem(sample.data, sample.mask(), True)
    got, rows = truth.start(sample, p), [truth.item_stores[n] for n in sample.names()]
    assert len(got) == p.size and got[p.at["trend"]].tolist() == [x["trend"] for x in rows] and got[p.at["log_k"]].tolist() == [math.log(x["k"]) for x in rows]
    cents = [int(sample.reference[j, sample.mid - 1]) for j in range(len(rows))]
    assert got[p.at["level"]].tolist() == [truth.level(i, s, sample.mid, c) for (i, s), c in zip(sample.names(), cents, strict=True)]
    assert got[p.at["logit_pi"]].tolist() == pytest.approx([math.log(0.001 / 0.999)] * len(rows))
    effects = dict(zip(sample.data.columns, got[p.at["effects"]], strict=True))
    assert effects["sin 1"] == 0.15 and effects["sin 2"] == 0 and effects["event SIM_event01"] == 0 and effects["snap"] == 0.10
    assert got[p.at["elasticity"]].tolist() == [truth.items[i]["elasticity"] for i in sample.items] and got[p.at["department"]] == [-3.0] and got[p.at["reference"]] == [-3.0]


def test_a_fit_that_starts_from_the_true_values_ends_no_higher_and_would_show_if_it_did(done, measured, monkeypatch):
    """D-0312's sign of error: the penalised log-likelihood, at the reported omega, of the pooled fits made again from the
    true values, less that of the reported ones. Here a reported fit is moved a little off its maximum."""
    assert abs(measured["from_the_truth"]["largest_gain"]) < 1e-6 and measured["from_the_truth"]["largest_difference"] < 1e-3
    whole = model.fit

    def off(*a, start=None, **how):
        f = whole(*a, start=start, **how)
        if start is None:
            f.theta[f.at["level"][0]] += f.se("level")[0]
        return f

    monkeypatch.setattr(model, "fit", off)
    got = recovery.made_again(done.folder, done.out)["from_the_truth"]
    assert 0.4 < got["largest_gain"] < 5 and got["largest_difference"] == pytest.approx(1, abs=0.01)


def test_the_log_elasticities_are_judged_in_s_apart_for_items_that_rest_on_their_department(done, measured):
    """prof-stats' first question: s_i is the standard error of ln|beta_i| (5.2, step 1), and an item rests on its department
    if its own prices have less than half the weight. The primary fit's numbers are those of skus.json."""
    truth = {x["item"]: x["elasticity"] for x in json.loads((done.folder / "SIMULATED.json").read_text())["truth"]["items"]}
    got, seen = measured["log_elasticity"]["primary"], 0
    for rests_on in ("own", "department"):
        rows = [x for x in done.sku_report if x["rests_on"] == rests_on]
        z = np.array([math.log(x["beta_tilde"] / truth[x["item"]]) / x["s"] for x in rows])
        assert 0 < len(rows) == got[rests_on]["n"] and got[rests_on]["rms_z"] == pytest.approx(math.sqrt((z**2).mean()))
        assert got[rests_on]["max_abs_z"] == pytest.approx(abs(z).max()) and got[rests_on]["coverage95"] == pytest.approx((abs(z) <= 1.96).mean())
        seen += len(rows)
    assert seen == len(done.skus) == sum(x["n"] for x in measured["log_elasticity"]["keep"].values())


def test_an_estimate_of_the_wrong_sign_has_no_log_and_is_in_no_group(monkeypatch):
    """The integrity-auditor took such estimates in as if their sign were right, and no test saw it (second review)."""
    monkeypatch.setattr(fit, "elasticities", lambda f: {"beta": [-2.0, 0.7, -4.0, 0.3], "s": [0.1, 0.2, 0.3, 0.4], "own_weight": [0.5, 0.9, 0.49, 0.1]})
    truth = SimpleNamespace(items={i: {"elasticity": -3.0} for i in "abcd"})
    assert recovery.log_elasticities(SimpleNamespace(items=list("abcd")), None, truth) == {
        "own": [((math.log(2), 0.1), math.log(3))], "department": [((math.log(4), 0.3), math.log(3))]}


# ---------------------------------------------------------------- the study beside the recovery runs, seldom_t24a.py
def test_the_study_measures_what_a_recovery_run_does(done, measured):
    """The same errors of ln|beta| in s, by the weight of the item's own prices; and once more with omega held."""
    rows = seldom_t24a.fitted(done.folder, model.Spec(**done.result["selected"]["spec"]))
    got = seldom_t24a.table([r["estimated"] for r in rows])
    assert got["departments"] == len(done.estimates["primary"]) and all(got[g]["log"].items() > measured["log_elasticity"]["primary"][g].items() for g in seldom_t24a.GROUPS)
    truth = json.loads((done.folder / "SIMULATED.json").read_text())["truth"]
    assert [r["estimated"]["omega"] for r in rows] == [e["omega"] for e in done.estimates["primary"].values()] and {r["held"]["omega"] for r in rows} == {truth["elasticity_sd"]}
    assert sum(sum(c.values()) for r in rows for c in r["labels"].values()) == len(done.skus)
    true, drawn = {x["item"]: x["elasticity"] for x in truth["items"]}, seldom_t24a.of_drawn_skus(rows)
    z = np.array([math.log(x["beta_tilde"] / true[x["item"]]) / x["s"] for x in done.sku_report if x["source"] == "data"])
    assert 0 < len(z) == drawn["data"]["any omega"]["n"] < len(done.skus) and drawn["data"]["any omega"]["rms_z"] == pytest.approx(math.sqrt((z**2).mean()))
    assert drawn["data and weak"] == drawn["data"] and drawn["weak"]["any omega"] == {"n": 0}  # this run has no `weak` SKU, and no department with omega at its floor
    assert drawn["data"]["omega at its floor"] == {"n": 0} and drawn["data"]["omega above its floor"] == drawn["data"]["any omega"]
    # with omega held it is the same SKUs, found here by their true elasticity, though one more of this set would be `data` then
    again = {of: (value - of) / s for r in rows for g in seldom_t24a.GROUPS for (value, s), of in r["held"][g]}
    z = np.array([again[math.log(-true[x["item"]])] for x in done.sku_report if x["source"] == "data"])
    held = seldom_t24a.of_drawn_skus(rows, "held")["data"]["any omega"]
    assert held["n"] == len(z) and held["rms_z"] == pytest.approx(math.sqrt((z**2).mean())) != pytest.approx(drawn["data"]["any omega"]["rms_z"])


def test_the_study_tells_the_drawn_skus_apart_by_source_and_by_omega_at_its_floor():
    """Event 3349: the SKUs at an edge of the band, whose s reaches no world, are in the study's groups and not here."""
    pair = lambda z: ((z, 1.0), 0.0)
    rows = [{"estimated": {"omega": omega}, "drawn": {"estimated": {"data": [pair(z) for z in data], "weak": [pair(z) for z in weak]}, "held": {"data": [pair(0.0) for _ in data], "weak": [pair(9.0) for _ in weak]}}}
            for omega, data, weak in ((model.OMEGA_MIN, [3.0, 1.0], []), (0.5, [1.0, 1.5], [2.5]), (0.02, [], [0.0]))]
    got, held = ({source: {where: (x["n"], x.get("coverage95")) for where, x in by.items()} for source, by in seldom_t24a.of_drawn_skus(rows, kind).items()} for kind in seldom_t24a.KINDS)
    assert held["data"] == {"any omega": (4, 1.0), "omega at its floor": (2, 1.0), "omega above its floor": (2, 1.0)} and held["weak"]["any omega"] == (2, 0.0)  # the floor is still that of the fit
    assert got == {"data": {"any omega": (4, 0.75), "omega at its floor": (2, 0.5), "omega above its floor": (2, 1.0)},
                   "weak": {"any omega": (2, 0.5), "omega at its floor": (0, None), "omega above its floor": (2, 0.5)},
                   "data and weak": {"any omega": (6, pytest.approx(4 / 6)), "omega at its floor": (2, 0.5), "omega above its floor": (4, 0.75)}}


def test_a_coverage_has_a_standard_error_with_the_department_as_the_unit():
    """Event 3587, by hand. One department has three SKUs and holds all three, one has a single SKU and misses it, and one has
    none: p = 3/4 over R = 2, h - p n is 3/4 and -3/4, and the error is sqrt(2/1 (9/16 + 9/16)) / 4 = 3/8."""
    pair = lambda z: ((z, 1.0), 0.0)
    of = [[pair(0.0), pair(1.0), pair(-1.0)], [pair(3.0)], []]
    table = lambda of: seldom_t24a.table([{"omega": 1.0, "own": [], "department": x} for x in of])["department"]["log"]
    drawn = lambda of: seldom_t24a.of_drawn_skus([{"estimated": {"omega": 1.0}, "drawn": {"estimated": {"data": x, "weak": []}}} for x in of])["data"]["any omega"]
    for cell in (table, drawn):
        assert [cell(of)[k] for k in ("n", "coverage95", "in_departments", "coverage95_se")] == [4, 0.75, 2, pytest.approx(3 / 8)]
        assert [cell(of[:1])[k] for k in ("n", "coverage95", "in_departments", "coverage95_se")] == [3, 1.0, 1, None]  # one department has no spread between departments


@pytest.mark.parametrize("what", ["expected", "repeated"])
def test_the_study_hashes_the_code_before_it_runs(what, tmp_path, monkeypatch):
    """The repeat takes a quarter of an hour, and the code can be edited meanwhile."""
    of = {"departments": 3, "omega_at_its_floor": 0.0, "department": {"log": {"coverage95": 0.9, "rms_z": 1.0}}}
    monkeypatch.setattr(seldom_t24a, what, lambda *_: {"estimated": of})
    edited_by(monkeypatch, seldom_t24a, what)
    monkeypatch.setattr(seldom_t24a.simulate, "load_set", lambda _: fit.code_version())  # the set's settings can be, too
    monkeypatch.setattr(sys, "argv", ["seldom_t24a", what])
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    seldom_t24a.main()
    r = json.loads((tmp_path / "result.json").read_text())
    assert r["code"] == r["set"] == "as it ran"


def test_the_breaks_name_the_commit_that_the_clones_were_made_of(tmp_path, monkeypatch):
    head = ["then"]
    monkeypatch.setattr(breaks_t24a, "BREAKS", [])
    monkeypatch.setattr(breaks_t24a, "red", lambda clone, tests: head.__setitem__(0, "a later one") or [])
    monkeypatch.setattr(subprocess, "run", lambda command, **_: SimpleNamespace(stdout=head[0] if "rev-parse" in command else ""))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    breaks_t24a.main([])
    assert json.loads((tmp_path / "result.json").read_text())["commit"] == "then"


def test_a_break_is_caught_only_if_its_tests_were_green_before(tmp_path, monkeypatch):
    """The integrity-auditor's third review: a test that is red on the unchanged code says nothing of a break."""
    def run(command, **_):
        if "clone" in command:
            (file := Path(command[-1], breaks_t24a.CODE, "x.py")).parent.mkdir(parents=True)
            file.write_text("old")
        return SimpleNamespace(stdout="")
    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(breaks_t24a, "BREAKS", [("a", "p", "x.py", "old", "new", ["test_green"]), ("b", "p", "x.py", "old", "new", ["test_red_anyway"])])
    monkeypatch.setattr(breaks_t24a, "red", lambda clone, tests: [t for t in tests if t == "test_red_anyway" or (clone / breaks_t24a.CODE / "x.py").read_text() == "new"])
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    breaks_t24a.main([])
    r = json.loads((tmp_path / "result.json").read_text())
    assert r["metrics"] == {"breaks": 2, "caught": 1, "red_without_a_break": 1} and r["not_caught"] == ["b, p"] and r["red_without_a_break"] == ["test_red_anyway"]


def test_the_studys_expectation_is_right_where_it_must_be():
    """In the normal model an interval holds the truth 19 times in 20 when omega is known, whatever the prices say; and
    what the spread's equation gives there solves it."""
    rng, info = np.random.default_rng(4), np.array([0.0, 0.0, 0.1, 0.2, 0.4, 1.0, 5.0, 50.0] * 3)
    rows = [seldom_t24a.drawn(-9.0, 1.0, info, rng) for _ in range(400)]  # so far from 0 that a log is as good as normal
    held, estimated = (seldom_t24a.table([r[kind] for r in rows]) for kind in ("held", "estimated"))
    for g in seldom_t24a.GROUPS:
        assert held[g]["plain"]["coverage95"] == pytest.approx(0.95, abs=0.015) and held[g]["plain"]["rms_z"] == pytest.approx(1, abs=0.05)
    assert held["omega_quantiles"] == [1.0] * 5 and estimated["department"]["plain"]["rms_z"] > 1.05
    v = np.array([0.5, 1.0, 2.0, 4.0])
    b = np.array([-6.0, -1.0, -4.0, 1.0])
    w = seldom_t24a.spread(b, v)
    at = w**2 + v
    mean, share = (b / at).sum() / (1 / at).sum(), w**2 / at
    assert ((share * (b - mean)) ** 2 + w**2 * (1 - share) + share**2 / (1 / at).sum()).sum() == pytest.approx(4 * w**2, rel=1e-3)
    assert seldom_t24a.spread(np.full(4, -3.0), v) == model.OMEGA_MIN


def changed(done, tmp_path, name, change):
    """The errors after `change` was made to one of the run's files."""
    out = shutil.copytree(done.out, tmp_path / "out")
    content = json.loads((out / name).read_text())
    change(content)
    (out / name).write_text(json.dumps(content))
    return recovery.errors(done.folder, out)


def add_to_windows(e, x):
    for row in e["window_levels"]:
        row["log_expected_demand"] = [v + x for v in row["log_expected_demand"]]


@pytest.mark.parametrize("kind,name", [("keep", "keeps_suspect_days"), ("primary", "primary")])
@pytest.mark.parametrize("group", ["elasticity", "level", "window_level", "trend", "log_dispersion", "effects", "reference"])
def test_each_group_reads_its_own_estimates(done, measured, tmp_path, kind, name, group):
    """Half added to every estimate of a group moves that group's mean error by a half, and no other group's."""
    def add(estimates):
        for e in estimates[name].values():
            pairs = {"elasticity": e["elasticity"].values(), "effects": e["effects"].values(), "reference": [e["reference"]],
                     "level": [x["level"] for x in e["item_stores"]], "trend": [x["trend"] for x in e["item_stores"]],
                     "log_dispersion": [x["log_k"] for x in e["item_stores"]], "window_level": []}
            for pair in pairs[group]:
                pair[0] += 0.5
            add_to_windows(e, 0.5 * (group == "window_level"))
    after = changed(done, tmp_path, "blobs/estimates.json", add)
    for k in ("keep", "primary"):
        for g, e in after[k].items():
            moved = k == kind and (g == group or (g == "run_ups" and group == "effects"))
            assert e["mean_error"] - measured[k][g]["mean_error"] == pytest.approx(0.5 * moved, abs=1e-9), (k, g)


def test_the_test_stores_are_judged_from_their_own_file(done, measured, tmp_path):
    def add(table):
        for e in table["report"]["estimates"].values():
            e["reference"][0] += 0.25
            for x in e["item_stores"]:
                x["level"][0] += 1.0
            add_to_windows(e, 0.5)
    after = changed(done, tmp_path, "blobs/test_store_parameters.json", add)
    moved = {g: after["test_stores"][g]["mean_error"] - e["mean_error"] for g, e in measured["test_stores"].items()}
    assert "elasticity" not in moved  # it is given there, not estimated (E7)
    assert moved == {g: pytest.approx({"level": 1.0, "window_level": 0.5, "reference": 0.25}.get(g, 0.0), abs=1e-9) for g in moved}


def test_departments_sources_and_the_holdout(done, measured, tmp_path):
    """The department's elasticity and omega count at their worst over both fits; a source is judged at the true elasticity."""
    def worse(estimates):
        e = next(iter(estimates["keeps_suspect_days"].values()))
        e["department"], e["omega"] = [40.0, 1.0], 9.0
    after = changed(done, tmp_path, "blobs/estimates.json", worse)
    dept = next(iter(done.estimates["primary"]))
    truth = json.loads((done.folder / "SIMULATED.json").read_text())["truth"]
    assert after["department_elasticity_max_abs_z"] == pytest.approx(40.0 - truth["elasticity_mean"][dept])
    assert after["between_item_sd_max_abs_error"] == pytest.approx(9.0 - truth["elasticity_sd"])
    assert 0 <= measured["source_agreement"] <= 1 and measured["holdout_coverage"] == done.result["holdout_checks"]["coverage_by_pit"]


def test_the_days_set_aside_are_the_odd_weeks_and_no_others(done, measured, tmp_path):
    """The set's odd weeks are the only prices outside 0.50 to 1.20. One day more or less in the fit's count shows."""
    assert measured["days_set_aside_are_the_odd_weeks"] is True
    def one_less(estimates):
        next(iter(estimates["keeps_suspect_days"].values()))["days"] -= 1
    assert changed(done, tmp_path, "blobs/estimates.json", one_less)["days_set_aside_are_the_odd_weeks"] is False


def test_the_specification_is_named_when_it_is_not_the_true_one(done, measured, tmp_path):
    true = json.loads((done.folder / "SIMULATED.json").read_text())["set"]["spec"]
    after = changed(done, tmp_path, "result.json", lambda r: r["selected"].update(spec=true))
    assert after["selected_specification"] == "the true one"
    after = changed(done, tmp_path / "2", "result.json", lambda r: r["selected"].update(spec={**true, "harmonics": 0}))
    assert after["selected_specification"] == "nb K0 event_type E3"


# ---------------------------------------------------------------- the program
def git(folder, *args):
    subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.com", *args], cwd=folder, check=True, capture_output=True)


@pytest.fixture
def ready(done, tmp_path, monkeypatch):
    """The program with a configuration of its own, committed in a repository of its own, and the fit's files at hand.
    The set is a copy whose note fits the files as runkit.hide left them."""
    folder = shutil.copytree(done.folder, tmp_path / "files")
    note = json.loads((folder / "SIMULATED.json").read_text())
    note["files"] = {name: recovery.fit.sha256(folder / name) for name in note["files"]}
    (folder / "SIMULATED.json").write_text(json.dumps(note))
    config = tmp_path / "repository" / "sets.json"
    config.parent.mkdir()
    config.write_text(json.dumps({"sets": {note["name"]: note["set"]}, "tolerances": {note["name"]: {"primary": {"level": {"median_abs_error_max": -1, "coverage95_min": 0}}}}}))
    git(config.parent, "init")
    git(config.parent, "add", ".")
    git(config.parent, "commit", "-m", "tolerances")
    monkeypatch.setattr(recovery, "CONFIG", config)
    monkeypatch.setattr(recovery.fit, "run", lambda folder, params, out, simulated, jobs: shutil.copytree(done.out, out))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path / "run"))
    return folder, config, tmp_path / "run"


def test_the_record_holds_the_seed_the_true_values_and_every_check(ready):
    """A check that does not hold is a finding: the program ends normally and the record says so."""
    folder, _, run = ready
    recovery.main([str(folder)])
    r, note = json.loads((run / "result.json").read_text()), json.loads((folder / "SIMULATED.json").read_text())
    assert json.loads((run / "true_values.json").read_text()) == note
    assert r["seed"] == note["set"]["seed"] and r["data_origin"] == "simulated" and r["set"] == note["name"]
    assert [c["holds"] for c in r["checks"]] == [False, True] and r["metrics"] == {"checks": 2, "failed": 1}
    assert len(r["tolerances_commit"]) == 40 and (run / "blobs" / "fit" / "blobs" / "parameters.json").is_file()
    assert {f.name for f in run.iterdir()} == {"result.json", "true_values.json", "blobs"}  # git ignores a blobs folder only where it lies directly in a run's folder (event 3019)


def test_a_wrong_specification_is_a_finding_too(ready, done, monkeypatch):
    """The fit names its events by the other coding and has no run-ups: those groups cannot be compared, their checks
    do not hold, and the record is written all the same."""
    folder, config, run = ready
    content = json.loads(config.read_text())
    next(iter(content["tolerances"].values())).update(
        selected_specification="the true one", keep={"effects": {"max_abs_z": 99}, "run_ups": {"max_abs_z": 99}, "trend": {"max_abs_z": 99}})
    config.write_text(json.dumps(content))
    git(config.parent, "commit", "-am", "more limits")
    def other_coding(folder, params, out, simulated, jobs):
        shutil.copytree(done.out, out)
        for name in ("result", "blobs/estimates"):
            x = json.loads((out / f"{name}.json").read_text())
            if name == "result":
                x["selected"]["spec"] = {"zero_inflated": False, "harmonics": 1, "events": "event_name", "leads": 0}
            else:
                for e in x["keeps_suspect_days"].values():
                    e["effects"] = {k.replace("event ", "event other "): v for k, v in e["effects"].items() if not k.startswith("run-up")}
            (out / f"{name}.json").write_text(json.dumps(x))
    monkeypatch.setattr(recovery.fit, "run", other_coding)
    recovery.main([str(folder)])
    r = json.loads((run / "result.json").read_text())
    checks = {c["check"]: (c["value"], c["holds"]) for c in r["checks"]}
    assert checks["selected_specification"] == ("nb K1 event_name E0", False)
    assert checks["keep.effects.max_abs_z"] == checks["keep.run_ups.max_abs_z"] == (None, False) and checks["keep.trend.max_abs_z"][1]
    assert r["metrics"] == {"checks": 6, "failed": 4}  # with the level's limit of -1


def test_the_code_is_hashed_before_the_recovery_run(ready, monkeypatch):
    folder, _, run = ready
    edited_by(monkeypatch, recovery.fit, "run")
    recovery.main([str(folder)])
    assert json.loads((run / "result.json").read_text())["code"] == "as it ran"


def test_tolerances_that_are_not_committed_are_refused(ready):
    folder, config, run = ready
    config.write_text(config.read_text().replace("-1", "9"))
    with pytest.raises(SystemExit, match="uncommitted"):
        recovery.main([str(folder)])
    assert not run.exists()


def test_files_that_are_not_the_committed_sets_are_refused(ready):
    """The files must be the ones the folder's note was written for, and the note must describe the committed set."""
    folder, config, _ = ready
    with open(folder / "sell_prices.csv", "a") as f:
        f.write("SIM_CA_1,FOODS_1_001,10001,1.00\n")
    with pytest.raises(SystemExit, match="not the files"):
        recovery.main([str(folder)])
    content = json.loads(config.read_text())
    next(iter(content["sets"].values()))["seed"] += 1
    config.write_text(json.dumps(content))
    git(config.parent, "commit", "-am", "another seed")
    with pytest.raises(SystemExit, match="not the set"):
        recovery.main([str(folder)])
