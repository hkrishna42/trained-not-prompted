"""T2.10a: the report's program (analysis/realism/report.py): from files to files on simulated sales, its sentences, what is open
and what it refuses. "5" is a section of docs/review_responses/T2.10a-definitions.md, and "expected, 12" one of
T2.10a-expected.md, whose answers were found by hand before the code."""
import csv
import json
import math
import os
import re
import shutil
import subprocess
from dataclasses import replace
from decimal import Decimal
from itertools import combinations, pairwise
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from realism_kit import (
    COUNT_RUN,
    FIT_RUN,
    LAST_DEV,
    LAST_FIT,
    WINDOW,
    call_report,
    count_folder,
    events_of,
    finished,
    itemcheck,
    report_inputs,
    reported,
    write_ledger,
)

from analysis.calibration import fit, m5
from analysis.realism import compare, rates, report, sides

FIVE = [f"volume group {g}" for g in range(1, 6)]
SOURCES = ["drawn from the data", "set at the low edge", "set at the high edge"]
ASKED = [("daily_sales", g) for g in FIVE] + [("zero_days", g) for g in FIVE] + [("weekdays", f"FOODS_{d}") for d in (1, 2, 3)] + [("prices", s) for s in SOURCES] + [("high_days", g) for g in FIVE]
CLOSED = "blobs/exploratory_realism.json"
SLOWEST = "In the slowest group no test shows that a tail too light by twice the limit would be found, because no value of k makes it that light."
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
FARTHEST = "The farthest that any difference reaches with its own margin: {}. That decides whether the row is within the limit."
NO_WORD = ("In the rows above without a word on the calibration's own error, that error is smaller than a tenth of the limit (median over the sets) or adds to the fault. "
           "For a k too small and for weekdays late its size was counted and not its direction, so there the missing word means nothing.")
STOPPED = "An earlier count, R-20261228-094231-6176fa, stopped on an error of its program before the first fit, so it has no rate. This one has new seeds (D-0405)."
SAME_COUNTS = ("Daily sales, zero days and high days are read from the same counts of the same items, and one fault, such as a wrong k, can show in all three. "
               "Several rows that are unlike may therefore be one fault, and several that are within the limit are not separate confirmations.")
CONFIRMED = ("In tests on simulated sales, a right simulator, fitted as here, was called within the limit in 100 to 146 of 200 sets in these rows, not settled in 50 to 77 of 200 and unlike in 4 to 23 of 200. "
             "One fitted in the same way and then made wrong by exactly the limit was called within the limit in 5 of 200, not settled in 150 of 200 and unlike in 45 of 200. "
             "One made wrong by twice the limit was called unlike in 200 of 200. The columns beside each row give the three kinds of set apart.")
SHOWED = "In tests on simulated sales a right simulator showed a difference in this row in {} sets fitted as here, and in {} with the set's true values."
# 5: the kinds of day of which five items must have one, by comparison; and what is withheld where fewer do (expected, 17)
RUNS, ZERO, SALE, HIGH, LOW, EACH = ("a day in a long run without a sale", "a zero day outside long runs", "a day with a sale", "a high day", "a day that is not high", "a day with a sale on one of the weekdays")
KINDS = {"daily_sales": (SALE,), "zero_days": (ZERO, SALE, RUNS), "weekdays": (EACH,), "high_days": (HIGH, LOW), "prices": ()}
NUMBERS, LOOK, MEAN, MEANS = "the numbers of this row", "the look over all days", "the mean units over all days", "the mean units a day"
ANOTHER = "another group's days in long runs could be worked out with this group's"
LOST = "the days that fewer than five items lose to their price could be worked out with this group's"
TOO_FEW = "fewer than five items have {}"
BY_DESIGN = " In this row the right simulator is off by about a quarter of the limit by design, because it holds the elasticity at the band's edge. So the second is no rate of false claims."


@pytest.fixture(scope="module")
def run():
    return finished(True)


@pytest.fixture(scope="module")
def place():
    return report_inputs()


@pytest.fixture(scope="module")
def written():
    return reported()


@pytest.fixture(scope="module")
def lines():
    return report.counted(count_folder())["lines"]


def read(folder, name):
    return json.loads((Path(folder) / name).read_text())


def table(folder, name="exploratory_realism"):
    with open(Path(folder) / "tables" / f"{name}.csv") as f:
        return list(csv.DictReader(f))


def decimals(x: float) -> int:
    return max(0, -Decimal(repr(x)).as_tuple().exponent)


def floats(x) -> list[float]:
    if isinstance(x, dict | list):
        return [n for v in (x.values() if isinstance(x, dict) else x) for n in floats(v)]
    return [x] if isinstance(x, float) else []


def joined(held, worlds, lines, fewer=None):
    """report.joined() for chosen rows. Ten items have a day of each kind behind them, or as many as `fewer` says. No item loses a day."""
    return report.joined(held, worlds, lines, {(x["comparison"], x["row"]): {kind: (fewer or {}).get(kind, 10) for kind in KINDS[x["comparison"]]} for x in held}, 0)


# ---------------------------------------------------------------- from files to files
def test_every_comparison_set_beforehand_is_in_the_report(written):
    """21 rows on each side (1.6), in the open file, in the closed one and in the table; and the in-sample side with its two words only."""
    rows, closed = read(written, "result.json")["rows"], read(written, CLOSED)["rows"]
    assert [(r["comparison"], r["row"]) for r in rows] == ASKED == [(r["comparison"], r["row"]) for r in closed]
    assert {r["in_sample"]["verdict"] for r in closed} <= {"unlike", "no flag (in-sample)", None}
    assert {r["held_out"]["verdict"] for r in closed} <= {"unlike", "within the limit", "not settled", None}
    lines = table(written)
    assert sorted((x["comparison"], x["row"]) for x in lines) == sorted((report.TITLES[c], row) for c, row in ASKED)
    for r in rows:
        line = next(x for x in lines if (x["comparison"], x["row"]) == (report.TITLES[r["comparison"]], r["row"]))
        assert line["items"] == str(r["held_out"]["items"]) and line["count_run"] == COUNT_RUN
        assert line["says"] == " ".join(r["held_out"].get("says", [])) or "not_printed" in r["held_out"]


def sides_of(run):
    """(the record, the held-out side on the days of the reference price's span alone, both sides on the days that count, the
    groups by the source in each fit), made here once more."""
    depts = [x["dept"] for x in run.skus]
    sales = sides.read(m5.Files(run.folder, simulated=True), run.items, depts, run.stores, LAST_FIT, LAST_DEV)
    held = sides.held_out(sales, sides.model.Spec(**run.fitted["specification"]), {x["item"]: sides.rules.band_of(x["shelf_class"], run.parameters["classification_band"]) for x in run.skus}, 8.0)
    worlds = sides.in_sample(sales, sides.read_worlds(run.worlds, run.out / "blobs" / "parameters.json", run.stores, LAST_FIT + 1), 8.0)
    both = held.side.inside[:, -WINDOW:] & worlds.inside[:, -WINDOW:]
    inside = lambda s: np.hstack([s.inside[:, :-WINDOW], both])
    pair = [sides.compare.Side(**{**{k: getattr(s, k) for k in ("log_mean", "q", "b", "cap", "k", "pi")}, "inside": inside(s)}) for s in (held.side, worlds)]
    groups = [sides.groups([x["volume_group"] for x in run.skus], depts, [x["source"] for x in of], 6) for of in (held.items, run.skus)]
    return sides.record(sales), held, *pair, *groups


@pytest.fixture(scope="module")
def apart(run):
    return sides_of(run)


@pytest.fixture(scope="module")
def made_again(apart):
    """The three tables of rows: held-out, in-sample, and held-out on the wider days."""
    record, held, ours, theirs, by_selection, by_refit = apart
    return compare.compare(record, ours, by_selection), compare.compare(record, theirs, by_refit, standard=ours), compare.compare(record, held.side, by_selection)


def test_the_closed_rows_are_those_of_the_comparisons(written, run, made_again):
    """On one set of days, the worlds against the held-out side's threshold and limit; and the held-out rows on the wider days too
    (1.4, 2.5). Every number with all its digits."""
    closed = read(written, CLOSED)
    plain = lambda x: json.loads(json.dumps(x).replace("Infinity", "null"))
    for r, a, b in zip(closed["rows"], *made_again[:2], strict=True):
        assert {k: v for k, v in r["held_out"].items() if k not in ("says", "withheld")} == {k: v for k, v in plain(a).items() if k not in ("comparison", "row")}
        verdict = {None: None, "unlike": "unlike"}.get(b["verdict"], "no flag (in-sample)")
        dropped = ("comparison", "row", "a_difference_is_there", "shown_by", "farthest", "farthest_at", "link_between_weeks", "without_each_week")
        assert {k: v for k, v in r["in_sample"].items() if k != "withheld"} == {k: {n: y for n, y in v.items() if n not in dropped} if k in ("after_the_rule", "over_all_days") else v for k, v in plain(b).items() if k not in dropped} | {"verdict": verdict}
    assert closed["held_out_with_the_days_that_1_4_leaves_out"] == plain(made_again[2])
    items = read(written, "blobs/items.json")
    assert [x["item"] for x in items["items"]] == run.items and len(items["item_stores"]) == 300


def test_the_open_numbers_are_the_closed_ones_as_printed(written):
    """The digits of `num` (5): three, two for mean units, and more only where a number would look like one of its marks."""
    seen = 0
    for r, full in zip(read(written, "result.json")["rows"], read(written, CLOSED)["rows"], strict=True):
        for side in ("held_out", "in_sample"):
            x, y = r[side], full[side]
            if "not_printed" in x or x["verdict"] is None:
                assert not floats(x)
                continue
            if LOOK in x.get("withheld", {}) and side == "held_out":  # the link is that of the look which is printed
                y = y | {"link_between_weeks": y["after_the_rule"]["link_between_weeks"]}
            limit = y.get("limit")
            marks = (0.0, 0.4, 1.0, *(limit if isinstance(limit, list) else [limit, -(limit or 0)] if limit else []))
            pairs = [(x[k], y[k]) for k in ("estimate", "low", "high", "farthest", "recorded", "simulated", "link_between_weeks") if x.get(k) is not None]
            pairs += [(x[look][k], y[look][k]) for look in ("after_the_rule", "over_all_days") if look in x for k in x[look]] + [(x["share_in_long_runs"][k], y["share_in_long_runs"][k]) for k in x.get("share_in_long_runs", ())]
            if "curve" in x:
                at = x["curve"].get("x", list(range(1, 8)))
                pairs += [(v, y["curve"][k][n - 1]) for k in ("recorded", "simulated") if k in x["curve"] for n, v in zip(at, x["curve"][k], strict=True)]
            for short, full_number in pairs:
                assert abs(short - full_number) <= 5e-4 + 1e-12 and (decimals(short) <= 3 or min(abs(full_number - m) for m in marks) < 1e-3)
            for side_of, u in x.get("mean_units_a_day", {}).items():
                assert all(decimals(v) <= 2 and abs(v - y["mean_units_a_day"][side_of][k]) <= 5e-3 + 1e-12 for k, v in u.items())
            seen += len(pairs)
            assert len(floats(x)) <= len(pairs) + 6
    assert seen > 250
    rest = {k: v for k, v in read(written, "result.json").items() if k not in ("rows", "what_the_fit_had_already_shown_on_these_days")}  # T2.4's block is copied
    assert all(decimals(x) <= 3 for x in floats(rest))


def test_the_table_and_the_claims_are_the_open_rows(written):
    """Both are made from what stands in result.json, so they cannot hold more."""
    rows, claims = read(written, "result.json")["rows"], read(written, "claims.json")
    lines = {(x["comparison"], x["row"]): x for x in table(written)}
    number = lambda text: None if text == "no bound" else float(text)
    withheld = []
    place = lambda r, at: DAYS[at] if r["comparison"] == "weekdays" else f"at most {at} unit{'s' * (at != 1)}"  # 2.1 and 2.3: the x or the weekday
    for r in rows:
        x, line, name = r["held_out"], lines[report.TITLES[r["comparison"]], r["row"]], f"{r['comparison']}_{r['row'].replace(' ', '_')}"
        if "not_printed" in x or x["verdict"] is None:
            assert not [k for k in claims if k.startswith(name)] and line["verdict"] == ("not printed" if "not_printed" in x else "no result")
            assert {k for k, v in line.items() if v} <= {"comparison", "row", "verdict", "items", "says", "count_run"} | {k for k in line if k.startswith("in_sample_")}
            continue
        look = x.get("after_the_rule", x)
        assert (line["verdict"], claims[f"{name}_verdict"]) == (x["verdict"],) * 2
        assert [number(line[k]) for k in ("difference_or_factor", "low", "high")] == [look[k] for k in ("estimate", "low", "high")]
        assert claims[f"{name}_difference"] == line["difference_or_factor"] and claims[f"{name}_interval"] == f"{line['low']} to {line['high']}"
        if "recorded" in look:
            assert [number(line[k]) for k in ("recorded", "simulated")] == [look[k] for k in ("recorded", "simulated")] and claims[f"{name}_recorded"] == line["recorded"]
        over = [[line[f"{side}{k}_over_all_days"] for k in ("difference", "low", "high")] for side in ("", "in_sample_")]
        if LOOK in x.get("withheld", {}):
            withheld.append(r["row"])
            assert over == [["withheld"] * 3] * 2 and "over_all_days" not in x and "over_all_days" not in r["in_sample"] and not [k for k in claims if k.startswith(name) and k.endswith("over_all_days")]
        elif r["comparison"] == "zero_days":
            assert [[*map(number, of)] for of in over] == [[r[side]["over_all_days"][k] for k in ("estimate", "low", "high")] for side in ("held_out", "in_sample")]
            assert (claims[f"{name}_difference_over_all_days"], claims[f"{name}_interval_over_all_days"]) == (over[0][0], f"{over[0][1]} to {over[0][2]}")
        else:
            assert over == [[""] * 3] * 2
        if "farthest" in x:
            where = place(r, x["farthest_at"])
            assert line["difference_at"] == claims[f"{name}_difference_at"] == place(r, x["at"]) and line["in_sample_difference_at"] == place(r, r["in_sample"]["at"])
            assert (number(line["farthest"]), line["farthest_at"], claims[f"{name}_farthest_at"]) == (x["farthest"], where, where) and FARTHEST.format(f"{line['farthest']} ({where})") in line["says"]
            assert abs(x["farthest"]) <= max(-x["low"], x["high"]) + 1e-9 and (x["verdict"] == "within the limit") == (abs(x["farthest"]) < x["limit"])
        assert line["in_sample_verdict"] == r["in_sample"].get("verdict", "not printed")
    assert withheld == FIVE[:2]  # expected, 17
    assert "withheld" not in claims.values()
    assert not [c for c in report.COLUMNS if c.startswith(("in_sample_farthest", "in_sample_link"))]
    assert all(isinstance(v, str) for v in claims.values()) and claims["count_run"] == COUNT_RUN


def test_a_line_is_not_put_first_for_a_verdict_that_it_does_not_print(tmp_path, lines):
    """"Unlike" comes first in the table (1.6), and the place of a closed row says nothing."""
    held = [full("zero_days", 9, verdict="unlike"), full("high_days", 12), full("weekdays", 6, verdict="unlike")]
    rows = report.opened(joined(held, [full(x["comparison"], x["items"]) for x in held], lines))
    report.table(tmp_path / "out.csv", rows, "R-1")
    with open(tmp_path / "out.csv") as f:
        assert [(x["comparison"], x["verdict"]) for x in csv.DictReader(f)] == [("weekday pattern", "unlike"), ("zero days", "not printed"), ("high days", "within the limit")]


# ---------------------------------------------------------------- 5: what is open
def full(comparison, items, moves=None, verdict="within the limit", row="volume group 3", why=None, at=2, **more):
    """A whole row as compare.py gives one, with chosen numbers."""
    x = {"comparison": comparison, "row": row, "items": items}
    behind = {} if moves is None else {"items_with_a_move": moves, "item_store_weeks_off_the_reference": 40 * moves}
    if verdict is None:
        return x | behind | {"verdict": None, "why_none": why} | more
    values = {"estimate": 0.0212345678, "margin": 0.0112345678, "low": 0.01, "high": 0.0324691356}
    one = {**values, "recorded": 0.4123456789, "simulated": 0.4335802467}
    x |= {"verdict": verdict, "a_difference_is_there": True, "limit": 0.05, "link_between_weeks": 0.1234567, "without_each_week": [0.02123, 0.02124]}
    if comparison == "zero_days":
        look = one | {"link_between_weeks": 0.1234567, "without_each_week": [0.02123, 0.02124]}
        return x | {"after_the_rule": look, "over_all_days": look, "share_in_long_runs": {"recorded": 0.0712345, "simulated": 0.0312345}, "shown_by": ["after the rule"]} | more
    if comparison == "prices":
        del x["link_between_weeks"], x["without_each_week"]
        return x | {"estimate": 1.2123456, "margin": 0.1, "low": 1.1123456, "high": 1.3123456, "margin_by_week": 0.1, "margin_by_item": 0.05, "limit": [3 ** (-1 / 3), 3 ** (1 / 3)]} | behind | more
    if comparison in ("daily_sales", "weekdays"):
        n = 9 if comparison == "daily_sales" else 7
        x |= {"at": at, "farthest": 0.0412345, "farthest_at": 1, "curve": {side: [*(first + 0.07 * k + 1e-7 for k in range(n - 1)), 1.0] for side, first in (("recorded", 0.4), ("simulated", 0.41))}}
    if comparison == "daily_sales":
        x["curve"]["printed_at"] = [1, 3, 5]
        x["mean_units_a_day"] = {side: {"over all days": 1.23456, "after the rule": 1.34567} for side in ("recorded", "simulated")}
    return x | one | more


FEWER, FEWER_MOVES = "fewer than ten items", "fewer than ten items with a price move"


@pytest.mark.parametrize("comparison, items, moves, verdict, why, closed", [
    ("daily_sales", 10, None, "unlike", None, None), ("zero_days", 9, None, "unlike", None, FEWER), ("high_days", 5, None, "not settled", None, FEWER), ("daily_sales", 4, None, None, "fewer than five items", None),
    ("weekdays", 5, None, "unlike", None, None), ("weekdays", 4, None, None, "fewer than five items", None),
    ("prices", 12, 10, "within the limit", None, None), ("prices", 12, 9, "unlike", None, FEWER_MOVES), ("prices", 12, 9, None, "the fit has no finite answer", FEWER_MOVES),
    ("prices", 12, 4, None, "fewer than five items with a price move", None), ("prices", 8, 4, None, "fewer than five items with a price move", FEWER),
    ("prices", 12, 11, None, "the fit has no finite answer", None), ("prices", 0, None, None, "fewer than five items", None)])
def test_which_rows_are_open(lines, comparison, items, moves, verdict, why, closed):
    """Expected, 10, on both sides: all of the row; its name, its numbers of items and why it is closed; or that it has no result."""
    row = {"weekdays": "FOODS_1", "prices": SOURCES[0]}.get(comparison, "volume group 3")
    x = full(comparison, items, moves, verdict, row, why)
    r = report.opened(joined([x], [x], lines))[0]
    numbers = {"items": items} | ({} if moves is None else {"items_with_a_move": moves})
    assert (r["comparison"], r["row"]) == (comparison, row)
    if closed or verdict is None:
        only = numbers | ({"not_printed": closed} if closed else {"verdict": None, "why_none": why})
        assert r["held_out"] == only == r["in_sample"] and r["counted"] == {}
        return
    assert r["held_out"].items() >= (numbers | {"verdict": verdict}).items() and floats(r["held_out"]) and r["counted"]
    assert r["in_sample"].items() >= (numbers | {"verdict": "unlike" if verdict == "unlike" else "no flag (in-sample)"}).items()
    assert not {"without_each_week", "margin", "margin_by_week", "margin_by_item"} & (r["held_out"].keys() | r["in_sample"].keys())


def test_the_price_rows_in_sample_say_a_verdict_and_a_side_of_1(lines):
    """2.4: a factor beside the held-out one could tell about the one item whose source or reference price differs."""
    for verdict, estimate, more in (("unlike", 1.6, {"factor": "above 1"}), ("unlike", 0.5, {"factor": "below 1"}), ("not settled", 1.6, {})):
        x = full("prices", 14, 12, verdict, SOURCES[0], estimate=estimate)
        r = report.opened(joined([x], [x], lines))[0]
        assert r["in_sample"] == {"items": 14, "items_with_a_move": 12, "verdict": "unlike" if verdict == "unlike" else "no flag (in-sample)", **more}
        assert r["held_out"]["estimate"] == estimate


@pytest.mark.parametrize("third, printed", [(full("prices", 0, None, None, SOURCES[2], "fewer than five items"), True), (full("prices", 11, 11, row=SOURCES[2]), True), (full("prices", 11, 8, row=SOURCES[2]), False),
                                            (full("prices", 3, None, None, SOURCES[2], "fewer than five items"), False), (full("prices", 11, 11, None, SOURCES[2], "the fit has no finite answer"), False)])
def test_item_store_weeks_stand_in_every_price_row_or_in_none(lines, third, printed):
    """2.4 and D-0329: they add up over the three rows, so one row that is left out could be found from the others."""
    held = [full("prices", 14, 12, row=SOURCES[0]), full("prices", 12, 10, row=SOURCES[1]), third]
    rows = report.opened(joined(held, held, lines))
    text = json.dumps(rows)
    assert ("item_store_weeks_off_the_reference" in text) == ("item-store-weeks" in text) == printed
    assert f"Behind it stand 12 items with a price move{' and 480 item-store-weeks off the reference price' if printed else ''}." in rows[0]["held_out"]["says"]


@pytest.mark.parametrize("at, shares", [(3, True), (2, False), (7, False)])
def test_the_shares_at_an_x_that_is_no_printed_count_stay_closed(lines, at, shares):
    """2.1 (event 3592, point 2): x, difference, interval and verdict stand, on both sides. The curve has its printed counts only,
    and none beyond the count that 99% of the selling days do not exceed."""
    x = full("daily_sales", 10, at=at)
    r = report.opened(joined([x], [x], lines))[0]
    for side in ("held_out", "in_sample"):
        assert (r[side]["at"], r[side]["estimate"], r[side]["low"], r[side]["high"]) == (at, 0.021, 0.01, 0.032)
        assert ({"recorded", "simulated"} <= r[side].keys()) == shares and ("recorded" in r[side] or "simulated" in r[side]) == shares
    assert r["held_out"]["curve"] == {"x": [1, 3, 5], "recorded": [0.4, 0.54, 0.68], "simulated": [0.41, 0.55, 0.69]} and "curve" not in r["in_sample"]
    short = full("daily_sales", 10, at=3, curve={"recorded": [0.9, 0.95, 0.985, 0.991, 0.999], "simulated": [0.9, 0.95, 0.985, 0.991, 0.999], "printed_at": [1, 3, 5]})
    assert report.opened(joined([short], [short], lines))[0]["held_out"]["curve"]["x"] == [1, 3]


# ---------------------------------------------------------------- 5: numbers that rest on days of fewer than five items
@pytest.mark.parametrize("runs, items, lone, few, further", [
    ((5, 5, 5, 5, 5), {}, None, (), None), ((4, 10, 10, 10, 10), {}, None, (1,), 2), ((10, 10, 10, 10, 4), {}, None, (5,), 1), ((3, 6, 10, 10, 10), {}, None, (1,), 2), ((10, 10, 8, 10, 1), {}, None, (5,), 3),
    ((3, 2, 9, 9, 9), {}, None, (1, 2), None), ((2, 2, 9, 9, 9), {}, None, (1, 2), 3), ((0, 2, 2, 10, 10), {}, None, (1, 2, 3), 4), ((0, 0, 0, 0, 9), {}, None, (1, 2, 3, 4), 5), ((0, 0, 0, 0, 0), {}, None, (1, 2, 3, 4, 5), None),
    ((9, 10, 10, 10, 10), {1: 9}, None, (), 2), ((4, 1, 10, 10, 10), {1: 9, 2: 9}, None, (), None), ((3, 1, 10, 6, 10), {1: 9, 2: 9}, None, (), 4), ((4, 5, 7, 7, 7), {1: 4}, None, (), 2),
    ((9, 9, 9, 9, 9), {}, 1, (), None), ((3, 9, 9, 9, 9), {}, 1, (), 2)])
def test_which_groups_print_no_look_over_all_days(runs, items, lone, few, further):
    """Expected, 17, the first table. runs: by volume group, the items with a day in a long run. items: where they are not ten. lone:
    the group in which four items have a zero day outside long runs. few, further: withheld for its own number, or for another group's."""
    looks_withheld(runs, items, lone, 0, dict.fromkeys(few, TOO_FEW.format(RUNS)) | ({further: ANOTHER} if further else {}))


@pytest.mark.parametrize("runs, losing, why", [
    ((5, 5, 5, 5, 5), 0, {}), ((5, 5, 5, 5, 5), 1, {1: LOST}), ((9, 8, 7, 10, 7), 4, {3: LOST}), ((9, 8, 7, 10, 7), 5, {}), ((4, 10, 10, 10, 10), 1, {1: TOO_FEW.format(RUNS), 2: ANOTHER}),
    ((3, 2, 9, 9, 9), 1, dict.fromkeys((1, 2), TOO_FEW.format(RUNS))), ((0, 0, 0, 0, 0), 1, dict.fromkeys(range(1, 6), TOO_FEW.format(RUNS)))])
def test_or_none_for_the_days_lost_to_the_price(runs, losing, why):
    """Expected, 22, the second table. losing: how many items lose days to their price."""
    looks_withheld(runs, {}, None, losing, why)


def looks_withheld(runs, items, lone, losing, why):
    """why: by volume group, the reason for which its look over all days is withheld."""
    rows, behind = [], {}
    for g, n in enumerate(runs, 1):
        size = items.get(g, 10)
        for name in ("daily_sales", "zero_days"):
            rows.append(full(name, size, verdict="not settled" if size > 4 else None, row=f"volume group {g}", why=None if size > 4 else "fewer than five items"))
            behind[name, f"volume group {g}"] = {ZERO: 4 if g == lone else size, SALE: size, RUNS: n} if name == "zero_days" else {SALE: size}
    want = {(name, f"volume group {g}"): {what: why[g]} if g in why else {} for name, what in (("daily_sales", MEAN), ("zero_days", LOOK)) for g in range(1, 6)}
    if lone:
        want |= {("zero_days", f"volume group {lone}"): {NUMBERS: TOO_FEW.format(ZERO)}, ("daily_sales", f"volume group {lone}"): {MEANS: TOO_FEW.format(ZERO)}}
    assert report.withheld(rows, behind, losing) == want


LINKED = ("The weeks behind this row hang together: {} from one week to the next{}, where chance alone mostly stays within about 0.4. Its interval is probably too short, and rates counted on independent days do not describe it.")
UNITS = {"recorded": {"over all days": 1.234, "after the rule": 1.301}, "simulated": {"over all days": 1.198, "after the rule": 1.25}}


def look(link):
    return {"estimate": 0.0333, "margin": 0.01, "low": 0.0233, "high": 0.0433, "recorded": 0.5111, "simulated": 0.5444, "link_between_weeks": link, "without_each_week": [0.03, 0.04]}


def in_table(tmp_path, rows):
    report.table(tmp_path / "out.csv", rows, "R-1")
    with open(tmp_path / "out.csv") as f:
        return {(x["comparison"], x["row"]): x for x in csv.DictReader(f)}


@pytest.mark.parametrize("after, over, printed, words", [(0.2, 0.45, 0.2, ("more than 0.4", " (the number is withheld)")), (0.45, 0.2, 0.45, ("0.450", "")), (0.2, 0.1, 0.2, None), (None, 0.45, None, ("more than 0.4", " (the number is withheld)"))])
def test_a_row_without_the_look_over_all_days(written, lines, tmp_path, after, over, printed, words):
    """Expected, 17: one look on both sides, its link, and why the other is not there; in the closed file, the open one, the table and
    the claims. Whether the weeks hang together goes by both looks, as before."""
    zero = full("zero_days", 10, after_the_rule=look(after), over_all_days=look(over) | {"estimate": 0.0777}, link_between_weeks=max(x for x in (after, over) if x is not None))
    daily, few = full("daily_sales", 10, at=3, mean_units_a_day=UNITS), TOO_FEW.format(RUNS)
    whole = joined([daily, zero], [daily, zero], lines, {RUNS: 4})
    assert whole[1]["items_behind"] == {ZERO: 10, SALE: 10, RUNS: 4} and whole[1]["held_out"]["over_all_days"]["estimate"] == 0.0777 and whole[0]["held_out"]["mean_units_a_day"] == UNITS
    one, two = rows = report.opened(whole)
    assert two["held_out"].keys() == {"items", "verdict", "a_difference_is_there", "shown_by", "limit", "after_the_rule", "link_between_weeks", "withheld", "says"} and two["held_out"]["link_between_weeks"] == printed
    assert two["in_sample"].keys() == {"items", "verdict", "limit", "after_the_rule", "withheld"} and two["held_out"]["withheld"] == two["in_sample"]["withheld"] == {LOOK: few}
    kinds = lambda n: ", ".join(f"{n} of 200 ({kind})" for kind in ("nb", "zinb", "edges"))
    claim = ["A difference is there, and it is smaller than the limit.", SHOWED.format(kinds(9), kinds(6))]
    assert two["held_out"]["says"] == [*claim, "The difference shows after the rule.", f"The look over all days is withheld, because {few}. The verdict rests on both looks all the same."] + ([LINKED.format(*words)] if words else [])
    assert one["held_out"]["mean_units_a_day"] == {"recorded": {"after the rule": 1.3}, "simulated": {"after the rule": 1.25}} and one["held_out"]["withheld"] == {MEAN: few} and "withheld" not in one["in_sample"]
    assert one["held_out"]["says"] == [*claim, FARTHEST.format("0.041 (at most 1 unit)"), "Mean units a day after the rule: 1.30 recorded and 1.25 simulated. No limit was set for the level.",
                                       f"The mean units over all days are withheld, because {few}."]
    assert whole[1]["held_out"]["says"] == two["held_out"]["says"] and report.links_of([zero]) == {"rows_that_have_one": 1, "above_0.4": int(words is not None), "a_later_count_is_due": words is not None}
    line, claims = in_table(tmp_path, rows)["zero days", "volume group 3"], report.claims_of({**read(written, "result.json"), "rows": rows})
    assert [line[f"{side}{k}_over_all_days"] for side in ("", "in_sample_") for k in ("difference", "low", "high")] == ["withheld"] * 6 and line["difference_or_factor"] == "0.033" == claims["zero_days_volume_group_3_difference"]
    assert "withheld" not in claims.values() and not [k for k in claims if k.startswith("zero_days") and "over_all_days" in k]


DECIDES, IN_SAMPLE = "The withheld look decides this verdict.", "In-sample the withheld look decides the verdict."


@pytest.mark.parametrize("after, over, verdict, ours, theirs", [
    ((0.01, 0.02), (0.08, 0.03), "unlike", True, True), ((0.01, 0.05), (0.08, 0.03), "unlike", True, True), ((0.01, 0.02), (0.04, 0.02), "not settled", True, False),
    ((0.08, 0.03), (0.08, 0.03), "unlike", False, False), ((0.01, 0.05), (0.04, 0.02), "not settled", False, False), ((0.01, 0.02), (-0.08, 0.03), "within the limit", False, False)])
def test_a_row_says_where_the_look_that_it_withholds_decides(lines, tmp_path, after, over, verdict, ours, theirs):
    """Expected, 24 (prof-stats, event 4113): on each side for itself, in the closed file, the open one and the table. Never where both
    looks are printed, or none."""
    assert compare.judge_zero_days(after, over, 0.05)[0] == verdict
    after, over = (look(0.1) | {"estimate": d, "margin": m, "low": d - m, "high": d + m} for d, m in (after, over))
    x = full("zero_days", 10, verdict=verdict, after_the_rule=after, over_all_days=over)
    whole = joined([x], [x], lines, {RUNS: 4})
    rows = report.opened(whole)
    for r in (*whole, *rows):
        says = r["held_out"]["says"]
        assert says[says.index(f"The look over all days is withheld, because {TOO_FEW.format(RUNS)}. The verdict rests on both looks all the same.") + 1:] == [DECIDES] * ours
        assert r["in_sample"].get("says", []) == [IN_SAMPLE] * theirs
    assert rows[0]["in_sample"].keys() - {"says"} == {"items", "verdict", "limit", "after_the_rule", "withheld"}
    assert in_table(tmp_path, rows)["zero days", "volume group 3"]["says"] == " ".join([*rows[0]["held_out"]["says"], *[IN_SAMPLE] * theirs])
    for fewer in ({RUNS: 5}, {ZERO: 4}):
        said = json.dumps(joined([x], [x], lines, fewer))
        assert DECIDES not in said and IN_SAMPLE not in said


@pytest.mark.parametrize("comparison, fewer, kind", [("zero_days", {ZERO: 4}, ZERO), ("zero_days", {SALE: 4}, SALE), ("zero_days", {ZERO: 4, SALE: 4, RUNS: 4}, ZERO), ("daily_sales", {SALE: 0}, SALE), ("weekdays", {EACH: 4}, EACH),
                                                     ("high_days", {HIGH: 4}, HIGH), ("high_days", {LOW: 4}, LOW)])
def test_a_row_of_which_the_verdict_alone_is_open(written, lines, tmp_path, comparison, fewer, kind):
    """Expected, 17: no number of the row in either file that is open, in the table or among the claims, and one reason."""
    row = "FOODS_1" if comparison == "weekdays" else "volume group 3"
    x = full(comparison, 10, row=row, link_between_weeks=0.4555, verdict="unlike")
    whole = joined([x], [x], lines, fewer)
    r, why = report.opened(whole)[0], {NUMBERS: TOO_FEW.format(kind)}
    shown = {"shown_by": ["after the rule"]} if comparison == "zero_days" else {}
    assert {k: v for k, v in r["held_out"].items() if k != "says"} == {"items": 10, "verdict": "unlike", "a_difference_is_there": True, "withheld": why, **shown}
    assert r["in_sample"] == {"items": 10, "verdict": "unlike", "withheld": why} and r["counted"] == whole[0]["counted"] != {}
    says = r["held_out"]["says"]
    assert f"The numbers of this row are withheld, because {why[NUMBERS]}." in says and says[-1] == LINKED.format("more than 0.4", " (the number is withheld)") and sum("withheld, because" in s for s in says) == 1
    assert set(re.findall(r"\d+\.\d+", " ".join(says))) == {"0.4"} and ("The simulator's tail is too heavy" in " ".join(says)) == (comparison == "high_days") and says[0].startswith("In tests on simulated sales a right simulator showed")
    line, name = in_table(tmp_path, [r])[report.TITLES[comparison], row], f"{comparison}_{row.replace(' ', '_')}"
    assert {k: v for k, v in line.items() if v and k not in ("says", *report.COUNTED, "on_recorded_sales")} == {
        "comparison": report.TITLES[comparison], "row": row, "verdict": "unlike", "items": "10", "difference_or_factor": "withheld", "in_sample_verdict": "unlike", "in_sample_items": "10", "in_sample_difference_or_factor": "withheld", "count_run": "R-1"}
    claims = report.claims_of({**read(written, "result.json"), "rows": [r]})
    assert {k: v for k, v in claims.items() if k.startswith(name)} == {f"{name}_verdict": "unlike", f"{name}_in_sample_verdict": "unlike"}


def test_daily_sales_without_mean_units(lines):
    """Expected, 17: with the curve they would tell roughly how many days had a sale."""
    held = [full("daily_sales", 10, at=3), full("zero_days", 10)]
    one, two = report.opened(joined(held, held, lines, {ZERO: 4}))
    assert "mean_units_a_day" not in one["held_out"] and {"estimate", "recorded", "simulated", "curve", "limit"} <= one["held_out"].keys() and one["held_out"]["withheld"] == {MEANS: TOO_FEW.format(ZERO)}
    assert one["held_out"]["says"][-1] == "The mean units a day are withheld, because fewer than five items have a zero day outside long runs." and "Mean units a day" not in " ".join(one["held_out"]["says"])
    assert "withheld" not in one["in_sample"] and one["in_sample"]["estimate"] == 0.021 and two["held_out"]["withheld"] == two["in_sample"]["withheld"] == {NUMBERS: TOO_FEW.format(ZERO)}


def having(record, side, high) -> set:
    """Day by day, from the definitions' words: (a kind of day, an item-store that has one), for the days that count on this side."""
    found, first = set(), record.y.shape[1] - WINDOW
    for j, d in zip(*np.nonzero(record.listed[:, first:] & side.inside[:, first:]), strict=True):
        units, out = record.y[j, first + d], record.suspect[j, first + d]
        found.add((SALE if units else RUNS if out else ZERO, j))
        if units and not record.event[d]:
            found.add((DAYS[record.weekday[d]], j))
        if not out:
            found.add((HIGH if units > high[j, d] else LOW, j))
    return found


KEPT, ALL, ANY = "a day outside long runs", "a day", "a day without a sale"
PARTS = {ANY: (ZERO, RUNS), KEPT: (HIGH, LOW), ALL: (HIGH, LOW, RUNS)}


def items_with(found, record, kind, mine) -> int:
    """How many items of these item-stores have a day of this kind; of the weekdays the one that fewest have."""
    if kind == EACH:
        return min(items_with(found, record, day, mine) for day in DAYS)
    return len({int(record.item[j]) for j in mine if any((part, j) in found for part in PARTS.get(kind, (kind,)))})


def behind_by_hand(record, side, groups) -> dict:
    found = having(record, side, compare.Pair(record, side).high)
    return {(name, row): {kind: items_with(found, record, kind, mine) for kind in KINDS[name]} for name in groups for row, mine in groups[name].items()}


def test_the_items_behind_each_row_by_hand(apart, written):
    """Expected, 17: how many items have a day of each kind that a row's recorded numbers count. The closed file has them, the open
    ones have none. Then the same with a few days in a thousand, because with all days nearly every item has a day of every kind. In
    these two samples each wrong way of counting that the breaks try gives another number."""
    record, _, ours, _, groups, _ = apart
    want = behind_by_hand(record, ours, groups)
    assert report.items_behind(compare.Pair(record, ours), groups) == want == {(r["comparison"], r["row"]): r["items_behind"] for r in read(written, CLOSED)["rows"]}
    for share in (0.007, 0.003):
        few = replace(ours, inside=ours.inside & (np.random.default_rng(3).random(ours.inside.shape) < share))
        assert report.items_behind(compare.Pair(record, few), groups) == behind_by_hand(record, few, groups)
    assert [want["zero_days", g] for g in FIVE] == [{ZERO: 10, SALE: 10, RUNS: n} for n in (3, 5, 8, 8, 9)] and [want["weekdays", f"FOODS_{d}"] for d in (1, 2, 3)] == [{EACH: n} for n in (17, 17, 16)]
    assert all(want["high_days", g] == {HIGH: 10, LOW: 10} and want["daily_sales", g] == {SALE: 10} for g in FIVE)
    assert read(written, CLOSED)["items_that_lose_days_to_their_price"] == 1  # expected, 22
    closed = {(r["comparison"], r["row"]): r for r in read(written, CLOSED)["rows"]}
    for name, what in (("zero_days", LOOK), ("daily_sales", MEAN)):
        assert [closed[name, g]["held_out"]["withheld"] for g in FIVE] == [{what: TOO_FEW.format(RUNS)}, {what: ANOTHER}, {}, {}, {}]


# ---------------------------------------------------------------- 5: what is open, in the files
def test_what_is_open(written):
    """Section 5: these five files. No item by name, nothing that the closed rows hold, no number of days of the report's own, and
    nothing that the program printed."""
    open_files = [f for f in written.rglob("*") if f.is_file() and "blobs" not in f.parts]
    assert {str(f.relative_to(written)) for f in open_files} == {"result.json", "claims.json", "tables/exploratory_realism.csv", "tables/exploratory_verdicts.csv", "figures/exploratory_realism.pdf"}
    for f in open_files:  # the lab's own check before a push, on each file as M5's would be marked. It stops a PDF by its type, and the lead looks at it
        assert itemcheck.why(f"results/R-1/{f.relative_to(written)}", f.read_bytes().replace(b"simulated", b"fitted-M5")) == ("a packed file, which cannot be read" if f.suffix == ".pdf" else None)
    text = "\n".join(f.read_text() for f in open_files)
    assert not re.search(r"FOODS_\d_\d{3}", text)
    for name in ("without_each_week", "printed_at", "margin_by_item", "leaves_out", "items_behind", "items_that_lose_days"):
        assert name in (written / CLOSED).read_text() and name not in text
    result = read(written, "result.json")
    of_t24 = result.pop("what_the_fit_had_already_shown_on_these_days")
    assert str(of_t24["holdout_checks"]["days"]) not in json.dumps(result)
    assert result["selection_fit"] == "made again from the same days; its number of scored days and its score are those of T2.4's run"
    assert result["data_origin"] == "simulated" and "simulated sales" in result["note"]
    assert result["definitions"]["commit"] == "c0ffee" and result["definitions"]["fixed_before_the_first_fit"] and "c0ffee" in result["caption"] and "xploratory" in result["caption"]
    assert result["bounds_on_k"] == {"the fitting code": [0.01, 1e6], "storegym": [0.01, 1e6]} and result["cap_on_the_price_lift"] == 8.0


def test_the_program_prints_nothing(tmp_path, monkeypatch, capfd):
    """The log is public too."""
    monkeypatch.setattr(compare, "RESAMPLES", 200)
    compare.draws.cache_clear()
    inputs = report_inputs(False)
    capfd.readouterr()  # made on their first use, and that prints
    call_report(monkeypatch, tmp_path / "out", inputs)
    compare.draws.cache_clear()
    assert capfd.readouterr() == ("", "")


def test_the_counts_of_verdicts_are_over_all_rows(written):
    """Also over those that are not printed (event 3533, point 2), and so are their claims."""
    for folder in (written, reported(False)):
        result, rows = read(folder, "result.json"), read(folder, CLOSED)["rows"]
        for side, words in (("held_out", ("unlike", "within the limit", "not settled", "no result")), ("in_sample", ("unlike", "no flag (in-sample)", "no result"))):
            counts = {v: sum((r[side]["verdict"] or "no result") == v for r in rows) for v in words}
            assert result["verdicts"][side] == counts and sum(counts.values()) == 21
            closed = [full["held_out" if side == "held_out" else side] for r, full in zip(result["rows"], rows, strict=True) if "not_printed" in r[side]]
            assert result["not_printed"][side] == {"rows": len(closed), "unlike": sum(x["verdict"] == "unlike" for x in closed)}
        ours = result["verdicts"]["held_out"]
        assert (result["metrics"]["unlike"], result["metrics"]["comparisons"]) == (ours["unlike"], 21 - ours["no result"])
        listed = {(x["side"], x["verdict"]): int(x["rows"]) for x in table(folder, "exploratory_verdicts")}
        assert listed["held_out", "unlike"] == ours["unlike"] and listed["held_out", "not printed"] == result["not_printed"]["held_out"]["rows"]


def test_at_the_real_thresholds_a_set_of_25_items_prints_no_row_by_volume_group():
    """Five items stand in each volume group there: every such row is worked out and none is printed. Its weekday rows have eight
    and nine items and are (5). The closed rows count in the numbers of verdicts and of links, and are named nowhere with an answer."""
    folder = reported(False)
    result, closed = read(folder, "result.json"), read(folder, CLOSED)["rows"]
    for r, whole in zip(result["rows"], closed, strict=True):
        if r["comparison"] in ("daily_sales", "zero_days", "high_days"):
            assert r["held_out"] == r["in_sample"] == {"items": 5, "not_printed": FEWER} and r["counted"] == {} and whole["held_out"]["verdict"] and "says" in whole["held_out"]
        elif r["comparison"] == "weekdays":
            assert r["held_out"]["items"] in (8, 9) and r["held_out"]["verdict"] == whole["held_out"]["verdict"] and floats(r["held_out"])
    links = [x["held_out"]["link_between_weeks"] for x in closed if x["held_out"].get("link_between_weeks") is not None]
    assert len(links) == 18 and result["links_between_weeks"] == {"rows_that_have_one": 18, "above_0.4": sum(x > 0.4 for x in links), "a_later_count_is_due": sum(x > 0.4 for x in links) >= 5}
    said = json.dumps([v for k, v in result.items() if k not in ("rows", "counted")]) + json.dumps(read(folder, "claims.json"))
    assert not re.search(r"volume group \d|volume_group_\d", said)
    line = next(x for x in table(folder) if (x["comparison"], x["row"]) == ("zero days", "volume group 2"))
    assert {k: v for k, v in line.items() if v} == {"comparison": "zero days", "row": "volume group 2", "verdict": "not printed", "items": "5", "in_sample_verdict": "not printed", "in_sample_items": "5",
                                                    "says": "Not printed: fewer than ten items.", "count_run": COUNT_RUN}


# ---------------------------------------------------------------- 5: nothing by subtraction
# By comparison and by the place of an open number that comes from recorded sales: the kind of day that it counts, the other kind,
# which it gives away too, what it measures, and over which days. None: a limit that was set beforehand
ROW = ("estimate", "low", "high", "farthest", "recorded", "simulated", "link_between_weeks", "curve")
PLACES = {
    "daily_sales": {**dict.fromkeys(ROW, (SALE, SALE, "units", SALE)), "limit": None, "after the rule": (SALE, SALE, "units", KEPT), "over all days": (SALE, SALE, "units", ALL)},
    "zero_days": {**dict.fromkeys(("after_the_rule", "limit", "link_between_weeks"), (ZERO, SALE, "days without a sale", KEPT)), "over_all_days": (ANY, SALE, "days without a sale", ALL), "share_in_long_runs": (RUNS, KEPT, "days in long runs", ALL)},
    "weekdays": {**dict.fromkeys(ROW, (EACH, EACH, "a weekday's units", KEPT)), "limit": None},
    "high_days": dict.fromkeys((*ROW, "limit"), (HIGH, LOW, "high days", KEPT))}
BETWEEN = {frozenset((SALE, KEPT)): ZERO, frozenset((KEPT, ALL)): RUNS, frozenset((SALE, ALL)): ANY}  # what lies between two sets of days


def places(x, at=()) -> list[tuple]:
    """Where the numbers with a decimal point stand in one open side of a row."""
    if isinstance(x, dict | list):
        return [p for k, v in (x.items() if isinstance(x, dict) else ((None, v) for v in x)) for p in places(v, at if k is None else (*at, k))]
    return [at] if isinstance(x, float) else []


def attacked(rows, record, held, ours, groups, scored) -> list[str]:
    """Expected, 17 and 22. What the open rows give, by the arithmetic that anybody can do who knows how many days count, and with T2.4's open
    number of scored days (`scored`), held against the recorded days one by one. It stops at a number that rests on days of fewer than
    five items. Returned are the volume groups whose days in long runs it could work out."""
    window, by, e = slice(-WINDOW, None), {(r["comparison"], r["row"]): r for r in rows}, 5e-4  # e: half of the last digit of a share
    found, runs = having(record, ours, compare.Pair(record, ours).high), record.suspect[:, window]
    counts, wider = (record.listed[:, window] & side.inside[:, window] for side in (ours, held))
    items = lambda kind, name, row: items_with(found, record, kind, groups[name][row])

    open_ones, told, truth = [], 0.0, 0
    for g in FIVE:  # the days in long runs, by each way that leads there: at least and at most what share of the group's days
        zero, daily = by["zero_days", g], by["daily_sales", g]["held_out"]
        ways, days = [], counts[groups["zero_days"][g]]
        for x in (zero["held_out"], zero["in_sample"]):
            if "share_in_long_runs" in x:
                share = x["share_in_long_runs"]["recorded"]
                ways.append((share - e, share + e))
            if "over_all_days" in x and "after_the_rule" in x:
                (a, b), of = (x[k]["recorded"] for k in ("after_the_rule", "over_all_days")), lambda a, b: (b - a) / (1 - a)
                ways.append((of(a + e, b - e), of(a - e, b + e)))
        units = daily.get("mean_units_a_day", {}).get("recorded", {})
        if len(units) == 2:
            a, b, of = units["after the rule"], units["over all days"], lambda a, b: 1 - b / a
            ways.append((of(a - 10 * e, b + 10 * e), of(a + 10 * e, b - 10 * e)))
        if ways:
            low, high, true = days.sum() * max(low for low, _ in ways), days.sum() * min(high for _, high in ways), int((days & runs[groups["zero_days"][g]]).sum())
            assert low <= true <= high, f"{g}: the arithmetic is wrong, {low} to {high} and not {true}"
            assert items(RUNS, "zero_days", g) >= 5, f"{g}: {days.sum() * sum(ways[0]) / 2:.0f} days in long runs, from {items(RUNS, 'zero_days', g)} items"
            open_ones.append(g)
            told, truth = told + (low + high) / 2, truth + true
    rest, everyone = [g for g in FIVE if g not in open_ones], np.concatenate(list(groups["zero_days"].values()))
    left = int(wider[everyone].sum()) - scored  # all days in long runs
    assert left == (wider & runs)[everyone].sum() and abs(told - truth) <= counts.sum() * e
    if rest:
        n, few = (sum(items(kind, "zero_days", g) for g in rest) for kind in (ALL, RUNS))
        assert n >= 10 and few >= 5, f"{', '.join(rest)}: {left - told:.0f} days in long runs, from {few} of {n} items"

    for r in rows:
        name, row, needs, over = r["comparison"], r["row"], set(), {}
        if name == "prices":  # ten items with a price move stand behind each of its open rows
            continue
        for at in (at for side in ("held_out", "in_sample") for at in places(r[side])):
            of = PLACES[name][at[-1] if at[0] == "mean_units_a_day" else at[0]]  # a number in a new place stops here
            if of:
                needs |= {of[0], of[1]}
                over.setdefault(of[2], set()).add(of[3])
        needs |= {BETWEEN[frozenset(two)] for days in over.values() for two in combinations(days, 2)}
        for kind in sorted(needs):
            assert items(kind, name, row) >= 5, f"{name}, {row}: {items(kind, name, row)} items have {kind}"
        if name == "daily_sales" and "curve" in r["held_out"]:
            mine, ends = groups[name][row], [0, *r["held_out"]["curve"]["x"], math.inf]
            y = (record.y[:, window] * counts)[mine]
            for a, b in pairwise(ends):
                n = len(set(record.item[mine][((a < y) & (y <= b)).any(axis=1)].tolist()))
                assert n >= 5, f"{name}, {row}: {n} items between {a} and {b} units"
        own = [abs(v) * times for v in floats({k: v for k, v in r["held_out"].items() if k != "says"}) for times in (1, 100)]
        for number in re.findall(r"\d+\.\d+", " ".join(r["held_out"].get("says", []))):  # a sentence has no number that its row does not have
            assert number == "0.4" or any(abs(float(number) - v) <= 0.5 * 10 ** -len(number.split(".")[1]) + 1e-9 for v in own), f"{name}, {row}: {number} stands in a sentence only"
    if not rest:  # nothing else is missing among the scored days, of all days of the window, but those that an item loses to its price
        lost = ~np.where(runs, counts, wider)[everyone]
        days, n = lost.size - scored - told, len(set(record.item[everyone][lost.any(axis=1)].tolist()))
        assert abs(days - lost.sum()) <= counts.sum() * e and (n >= 5 or n == 0), f"{days:.0f} days lost to the price, from {n} items"
    return open_ones


def test_nothing_comes_out_by_subtraction(written, run, apart, lines):
    """Expected, 10, 17 and 22. An attack with the open files alone, on a set in which one item costs a quarter more for good from the
    window's second price week on and the best seller sells five times as much. What an open number rests on, and what two of them
    give together, is asked of the recorded days: never of fewer than five items. In that set no share has fewer than ten behind it,
    so the same attack also meets a record in which four items have a high day."""
    result = read(written, "result.json")
    record, held, ours, _, groups, _ = apart
    lost = record.listed[:, -WINDOW:] & held.side.inside[:, -WINDOW:] & ~ours.inside[:, -WINDOW:]
    assert {run.items[i] for i in record.item[lost.any(axis=1)]} == {run.dearer} and lost.sum() > 300  # so there is something to find
    y, group = record.y[:, -WINDOW:] * (record.listed[:, -WINDOW:] & ours.inside[:, -WINDOW:]), np.repeat([x["volume_group"] for x in run.skus], 6)
    behind = lambda g, low, high: len(set(record.item[(group == g) & ((low < y) & (y <= high)).any(axis=1)]))
    best = record.item == run.items.index(run.best)
    assert behind(1, y[(group == 1) & ~best].max(), math.inf) == 1 and (y[best] > 2 * y[(group == 1) & ~best].max()).any()  # it has the top of its curve for itself

    assert attacked(result["rows"], record, held.side, ours, groups, result["what_the_fit_had_already_shown_on_these_days"]["holdout_checks"]["days"]) == FIVE[2:]
    curves = [r["held_out"]["curve"] for r in result["rows"] if r["comparison"] == "daily_sales"]
    assert all(len(c["x"]) == len(c["recorded"]) == len(c["simulated"]) > 4 for c in curves) and sum(1 + len(c["x"]) for c in curves) > 60
    for r, curve in zip((r for r in result["rows"] if r["comparison"] == "daily_sales"), curves, strict=True):
        for side in ("held_out", "in_sample"):  # the two shares of a row are no further point of the curve
            assert "recorded" not in r[side] or r[side]["recorded"] == curve["recorded"][curve["x"].index(r[side]["at"])]

    twice = 0
    for r in result["rows"]:  # a recorded figure is one number, whichever side it stands on
        a, b = r["held_out"], r["in_sample"]
        if r["comparison"] == "prices":
            assert not floats(b)
            continue
        for x, y_ in ((a, b), *((a[k], b[k]) for k in ("after_the_rule", "over_all_days") if k in a)):
            if x.get("at") == y_.get("at"):
                assert x.get("recorded") == y_.get("recorded")
                twice += "recorded" in x
        assert a["limit"] == b["limit"] and "recorded" not in b.get("curve", {}) and not {"mean_units_a_day", "share_in_long_runs"} & b.keys()
    assert twice >= 10

    everything = "\n".join(f.read_text() for f in written.rglob("*") if f.is_file() and "blobs" not in f.parts)
    assert "That takes days from fewer than ten items." in everything
    counted = record.listed[:, -WINDOW:] & ours.inside[:, -WINDOW:]
    numbers = {int(x) for x in re.findall(r"(?<![\w.-])\d+(?![\w.])", everything)}
    for days in (counted, counted & ~record.suspect[:, -WINDOW:], lost, lost & ~record.suspect[:, -WINDOW:]):
        assert not ({int(days.sum()), *(int(days[group == g].sum()) for g in range(1, 6))} - {0}) & numbers

    four = with_days(apart, HIGH, 4)
    assert attacked(report.opened(rows_of(four, held.side, ours, groups, lines)), four, held.side, ours, groups, scored_days(four, held)) == FIVE[1:]


def scored_days(record, held) -> int:
    """T2.4's open number, for this record."""
    return int((record.listed & held.side.inside & ~record.suspect)[:, -WINDOW:].sum())


def test_the_items_are_counted_on_the_days_that_both_sides_have(apart, tmp_path, monkeypatch):
    """1.4, and expected, 22. The numbers of this set would not show it: the item that loses days there keeps some of each kind, and one
    item loses days whichever side is asked."""
    class Asked(Exception):
        pass

    def asked(*given):
        raise Asked(*given)

    record, held, ours, *_ = apart
    monkeypatch.setattr(report, "items_behind", lambda pair, groups: pair)
    monkeypatch.setattr(report, "items_that_lose_days", lambda *given: given)
    monkeypatch.setattr(report, "joined", asked)
    with pytest.raises(Asked) as given:
        call_report(monkeypatch, tmp_path / "out")
    *_, pair, (same, theirs, both) = given.value.args
    right, wide = (compare.Pair(record, side).on for side in (ours, held.side))
    assert np.array_equal(pair.on, right) and (right != wide).any() and np.array_equal(same.suspect, record.suspect)
    assert np.array_equal(theirs.inside, held.side.inside) and np.array_equal(both.inside, ours.inside)


@pytest.mark.parametrize("listed, theirs, worlds, in_a_run, otherwise", [(False, True, True, 1, 1), (True, False, True, 1, 1), (True, True, False, 1, 0), (True, True, True, 0, 0)])
def test_which_days_an_item_loses_to_its_price(listed, theirs, worlds, in_a_run, otherwise):
    """Expected, 22, the first table: two item-stores of one item and one of another, on two days before the window and two in it."""
    def losing(day, run):
        at = lambda usual, v: np.array([[v if d == day else usual for d in range(4)]] * 2 + [[usual] * 4])
        record = SimpleNamespace(week=np.zeros(2, dtype=int), item=np.array([0, 0, 1]), listed=at(True, listed), suspect=at(False, run))
        return report.items_that_lose_days(record, SimpleNamespace(inside=at(True, theirs)), SimpleNamespace(inside=at(True, theirs and worlds)))
    assert [losing(day, run) for day in (2, 3) for run in (True, False)] == [in_a_run, otherwise] * 2
    assert [losing(day, run) for day in (0, 1) for run in (True, False)] == [0] * 4


@pytest.mark.parametrize("more", [0, 3, 4])
def test_the_days_that_fewer_than_five_items_lose_cannot_be_worked_out(run, apart, lines, more):
    """Expected, 22: every item has a long run, the dearer one loses days to its price, and so do `more` others, each a day without a
    price. Unless there are five of them, one group withholds its look, and without that the attack finds their days."""
    _, held, ours, _, groups, _ = apart
    record = with_days(apart, RUNS, 10)
    others, listed = [i for i in range(len(run.items)) if run.items[i] != run.dearer][:more], record.listed.copy()
    listed[[6 * i + 1 for i in others], -1] = False
    record, enough = replace(record, listed=listed), more == 4
    assert report.items_that_lose_days(record, held.side, ours) == 1 + more
    rows, scored = report.opened(rows_of(record, held.side, ours, groups, lines)), scored_days(record, held)
    assert attacked(rows, record, held.side, ours, groups, scored) == (FIVE if enough else FIVE[1:])
    assert ["over_all_days" in r["held_out"] for r in rows if r["comparison"] == "zero_days"] == [enough, True, True, True, True]
    assert (f"The look over all days is withheld, because {LOST}. The verdict rests on both looks all the same." in json.dumps(rows, ensure_ascii=False)) == (not enough)
    if not enough:
        with pytest.raises(AssertionError, match=rf"^\d+ days lost to the price, from {1 + more} items"):
            attacked(report.opened(rows_of(record, held.side, ours, groups, lines, losing=5)), record, held.side, ours, groups, scored)


def with_days(apart, kind, n):
    """The run's record, changed so that exactly n items of volume group 3, or of FOODS_1 for the weekdays, have a day of this kind that
    counts. Before that every item of every group is given a long run, so that a group is short of days only where this makes it so."""
    record, _, ours, _, groups, _ = apart
    y, suspect, high = record.y.copy(), record.suspect.copy(), compare.Pair(record, ours).high.astype(record.y.dtype)
    now, out = y[:, -WINDOW:], suspect[:, -WINDOW:]
    now[::6, :3], out[::6, :3] = 0, True  # at each item's first store
    mine = groups["weekdays"]["FOODS_1"] if kind == EACH else groups["zero_days"][FIVE[2]]
    others = np.isin(record.item, sorted(set(record.item[mine].tolist()))[n:])
    if kind == EACH:
        now[np.ix_(others, record.weekday == 6)] = 0
    elif kind == RUNS:
        now[others & out.any(axis=1)] = np.maximum(now[others & out.any(axis=1)], out[others & out.any(axis=1)])
        out[others] = False
    else:
        now[others] = {ZERO: np.where(out, 0, np.maximum(now, 1)), SALE: 0 * now, HIGH: np.minimum(now, high), LOW: np.where(out, 0, high + 1)}[kind][others]
    return replace(record, y=y, suspect=suspect)


def rows_of(record, held, ours, groups, lines, behind=None, losing=None):
    """The closed rows of this record on the held-out side, which stands for the in-sample one too. 200 resamples are enough for what is
    asked here, since none of it is an interval. behind, losing: report.items_behind()'s and items_that_lose_days()'s, or what is said
    instead of them."""
    rng = lambda n: np.random.default_rng(1).multinomial(n, [1 / n] * n, size=200).astype(float)
    groups = {name: of for name, of in groups.items() if name != "prices"}
    found = compare.compare(record, ours, groups, compare.Draws(rng(record.week[-1] + 1), rng))
    return report.joined(found, found, lines, behind or report.items_behind(compare.Pair(record, ours), groups), losing or report.items_that_lose_days(record, held, ours))


THIRD = "volume group 3"
SHORT = {  # expected, 17: what is withheld where four items have such a day. The first group is the one that goes for the third's sake
    RUNS: {("zero_days", THIRD): {LOOK: TOO_FEW.format(RUNS)}, ("daily_sales", THIRD): {MEAN: TOO_FEW.format(RUNS)}, ("zero_days", FIVE[0]): {LOOK: ANOTHER}, ("daily_sales", FIVE[0]): {MEAN: ANOTHER}},
    ZERO: {("zero_days", THIRD): {NUMBERS: TOO_FEW.format(ZERO)}, ("daily_sales", THIRD): {MEANS: TOO_FEW.format(ZERO)}},
    SALE: {("zero_days", THIRD): {NUMBERS: TOO_FEW.format(SALE)}, ("daily_sales", THIRD): {NUMBERS: TOO_FEW.format(SALE)}, ("high_days", THIRD): {NUMBERS: TOO_FEW.format(HIGH)}},
    HIGH: {("high_days", THIRD): {NUMBERS: TOO_FEW.format(HIGH)}},
    LOW: {("high_days", THIRD): {NUMBERS: TOO_FEW.format(LOW)}, ("zero_days", THIRD): {NUMBERS: TOO_FEW.format(ZERO)}, ("daily_sales", THIRD): {MEANS: TOO_FEW.format(ZERO)}},
    EACH: {("weekdays", "FOODS_1"): {NUMBERS: TOO_FEW.format(EACH)}}}


@pytest.mark.parametrize("n", [5, 4])
@pytest.mark.parametrize("kind", SHORT)
def test_a_number_that_rests_on_days_of_four_items_is_withheld(apart, lines, kind, n):
    """Expected, 17: with five items the row's numbers stand, with four they do not, and the attack finds none of them either way. One
    item loses days to its price, so one group withholds a look for that where all five would print both (expected, 22)."""
    _, held, ours, _, groups, _ = apart
    record = with_days(apart, kind, n)
    whole = rows_of(record, held.side, ours, groups, lines)
    assert next(r for r in whole if (r["comparison"], r["row"]) == next(iter(SHORT[kind])))["items_behind"][kind] == n
    gone = SHORT[kind] if n == 4 else {}
    if not any(name == "zero_days" for name, _ in gone):
        g = THIRD if kind == RUNS else FIVE[0]
        gone = gone | {("zero_days", g): {LOOK: LOST}, ("daily_sales", g): {MEAN: LOST}}
    assert {(r["comparison"], r["row"]): r["held_out"]["withheld"] for r in whole if r["held_out"]["withheld"]} == gone
    rows, scored = report.opened(whole), scored_days(record, held)
    for r in rows:
        assert bool(floats(r["held_out"])) == bool(floats(r["in_sample"])) == (NUMBERS not in gone.get((r["comparison"], r["row"]), {}))
    closed_ways = {row for name, row in gone if name == "zero_days"}
    assert attacked(rows, record, held.side, ours, groups, scored) == [g for g in FIVE if g not in closed_ways]


@pytest.mark.parametrize("kind", SHORT)
def test_the_attack_finds_what_is_not_withheld(apart, lines, kind):
    """The same records, opened as if ten items had each kind of day and five lost days to their price: the attack stops at the four."""
    _, held, ours, _, groups, _ = apart
    record = with_days(apart, kind, 4)
    whole = rows_of(record, held.side, ours, groups, lines, {(name, row): dict.fromkeys(KINDS[name], 10) for name, of in groups.items() for row in of}, 5)
    with pytest.raises(AssertionError, match=r"(from|:) 4 items"):
        attacked(report.opened(whole), record, held.side, ours, groups, scored_days(record, held))


def test_what_the_attack_found_before_these_numbers_were_withheld(written, apart):
    """The auditor's first finding of round 2 (event 3808), on the written files: 54 days in the first group, where 56 days of three
    items are the truth. And if that group alone is withheld, T2.4's number of scored days gives it back."""
    record, held, ours, _, groups, _ = apart
    scored = read(written, "result.json")["what_the_fit_had_already_shown_on_these_days"]["holdout_checks"]["days"]

    def opened(*keep):
        return report.opened([{**r, **{side: {**r[side], "withheld": r[side]["withheld"] if r["row"] in keep else {}} for side in ("held_out", "in_sample")}} for r in read(written, CLOSED)["rows"]])
    with pytest.raises(AssertionError, match="^volume group 1: 54 days in long runs, from 3 items"):
        attacked(opened(), record, held.side, ours, groups, scored)
    with pytest.raises(AssertionError, match=r"^volume group 1: \d+ days in long runs, from 3 of 10 items"):
        attacked(opened(FIVE[0]), record, held.side, ours, groups, scored)
    assert attacked(opened(*FIVE[:2]), record, held.side, ours, groups, scored) == FIVE[2:]


def test_a_closed_group_of_nine_items_cannot_be_found_from_the_others(apart, lines):
    """Expected, 17: with nine items in the first group no row of it is open, and the second gives up its look over all days."""
    record, held, ours, _, groups, _ = apart
    record = with_days(apart, RUNS, 10)
    nine = {name: {row: mine[6:] if row == FIVE[0] else mine for row, mine in of.items()} for name, of in groups.items()}
    whole, everyone = rows_of(record, held.side, ours, nine, lines), np.concatenate(list(nine["zero_days"].values()))
    scored = int((record.listed & held.side.inside & ~record.suspect)[everyone, -WINDOW:].sum())
    assert {(r["comparison"], r["row"]): r["held_out"]["withheld"] for r in whole if r["held_out"]["withheld"]} == {("zero_days", FIVE[1]): {LOOK: ANOTHER}, ("daily_sales", FIVE[1]): {MEAN: ANOTHER}}
    assert attacked(report.opened(whole), record, held.side, ours, nine, scored) == FIVE[2:]
    for r in whole:
        r["held_out"]["withheld"] = r["in_sample"]["withheld"] = {}
    with pytest.raises(AssertionError, match=r"^volume group 1: \d+ days in long runs, from 9 of 9 items"):
        attacked(report.opened(whole), record, held.side, ours, nine, scored)


@pytest.mark.parametrize("change", [lambda x: x["curve"]["recorded"].__setitem__(1, 0.4711), lambda x: x["mean_units_a_day"]["recorded"].update({"after the rule": 1.4711}), lambda x: x["curve"].update(printed_at=[1]),
                                    lambda x: x.update(items=11)])
def test_two_recorded_sides_stop_the_program(change):
    """1.4 and 5: named by the row, and without a value."""
    assert report.one_recorded_side([full("daily_sales", 10)], [full("daily_sales", 10, at=5, estimate=0.3)]) is None  # where the largest gap lies is each side's own
    other = full("daily_sales", 10)
    change(other)
    with pytest.raises(sides.Refused) as stop:
        report.one_recorded_side([full("daily_sales", 10)], [other])
    assert str(stop.value) == "daily sales, volume group 3: the recorded sales or the limit are not the same on both sides"


@pytest.mark.parametrize("comparison, where", [("zero_days", "after_the_rule"), ("zero_days", "over_all_days"), ("zero_days", "share_in_long_runs"), ("weekdays", "curve"), ("high_days", None)])
def test_in_every_comparison_but_the_prices(comparison, where):
    for key in ("recorded", "limit"):
        other = json.loads(json.dumps(full(comparison, 10)))
        at = other[where] if where and key == "recorded" else other
        at[key] = [0.5] * 7 if where == "curve" and key == "recorded" else 0.4711
        with pytest.raises(sides.Refused, match="not the same on both sides"):
            report.one_recorded_side([full(comparison, 10)], [other])
    assert report.one_recorded_side([full("prices", 12, 11)], [full("prices", 13, 12, estimate=0.7)]) is None  # its rows have other items on each side


# ---------------------------------------------------------------- the sentences
def test_the_opening_sentences():
    """Expected, 13, word for word (event 3132, point 6; event 3156, point 8; event 3533, point 2)."""
    row = lambda c, name, v, items=12, why=None, moves=None: {"comparison": c, "row": name, "held_out": {"verdict": v, "items": items} | ({"why_none": why} if why else {}) | ({"items_with_a_move": moves} if moves else {})}
    made = [row("daily_sales", "volume group 1", "unlike"), row("zero_days", "volume group 5", "unlike", 9), row("weekdays", "FOODS_1", "within the limit"), row("weekdays", "FOODS_2", "not settled"),
            row("prices", "set at the high edge", None, 3, "fewer than five items"), row("prices", "drawn from the data", None, 8, "the fit has no finite answer", 6)]
    first = ("On held-out days the simulated demand is unlike the recorded sales in 2 of 4 comparisons: daily sales, volume group 1. In 1 the difference is within a limit set beforehand, and in 1 that is not settled. "
             "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared.")
    assert report.opening(made, "The days.") == [
        first, "The days.", "Of the 6 comparisons set beforehand, 2 have no result: price response, set at the high edge (fewer than five items). That says nothing for or against the simulator.",
        "2 of the 6 rows are not printed, because fewer than ten items stand behind them. The numbers above count them. 1 of them is unlike the data.", SAME_COUNTS]
    assert report.opening(made[2:4], "The days.") == [
        ("On held-out days the simulated demand is unlike the recorded sales in 0 of 2 comparisons. In 1 the difference is within a limit set beforehand, and in 1 that is not settled. "
         "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared."), "The days.", SAME_COUNTS]  # event 3366, point 2
    hidden = lambda *verdicts: report.opening([row("zero_days", f"volume group {n}", v, 6) for n, v in enumerate(verdicts, 1)] + [row("weekdays", "FOODS_1", "unlike")], "The days.")
    assert hidden("not settled")[2] == "1 of the 2 rows is not printed, because fewer than ten items stand behind it. The numbers above count it. It is not unlike the data."
    assert hidden("unlike")[2].endswith("The numbers above count it. It is unlike the data.") and hidden("unlike")[0].startswith("On held-out days the simulated demand is unlike the recorded sales in 2 of 2 comparisons: weekday pattern, FOODS_1. ")
    assert hidden("not settled", "within the limit")[2].endswith("The numbers above count them. None of them is unlike the data.") and hidden("unlike", "unlike")[2].endswith("2 of them are unlike the data.")
    alone = report.opening([row("prices", "drawn from the data", None, 8, "the fit has no finite answer", 6), row("weekdays", "FOODS_1", "unlike")], "The days.")
    assert alone[2] == "Of the 2 comparisons set beforehand, 1 has no result. That says nothing for or against the simulator."


@pytest.mark.parametrize("items, share, other, words", [
    (0, 0.0, [], "none of the items."),
    (3, 0.004, ["unlike", "not settled"], "fewer than ten items. With those days 2 of the 21 rows would have another verdict, and 1 of these would be unlike."),
    (12, 0.0134, ["not settled"], "12 items, 1.3 percent of the days that would otherwise count. With those days 1 of the 21 rows would have another verdict, and none of these would be unlike."),
    (10, 0.0134, [None], "10 items, 1.3 percent of the days that would otherwise count. With those days 1 of the 21 rows would have another verdict, and none of these would be unlike."),
    (9, 0.0134, [], "fewer than ten items. With those days no row would have another verdict.")])
def test_what_the_days_left_out_do(items, share, other, words):
    """Expected, 7. A row with a result on one set of days only counts as another verdict."""
    ours = [{"verdict": "within the limit"}] * 21
    wider = [{"verdict": v} for v in other] + ours[len(other):]
    assert report.days_left_out(items, share, ours, wider) == ("Days at a price outside 0.50 to 1.20 of the list price that the worlds hold are not among these days. That takes days from " + words)


def test_the_days_left_out_in_the_whole_report(written, made_again):
    """The two counts, from the three tables made again. Nothing else of the wider days is open (event 3592, point 5)."""
    ours, _, wider = made_again
    other = [w["verdict"] for x, w in zip(ours, wider, strict=True) if x["verdict"] != w["verdict"]]
    said = read(written, "result.json")["opens_with"][1]
    assert said == report.days_left_out(1, 0.0, ours, wider)
    assert (f"With those days {len(other)} of the 21 rows would have another verdict, and {other.count('unlike') or 'none'} of these would be unlike." if other else "With those days no row would have another verdict.") in said
    assert "those days" not in (written / "claims.json").read_text() + "".join(f.read_text() for f in (written / "tables").iterdir())


def held(verdict, there=False, **more):
    return {"verdict": verdict, "a_difference_is_there": there, "withheld": {}, "items": 10, "estimate": 0.02, "margin": 0.01, "low": 0.01, "high": 0.03, "limit": 0.05, **more}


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


def zero_days(verdict, shown_by, over_all):
    return {"verdict": verdict, "a_difference_is_there": bool(shown_by), "shown_by": shown_by, "withheld": {}, "items": 10, "limit": 0.05, "share_in_long_runs": {"recorded": 0.0712, "simulated": 0.0301},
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


# ---------------------------------------------------------------- 1.5: the interval
@pytest.mark.parametrize("link, words", [(0.471, "0.471"), (0.4004, "0.4004"), (0.4, None), (0.1, None), (None, None)])
def test_a_row_whose_weeks_hang_together_says_so_last(lines, link, words):
    """Expected, 9."""
    x = full("weekdays", 8, row="FOODS_1", link_between_weeks=link)
    says = joined([x], [x], lines)[0]["held_out"]["says"]
    assert (says[-1] == LINKED.format(words, "")) if words else not any("hang together" in s for s in says)


@pytest.mark.parametrize("above, have, due", [(4, 18, False), (5, 18, True), (4, 16, False), (5, 16, True), (0, 18, False)])
def test_when_a_later_count_is_due(above, have, due):
    """D-0374: in more than a quarter of the rows that have a link. A row with fewer than five items has no result and is not among
    them, and neither is a price row (event 3596)."""
    rows = [{"verdict": "unlike", "link_between_weeks": 0.41 if n < above else 0.4} for n in range(have)]
    rows += [{"items": 3, "verdict": None, "why_none": "fewer than five items"}, {"verdict": "unlike"}, {"verdict": "unlike", "link_between_weeks": None}]
    found = report.links_of(rows)
    assert found == {"rows_that_have_one": have, "above_0.4": above, "a_later_count_is_due": due}
    said = report.said_of_links(found)
    assert said.startswith(f"It is above 0.4 in {above} of the {have} rows that have one. ")
    assert said.endswith("That is more than a quarter of them, so a count on simulated sales whose weeks hang together is due (D-0374)." if due else
                         "From more than a quarter of them on, a count on simulated sales whose weeks hang together would be due (D-0374).")


def test_the_sentences_on_the_interval(written):
    """1.5: whom the interval speaks for, with T2.4's autocorrelation beside it and what that number is, for all rows but 2.4's; and
    in how many rows the weeks hang together."""
    auto, result = read(finished(True).out, "result.json")["holdout_checks"]["residual_autocorrelation"], read(written, "result.json")
    assert result["interval"] == [
        ("Except for the price response, an interval speaks for these items, in weeks like these. The autocorrelation of the fit's residuals on these days is "
         f"{report.num(auto['7'])} at 7 days and {report.num(auto['28'])} at 28 days ({FIT_RUN}). That is the one of single days of single items at single stores, so a shock that a store's items share for weeks may hardly show in it."),
        ("So each of these rows has a link between its weeks: one price week at a time is left out, and the link is the autocorrelation of these differences from one week to the next. By chance alone it mostly stays within about 0.4, "
         "so it can show a strong link and cannot exclude a weak one. " + report.said_of_links(result["links_between_weeks"]))]
    links = [x["held_out"]["link_between_weeks"] for x in read(written, CLOSED)["rows"] if x["comparison"] != "prices"]
    assert result["links_between_weeks"]["above_0.4"] == sum(x > 0.4 for x in links) and result["links_between_weeks"]["rows_that_have_one"] == 18


def test_what_stands_beside_the_comparisons(written):
    """Whatever they find: that one fault can show in several rows (event 3366, point 2); T2.4's own checks on these days, cited by
    run, and that this is no further evidence (3); the number of comparisons and that the limits are judgements (1.6); what no
    comparison isolates, and what the worlds' first days do (1.4); and what was changed for us (1.6)."""
    result, theirs = read(written, "result.json"), read(finished(True).out, "result.json")
    assert result["what_the_fit_had_already_shown_on_these_days"] == {"run": FIT_RUN, "holdout_checks": theirs["holdout_checks"], "item_stores_below_the_floor_on_k": theirs["dispersion_limits"]["holdout"]}
    assert not set(theirs["dispersion_limits"]["holdout"]) - {"items", "item_stores", "score_at_k_min", "score_at_k_hat", "says"}  # expected, 20: no number of days (D-0409)
    assert result["opens_with"][-1] == SAME_COUNTS == read(written, CLOSED)["opens_with"][-1]
    assert result["beside_the_comparisons"] == [
        SAME_COUNTS,
        "The comparisons below use the same days and the same fit. They look at the same evidence from another side and are not further evidence. The in-sample side is a third look at these days.",
        "21 comparisons were set beforehand on the held-out days, and the same 21 in-sample. No verdict is adjusted for their number.",
        "The limits are judgements that were made before any data were seen.",
        "No comparison isolates event days. A fault there can stay unseen, and the simulator then looks more like the data than it is.",
        ("A world begins 28 days before the window. Where only longer runs without a sale are suspect, too few of the window's first days count as suspect in it. In-sample the worlds then seem to have too many zero days after the rule, "
         "which is against the simulator."),
        ("Two rules were changed in the simulator's favour before the count. The rule behind \"within the limit\" was changed for daily sales and weekdays, after thirty simulated sets had shown that a right simulator was rarely confirmed "
         "in the weekday rows. It can only turn \"not settled\" into \"within the limit\". And days at a price outside the span around the worlds' list price were left out after the first review, so that no item's sales can be worked out "
         "from this report. The definitions were fixed before the recorded sales were first fitted.")]


def test_the_figure_is_drawn_from_the_open_file(written):
    source = written / "result.json"
    assert (written / "figures" / "exploratory_realism.pdf").read_text() == f"drawn from {source.name}, {source.stat().st_size} bytes"
    caption = read(written, "result.json")["caption"]
    assert [f"({x})" for x in "abcde"] == re.findall(r"\([a-e]\)", caption) and caption == read(written, CLOSED)["caption"]
    assert "Monday to Sunday. The intervals cover all seven at once. Whether a department is within the limit is judged with a margin for each weekday, which is never wider. (d)" in caption
    assert "A curve has a step only at counts so far apart that at least five items have a day with a sale between two of them." in caption and "In-sample only its verdict is given, so it has no marker." in caption
    assert "Rows by volume group and by source with fewer than ten items behind them are not printed, and neither are numbers that rest on days of fewer than five items." in caption


def test_the_caption_says_whether_the_definitions_came_first():
    """Only what git shows: whether their last change was in the code that the first fit was made from. The sentence on what was
    changed for us ends with the same answer (event 3591, B5)."""
    git = lambda *a: subprocess.run(["git", *a], cwd=fit.ROOT, capture_output=True, text=True, check=True).stdout.split()[0]
    head, root = git("rev-parse", "HEAD"), git("rev-list", "--max-parents=0", "HEAD")
    assert report.fixed_before(root, head) and report.fixed_before(head, head) and not report.fixed_before(head, root)
    with pytest.raises(sides.Refused, match="not in this repository"):
        report.fixed_before(head, "0" * 40)
    yes, no = (report.caption_of(False, "c0ffee", "R-1", before) for before in (True, False))
    assert yes == f"{report.CAPTION}Exploratory (protocol 1). The definitions (T2.10a-definitions.md, commit c0ffee) were fixed before these sales were first fitted (R-1)."
    assert no == f"{report.CAPTION}Exploratory (protocol 1). The definitions (T2.10a-definitions.md, commit c0ffee) were last changed after these sales were first fitted (R-1)."
    assert "Simulated sales stand in the place of the recorded ones." in report.caption_of(True, "c0ffee", "R-1", True)
    assert report.beside(21, True)[-1].endswith(" The definitions were fixed before the recorded sales were first fitted.")
    assert report.beside(21, False)[-1].endswith(" The definitions were last changed after the recorded sales were first fitted.")


# ---------------------------------------------------------------- 4: how often the verdicts are right
def test_what_the_count_says(written):
    """Expected, 12: the rates as counted and not "at most 5%", each with the values it was counted with; the number of marks beside
    those missed, every missed and untested one by name; where the calibration's own error can hide a fault; and for which sales the
    rates hold. The kit chose the counts."""
    c = read(written, "result.json")["counted"]
    assert {k: c[k] for k in ("run", "marks", "hold", "missed", "not_tested")} == {"run": COUNT_RUN, "marks": 220, "hold": 212, "missed": 2, "not_tested": 6}
    assert set(c["kinds"]) == {"nb", "zinb", "edges"} and c["config"]["commit"] == "c0ffee" and c["changed_since"] == [] and "lines" not in c
    assert c["says"] == [
        f"How often such verdicts are right was counted on simulated sales whose truth is known, 200 sets of each of 3 kinds ({COUNT_RUN}).", STOPPED,
        ("Row by row, a right simulator, fitted as here, was called unlike the data in 4 of 200 to 23 of 200 sets, the most in weekday pattern, FOODS_2 (zinb). In any row at all that happened in "
         "4 of 200 (nb), 23 of 200 (zinb), 4 of 200 (edges). It was called within the limit in 100 of 200 to 196 of 200 sets, the fewest in weekday pattern, FOODS_2 (zinb), and not settled in 0 of 200 to 77 of 200 sets, "
         "the most in weekday pattern, FOODS_2 (zinb)."),
        ("It showed a difference in 9 of 200 to 40 of 200 sets, the most in weekday pattern, FOODS_2 (zinb), and with the set's true values in 6 of 200 sets. The last number leaves out the two edge rows of the price response, "
         "where the right simulator is off by about a quarter of the limit by design."),
        "One fitted in the same way and then made wrong by twice the limit was called unlike in 141 of 200 to 200 of 200 sets, the fewest in daily sales, volume group 4, k too small (edges).",
        ("One with the set's true values, made wrong by exactly the limit, was called within the limit in 2 of 200 to 12 of 200 sets, the most in high days, volume group 3, tail too light (nb). Fitted first, as here, it was called within the "
         "limit in 5 of 200 to 190 of 200 sets, the most in zero days, volume group 5, too many zero days (nb), not settled in 10 of 200 to 150 of 200 sets and unlike in 0 of 200 to 45 of 200 sets."),
        ("In zero days, volume group 5, too many zero days (nb) a fitted simulator with a fault of exactly the limit was called within the limit in 190 of 200 sets. The right one is itself off by 0.97 limits there, in the other direction "
         "(medians over the sets), so the calibration's own error can hide a fault as large as the limit."),
        "In daily sales, volume group 3, k too small (zinb) a fitted simulator with a fault of exactly the limit was called within the limit in 22 of 200 sets.", NO_WORD,
        ("Of the 220 marks written down before the count, 2 were missed: weekday pattern, FOODS_2 (zinb), a right simulator: 23 of 200, where 22 or more is a miss; "
         "daily sales, volume group 4, k too small (edges), wrong by twice the limit: 141 of 200, where 141 or fewer is a miss. "
         "A mark is missed only at a count that a rate exactly at its target would give with a probability below 0.001, so one that holds does not show that the rate is at its target."),
        ("6 of them were not tested, because fewer than 100 sets have a result there: high days, volume group 5, tail too light (nb), wrong by twice the limit: 28 sets; "
         "high days, volume group 5, tail too light (zinb), wrong by twice the limit: 0 sets; price response, set at the low edge (edges), a right simulator: 90 sets; "
         "price response, set at the low edge, response too strong (edges), wrong by twice the limit: 90 sets; price response, set at the low edge, response too weak (edges), wrong by twice the limit: 90 sets; "
         "high days, volume group 5, tail too light (edges), wrong by twice the limit: 0 sets."),
        SLOWEST, *report.LEAN]
    assert (written / "result.json").read_text().count("R-20261228-094231-6176fa") == 1  # the count that stopped, once (expected, 19)


def test_for_which_sales_the_rates_hold(written):
    """prof-stats' r1, M1 (definitions 4): said with the count and in the line of every row that prints a rate, with the direction of
    each. The table is the definitions' own."""
    text = (fit.ROOT / "docs" / "review_responses" / "T2.10a-definitions.md").read_text()
    theirs = [[c.strip() for c in line.strip("|\n ").split("|")] for line in text[text.index("| Rate | If sales hang together"):].split("\n\n")[0].splitlines()[2:]]
    leans = read(written, "result.json")["counted"]["leans"]
    assert [[x["rate"], x["if sales hang together from week to week"], x["because the model was chosen on these days"]] for x in leans] == theirs and len(theirs) == 4
    said = " ".join(report.LEAN)
    for words in ("independent", "true form of the model", "chosen among 24 on these same days", "nobody can say which way", "rates of the held-out side", "None were counted for the in-sample side", "tail that is too heavy", "margin over items"):
        assert words in said, words
    for r, line in ((r, next(x for x in table(written) if (x["comparison"], x["row"]) == (report.TITLES[r["comparison"]], r["row"]))) for r in read(written, "result.json")["rows"]):
        printed = bool(r["counted"])
        assert printed == bool(line["right_fitted_called_unlike"]) == bool(line["on_recorded_sales"]) == ("on_recorded_sales" in r["counted"])
        assert not printed or line["on_recorded_sales"] == report.ON_RECORDED_SALES == r["counted"]["on_recorded_sales"]
    assert report.ON_RECORDED_SALES == (
        "On recorded sales these rates may lie elsewhere. If sales hang together from week to week: a right simulator is unlike or shows a difference more often, and is within the limit less often; a wrong one is found less often and passes more often. "
        "Because the model was chosen on these days: a right one is unlike or shows a difference less often, and is within the limit more often; a wrong one is found less often and passes more often.")


def test_what_the_count_says_when_nothing_is_missed():
    """And if the slowest group is judged in one kind of set, the sentence that no test shows it is not true and is not printed."""
    x = read(count_folder(), "result.json")
    for line in x["rates"]:
        if line["mark"]:
            line |= {"mark": "holds", "sets": 200, "count": 200 if line["simulator"] == "twice the limit" else 2}
    says = report.told(x, COUNT_RUN)
    assert says[9].startswith("Of the 220 marks written down before the count, none was missed. A mark is missed only at") and says[10:] == list(report.LEAN)
    x = read(count_folder(), "result.json")
    slowest = [r for r in x["rates"] if (r["row"], r["fault"], r["simulator"], r["kind"]) == ("volume group 5", "tail too light", "twice the limit", "nb") and r["mark"]]
    slowest[0] |= {"sets": 163, "count": 160, "mark": "holds"}
    x["sets_without_a_fit"] = [{"kind": "nb", "seed": 20270004, "why": "no"}, {"kind": "edges", "seed": 20272009, "why": "no"}]
    says = report.told(x, COUNT_RUN)
    assert SLOWEST not in says and says[10].startswith("5 of them were not tested") and says[0].endswith("In 2 of them the fit did not converge, so they have no result in any row.")


@pytest.mark.parametrize("within, own, printed", [((21, 200), -0.5, None), ((22, 200), 0.3, ""), ((22, 200), -0.3, "0.30"), ((22, 200), -0.1, "0.10"), ((22, 200), -0.0999, ""), ((13, 100), -0.3, None), ((14, 100), -0.3, "0.30"),
                                                  ((40, 99), -0.3, None), ((22, 200), None, "")])
def test_where_the_calibrations_own_error_can_hide_a_fault(within, own, printed):
    """Expected, 18. Named from the mark's own count on, by the number of sets; the second sentence only where the fitted right
    simulator is off against the fault by at least a tenth of the limit; and once, what it means where that sentence is missing."""
    line = {"kind": "nb", "simulator": "the limit", "values": "fitted", "fault": "too few zero days", "comparison": "zero_days", "row": "volume group 4", "within the limit": within[0], "sets": within[1], "right_fitted_is_off_by": own}
    said = report.hidden([line], 0.05, 0.001, 100)
    if printed is None:
        assert said == []
        return
    assert said[0].startswith(f"In zero days, volume group 4, too few zero days (nb) a fitted simulator with a fault of exactly the limit was called within the limit in {within[0]} of {within[1]} sets.")
    assert said[1:] == ([] if printed else [NO_WORD]) and report.hidden([line, {**line, "right_fitted_is_off_by": -0.5}, line], 0.05, 0.001, 100).count(NO_WORD) == (not printed)
    assert said[0].endswith("sets." if not printed else f"The right one is itself off by {printed} limits there, in the other direction (medians over the sets), so the calibration's own error can hide a fault as large as the limit.")


@pytest.mark.parametrize("tested, words", [
    ({}, SLOWEST),
    ({"nb": (160, 163)}, ("In the slowest group a tail too light by twice the limit could be tested only in the simulated sets of the kind nb, where it was found in 160 of 163. "
                          "In the kinds zinb and edges too few sets can have such a tail, whatever the value of k, so it was not tested there.")),
    ({"zinb": (150, 160), "edges": (101, 104)}, ("In the slowest group a tail too light by twice the limit could be tested only in the simulated sets of the kinds zinb and edges, where it was found in 150 of 160 and 101 of 104. "
                                                 "In the kind nb too few sets can have such a tail, whatever the value of k, so it was not tested there.")),
    ({"nb": (150, 200), "zinb": (150, 160), "edges": (101, 104)}, None)])
def test_what_the_count_says_of_the_slowest_groups_tail(tmp_path, tested, words):
    """Event 3156, point 6, and event 3366, point 3."""
    out = tmp_path / COUNT_RUN
    shutil.copytree(count_folder(), out)
    x = read(out, "result.json")
    for r in x["rates"]:
        if (r["row"], r["fault"], r["simulator"]) == ("volume group 5", "tail too light", "twice the limit") and r["comparison"] == "high_days" and r["kind"] in tested:
            r |= {"count": tested[r["kind"]][0], "sets": tested[r["kind"]][1], "mark": "holds"}
    (out / "result.json").write_text(json.dumps(x))
    counted = report.counted(out)
    assert [s for s in counted["says"] if "slowest group" in s] == ([words] if words else [])
    assert counted["slowest_tail_found"] == {kind: f"{a} of {b}" for kind, (a, b) in tested.items()}


def test_the_weekday_rows_say_how_often_a_right_simulator_was_confirmed(written):
    """2.3 (event 3591, B1 and B2): with these rows and no others."""
    for r in read(written, "result.json")["rows"]:
        assert (CONFIRMED in r["held_out"].get("says", [])) == (r["comparison"] == "weekdays") and "says" not in r["in_sample"]
    assert sorted(x["row"] for x in table(written) if CONFIRMED in x["says"]) == ["FOODS_1", "FOODS_2", "FOODS_3"]


def test_the_sentence_with_the_weekday_rows():
    """Expected, 12, with other counts. A row that was not tested and the rows of other comparisons stay out."""
    line = lambda simulator, unlike, within, unsettled, sets=200, **more: {
        "kind": "nb", "comparison": "weekdays", "row": "FOODS_1", "simulator": simulator, "values": "fitted", "fault": None if simulator == "right" else "weekdays late", "mark": None, "tested": sets >= 100,
        "unlike": unlike, "within the limit": within, "not settled": unsettled, rates.THERE: unlike, rates.LINKED: 0, "sets": sets, **more}
    lines = [line("right", 0, 61, 137, 198), line("right", 2, 140, 58), line("the limit", 100, 2, 98), line("the limit", 90, 7, 103), line("twice the limit", 190, 0, 8, 198), line("twice the limit", 200, 0, 0),
             line("right", 50, 1, 39, 90), line("right", 199, 1, 0, comparison="zero_days"), line("the limit", 1, 199, 0, values="true")]
    assert report.confirmed(lines) == (
        "In tests on simulated sales, a right simulator, fitted as here, was called within the limit in 61 of 198 to 140 of 200 sets in these rows, not settled in 58 of 200 to 137 of 198 and unlike in 0 of 198 to 2 of 200. "
        "One fitted in the same way and then made wrong by exactly the limit was called within the limit in 2 to 7 of 200, not settled in 98 to 103 of 200 and unlike in 90 to 100 of 200. "
        "One made wrong by twice the limit was called unlike in 190 of 198 to 200 of 200. The columns beside each row give the three kinds of set apart.")


def test_no_sentence_draws_a_conclusion_from_not_settled(written):
    """prof-stats' r1, B2: neither of the two sentences that did."""
    text = "\n".join(f.read_text() for f in written.rglob("*") if f.is_file() and "blobs" not in f.parts)
    assert "no sign of a fault" not in text and "mostly called not settled" not in text and "not settled in 150 of 200" in text


def test_a_row_that_claims_a_difference_says_how_often_a_right_simulator_showed_one(lines):
    """1.6 (prof-stats' r1, B3; event 3591, B3). Expected, 12."""
    says = lambda x: joined([x], [x], lines)[0]["held_out"]["says"]
    kinds = lambda n, of="": ", ".join(f"{n} of 200 ({kind}{of})" for kind in ("nb", "zinb", "edges"))
    claims = full("daily_sales", 10, row="volume group 1")
    assert SHOWED.format(kinds(9), kinds(6)) in says(claims) and says(claims)[0].startswith("A difference is there")
    assert SHOWED.format(kinds(9), kinds(6)) in says({**claims, "verdict": "unlike"})  # that is a claim too
    assert not any(s.startswith("In tests on simulated sales a right simulator showed") for s in says({**claims, "a_difference_is_there": False}))
    for edge, fitted in ((SOURCES[1], "9 of 90 (edges, not tested)"), (SOURCES[2], "9 of 200 (edges)")):
        assert SHOWED.format(fitted, "60 of 200 (edges)") + BY_DESIGN in says(full("prices", 14, 12, "unlike", edge))
    assert SHOWED.format(kinds(9), kinds(6)) in says(full("prices", 14, 12, "unlike", SOURCES[0]))


def test_each_row_says_how_often_its_verdict_was_right(written):
    """The rates stand beside the verdicts, since a row at twice the target still passes two times in three (event 3156). Every column
    names the values it was counted with, and what a fault does to other rows is in none (prof-stats' r1, B1; expected, 12)."""
    rows = {(r["comparison"], r["row"]): {k: v for k, v in r["counted"].items() if k != "on_recorded_sales"} for r in read(written, "result.json")["rows"]}
    each = lambda n: f"nb {n} of 200, zinb {n} of 200, edges {n} of 200"
    assert list(rows["daily_sales", "volume group 4"]) == list(report.COUNTED) == [
        "right_fitted_called_unlike", "right_fitted_called_within", "right_fitted_not_settled", "right_fitted_shows_a_difference", "right_true_values_shows_a_difference", "right_fitted_weeks_hang_together",
        "twice_the_limit_fitted_called_unlike", "the_limit_true_values_called_within", "the_limit_fitted_called_within", "the_limit_fitted_not_settled", "the_limit_fitted_called_unlike"]
    assert list(rows["daily_sales", "volume group 4"].values()) == [
        each(4), each(196), each(0), each(9), each(6), each(3), "k too small: nb 200 of 200, zinb 200 of 200, edges 141 of 200 (missed)", f"k too small: {each(2)}", f"k too small: {each(5)}", f"k too small: {each(150)}", f"k too small: {each(45)}"]
    assert rows["zero_days", "volume group 1"]["the_limit_true_values_called_within"] == f"too many zero days: {each(2)}; too few zero days: {each(2)}"
    low = rows["prices", "set at the low edge"]
    assert (low["right_fitted_called_unlike"], low["right_fitted_called_within"], low["right_true_values_shows_a_difference"], low["right_fitted_weeks_hang_together"]) == ("edges 4 of 90 (not tested)", "edges 86 of 90 (not tested)", "edges 60 of 200", "")
    assert low["twice_the_limit_fitted_called_unlike"] == "response too strong: edges 90 of 90 (not tested); response too weak: edges 90 of 90 (not tested)"
    assert not [v for r in rows.values() for v in r.values() if "77 of 200" in v and "zinb 77" not in v]  # what the kit gives a fault in other rows
    line = next(r for r in table(written) if r["row"] == "FOODS_2")
    assert line["right_fitted_called_unlike"] == "nb 4 of 200, zinb 23 of 200 (missed), edges 4 of 200" and line["right_fitted_not_settled"] == "nb 50 of 200, zinb 77 of 200, edges 50 of 200"


def test_the_claims_on_the_count(written):
    """What the paper may say of how often such verdicts are right, each with its values in its name."""
    ends = {"right_fitted_called_unlike": (4, 23), "right_fitted_called_within": (100, 196), "right_fitted_not_settled": (0, 77), "right_fitted_shows_a_difference": (9, 40), "right_true_values_shows_a_difference": (6, 6),
            "right_fitted_weeks_hang_together": (3, 3), "twice_the_limit_fitted_called_unlike": (141, 200), "the_limit_true_values_called_within": (2, 12), "the_limit_fitted_called_within": (5, 190),
            "the_limit_fitted_not_settled": (10, 150), "the_limit_fitted_called_unlike": (0, 45)}
    weekdays = {"right_fitted_called_unlike": (4, 23), "right_fitted_called_within": (100, 146), "right_fitted_not_settled": (50, 77), "twice_the_limit_fitted_called_unlike": (200, 200),
                "the_limit_fitted_called_within": (5, 5), "the_limit_fitted_not_settled": (150, 150), "the_limit_fitted_called_unlike": (45, 45)}
    want = {"count_run": COUNT_RUN, "count_sets_of_each_kind": "200", "count_marks": "220", "count_missed": "2", "count_not_tested": "6", "count_any_row_at_all_nb": "4 of 200", "count_any_row_at_all_zinb": "23 of 200", "count_any_row_at_all_edges": "4 of 200"}
    want |= {f"count_{at}{column}_{end}": f"{n} of 200" for at, of in (("", ends), ("weekdays_", weekdays)) for column, two in of.items() for end, n in zip(("from", "to"), two, strict=True)}
    assert {k: v for k, v in read(written, "claims.json").items() if k.startswith("count_")} == want


@pytest.mark.parametrize("what, words", [("development", "whole count"), ("compare.py", "compare.py"), ("sides.py", "sides.py"), ("rates.py", "rates.py"), ("rates.json", "rates.json"), ("the fitting code", "fitting code"), ("a file that both rest on", None)])
def test_a_count_of_other_code_is_refused(place, tmp_path, monkeypatch, what, words):
    """Only the whole count, made with the present fitting code, comparisons, sides, program and config (prof-stats' r1, m2). What
    they rest on is named if it changed."""
    out = tmp_path / COUNT_RUN
    shutil.copytree(count_folder(), out)
    x = read(out, "result.json")
    if what == "development":
        x["count"] = "development: no mark is judged"
    elif what == "the fitting code":
        x["code"]["calibration"]["tree"] = "0" * 64
    elif what == "rates.json":
        x["config"]["sha256"] = "0" * 64
    elif words:
        x["code"]["realism"][what] = "0" * 64
    else:
        x["code"]["calibration"]["rests_on"]["uv.lock"] = "0" * 64
    (out / "result.json").write_text(json.dumps(x))
    if words is None:
        assert report.counted(out)["changed_since"] == ["uv.lock"]
        return
    with pytest.raises(SystemExit, match=f"^refused: .*{words}"):
        call_report(monkeypatch, tmp_path / "written", [*place[:3], str(out), "--simulated"])
    assert not [f for f in (tmp_path / "written").rglob("*") if f.is_file()]


def test_a_rounded_number_does_not_hide_where_it_lies():
    assert [report.num(x, (0.0, 0.05)) for x in (0.0504, 0.05, 0.0012, -0.0003, 0.0, 0.123456)] == ["0.0504", "0.050", "0.001", "-0.0003", "0.000", "0.123"]
    assert report.num(None) == "no bound" and report.num(-0.0) == "0.000" and report.num(1.046, digits=2) == "1.05"
    assert [report.padded(x) for x in (0.0504, 0.05, 1.0, -0.0003, 1e-05, None)] == ["0.0504", "0.050", "1.000", "-0.0003", "0.00001", "no bound"]  # an open number as text again


# ---------------------------------------------------------------- 5: the runs are held to the ledger
def test_the_record_has_the_hashes_of_what_was_taken_over(written, run):
    inputs = read(written, "result.json")["inputs"]
    assert inputs["runs"] == {FIT_RUN: {name: fit.sha256(run.out / name) for name in ("result.json", "blobs/parameters.json")}, COUNT_RUN: {"result.json": fit.sha256(count_folder() / "result.json")}}
    assert inputs["sha256"][m5.SALES] == fit.sha256(run.folder / m5.SALES) and len(inputs["worlds"]) == 6


def at(events, run, kind):
    return next(e["data"] for e in events if e["type"] == kind and e["data"].get("run_id") == run)


@pytest.mark.parametrize("run_id, change, words", [
    (FIT_RUN, lambda e, run: at(e, run, "run_end")["files"]["result.json"].update(sha="0" * 64), "result.json of {} is not the file that the ledger has"),
    (FIT_RUN, lambda e, run: at(e, run, "run_end")["files"]["blobs/parameters.json"].update(sha="0" * 64), "blobs/parameters.json of {} is not the file that the ledger has"),
    (COUNT_RUN, lambda e, run: at(e, run, "run_end")["files"].pop("result.json"), "result.json of {} is not the file that the ledger has"),
    (FIT_RUN, lambda e, run: [e.remove(x) for x in [x for x in e if x["data"].get("run_id") == run]], "the ledger has no run {} that ended without an error"),
    (COUNT_RUN, lambda e, run: e.remove(next(x for x in e if x["type"] == "run_end" and x["data"]["run_id"] == run)), "the ledger has no run {} that ended without an error"),
    (COUNT_RUN, lambda e, run: at(e, run, "run_end").update(exit=1), "the ledger has no run {} that ended without an error"),
    (FIT_RUN, lambda e, run: at(e, run, "run_start").update(cmd=["python", "-m", "analysis.calibration.recovery", "data"]), "by the ledger, {} is no run of analysis.calibration.fit"),
    (COUNT_RUN, lambda e, run: at(e, run, "run_start").update(cmd=["pytest", "analysis/tests/test_realism_rates.py"]), "by the ledger, {} is no run of analysis.realism.rates"),
    (COUNT_RUN, lambda e, run: at(e, run, "run_start").update(cmd=["python", "-m", "analysis.realism.rates", "--help"]), "by the ledger, {} is no run of analysis.realism.rates")])  # expected, 23
def test_a_folder_that_is_not_the_ledgers_run_is_refused(place, tmp_path, monkeypatch, run_id, change, words):
    """The auditor's third finding (event 3514): a folder's name is no proof of what is in it. Expected, 11."""
    events = events_of(place[1], place[3])
    change(events, run_id)
    with pytest.raises(SystemExit) as stop:
        call_report(monkeypatch, tmp_path / "written", events=events)
    assert stop.value.code == f"refused: {words.format(run_id)}" and not [f for f in (tmp_path / "written").rglob("*") if f.is_file()]


def ledger(patch, tmp_path, *runs):
    """A ledger with these runs, (ID, commit, command)."""
    write_ledger(patch, tmp_path / "events.jsonl", [{"type": "note", "data": {"text": "python -m analysis.calibration.fit data"}}, *({"type": "run_start", "data": {"run_id": run, "commit": commit, "cmd": cmd}} for run, commit, cmd in runs)])


def test_a_repeat_of_the_fit_is_not_the_first_one(tmp_path, monkeypatch):
    """The study's official fit repeats T2.4's first one, and comes after everything (protocol 7.1). So a caption that asked
    whether the definitions came before the repeat would always say yes."""
    command = lambda program, *arguments: ["python", "-m", f"analysis.calibration.{program}", *arguments]
    ledger(monkeypatch, tmp_path, ("R-1", "a", command("fit", "simulated-sales", "--simulated")), ("R-2", "b", command("recovery", "simulated-sales")),
           ("R-3", "c", command("fit", "data", "--jobs", "4")), ("R-4", "d", command("fit", "data", "--jobs", "4")))
    assert report.first_fit("R-4") == report.first_fit("R-3") == ("R-3", "c")
    with pytest.raises(sides.Refused, match="R-1 is no fit of recorded sales"):
        report.first_fit("R-1")


# The command of R-20261228-113853-15576d (event 3956), word for word. It printed the options of six programs and read no sale
SIX_ASKED_FOR_HELP = [
    "env", "PYTHONDONTWRITEBYTECODE=1", "PYTHONPYCACHEPREFIX=/var/empty", "PYTHONPATH=", "PYTHONSAFEPATH=", "UV_PROJECT_ENVIRONMENT=/private/tmp/claude-501/s/266707906230/scratchpad/run-env-t23e-3", "UV_NO_EDITABLE=1", "OMP_NUM_THREADS=1",
    "uv", "run", "--locked", "--no-editable", "bash", "-c",
    'for m in scripts.worlds analysis.calibration.fit analysis.calibration.recovery analysis.calibration.worldcheck analysis.realism.rates analysis.confirm; do echo "== $m"; python -m $m --help; echo "exit $?"; done']


@pytest.mark.parametrize("command, a_fit", [
    (["uv", "run", "python", "-m", "analysis.calibration.fit", "data"], True), (["bash", "-c", "nice python -m analysis.calibration.fit data"], True), (["python", "analysis/calibration/fit.py", "data"], True),
    (["bash", "-c", "python -m analysis.calibration.fit data --simulated"], False), (["python", "-m", "analysis.calibration.recovery", "data"], False), (["pytest", "tests/calibration/test_cal_fit.py"], False),
    (SIX_ASKED_FOR_HELP, False), (["uv", "run", "python", "-m", "analysis.calibration.fit", "--help"], False)])
def test_a_fit_is_found_however_it_was_started(tmp_path, monkeypatch, command, a_fit):
    """The auditor's fifth finding (event 3514): through a shell or by the file's path too. Expected, 11. And a run that asked for help
    is none (expected, 23)."""
    ledger(monkeypatch, tmp_path, ("R-1", "a", command), ("R-2", "b", ["python", "-m", "analysis.calibration.fit", "data"]))
    assert report.first_fit("R-2") == (("R-1", "a") if a_fit else ("R-2", "b"))


@pytest.mark.parametrize("ended", [[{"type": "run_end", "data": {"run_id": "R-1", "exit": 1, "files": {}}}], []])
def test_a_fit_that_failed_is_still_the_first_one(tmp_path, monkeypatch, ended):
    """Expected, 23: it may have read the sales. So may one whose end the ledger does not have."""
    first, second = ({"type": "run_start", "data": {"run_id": run, "commit": commit, "cmd": ["python", "-m", "analysis.calibration.fit", "data"]}} for run, commit in (("R-1", "a"), ("R-2", "b")))
    write_ledger(monkeypatch, tmp_path / "events.jsonl", [first, *ended, second, {"type": "run_end", "data": {"run_id": "R-2", "exit": 0, "files": {}}}])
    assert report.first_fit("R-2") == ("R-1", "a")


# ---------------------------------------------------------------- what it refuses
@pytest.mark.parametrize("what, words", [("sales", "not the files"), ("the score", "score"), ("the days", "score"), ("the stores", "stores"), ("the origin", "simulated")])
def test_input_that_does_not_belong_together(run, place, tmp_path, monkeypatch, what, words):
    """Files that T2.4's run did not hash, and a selection fit without that run's score and number of days (section 5). The ledger
    has the changed files here, so each of these is caught by itself."""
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
        call_report(monkeypatch, tmp_path / "written", [str(folder), str(out), *place[2:]])
    assert not [f for f in (tmp_path / "written").rglob("*") if f.is_file()]


@pytest.mark.parametrize("env, words", [({"HARNESS_RUN_KIND": "dev"}, "analysis"), ({"HARNESS_INPUTS": f"R-1,{COUNT_RUN}"}, "T2.4's run is not"), ({"HARNESS_INPUTS": f"R-1,{FIT_RUN}"}, "the count's run is not"),
                                        ({"HARNESS_RUN_KIND": "official", "HARNESS_INPUTS": "R-1"}, "T2.4's run is not")])
def test_a_run_of_another_kind_or_without_its_inputs(tmp_path, monkeypatch, env, words):
    """The paper's own report is an official run (protocol 7.1), which passes the first of these checks and has to pass the others."""
    with pytest.raises(SystemExit, match=f"^refused: .*{words}"):
        call_report(monkeypatch, tmp_path / "written", env=env)


def test_simulated_files_are_never_read_as_m5s(run, place, tmp_path, monkeypatch):
    """Refused by what T2.4's run says of its data, and by the files' own marks if that were wrong."""
    with pytest.raises(SystemExit, match="^refused: the fit's data_origin is simulated"):
        call_report(monkeypatch, tmp_path / "written", place[:4])
    out = tmp_path / run.out.name
    shutil.copytree(run.out, out)
    (out / "result.json").write_text(json.dumps(read(out, "result.json") | {"data_origin": "fitted-M5"}))
    with pytest.raises(ValueError, match="simulated files, never read as M5"):
        call_report(monkeypatch, tmp_path / "written", [place[0], str(out), *place[2:4]])


def test_the_kit_leaves_nothing_in_the_folder_of_the_run_that_it_is_in(tmp_path, monkeypatch):
    """Expected, 21. These tests may be in a registered run, and what a program that the kit starts wrote into its folder would be the
    tests' own record. It spoke of the world generator's 444 worlds once (event 3808, finding 3)."""
    ours, seen, run_of_the_fit = tmp_path / "the run of these tests", [], fit.run
    ours.mkdir()
    monkeypatch.setenv("HARNESS_RUN_DIR", str(ours))
    monkeypatch.setattr(fit, "run", lambda *a, **k: (seen.append(os.environ.get("HARNESS_RUN_DIR")), run_of_the_fit(*a, **k)))
    made, *others = finished.__wrapped__(True), count_folder.__wrapped__(), reported.__wrapped__()
    assert set(seen) == {None} and [*ours.iterdir()] == [] and all((folder / "result.json").exists() for folder in others)
    assert read(made.generator, "result.json")["metrics"]["worlds"] == len(read(made.worlds, "index.json")["worlds"]) > 400


def test_no_test_store_and_no_sealed_file_is_opened(run, written):
    """The kit deleted T2.4's file of the test stores and the sealed worlds, and put "?" into every sale and price that the report
    may not see, so the program could not have finished if it had opened one of them (event 3132, point 14)."""
    assert not (run.out / "blobs" / "test_store_parameters.json").exists() and not (run.worlds / "sealed").exists() and "?" in (run.folder / m5.SALES).read_text()
    assert read(written, "result.json")["reads"] == [
        {"purpose": sides.PURPOSE, "table": name, "stores": run.stores, "first_day": 1, "last_day": LAST_DEV} for name in ("sales", "prices")]


def test_one_set_goes_from_files_through_the_fit_and_the_generator_to_the_report(written, run):
    """Section 4. The worlds are scripts/worlds.py's own, made from the two files that T2.4's program wrote."""
    index = json.loads((run.worlds / "index.json").read_text())
    inputs = read(written, "result.json")["inputs"]
    assert index["inputs"]["params"] == fit.sha256(run.out / "blobs" / "parameters.json") == inputs["parameters_sha256"] and inputs["worlds_index_sha256"] == fit.sha256(run.worlds / "index.json")
    dev = [e for e in index["worlds"] if e["family"] == "dev"]
    assert inputs["worlds"] == [f"{store}-{LAST_FIT + 1}-1" for store in run.stores] and len(dev) == 6 and all("content_sha256" in e for e in dev)
    assert rates.WHOLE == read(count_folder(), "result.json")["count"]
