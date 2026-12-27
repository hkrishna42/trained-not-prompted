"""analysis/calibration/recovery.py: a run's estimates against the true values of its simulated set. The numbers here test
the arithmetic. No test asks whether the fit recovers anything: the recovery runs do, under tolerances committed first."""
import copy
import json
import math
import shutil
import subprocess

import pytest

from analysis.calibration import recovery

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
    with pytest.raises(KeyError):
        recovery.judge({"keep": {"level": {}}}, {"keep": {"level": {"median_abs_error_max": 0.1}}})


# ---------------------------------------------------------------- on a run's files
@pytest.fixture(scope="module")
def measured(done):
    return recovery.errors(done.folder, done.out)


def test_every_committed_tolerance_has_a_value_to_judge(measured):
    for tolerances in json.loads(recovery.CONFIG.read_text())["tolerances"].values():
        if isinstance(tolerances, dict):
            limits = {k: v for k, v in tolerances.items() if k != "primary_level_error_below_keep_where_stockouts"}
            limits["primary"] = {k: v for k, v in limits["primary"].items() if k != "zero_share"}  # this set's fit has no zero share
            assert all(set(c) == {"check", "value", "limit", "holds"} for c in recovery.judge(measured, limits))


def changed(done, tmp_path, name, change):
    """The errors after `change` was made to one of the run's files."""
    out = shutil.copytree(done.out, tmp_path / "out")
    content = json.loads((out / name).read_text())
    change(content)
    (out / name).write_text(json.dumps(content))
    return recovery.errors(done.folder, out)


@pytest.mark.parametrize("kind,name", [("keep", "keeps_suspect_days"), ("primary", "primary")])
@pytest.mark.parametrize("group", ["elasticity", "level", "window_level", "trend", "log_dispersion", "effects", "reference"])
def test_each_group_reads_its_own_estimates(done, measured, tmp_path, kind, name, group):
    """Half added to every estimate of a group moves that group's mean error by a half, and no other group's."""
    def add(estimates):
        for e in estimates[name].values():
            pairs = {"elasticity": e["elasticity"].values(), "effects": e["effects"].values(), "reference": [e["reference"]],
                     "level": [x["level"] for x in e["item_stores"]], "trend": [x["trend"] for x in e["item_stores"]],
                     "log_dispersion": [x["log_k"] for x in e["item_stores"]], "window_level": [v for x in e["window_levels"] for v in x["levels"]]}
            for pair in pairs[group]:
                pair[0] += 0.5
    after = changed(done, tmp_path, "estimates.json", add)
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
            for pair in (v for x in e["window_levels"] for v in x["levels"]):
                pair[0] += 0.5
    after = changed(done, tmp_path, "test_store_parameters.json", add)
    moved = {g: after["test_stores"][g]["mean_error"] - e["mean_error"] for g, e in measured["test_stores"].items()}
    assert "elasticity" not in moved  # it is given there, not estimated (E7)
    assert moved == {g: pytest.approx({"level": 1.0, "window_level": 0.5, "reference": 0.25}.get(g, 0.0), abs=1e-9) for g in moved}


def test_departments_sources_and_the_holdout(done, measured, tmp_path):
    """The department's elasticity and omega count at their worst over both fits; a source is judged at the true elasticity."""
    def worse(estimates):
        e = next(iter(estimates["keeps_suspect_days"].values()))
        e["department"], e["omega"] = [40.0, 1.0], 9.0
    after = changed(done, tmp_path, "estimates.json", worse)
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
    assert changed(done, tmp_path, "estimates.json", one_less)["days_set_aside_are_the_odd_weeks"] is False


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
    The set is a copy whose note fits the sales file as runkit.hide left it."""
    folder = shutil.copytree(done.folder, tmp_path / "files")
    note = json.loads((folder / "SIMULATED.json").read_text())
    note["files"]["sales_train_evaluation.csv"] = recovery.fit.sha256(folder / "sales_train_evaluation.csv")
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
    assert len(r["tolerances_commit"]) == 40 and (run / "fit" / "parameters.json").is_file()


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
