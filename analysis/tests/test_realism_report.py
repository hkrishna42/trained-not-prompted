"""T2.10a: the report's program (analysis/realism/report.py): from files to files on simulated sales, its sentences, what may
stand in git, and what it refuses. "5" is a section of docs/review_responses/T2.10a-definitions.md."""
import csv
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from realism_kit import (
    LAST_DEV,
    LAST_FIT,
    call_report,
    finished,
    itemcheck,
    report_inputs,
    reported,
)

from analysis.calibration import fit, m5
from analysis.realism import compare, report, sides

FIVE = [f"volume group {g}" for g in range(1, 6)]
SOURCES = ["drawn from the data", "set at the low edge", "set at the high edge"]
COUNT = "R-20261228-000000-c0047e"
SLOWEST = "In the slowest group no test shows that a tail too light by twice the limit would be found, because no value of k makes it that light."
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
FARTHEST = "The farthest that any difference reaches with its own margin: {}. That decides whether the row is within the limit."
SAME_COUNTS = ("Daily sales, zero days and high days are read from the same counts of the same items, and one fault, such as a wrong k, can show in all three. "
               "Several rows that are unlike may therefore be one fault, and several that are within the limit are not separate confirmations.")
CONFIRMED = ("In tests on simulated sales, a right simulator was called within the limit in 177 to 196 of 200 sets in these rows, and otherwise not settled, or unlike (4 to 23). "
             "Not settled is therefore no sign of a fault here. A fault of twice the limit was called unlike in 200 of 200.")


@pytest.fixture(scope="module")
def run():
    return finished()


@pytest.fixture(scope="module")
def place():
    return report_inputs()


@pytest.fixture(scope="module")
def written():
    return reported()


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
        for key in ("estimate", "margin", "farthest", "farthest_at", "limit", "recorded", "simulated"):
            assert a.get(key) == b.get(key) or b[key] == math.inf and a[key] is None
        assert ("farthest" in a) == (mine["comparison"] in ("daily_sales", "weekdays"))
    items = read(written, "blobs/items.json")
    assert [x["item"] for x in items["items"]] == run.items and items["items"][0]["b_hat"] == held.items[0]["b_hat"]


def test_the_farthest_reach_stands_beside_the_interval(written):
    """1.6 (event 3366): in every row of 2.1 and 2.3, with its count or weekday. Not on the in-sample side, which is never called
    within the limit."""
    assert report.COLUMNS[report.COLUMNS.index("low"):][:5] == ("low", "high", "farthest", "farthest_at", "limit") and not [c for c in report.COLUMNS if c.startswith("in_sample_farthest")]
    with open(written / "blobs" / "exploratory_realism.csv") as f:
        table = {(x["comparison"], x["row"]): x for x in csv.DictReader(f)}
    for r in read(written, "blobs/exploratory_realism.json")["rows"]:
        x, line = r["held_out"], table[report.TITLES[r["comparison"]], r["row"]]
        assert not {"farthest", "farthest_at"} & r["in_sample"].keys()
        if r["comparison"] not in ("daily_sales", "weekdays"):
            assert (line["farthest"], line["farthest_at"]) == ("", "") and "farthest" not in line["says"]
            continue
        where = DAYS[x["farthest_at"]] if r["comparison"] == "weekdays" else f"at most {x['farthest_at']} unit{'s' * (x['farthest_at'] != 1)}"
        assert float(line["farthest"]) == pytest.approx(x["farthest"], abs=5e-4) and line["farthest_at"] == where
        assert FARTHEST.format(f"{line['farthest']} ({where})") in line["says"]
        assert abs(x["farthest"]) <= max(-x["low"], x["high"]) and (x["verdict"] == "within the limit") == (abs(x["farthest"]) < x["limit"])


def test_what_stands_in_git(written, run):
    """Until Hari answers Q-040: the weekday rows by department and the number of rows with each verdict (section 5). No row, curve
    or sentence by volume group or source, and no item."""
    open_files = [f for f in written.rglob("*") if f.is_file() and "blobs" not in f.parts]
    assert {str(f.relative_to(written)) for f in open_files} == {"result.json", "claims.json", "tables/exploratory_weekdays.csv", "tables/exploratory_verdicts.csv"}
    result, rows = read(written, "result.json"), read(written, "blobs/exploratory_realism.json")["rows"]
    assert [result["counted"].pop(k) for k in ("says", "ends")]  # they name rows of simulated sets, which hold nothing of the data
    assert "volume group" not in json.dumps(result["counted"])
    for f in open_files:  # the lab's own check before a push, on each file as M5's would be marked
        assert itemcheck.why(f"results/R-1/{f.relative_to(written)}", f.read_bytes().replace(b"simulated", b"fitted-M5")) is None
    text = json.dumps(result) + "\n".join(f.read_text() for f in open_files if f.name != "result.json")
    assert not re.search(r"volume group \d|" + "|".join(SOURCES) + r"|FOODS_\d_\d{3}", text)
    closed = {x for r in rows if r["comparison"] != "weekdays" for side in ("held_out", "in_sample") for x in numbers(r[side])}
    assert len(closed) > 200 and not closed & set(numbers(result))
    assert [r["row"] for r in result["weekdays"]] == ["FOODS_1", "FOODS_2", "FOODS_3"]
    counts = {v: sum((r["held_out"]["verdict"] or "no result") == v for r in rows) for v in ("unlike", "within the limit", "not settled", "no result")}
    assert result["verdicts"]["held_out"] == counts and sum(counts.values()) == 21
    assert result["metrics"]["unlike"] == counts["unlike"] and result["metrics"]["comparisons"] == 21 - counts["no result"]
    assert result["data_origin"] == "simulated" and "simulated sales" in result["note"]
    assert result["definitions"]["commit"] == "c0ffee" and result["definitions"]["fixed_before_the_first_fit"] and "c0ffee" in result["caption"] and "xploratory" in result["caption"]
    assert result["bounds_on_k"] == {"the fitting code": [0.01, 1e6], "storegym": [0.01, 1e6]} and result["cap_on_the_price_lift"] == 8.0


def numbers(x):
    """Every number with a fraction in it."""
    if isinstance(x, dict | list):
        return [n for v in (x.values() if isinstance(x, dict) else x) for n in numbers(v)]
    return [x] if isinstance(x, float) and x != round(x, 2) else []


def test_a_small_department_gives_its_name_and_number_of_items_only(tmp_path, monkeypatch):
    """D-0329, by the rows of the open record themselves."""
    monkeypatch.setattr(compare, "FEW", 9)  # FOODS_2 and FOODS_3 have eight items
    call_report(monkeypatch, tmp_path / "out")
    small = next(r for r in read(tmp_path / "out", "result.json")["weekdays"] if r["row"] == "FOODS_2")
    assert small["held_out"] == {"items": 8, "verdict": None, "why_none": "fewer than five items", "says": []}
    assert small["in_sample"] == {"items": 8, "verdict": None, "why_none": "fewer than five items"}
    with open(tmp_path / "out" / "tables" / "exploratory_weekdays.csv") as f:
        line = next(x for x in csv.DictReader(f) if x["row"] == "FOODS_2")
    assert {k: v for k, v in line.items() if v} == {"comparison": "weekday pattern", "row": "FOODS_2", "verdict": "no result", "items": "8", "in_sample_verdict": "no result", "in_sample_items": "8", "says": "No result: fewer than five items."}


def test_the_figure_is_drawn_from_the_closed_file(written):
    """It has rows by volume group, so it waits in blobs/ for Q-040 too."""
    source = written / "blobs" / "exploratory_realism.json"
    assert (written / "blobs" / "exploratory_realism.pdf").read_text() == f"drawn from {source.name}, {source.stat().st_size} bytes"
    caption = read(written, "result.json")["caption"]
    assert [f"({x})" for x in "abcde"] == re.findall(r"\([a-e]\)", caption) and caption == read(written, "blobs/exploratory_realism.json")["caption"]
    assert "Monday to Sunday. The intervals cover all seven at once. Whether a department is within the limit is judged with a margin for each weekday, which is never wider. (d)" in caption


def test_the_claims_are_formatted_here(written):
    claims, result = read(written, "claims.json"), read(written, "result.json")
    assert all(isinstance(v, str) for v in claims.values())
    assert claims["unlike"] == str(result["metrics"]["unlike"]) and claims["comparisons"] == str(result["metrics"]["comparisons"])
    row = result["weekdays"][0]["held_out"]
    assert float(claims["weekdays_FOODS_1_difference"]) == pytest.approx(row["estimate"], abs=5e-4)
    assert claims["weekdays_FOODS_1_interval"] == f"{report.num(row['low'], (0.0,))} to {report.num(row['high'], (0.1,))}"
    assert claims["weekdays_FOODS_1_farthest"] == report.num(row["farthest"], (0.0, 0.1, -0.1)) and claims["weekdays_FOODS_1_farthest_weekday"] == DAYS[row["farthest_at"]]
    assert {k: v for k, v in claims.items() if k.startswith("count_")} == {  # what the paper may say of how often such verdicts are right
        "count_sets_of_each_kind": "200", "count_marks": "220", "count_missed": "2", "count_not_tested": "6",
        "count_right_called_unlike_from": "4 of 200", "count_right_called_unlike_to": "23 of 200", "count_right_called_within_from": "177 of 200", "count_right_called_within_to": "196 of 200",
        "count_twice_the_limit_called_unlike_from": "141 of 200", "count_twice_the_limit_called_unlike_to": "200 of 200",
        "count_the_limit_called_within_from": "2 of 200", "count_the_limit_called_within_to": "12 of 200",
        "count_weekdays_right_called_within_from": "177 of 200", "count_weekdays_right_called_within_to": "196 of 200",
        "count_weekdays_right_called_unlike_from": "4 of 200", "count_weekdays_right_called_unlike_to": "23 of 200",
        "count_weekdays_twice_the_limit_called_unlike_from": "200 of 200", "count_weekdays_twice_the_limit_called_unlike_to": "200 of 200",
        "count_any_row_at_all_nb": "4 of 200", "count_any_row_at_all_zinb": "23 of 200", "count_any_row_at_all_edges": "4 of 200"}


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
        "That says nothing for or against the simulator."), SAME_COUNTS]
    assert report.opening(made[2:4]) == [
        ("On held-out days the simulated demand is unlike the recorded sales in 0 of 2 comparisons. In 1 the difference is within a limit set beforehand, and in 1 that is not settled. "
        "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared."), SAME_COUNTS]  # event 3366, point 2


def test_what_a_verdict_adds():
    """1.6 (event 3132, point 6)."""
    row, reach = {"at": 3, "recorded": 1.1, "simulated": 1.12, "farthest": 0.0312, "farthest_at": 4}, FARTHEST.format("0.031 (Friday)")
    assert report.says("weekdays", held("unlike", True, **row)) == [reach] and report.says("weekdays", held("not settled", **row)) == [reach]
    assert report.says("weekdays", held("within the limit", True, **row)) == ["A difference is there, and it is smaller than the limit.", reach]
    assert report.says("weekdays", held("not settled", True, **row)) == ["A difference is there; whether it passes the limit is not settled.", reach]
    assert report.says("weekdays", {"verdict": None, "why_none": "fewer than five items", "items": 3}) == []


@pytest.mark.parametrize("comparison, farthest, at, words", [
    ("weekdays", -0.0934, 3, "-0.093 (Thursday)"), ("weekdays", None, 3, "no bound (Thursday)"), ("weekdays", -0.0998, 0, "-0.0998 (Monday)"),  # not -0.100, the limit
    ("daily_sales", 0.0312, 2, "0.031 (at most 2 units)"), ("daily_sales", -0.0499, 1, "-0.0499 (at most 1 unit)")])
def test_the_farthest_reach_in_words(comparison, farthest, at, words):
    """1.6 (event 3366), without a bound too, and never rounded to the limit."""
    units = {side: {"over all days": 1.0, "after the rule": 1.0} for side in ("recorded", "simulated")}
    row = held("not settled", farthest=farthest, farthest_at=at, mean_units_a_day=units) | {"limit": 0.10 if comparison == "weekdays" else 0.05}
    assert report.says(comparison, row)[0] == FARTHEST.format(words)
    assert " ".join(report.cells(comparison, row)[k] for k in ("farthest", "farthest_at")) == words.replace("(", "").replace(")", "")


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
    assert report.says("prices", wide | {"low": 0.1}) == report.says("prices", wide | {"high": 0.9}) == [behind]  # the interval has to hold both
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
    assert report.says("daily_sales", held("not settled", mean_units_a_day=units, farthest=0.031, farthest_at=2)) == [
        FARTHEST.format("0.031 (at most 2 units)"), "Mean units a day: 1.23 recorded and 1.20 simulated over all days, 1.30 and 1.25 after the rule. No limit was set for the level."]


def test_the_sentence_on_the_interval(written):
    """1.5: whom the interval speaks for, with T2.4's autocorrelation beside it, for all rows but 2.4's."""
    auto = read(finished().out, "result.json")["holdout_checks"]["residual_autocorrelation"]
    assert read(written, "result.json")["interval"] == (
        "Except for the price response, an interval speaks for these items, in weeks like these. The autocorrelation of the fit's residuals on these days is "
        f"{report.num(auto['7'])} at 7 days and {report.num(auto['28'])} at 28 days ({finished().out.name}).")


def test_what_stands_beside_the_comparisons(written):
    """Whatever they find: that one fault can show in several rows (event 3366, point 2), as in the closed file right after the
    sentences that count rows; T2.4's own checks on these days, cited by run, and that this is no further evidence (3); the number
    of comparisons and that the limits are judgements (1.6); and what no comparison isolates (1.4)."""
    result, theirs = read(written, "result.json"), read(finished().out, "result.json")
    assert result["what_the_fit_had_already_shown_on_these_days"] == {
        "run": finished().out.name, "holdout_checks": theirs["holdout_checks"], "item_stores_below_the_floor_on_k": theirs["dispersion_limits"]["holdout"]}
    assert read(written, "blobs/exploratory_realism.json")["opens_with"][-1] == SAME_COUNTS
    assert result["beside_the_comparisons"] == [
        SAME_COUNTS,
        "The comparisons below use the same days and the same fit. They look at the same evidence from another side and are not further evidence. The in-sample side is a third look at these days.",
        "21 comparisons were set beforehand on the held-out days, and the same 21 in-sample. No verdict is adjusted for their number.",
        "The limits are judgements that were made before any data were seen.",
        "No comparison isolates event days. A fault there can stay unseen, and the simulator then looks more like the data than it is."]


def test_the_caption_says_whether_the_definitions_came_first():
    """Only what git shows: whether their last change was in the code that the first fit was made from."""
    git = lambda *a: subprocess.run(["git", *a], cwd=fit.ROOT, capture_output=True, text=True, check=True).stdout.split()[0]
    head, root = git("rev-parse", "HEAD"), git("rev-list", "--max-parents=0", "HEAD")
    assert report.fixed_before(root, head) and report.fixed_before(head, head) and not report.fixed_before(head, root)
    with pytest.raises(sides.Refused, match="not in this repository"):
        report.fixed_before(head, "0" * 40)
    yes, no = (report.caption_of(False, "c0ffee", "R-1", before) for before in (True, False))
    assert yes == f"{report.CAPTION}Exploratory (protocol 1). The definitions (T2.10a-definitions.md, commit c0ffee) were fixed before these sales were first fitted (R-1)."
    assert no == f"{report.CAPTION}Exploratory (protocol 1). The definitions (T2.10a-definitions.md, commit c0ffee) were last changed after these sales were first fitted (R-1)."
    assert "Simulated sales stand in the place of the recorded ones." in report.caption_of(True, "c0ffee", "R-1", True)


def ledger(monkeypatch, tmp_path, *runs):
    """A ledger with these runs, (ID, commit, command), among other events, and a last line that is still being written."""
    events = [{"type": "note", "data": {"text": "python -m analysis.calibration.fit data"}}, *({"type": "run_start", "data": {"run_id": run, "commit": commit, "cmd": cmd.split()}} for run, commit, cmd in runs)]
    monkeypatch.setattr(report, "LEDGER", tmp_path / "events.jsonl")
    report.LEDGER.write_text("\n".join(map(json.dumps, events)) + '\n{"type": "run_st')


def test_a_repeat_of_the_fit_is_not_the_first_one(tmp_path, monkeypatch):
    """The study's official fit repeats T2.4's first one, and comes after everything (protocol 7.1). So a caption that asked
    whether the definitions came before the repeat would always say yes."""
    ledger(monkeypatch, tmp_path, ("R-1", "a", "python -m analysis.calibration.fit simulated-sales --simulated"), ("R-2", "b", "python -m analysis.calibration.recovery simulated-sales"),
           ("R-3", "c", "python -m analysis.calibration.fit data --jobs 4"), ("R-4", "d", "python -m analysis.calibration.fit data --jobs 4"))
    assert report.first_fit("R-4") == report.first_fit("R-3") == ("R-3", "c")
    with pytest.raises(sides.Refused, match="R-1 is no fit of recorded sales"):
        report.first_fit("R-1")


# ---------------------------------------------------------------- 4: how often the verdicts are right
def test_what_the_count_says(written):
    """Event 3132, point 11 (f), and event 3156: the rates as counted and not "at most 5%", the number of marks beside those
    missed, every missed and untested one by name, and the sentence on the slowest group. The kit made the counts up."""
    c = read(written, "result.json")["counted"]
    assert {k: c[k] for k in ("run", "marks", "hold", "missed", "not_tested")} == {"run": COUNT, "marks": 220, "hold": 212, "missed": 2, "not_tested": 6}
    assert set(c["kinds"]) == {"nb", "zinb", "edges"} and c["config"]["commit"] == "c0ffee" and c["changed_since"] == []
    assert c["says"] == [
        f"How often such verdicts are right was counted on simulated sales whose truth is known, 200 sets of each of 3 kinds ({COUNT}).",
        ("Row by row, a right simulator was called unlike the data in 4 of 200 to 23 of 200 sets, the most in weekday pattern, FOODS_2 (zinb). In any row at all that happened in "
         "4 of 200 (nb), 23 of 200 (zinb), 4 of 200 (edges). It was called within the limit in 177 of 200 to 196 of 200 sets, the fewest in weekday pattern, FOODS_2 (zinb). "
         "Where that is rare, a right simulator is mostly called not settled."),
        "One that is wrong by twice the limit was called unlike in 141 of 200 to 200 of 200 sets, the fewest in daily sales, volume group 4, k too small (edges).",
        "One that is wrong by exactly the limit was called within the limit in 2 of 200 to 12 of 200 sets, the most in high days, volume group 3, tail too light (nb).",
        ("Of the 220 marks written down before the count, 2 were missed: weekday pattern, FOODS_2 (zinb), a right simulator: 23 of 200, where 22 or more is a miss; "
         "daily sales, volume group 4, k too small (edges), wrong by twice the limit: 141 of 200, where 141 or fewer is a miss. "
         "A mark is missed only at a count that a rate exactly at its target would give with a probability below 0.001, so one that holds does not show that the rate is at its target."),
        ("6 of them were not tested, because fewer than 100 sets have a result there: high days, volume group 5, tail too light (nb), wrong by twice the limit: 28 sets; "
         "high days, volume group 5, tail too light (zinb), wrong by twice the limit: 0 sets; price response, set at the low edge (edges), a right simulator: 90 sets; "
         "price response, set at the low edge, response too strong (edges), wrong by twice the limit: 90 sets; price response, set at the low edge, response too weak (edges), wrong by twice the limit: 90 sets; "
         "high days, volume group 5, tail too light (edges), wrong by twice the limit: 0 sets."),
        SLOWEST]


def test_what_the_count_says_when_nothing_is_missed(place):
    """And if the slowest group is judged in one kind of set, the sentence that no test shows it is not true and is not printed."""
    x = read(Path(place[0][3]), "result.json")
    for line in x["rates"]:
        if line["mark"]:
            line |= {"mark": "holds", "sets": 200, "count": 200 if line["simulator"] == "twice the limit" else 2}
    says = report.told(x, COUNT)
    assert len(says) == 5 and says[4].startswith("Of the 220 marks written down before the count, none was missed. A mark is missed only at")
    x = read(Path(place[0][3]), "result.json")
    slowest = [r for r in x["rates"] if (r["row"], r["fault"], r["simulator"], r["kind"]) == ("volume group 5", "tail too light", "twice the limit", "nb")]
    slowest[0] |= {"sets": 163, "count": 160, "mark": "holds"}
    x["sets_without_a_fit"] = [{"kind": "nb", "seed": 20270004, "why": "no"}, {"kind": "edges", "seed": 20272009, "why": "no"}]
    says = report.told(x, COUNT)
    assert SLOWEST not in says and says[5].startswith("5 of them were not tested") and says[0].endswith("In 2 of them the fit did not converge, so they have no result in any row.")


@pytest.mark.parametrize("tested, words", [
    ({}, SLOWEST),
    ({"nb": (160, 163)}, ("In the slowest group a tail too light by twice the limit could be tested only in the simulated sets of the kind nb, where it was found in 160 of 163. "
                          "In the kinds zinb and edges too few sets can have such a tail, whatever the value of k, so it was not tested there.")),
    ({"zinb": (150, 160), "edges": (101, 104)}, ("In the slowest group a tail too light by twice the limit could be tested only in the simulated sets of the kinds zinb and edges, where it was found in 150 of 160 and 101 of 104. "
                                                 "In the kind nb too few sets can have such a tail, whatever the value of k, so it was not tested there.")),
    ({"nb": (150, 200), "zinb": (150, 160), "edges": (101, 104)}, None)])
def test_what_the_count_says_of_the_slowest_groups_tail(place, tmp_path, tested, words):
    """Event 3156, point 6, and event 3366, point 3."""
    out = tmp_path / COUNT
    shutil.copytree(place[0][3], out)
    x = read(out, "result.json")
    for r in x["rates"]:
        if (r["row"], r["fault"], r["simulator"]) == ("volume group 5", "tail too light", "twice the limit") and r["comparison"] == "high_days" and r["kind"] in tested:
            r |= {"count": tested[r["kind"]][0], "sets": tested[r["kind"]][1], "mark": "holds"}
    (out / "result.json").write_text(json.dumps(x))
    counted = report.counted(out)
    assert [s for s in counted["says"] if "slowest group" in s] == ([words] if words else [])
    claims = report.claims_of({"metrics": {}, "counted": counted, "weekdays": []})
    assert {k: v for k, v in claims.items() if "slowest" in k} == {f"count_slowest_tail_found_{kind}": f"{a} of {b}" for kind, (a, b) in tested.items()}


def test_the_weekday_rows_say_how_often_a_right_simulator_was_confirmed(written):
    """2.3 (event 3366, point 1): with these rows and no others, in the closed file and in git."""
    for r in read(written, "blobs/exploratory_realism.json")["rows"] + read(written, "result.json")["weekdays"]:
        assert (r["held_out"]["says"][-1:] == [CONFIRMED]) == (r["comparison"] == "weekdays") and "says" not in r["in_sample"]
    for name in ("blobs/exploratory_realism.csv", "tables/exploratory_weekdays.csv"):
        with open(written / name) as f:
            assert sorted(x["row"] for x in csv.DictReader(f) if x["says"].endswith(CONFIRMED)) == ["FOODS_1", "FOODS_2", "FOODS_3"]


@pytest.mark.parametrize("within, unlike, sets, twice, words", [
    ((61, 88, 140), (0, 0, 0), (200, 200, 200), (196, 200, 199), "in 61 to 140 of 200 sets in these rows, and not settled in nearly all others. | in 196 to 200 of 200."),
    ((61, 88, 140), (0, 1, 0), (200, 200, 200), (200, 200, 200), "in 61 to 140 of 200 sets in these rows, and otherwise not settled, or unlike (0 to 1). | in 200 of 200."),
    ((61, 88, 140), (2, 2, 2), (198, 200, 200), (190, 200, 200), "in 61 of 198 to 140 of 200 sets in these rows, and otherwise not settled, or unlike (2). | in 190 of 198 to 200 of 200.")])
def test_the_sentence_with_the_weekday_rows(within, unlike, sets, twice, words):
    """T2.10a-expected.md, section 5. A row that was not tested and the rows of other comparisons stay out."""
    line = lambda simulator, count, inside, n, **more: {"kind": "nb", "comparison": "weekdays", "row": "FOODS_1", "simulator": simulator, "fault": None, "count": count, "within the limit": inside, "sets": n, "mark": "holds", **more}
    lines = [line("right", u, w, n) for w, u, n in zip(within, unlike, sets, strict=True)] + [line("twice the limit", c, 0, n) for c, n in zip(twice, sets, strict=True)]
    lines += [line("right", 9, 3, 90, mark="not tested"), line("right", 30, 2, 200, comparison="zero_days"), line("twice the limit", 5, 0, 200, comparison="zero_days"),
              line("the limit", 1, 1, 200), line("the limit", 2, 2, 200), line("right", 50, None, 200, comparison=None)]
    first, last = words.split(" | ")
    assert report.confirmed(lines) == (f"In tests on simulated sales, a right simulator was called within the limit {first} Not settled is therefore no sign of a fault here. "
                                       f"A fault of twice the limit was called unlike {last}")


def test_each_row_says_how_often_its_verdict_was_right(written, place):
    """The rates stand beside the verdicts, since a row at twice the target still passes two times in three (event 3156)."""
    rows = {(r["comparison"], r["row"]): r["counted"] for r in read(written, "blobs/exploratory_realism.json")["rows"]}
    assert rows["daily_sales", "volume group 4"] == {
        "right_called_unlike": "nb 4 of 200, zinb 4 of 200, edges 4 of 200", "right_called_within": "nb 196 of 200, zinb 196 of 200, edges 196 of 200",
        "twice_the_limit_called_unlike": "k too small: nb 200 of 200, zinb 200 of 200, edges 141 of 200 (missed)",
        "the_limit_called_within": "k too small: nb 2 of 200, zinb 2 of 200, edges 2 of 200"}
    assert rows["zero_days", "volume group 1"]["the_limit_called_within"] == "too many zero days: nb 2 of 200, zinb 2 of 200, edges 2 of 200; too few zero days: nb 2 of 200, zinb 2 of 200, edges 2 of 200"
    lines = read(Path(place[0][3]), "result.json")["rates"]
    assert report.rates_of(lines, "prices", "set at the low edge") == {
        "right_called_unlike": "edges 4 of 90 (not tested)", "right_called_within": "edges 86 of 90", "twice_the_limit_called_unlike": "response too strong: edges 90 of 90 (not tested); response too weak: edges 90 of 90 (not tested)",
        "the_limit_called_within": "response too strong: edges 2 of 200; response too weak: edges 2 of 200"}
    with open(written / "tables" / "exploratory_weekdays.csv") as f:
        line = next(r for r in csv.DictReader(f) if r["row"] == "FOODS_2")
    assert line["right_called_unlike"] == "nb 4 of 200, zinb 23 of 200 (missed), edges 4 of 200" and line["right_called_within"] == "nb 196 of 200, zinb 177 of 200, edges 196 of 200"


@pytest.mark.parametrize("what, words", [("development", "whole count"), ("compare.py", "compare.py"), ("sides.py", "sides.py"), ("the fitting code", "fitting code"), ("a file that both rest on", None)])
def test_a_count_of_other_code_is_refused(place, tmp_path, monkeypatch, what, words):
    """Only the whole count, made with the present fitting code, comparisons and sides. What they rest on is named if it changed."""
    out = tmp_path / COUNT
    shutil.copytree(place[0][3], out)
    x = read(out, "result.json")
    if what == "development":
        x["count"] = "development: no mark is judged"
    elif what == "the fitting code":
        x["code"]["calibration"]["tree"] = "0" * 64
    elif words:
        x["code"]["realism"][what] = "0" * 64
    else:
        x["code"]["calibration"]["rests_on"]["uv.lock"] = "0" * 64
    (out / "result.json").write_text(json.dumps(x))
    if words is None:
        assert report.counted(out)["changed_since"] == ["uv.lock"]
        return
    with pytest.raises(SystemExit, match=f"^refused: .*{words}"):
        call_report(monkeypatch, tmp_path / "written", [*place[0][:3], str(out), "--simulated"])
    assert not [f for f in (tmp_path / "written").rglob("*") if f.is_file()]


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
        call_report(monkeypatch, tmp_path / "written", [str(folder), str(out), *place[0][2:]])
    assert not [f for f in (tmp_path / "written").rglob("*") if f.is_file()]


@pytest.mark.parametrize("env, words", [({"HARNESS_RUN_KIND": "dev"}, "analysis"), ({"HARNESS_INPUTS": f"R-1,{COUNT}"}, "T2.4's run is not"), ({"HARNESS_INPUTS": "R-1,R-20261228-000000-00f17e"}, "the count's run is not"),
                                        ({"HARNESS_RUN_KIND": "official", "HARNESS_INPUTS": "R-1"}, "T2.4's run is not")])
def test_a_run_of_another_kind_or_without_its_inputs(tmp_path, monkeypatch, env, words):
    """The paper's own report is an official run (protocol 7.1), which passes the first of these checks and has to pass the others."""
    with pytest.raises(SystemExit, match=f"^refused: .*{words}"):
        call_report(monkeypatch, tmp_path / "written", env=env)


def test_simulated_files_are_never_read_as_m5s(run, place, tmp_path, monkeypatch):
    """Refused by what T2.4's run says of its data, and by the files' own marks if that were wrong."""
    with pytest.raises(SystemExit, match="^refused: the fit's data_origin is simulated"):
        call_report(monkeypatch, tmp_path / "written", place[0][:4])
    out = tmp_path / run.out.name
    shutil.copytree(run.out, out)
    (out / "result.json").write_text(json.dumps(read(out, "result.json") | {"data_origin": "fitted-M5"}))
    ledger(monkeypatch, tmp_path, (run.out.name, "c", "python -m analysis.calibration.fit data"))
    with pytest.raises(ValueError, match="simulated files, never read as M5"):
        call_report(monkeypatch, tmp_path / "written", [place[0][0], str(out), *place[0][2:4]])


def test_no_test_store_and_no_sealed_file_is_opened(run, written):
    """The kit deleted T2.4's file of the test stores, made no sealed/ folder and put "?" into every sale and price that the
    report may not see, so the program could not have finished if it had opened one of them (event 3132, point 14)."""
    assert not (run.out / "blobs" / "test_store_parameters.json").exists() and "?" in (run.folder / m5.SALES).read_text()
    assert read(written, "result.json")["reads"] == [
        {"purpose": sides.PURPOSE, "table": table, "stores": run.stores, "first_day": 1, "last_day": LAST_DEV} for table in ("sales", "prices")]
    assert fit.sha256(run.folder / m5.SALES) == read(written, "result.json")["inputs"]["sha256"][m5.SALES]
