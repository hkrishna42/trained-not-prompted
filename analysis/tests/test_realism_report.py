"""T2.10a: the report's program (analysis/realism/report.py): from files to files on simulated sales, its sentences, what may
stand in git, and what it refuses. "5" is a section of docs/review_responses/T2.10a-definitions.md."""
import csv
import json
import math
import re
import shutil
from types import SimpleNamespace

import pytest
from realism_kit import LAST_DEV, LAST_FIT, finished, runkit, write_worlds

from analysis import realism
from analysis.calibration import fit, m5
from analysis.realism import compare, report, sides
from storegym import world as storegym_world

FIVE = [f"volume group {g}" for g in range(1, 6)]
SOURCES = ["drawn from the data", "set at the low edge", "set at the high edge"]


@pytest.fixture(scope="module")
def run():
    return finished()


@pytest.fixture(scope="module")
def place(run, tmp_path_factory):
    """(the arguments, the environment and the output's folder) of one call."""
    base = tmp_path_factory.mktemp("report")
    w = next(k for k, x in enumerate(run.fitted["windows"]) if x["split"] == "dev")
    worlds = write_worlds(base / "worlds", {store: runkit.world(run, store, w) for store in run.stores}, run.out / "blobs" / "parameters.json")
    return [str(run.folder), str(run.out), str(worlds), "--simulated"], {"HARNESS_RUN_KIND": "analysis", "HARNESS_INPUTS": f"R-1,{run.out.name}"}, base


def call(monkeypatch, place, out, argv=None, env=None):
    monkeypatch.setattr(storegym_world, "K_MAX", 1_000_000, raising=False)  # storegym has it once T2.6c's branch is merged
    monkeypatch.setattr(report.recovery, "last_commit", lambda path: "c0ffee")  # the definitions may be open in an editor
    monkeypatch.setattr(realism, "figure", SimpleNamespace(draw=lambda *files: None), raising=False)  # its own tests draw it
    out.mkdir(exist_ok=True)
    for k, v in {**place[1], "HARNESS_RUN_DIR": str(out), **(env or {})}.items():
        monkeypatch.setenv(k, v)
    report.main(argv or place[0])


@pytest.fixture(scope="module")
def written(place):
    with pytest.MonkeyPatch.context() as patch:
        call(patch, place, place[2] / "out")
    return place[2] / "out"


def read(folder, name):
    return json.loads((folder / name).read_text())


# ---------------------------------------------------------------- from files to files
def test_every_comparison_set_beforehand_is_in_the_closed_files(written, run):
    """21 rows on each side (1.6), "unlike" first in the table, and the in-sample side with its two words only."""
    rows = read(written, "blobs/exploratory_realism.json")["rows"]
    asked = [("daily_sales", g) for g in FIVE] + [("zero_days", g) for g in FIVE] + [("weekdays", f"FOODS_{d}") for d in (1, 2, 3)] + [("prices", s) for s in SOURCES] + [("high_days", g) for g in FIVE]
    assert [(r["comparison"], r["row"]) for r in rows] == asked
    assert {r["in_sample"]["verdict"] for r in rows} <= {"unlike", "no flag (in-sample)", None}
    assert {r["held_out"]["verdict"] for r in rows} <= {"unlike", "within the limit", "not settled", None}
    with open(written / "blobs" / "exploratory_realism.csv") as f:
        table = list(csv.DictReader(f))
    assert sorted((x["comparison"], x["row"]) for x in table) == sorted((report.TITLES[c], row) for c, row in asked)
    order = [x["verdict"] == "unlike" for x in table]
    assert order == sorted(order, reverse=True)
    for r in rows:
        line = next(x for x in table if (x["comparison"], x["row"]) == (report.TITLES[r["comparison"]], r["row"]))
        assert line["items"] == str(r["held_out"]["items"]) and line["in_sample_verdict"] == (r["in_sample"]["verdict"] or "no result")
        for sentence in r["held_out"]["says"]:
            assert sentence in line["says"]


def test_the_numbers_are_those_of_the_comparisons(written, run):
    """The rows are what compare.py gives for the two sides that sides.py makes."""
    files = m5.Files(run.folder, simulated=True)
    depts = [x["dept"] for x in run.skus]
    sales = sides.read(files, run.items, depts, run.stores, LAST_FIT, LAST_DEV)
    held = sides.held_out(sales, sides.model.Spec(**run.fitted["specification"]), {x["item"]: sides.rules.band_of(x["shelf_class"], run.parameters["classification_band"]) for x in run.skus}, 8.0)
    groups = sides.groups([x["volume_group"] for x in run.skus], depts, [x["source"] for x in held.items], 6)
    rows = read(written, "blobs/exploratory_realism.json")["rows"]
    for mine, theirs in zip(rows, compare.compare(sides.record(sales), held.side, groups), strict=True):
        a, b = mine["held_out"], theirs
        assert (a["verdict"], a["items"]) == (b["verdict"], b["items"])
        for key in ("estimate", "margin", "limit", "recorded", "simulated"):
            assert a.get(key) == b.get(key) or b[key] == math.inf and a[key] is None
    items = read(written, "blobs/items.json")
    assert [x["item"] for x in items["items"]] == run.items and items["items"][0]["b_hat"] == held.items[0]["b_hat"]


def test_what_stands_in_git(written, run):
    """Until Hari answers Q-040: the weekday rows by department and the number of rows with each verdict (section 5). No row, curve
    or sentence by volume group or source, and no item."""
    open_files = [f for f in written.rglob("*") if f.is_file() and "blobs" not in f.parts]
    assert {str(f.relative_to(written)) for f in open_files} == {"result.json", "claims.json", "tables/exploratory_weekdays.csv", "tables/exploratory_verdicts.csv"}
    text = "\n".join(f.read_text() for f in open_files)
    assert not re.search(r"volume group \d|" + "|".join(SOURCES) + r"|FOODS_\d_\d{3}", text)
    result, rows = read(written, "result.json"), read(written, "blobs/exploratory_realism.json")["rows"]
    closed = {x for r in rows if r["comparison"] != "weekdays" for side in ("held_out", "in_sample") for x in numbers(r[side])}
    assert len(closed) > 200 and not closed & set(numbers(result))
    assert [r["row"] for r in result["weekdays"]] == ["FOODS_1", "FOODS_2", "FOODS_3"]
    counts = {v: sum((r["held_out"]["verdict"] or "no result") == v for r in rows) for v in ("unlike", "within the limit", "not settled", "no result")}
    assert result["verdicts"]["held_out"] == counts and sum(counts.values()) == 21
    assert result["metrics"]["unlike"] == counts["unlike"] and result["metrics"]["comparisons"] == 21 - counts["no result"]
    assert result["data_origin"] == "simulated" and "simulated sales" in result["note"]
    assert result["definitions"]["commit"] == "c0ffee" and "c0ffee" in result["caption"] and "xploratory" in result["caption"]
    assert result["bounds_on_k"] == {"the fitting code": [0.01, 1e6], "storegym": [0.01, 1e6]} and result["cap_on_the_price_lift"] == 8.0


def numbers(x):
    """Every number with a fraction in it."""
    if isinstance(x, dict | list):
        return [n for v in (x.values() if isinstance(x, dict) else x) for n in numbers(v)]
    return [x] if isinstance(x, float) and x != round(x, 2) else []


def test_a_small_department_gives_its_name_and_number_of_items_only(place, tmp_path, monkeypatch):
    """D-0329, by the rows of the open record themselves."""
    monkeypatch.setattr(compare, "FEW", 9)  # FOODS_2 and FOODS_3 have eight items
    call(monkeypatch, place, tmp_path / "out")
    small = next(r for r in read(tmp_path / "out", "result.json")["weekdays"] if r["row"] == "FOODS_2")
    assert small["held_out"] == {"items": 8, "verdict": None, "why_none": "fewer than five items", "says": []}
    assert small["in_sample"] == {"items": 8, "verdict": None, "why_none": "fewer than five items"}
    with open(tmp_path / "out" / "tables" / "exploratory_weekdays.csv") as f:
        line = next(x for x in csv.DictReader(f) if x["row"] == "FOODS_2")
    assert {k: v for k, v in line.items() if v} == {"comparison": "weekday pattern", "row": "FOODS_2", "verdict": "no result", "items": "8", "in_sample_verdict": "no result", "in_sample_items": "8", "says": "No result: fewer than five items."}


def test_the_claims_are_formatted_here(written):
    claims, result = read(written, "claims.json"), read(written, "result.json")
    assert all(isinstance(v, str) for v in claims.values())
    assert claims["unlike"] == str(result["metrics"]["unlike"]) and claims["comparisons"] == str(result["metrics"]["comparisons"])
    row = result["weekdays"][0]["held_out"]
    assert float(claims["weekdays_FOODS_1_difference"]) == pytest.approx(row["estimate"], abs=5e-4)
    assert claims["weekdays_FOODS_1_interval"] == f"{report.num(row['low'], (0.0,))} to {report.num(row['high'], (0.1,))}"


def test_the_curves_stop_where_99_percent_of_the_selling_days_end(written):
    """Section 5: the last steps are single days of single items."""
    for r in read(written, "blobs/exploratory_realism.json")["rows"][:5]:
        recorded, simulated = (r["held_out"]["curve"][k] for k in ("recorded", "simulated"))
        assert len(recorded) == len(simulated) and recorded[-1] >= 0.99 and all(x < 0.99 for x in recorded[:-1])


# ---------------------------------------------------------------- the sentences
def held(verdict, there=False, **more):
    return {"verdict": verdict, "a_difference_is_there": there, "items": 10, "estimate": 0.02, "margin": 0.01, "low": 0.01, "high": 0.03, "limit": 0.05, **more}


def test_the_opening_sentence():
    """1.6, word for word (event 3132, point 6; event 3156, point 8)."""
    made = [{"comparison": c, "row": row, "held_out": {"verdict": v} | ({} if v else {"why_none": why})} for c, row, v, why in (
        ("daily_sales", "volume group 1", "unlike", ""), ("zero_days", "volume group 5", "unlike", ""), ("weekdays", "FOODS_1", "within the limit", ""),
        ("weekdays", "FOODS_2", "not settled", ""), ("prices", "set at the high edge", None, "fewer than five items"), ("prices", "drawn from the data", None, "the fit has no finite answer"))]
    assert report.opening(made) == [
        ("On held-out days the simulated demand is unlike the recorded sales in 2 of 4 comparisons: daily sales, volume group 1; zero days, volume group 5. "
        "In 1 the difference is within a limit set beforehand, and in 1 that is not settled. "
        "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared."),
        ("Of the 6 comparisons set beforehand, 2 have no result: price response, set at the high edge (fewer than five items); price response, drawn from the data (the fit has no finite answer). "
        "That says nothing for or against the simulator.")]
    assert report.opening(made[2:4]) == [
        ("On held-out days the simulated demand is unlike the recorded sales in 0 of 2 comparisons. In 1 the difference is within a limit set beforehand, and in 1 that is not settled. "
        "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared.")]


def test_what_a_verdict_adds():
    """1.6 (event 3132, point 6)."""
    row = {"at": 3, "recorded": 1.1, "simulated": 1.12}
    assert report.says("weekdays", held("unlike", True, **row)) == [] and report.says("weekdays", held("not settled", **row)) == []
    assert report.says("weekdays", held("within the limit", True, **row)) == ["A difference is there, and it is smaller than the limit."]
    assert report.says("weekdays", held("not settled", True, **row)) == ["A difference is there; whether it passes the limit is not settled."]
    assert report.says("weekdays", {"verdict": None, "why_none": "fewer than five items", "items": 3}) == []


def zero_days(verdict, shown_by, over_all):
    return {"verdict": verdict, "a_difference_is_there": bool(shown_by), "shown_by": shown_by, "items": 10, "limit": 0.05, "share_in_long_runs": {"recorded": 0.0712, "simulated": 0.0301},
            "after_the_rule": {"estimate": 0.01, "margin": 0.01, "low": 0.0, "high": 0.02}, "over_all_days": {"estimate": over_all, "margin": 0.01, "low": over_all - 0.01, "high": over_all + 0.01}}


def test_what_zero_days_always_say():
    """2.2 (event 3132, point 4; event 3156, point 2)."""
    always = ("Of the recorded days 7.1 percent stand in long runs without a sale, of the simulated days 3.0 percent. The data cannot say whether those were empty shelves or days "
              "without demand. If all were days without demand, the simulator has {} zero days than the data.")
    assert report.says("zero_days", zero_days("not settled", [], -0.0251)) == [always.format("2.5 points fewer")]
    assert report.says("zero_days", zero_days("unlike", ["over all days"], 0.061)) == ["The difference shows over all days.", always.format("6.1 points more")]
    assert report.says("zero_days", zero_days("within the limit", ["after the rule", "over all days"], 0.004)) == [
        "A difference is there, and it is smaller than the limit.", "The difference shows after the rule and over all days.", always.format("0.4 points more")]


def test_what_prices_say():
    """2.4 (event 3132, point 10)."""
    row = {"items_with_a_move": 17, "item_store_weeks_off_the_reference": 240, "limit": [3 ** (-1 / 3), 3 ** (1 / 3)]}
    behind = "Behind it stand 17 items with a price move and 240 item-store-weeks off the reference price."
    near = held("within the limit", False, **row) | {"estimate": 1.043, "low": 0.91, "high": 1.176}
    assert report.says("prices", near) == [behind, ("On held-out days, sales moved with the price about as the simulator has it (factor 1.04, 0.91 to 1.18; the limits are 0.69 and 1.44). "
                                                   "Prices were not set at random, so this is an association that lasted, not an effect of price.")]
    wide = held("not settled", False, **row) | {"estimate": 0.6, "low": -0.1, "high": 1.3}
    assert report.says("prices", wide) == [behind, "On these days, sales do not tell the simulator's price response from none at all."]
    assert report.says("prices", wide | {"low": 0.1}) == [behind]
    assert report.says("prices", wide | {"low": None, "high": None}) == [behind, "On these days, sales do not tell the simulator's price response from none at all."]  # no bound at all


def test_what_high_days_say():
    """2.5: which way the tail errs, and what that does to every arm (event 3132, point 7; event 3156, point 4)."""
    light, heavy = (report.says("high_days", held("unlike", True) | {"estimate": x}) for x in (-0.03, 0.03))
    assert light == ["The simulator's tail is too light, which makes the store easier for every arm."]
    assert heavy == ["The simulator's tail is too heavy, which makes the store harder for every arm. It can never be more than twice the limit away, since no share is below zero."]
    assert report.says("high_days", held("not settled", False) | {"estimate": -0.03}) == []


def test_mean_units_are_printed_beside_daily_sales():
    """2.1 (event 3132, point 7)."""
    units = {"recorded": {"over all days": 1.234, "after the rule": 1.301}, "simulated": {"over all days": 1.198, "after the rule": 1.25}}
    assert report.says("daily_sales", held("not settled", mean_units_a_day=units)) == [
        "Mean units a day: 1.23 recorded and 1.20 simulated over all days, 1.30 and 1.25 after the rule. No limit was set for the level."]


def test_the_sentence_on_the_interval(written):
    """1.5: whom the interval speaks for, with T2.4's autocorrelation beside it, for all rows but 2.4's."""
    auto = read(finished().out, "result.json")["holdout_checks"]["residual_autocorrelation"]
    assert read(written, "result.json")["interval"] == (
        "Except for the price response, an interval speaks for these items, in weeks like these. The autocorrelation of the fit's residuals on these days is "
        f"{report.num(auto['7'])} at 7 days and {report.num(auto['28'])} at 28 days ({finished().out.name}).")


def test_a_rounded_number_does_not_hide_where_it_lies():
    assert [report.num(x, (0.0, 0.05)) for x in (0.0504, 0.05, 0.0012, -0.0003, 0.0, 0.123456)] == ["0.0504", "0.050", "0.001", "-0.0003", "0.000", "0.123"]
    assert report.num(None) == "no bound" and report.num(-0.0) == "0.000" and report.num(1.046, digits=2) == "1.05"


# ---------------------------------------------------------------- what it refuses
@pytest.mark.parametrize("what, words", [("sales", "not the files"), ("the score", "score"), ("the days", "score"), ("the stores", "stores"), ("the origin", "simulated")])
def test_input_that_does_not_belong_together(run, place, tmp_path, monkeypatch, what, words):
    """Files that T2.4's run did not hash, and a selection fit without that run's score and number of days (section 5)."""
    folder, out = tmp_path / "files", tmp_path / run.out.name
    shutil.copytree(run.folder, folder)
    shutil.copytree(run.out, out)
    result = read(out, "result.json")
    if what == "sales":
        with open(folder / m5.CALENDAR, "a") as f:
            f.write("\n")
    elif what == "the score":
        result["selected"]["score"] += 2e-9
    elif what == "the days":
        result["holdout_checks"]["days"] += 1
    elif what == "the stores":
        result["stores"]["train_dev"] = result["stores"]["train_dev"][1:] + result["stores"]["test"][:1]
    else:
        result["data_origin"] = "fitted-M5"
    (out / "result.json").write_text(json.dumps(result))
    with pytest.raises(SystemExit, match=f"^refused: .*{words}"):
        call(monkeypatch, place, tmp_path / "written", [str(folder), str(out), *place[0][2:]])
    assert not [f for f in (tmp_path / "written").rglob("*") if f.is_file()]


@pytest.mark.parametrize("env, words", [({"HARNESS_RUN_KIND": "dev"}, "analysis"), ({"HARNESS_INPUTS": "R-1"}, "inputs")])
def test_a_run_of_another_kind_or_without_the_fit_among_its_inputs(place, tmp_path, monkeypatch, env, words):
    with pytest.raises(SystemExit, match=f"^refused: .*{words}"):
        call(monkeypatch, place, tmp_path / "written", env=env)


def test_simulated_files_are_never_read_as_m5s(run, place, tmp_path, monkeypatch):
    """Refused by what T2.4's run says of its data, and by the files' own marks if that were wrong."""
    with pytest.raises(SystemExit, match="^refused: the fit's data_origin is simulated"):
        call(monkeypatch, place, tmp_path / "written", place[0][:3])
    out = tmp_path / run.out.name
    shutil.copytree(run.out, out)
    (out / "result.json").write_text(json.dumps(read(out, "result.json") | {"data_origin": "fitted-M5"}))
    with pytest.raises(ValueError, match="simulated files, never read as M5"):
        call(monkeypatch, place, tmp_path / "written", [place[0][0], str(out), place[0][2]])


def test_no_test_store_and_no_sealed_file_is_opened(run, place, written):
    """The kit deleted T2.4's file of the test stores, made no sealed/ folder and put "?" into every sale and price that the
    report may not see, so the program could not have finished if it had opened one of them (event 3132, point 14)."""
    assert not (run.out / "blobs" / "test_store_parameters.json").exists() and "?" in (run.folder / m5.SALES).read_text()
    assert read(written, "result.json")["reads"] == [
        {"purpose": sides.PURPOSE, "table": table, "stores": run.stores, "first_day": 1, "last_day": LAST_DEV} for table in ("sales", "prices")]
    assert fit.sha256(run.folder / m5.SALES) == read(written, "result.json")["inputs"]["sha256"][m5.SALES]
