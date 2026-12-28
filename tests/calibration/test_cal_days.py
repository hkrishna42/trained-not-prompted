"""D-0409: the open record gives no number of days that belongs to one to four items, and none can be worked out from it
(event 3917). In the sets played here all days of each kind are those of one item, and then of four. Whether the numbers
that are given are right is asked in test_cal_pipeline.py."""
import json
from fractions import Fraction
from itertools import combinations
from types import SimpleNamespace

import calkit
import numpy as np
import pytest
from runkit import LAST_DEV, OPERATING, T, groups

from analysis.calibration import fit, m5, model, rules

STORES = {"SIM_CA_1": "CA", "SIM_CA_2": "CA", "SIM_CA_3": "CA", "SIM_TX_1": "TX", "SIM_TX_2": "TX"}
WEEK = 2 * 7  # item-store-days in a week at the two train-and-dev stores
WEEKS = 144
QUANTILES = {"p10": 0.1, "p25": 0.25, "median": 0.5, "p75": 0.75, "p90": 0.9}
CLOSED = {"says": fit.TOO_FEW}


def of_days(items, days, share):
    return {"items": items, "days": days, "share": share}


def write_files(folder, n):
    """FOODS_1 has five items whose price never changes, and n that have every kind of day asked about here. In FOODS_2 five
    of five items, and in FOODS_3 five of six, now and then cost less for a week, the last time at one store only. Returned
    are, by kind and by item of the n, the days to the last dev day at the train-and-dev stores."""
    rng, week, first_store = np.random.default_rng(n), np.arange(T) // 7, m5.split_stores(STORES)["train_dev"][0]
    names = [(d, k) for d, size in (("FOODS_1", 5 + n), ("FOODS_2", 5), ("FOODS_3", 6)) for k in range(size)]
    sales, prices, days = {}, [], {}
    for a, (dept, k) in enumerate(names):
        item, regular, zero, listed_from, one_store = f"{dept}_{k + 1:03d}", 400 + 200 * a, [], 0, []
        ratio = np.ones(WEEKS)
        if dept == "FOODS_1" and k < n:
            listed_from = 3
            ratio[42:] = 0.9  # for good: twelve weeks later it is the reference price
            aside = [10, 14, 18, 22, 62, 64, 66, 68, 70][:6 + k]
            ratio[aside] = 0.45 * ratio[aside]
            ratio[[12, 16, 20, 24]], ratio[[33, 37]] = 0.5, 0.8
            zero = [(21, 31 + 2 * k), (500, 17 + k)]  # at one store
            days[item] = {"unlisted": 3 * WEEK, "suspect": 48 + 3 * k, "set aside": len(aside) * WEEK, "a lift above 8": 4 * WEEK, "lasting": 12 * WEEK,
                          "other": (len(aside) + 6) * WEEK, "off the reference in the fit": 18 * WEEK, "not scored": sum(w >= 59 for w in aside) * WEEK + 17 + k}
        elif dept != "FOODS_1" and k < 5:
            cheap = 30 + 3 * np.arange(6 + 2 * k + (dept == "FOODS_2"))
            ratio[cheap], one_store = (0.9, 0.8, 0.7)[k % 3], cheap[-1:]
        for store, state in STORES.items():
            here = ratio.copy()
            here[one_store if store != first_store else []] = 1
            cents = np.rint(regular * here).astype(int)
            mean = 6 * np.exp(0.15 * np.sin(2 * np.pi * np.arange(T) / 7)) * here[week] ** (-3.5 if dept == "FOODS_1" else -3.2)
            y = rng.negative_binomial(5, 5 / (5 + mean))
            y[week < listed_from] = 0
            for start, length in zero if store == first_store else ():
                y[start:start + length] = 0
            sales[item, dept, "FOODS", store, state] = y.tolist()
            prices += [(store, item, w, f"{cents[w] / 100:.2f}") for w in range(listed_from, WEEKS)]
    calkit.write(folder, sales, prices, days=T, calendar_days=7 * WEEKS, events=[(d, "SIM_event", "SIM_type") for d in range(40, 1000, 90)],
                 snap={(state, d) for state in ("CA", "TX") for d in range(1, 7 * WEEKS + 1) if d % 30 < 9})
    return {kind: {item: v[kind] for item, v in days.items()} for kind in next(iter(days.values()))}


@pytest.fixture(scope="module", params=[1, 4], ids=["one item", "four items"])
def scarce(request, tmp_path_factory):
    """T2.4's program on such a set, with one candidate. Every dispersion is below the floor, so that the block on their
    holdout score is about all items."""
    folder, out = (tmp_path_factory.mktemp("scarce") / name for name in ("files", "out"))
    days = write_files(folder, request.param)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(model, "candidates", lambda: [model.Spec(False, 0, "event_type", 0)])
        patch.setattr(fit, "K_MIN", 1e5)
        fit.run(folder, OPERATING, out, simulated=True, jobs=1)
    read = lambda name: json.loads((out / name).read_text())
    return SimpleNamespace(n=request.param, days=days, result=read("result.json"), whole=read("blobs/result_with_small_groups.json"), skus=read("blobs/skus.json"))


# ---------------------------------------------------------------- what an outsider can do with the open record
OF_ITEMS = ("items", "skus_with_such_days", "item_stores", "item_stores_with_no_sale", "items_with_an_unscored_holdout_day")


def given(x) -> set:
    """The whole numbers above 1 in a part of a record that count no items; and the two whose ratio a share or a mean with all
    its digits is, up to a common factor of 8 at most."""
    if isinstance(x, (dict, list)):
        return set().union(*map(given, [v for k, v in x.items() if k not in OF_ITEMS] if isinstance(x, dict) else x))
    if isinstance(x, (bool, str)) or x in (None, 0, 1):
        return set()
    if x == int(x):
        return {int(x)}
    ratio = Fraction(x).limit_denominator(40_000)
    if x == round(x, 3) or abs(x - ratio) > 1e-14:
        return set()
    return {k * part for part in (ratio.numerator, ratio.denominator) for k in range(1, 9)}


def worked_out(record) -> set:
    """Every number of days that the tables of days give an outsider: those in them, two of them together, and what is left when
    one or two are taken from another, or from all days of a group of five or more, to the last dev day or in a window. The
    number of scored holdout days is not among them: event 3917 lets it stand, for a look (the test below)."""
    parts = [record[k] for k in ("days", "lift_above_8")] + [record["dispersion_limits"]["holdout"]]
    parts += [d.get(k) for d in record["departments"] for k in ("share_off_reference", "lasting_share_at_level", "price_variation")]
    found = given(parts)
    every = {size * 2 * span for size in {record["metrics"]["skus"]} | {g["items"] for g in groups(record)} for span in (LAST_DEV, 180) if size >= 5}
    taken = found | {a + b for a, b in combinations(found, 2)}
    return taken | {abs(a - b) for a in found | every for b in taken}


def test_no_number_of_days_of_one_to_four_items_can_be_worked_out(scarce):
    """Event 3917's test, on the open file alone: the days of each kind, of one of these items or of all of them, alone or
    with those of another kind."""
    of_kind = [set(d.values()) | {sum(d.values())} for d in scarce.days.values()]
    together = {a + b for x, y in combinations(scarce.days.values(), 2) for a, b in [(sum(x.values()), sum(y.values()))]}
    closed = set().union(*of_kind) | together
    assert len(closed) > 20 and not closed & worked_out(scarce.result)


def test_the_closed_record_says_how_many_items_have_such_days(scarce):
    """And the sets are what they are meant to be: each table that is closed is about exactly these items, and its number is
    theirs, as the files were written."""
    whole, sums, first = scarce.whole, {kind: sum(d.values()) for kind, d in scarce.days.items()}, scarce.whole["departments"][0]
    assert {kind: (whole["days"][name]["items"], whole["days"][name]["days"]) for kind, name in (("suspect", "suspect"), ("set aside", "outside_span"))} == {
        kind: (scarce.n, sums[kind]) for kind in ("suspect", "set aside")}
    assert {k: (x["items"], x["days"]) for k, x in first["share_off_reference"].items()} == {k: (scarce.n, sums[k]) for k in ("lasting", "other")}
    listed = 2 * LAST_DEV * first["items"] - sums["unlisted"]
    assert all(x["share"] == x["days"] / listed for x in first["share_off_reference"].values())
    kinds = lambda lasting: {"by_kind": {"lasting": {"items": lasting}, "other": {"items": scarce.n}}}
    assert first["lasting_share_at_level"] == {"0.8": of_days(scarce.n, 0, 0.0) | kinds(0), "0.9": of_days(scarce.n, sums["lasting"], 12 / 14) | kinds(scarce.n)}
    assert whole["lift_above_8"]["data"] == {"items": 16 + scarce.n, "skus_with_such_days": scarce.n}
    assert first["price_variation"]["fitted_days_off_reference"]["items"] == first["price_variation"]["sd_log_price_ratio"]["items"] == scarce.n
    own = {x["item"]: x for x in scarce.skus}
    for kind, key in (("set aside", "days_set_aside_by_price"), ("a lift above 8", "days_with_a_lift_above_8"), ("off the reference in the fit", "fitted_days_off_reference")):
        of_the_few = scarce.days[kind]
        assert {i: x[key] for i, x in own.items() if i in of_the_few} == of_the_few
        assert key == "fitted_days_off_reference" or not any(x[key] for i, x in own.items() if i not in of_the_few)
    # no other table has a number of days without that of the items that have them
    counted = lambda x: [y for v in x.values() for y in counted(v)] + [x] * ("days" in x) if isinstance(x, dict) else [y for v in x for y in counted(v)] if isinstance(x, list) else []
    assert [x for x in counted(whole) if not isinstance(x["days"], dict) and "items" not in x] == [whole["holdout_checks"]]
    # the scored days of the holdout stay, so the record says how many items have others: one to four, and the file stays out of git
    for r in (whole, scarce.result):
        assert r["days"]["items_with_an_unscored_holdout_day"] == scarce.n
        assert (16 + scarce.n) * 2 * 180 - r["holdout_checks"]["days"] == sums["not scored"] and r["candidates"][0]["holdout_days"] == r["holdout_checks"]["days"]


def test_the_open_record_says_that_such_a_number_is_missing_and_why(scarce):
    """env_spec 5.3 asks for the share of suspect days by shelf-life class and section 6 for the lasting share at a level. A
    table of one to four items gives their number and the reason. In a table by class the others are closed with it."""
    r, few = scarce.result, {"items": scarce.n, **CLOSED}
    assert "fewer than five items" in fit.TOO_FEW and fit.WHOLE in fit.TOO_FEW
    first = r["departments"][0]
    assert r["days"]["suspect"] == r["days"]["outside_span"] == few and first["share_off_reference"] == {"lasting": few, "other": few}
    assert first["lasting_share_at_level"] == {"0.8": few, "0.9": few}
    assert first["price_variation"] == {"fitted_days_off_reference": few, "sd_log_price_ratio": few}
    for name in ("suspect", "outside_span"):
        by_class = [x[name] for x in r["days"]["by_class"].values()]
        assert all(set(x) == {"items", "says"} for x in by_class) and sum(x["items"] for x in by_class) == scarce.n
    assert all(x["items"] >= 5 for x in r["days"]["by_class"].values())
    # what five items have is shown
    for d in r["departments"][1:]:
        x = d["share_off_reference"]
        assert x["lasting"] == {"items": 0, "share": 0.0} and x["other"]["items"] == 5 and 0.05 < x["other"]["share"] == round(x["other"]["share"], 3)
        assert d["lasting_share_at_level"]["0.9"] == {"items": 5, "share": 0.0, "by_kind": {"lasting": {"items": 0}, "other": {"items": 5}}}


def test_the_floors_score_comes_without_its_days(scarce):
    """env_spec 5.1 asks for the number of item-stores and the two scores. From all days of theirs the scored ones would
    leave those that a few of the items lost."""
    for r in (scarce.whole, scarce.result):
        held = r["dispersion_limits"]["holdout"]
        assert set(held) == {"items", "item_stores", "score_at_k_min", "score_at_k_hat"} and held["items"] == 16 + scarce.n and held["item_stores"] == 2 * held["items"]


# ---------------------------------------------------------------- a kind of days, as it is written
def test_a_share_of_days_loses_its_digits_and_its_number_of_days():
    """With all its digits a share is a fraction that gives both numbers of days back, and so the days without a price record,
    which one to four items of a class may have: 41 of 5,906 listed days are 0.00694209..., and 5,920 less 5,906 are 14."""
    assert given(41 / 5906) >= {41, 5906} and given(0.007) == set()
    assert fit.published({"a": of_days(5, 41, 41 / 5906), "b": of_days(0, 0, 0.0), "c": of_days(4, 41, 41 / 5906)}) == {
        "a": {"items": 5, "share": 0.007}, "b": {"items": 0, "share": 0.0}, "c": {"items": 4, **CLOSED}}


def test_a_level_says_how_many_items_have_a_lasting_day_there_and_how_many_another():
    """Six items cost 2.00 at one store. One costs a tenth less from week 30 on, which is its reference price thirteen weeks
    later. The others cost a tenth less for a week each."""
    weekly, week = np.full((6, 1, 60), 200), np.arange(60 * 7) // 7
    weekly[0, 0, 30:] = weekly[range(1, 6), 0, range(34, 44, 2)] = 180
    panel = SimpleNamespace(items=None, stores=None, depts=["FOODS_1"] * 6, cents=weekly[..., week], reference=rules.reference_price(weekly)[..., week])
    files = SimpleNamespace(prices=lambda *a: weekly, calendar=SimpleNamespace(week=week))
    assert fit.price_reports(files, panel, {"train": [(1, 60 * 7)]})["FOODS_1"]["lasting_share_at_level"] == {
        "0.9": of_days(6, 13 * 7, 13 / 18) | {"by_kind": {"lasting": {"items": 1}, "other": {"items": 5}}}}


def test_the_lasting_share_at_a_level_is_closed_if_few_items_have_the_others():
    """One less the share is that of the other days at or beyond the level. So it is closed if one to four items have a day
    there at all, a lasting one, or another one."""
    kinds = lambda lasting, other, **note: {"by_kind": {"lasting": {"items": lasting, **note}, "other": {"items": other, **note}}}
    at = lambda n, *of: of_days(n, 30, 0.25) | kinds(*of)
    assert fit.published({"0.7": at(4, 0, 4), "0.8": at(9, 3, 9), "0.9": at(9, 9, 1), "1.1": at(9, 5, 8), "1.2": at(9, 0, 9)}) == {
        "0.7": {"items": 4, **CLOSED}, "0.8": {"items": 9} | kinds(3, 9, **CLOSED), "0.9": {"items": 9} | kinds(9, 1, **CLOSED),
        "1.1": {"items": 9, "share": 0.25} | kinds(5, 8), "1.2": {"items": 9, "share": 0.25} | kinds(0, 9)}


def test_if_one_class_has_too_few_items_with_such_days_no_class_gives_its_share():
    """And the share of all classes stays. The other kinds of days are not touched."""
    of = lambda items, *n: {"items": items, "suspect": of_days(n[0], 10 * n[0], 0.1234), "outside_span": of_days(n[1], n[1], 0.0321)}
    r = {"suspect": of_days(12, 120, 0.1234), "outside_span": of_days(18, 18, 0.0321), "by_class": {"A": of(15, 3, 7), "B": of(15, 9, 5), "C": of(20, 0, 6)}}
    assert fit.published(r) == {"suspect": {"items": 12, "share": 0.123}, "outside_span": {"items": 18, "share": 0.032}, "by_class": {
        c: {"items": k, "suspect": {"items": a, **CLOSED}, "outside_span": {"items": b, "share": 0.032}} for c, k, a, b in (("A", 15, 3, 7), ("B", 15, 9, 5), ("C", 20, 0, 6))}}


# ---------------------------------------------------------------- a group's distribution
def equations(n, x) -> list:
    """What a table says of a group's n values in ascending order, as rows of a linear system: numpy's quantiles, the mean and the ends."""
    rows = {"smallest": np.eye(n)[0], "largest": np.eye(n)[-1], "mean": np.full(n, 1 / n)}
    for name, q in QUANTILES.items():
        rows[name] = np.array([np.quantile(unit, q) for unit in np.tri(n)[::-1]])  # by how much it rises if the values from the k-th on rise
        rows[name] = rows[name] - np.append(rows[name][1:], 0)
    return [rows[name] for name in x if name in rows]


def test_a_groups_numbers_do_not_give_every_one_of_its_values():
    """Event 3917, place 5: the five quantiles of five values are five equations. For five the median is given alone. A mean
    would be one more equation, and times the number of items the days of a few of them."""
    v = np.random.default_rng(5).normal(size=7)
    assert equations(7, QUANTILES) @ np.sort(v) == pytest.approx([np.quantile(v, q) for q in QUANTILES.values()])
    assert np.linalg.matrix_rank(equations(5, QUANTILES)) == 5
    for n in range(5, 60):
        x = fit.summary(np.arange(n) / 7)
        assert x["items"] == n and set(x) - {"items"} == (set(QUANTILES) if n > 5 else {"median"}) and x["median"] == pytest.approx((n - 1) / 14)
        assert np.linalg.matrix_rank(equations(n, x)) < n
    assert fit.summary([]) == {"items": 0}


def test_the_price_variation_is_that_of_the_items_whose_price_moved(scarce):
    """Of six items one never left its reference price. Beside its 0 the quantiles of all six would give the days of the other
    five. So the table is about those five, and of five it gives the median."""
    own = {x["item"]: x for x in scarce.skus}
    for d in scarce.result["departments"][1:]:
        moved = [x for x in own.values() if x["dept"] == d["dept"] and x["fitted_days_off_reference"]]
        assert len(moved) == 5 and d["items"] == {"FOODS_2": 5, "FOODS_3": 6}[d["dept"]]
        for key, x in d["price_variation"].items():
            assert x == {"items": 5, "median": np.median([e[key] for e in moved])}
