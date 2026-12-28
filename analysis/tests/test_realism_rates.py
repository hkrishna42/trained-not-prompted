"""T2.10a: how the realism report's verdicts are tested (analysis/realism/rates.py). "4" is a section of
docs/review_responses/T2.10a-definitions.md. Everything here is simulated."""
import csv
import json
import math
from dataclasses import replace
from datetime import date

import numpy as np
import pytest
from realism_kit import made, write_count
from scipy.stats import nbinom

from analysis.calibration import fit, m5, rules, simulate
from analysis.realism import compare, rates, report, sides

CONFIG = json.loads(rates.CONFIG.read_text())
ONE = {name: {"one": np.arange(60)} for name in compare.COMPARISONS}


def small(kind, **changes):
    """A set of a kind, cut to 25 items and M5 to 1,040 days, so that a fit takes a second."""
    c = json.loads(json.dumps(CONFIG))
    c |= {"T": 1040, "sets_of_each_kind": 2, "least_sets": 2, "first_seed": {k: seed + 100 for k, seed in c["first_development_seed"].items()}}  # no test makes a counted set
    c["sets"]["common"] |= {"days": 652, "calendar_days": 665, "items": {"FOODS_1": 9, "FOODS_2": 8, "FOODS_3": 8}, "promotion_rate": [0.1, 0.2]}
    c["sets"][kind] |= changes
    return c


# ---------------------------------------------------------------- the config
def tail(count, n, rate, upper):
    """P(at least, or at most, `count` of n), added up term by term."""
    return math.fsum(math.comb(n, x) * rate**x * (1 - rate) ** (n - x) for x in (range(count, n + 1) if upper else range(count + 1)))


def test_the_marks_fail_on_counts_less_likely_than_one_in_a_thousand():
    """The file's marks are the definitions' (section 4), and the rule gives them; so it does for the numbers of sets between."""
    assert [t["fails_at"] for t in CONFIG["targets"]] == [{"200": 22, "100": 14}, {"200": 59}, {"200": 141, "100": 66}, {"200": 22, "100": 14}]
    for t in CONFIG["targets"]:
        assert {n: rates.fails_at(int(n), t, 0.001) for n in t["fails_at"]} == t["fails_at"]
        rate, upper = t.get("at_most", t.get("at_least")), "at_most" in t
        for n in (100, 137, 200):
            c = rates.fails_at(n, t, 0.001)
            assert tail(c, n, rate, upper) < 0.001 <= tail(c - 1 if upper else c + 1, n, rate, upper)


def test_the_seeds_are_nobody_elses():
    counted, development = ([range(CONFIG[key][k], CONFIG[key][k] + CONFIG["sets_of_each_kind"]) for k in rates.KINDS] for key in ("first_seed", "first_development_seed"))
    every = [x for r in counted + development for x in r]
    theirs = {s["seed"] for s in json.loads(simulate.CONFIG.read_text())["sets"].values()}
    stopped = {first + n for first in (20270001, 20271001, 20272001) for n in range(200)}  # the count that stopped had them, and they are free for trials since (D-0405)
    assert len(every) == len(set(every)) == 6 * 200 and not set(every) & (theirs | stopped | {20261223, 20261224, 20279901})  # protocol 7's two, and this folder's test kit


def test_the_days_are_those_that_the_report_may_see():
    c, win = CONFIG["sets"]["common"], m5.windows(CONFIG["T"])
    assert c["days"] == win["last_dev_day"] == 1553 and c["calendar_days"] % 7 == 0 and c["calendar_days"] >= c["days"] + 3
    assert date.fromisoformat(c["start_date"]) == date(2011, 1, 29) and sum(c["stores"].values()) == 6 and sum(c["items"].values()) == m5.N_ITEMS


def test_where_the_true_elasticities_lie():
    """nb and zinb: inside both bands, 5 standard deviations deep. edges: one group of five items or more at each edge, each
    from one class, and the errors no larger than a tenth."""
    bands = json.loads(fit.OPERATING.read_text())["classification_band"]
    items = [f"{d}_{n + 1:03d}" for d, k in CONFIG["sets"]["common"]["items"].items() for n in range(k)]
    for kind in rates.KINDS:
        s = CONFIG["sets"][kind]
        sources = {i: {rules.source_of(s["elasticity_mean"][i[:7]] + z * s["elasticity_sd"], 0.0, rules.band_of(c, bands))["source"] for z in (-5, 0, 5)} for i, c in zip(items, rules.shelf_classes(items), strict=True)}
        assert all(len(x) == 1 for x in sources.values())
        n = {x: sum(v == {x} for v in sources.values()) for x in ("data", "edge_inelastic", "edge_elastic")}
        assert n == ({"data": 21, "edge_inelastic": 16, "edge_elastic": 13} if kind == "edges" else {"data": 50, "edge_inelastic": 0, "edge_elastic": 0})


# ---------------------------------------------------------------- the truth behind a set
@pytest.mark.parametrize("kind", ["nb", "zinb"])
def test_the_truth_is_the_generators(kind, monkeypatch):
    """Mean demand, k and zero share of every item-store and day as the generator handed them to storegym's quantile."""
    seen, real = [], simulate.quantile
    monkeypatch.setattr(simulate, "quantile", lambda u, lam, k, pi: seen.append((np.array(lam), k, pi)) or real(u, lam, k, pi))
    m = rates.make(kind, 20279002, small(kind))
    order = [i * 6 + s for i in range(25) for s in range(6)]
    names = [(i, s) for d, n in (("FOODS_1", 9), ("FOODS_2", 8), ("FOODS_3", 8)) for i in [f"{d}_{k + 1:03d}" for k in range(n)] for s in ("SIM_CA_1", "SIM_CA_2", "SIM_TX_1", "SIM_TX_2", "SIM_WI_1", "SIM_WI_2")]
    at = [names.index((i, s)) for i in m.sales.panel.items for s in m.sales.panel.stores]
    assert sorted(at) == order and len(seen) == 150
    listed, days = m.record.listed, m.record.y.shape[1]
    lam = np.array([seen[j][0] for j in at])
    assert m.data.lam[listed] == pytest.approx(lam[listed], rel=1e-6)  # the generator keeps its levels in single precision
    assert m.data.k[:, 0].tolist() == [seen[j][1] for j in at]
    out = np.broadcast_to(m.data.pi, (150, days)) == 1
    assert np.array_equal(out.any(axis=1).sum() > 30, kind == "zinb") and not m.record.y[out].any()
    assert np.where(out, 0, m.data.pi - np.array([[seen[j][2]] for j in at])) == pytest.approx(0)


def test_the_right_simulator_departs_from_the_sales_only_by_its_own_rules():
    """With elasticities inside their bands and no stockout it is the sales' own demand. At an edge it is a tenth off."""
    m = rates.make("nb", 20279003, small("nb"))
    assert set(m.sources) == {"data"} and np.array_equal(m.right.lam, m.data.lam) and m.right.pi.max() == m.data.pi.max() == 0
    e = rates.make("edges", 20279603, small("edges"))
    band = {i: rules.band_of(c, json.loads(fit.OPERATING.read_text())["classification_band"]) for i, c in zip(e.sales.panel.items, rules.shelf_classes(e.sales.panel.items), strict=True)}
    for n, (i, source) in enumerate(zip(e.sales.panel.items, e.sources, strict=True)):
        b, true = e.right.b[6 * n, 0], e.data.b[6 * n, 0]
        assert b == pytest.approx({"data": true, "edge_elastic": 1 / band[i][0], "edge_inelastic": 1 / band[i][1]}[source]) and abs(math.log(true / b)) < 0.12
    assert {x: e.sources.count(x) >= 5 for x in ("edge_elastic", "edge_inelastic")} == {"edge_elastic": True, "edge_inelastic": True}
    already = rates.sizes(e)["response too strong"]["the limit"]
    for row, true, edge in (("set at the low edge", 2.6, 1 / 0.35), ("set at the high edge", 4.4, 1 / 0.25)):
        assert already[row]["without"] == pytest.approx(3 * math.log(edge / true, 3), abs=0.06)  # a quarter of the limit, each its own way


def test_the_volume_groups_are_t24s():
    """Protocol 3.4's groups, from sales in the train windows alone."""
    m = rates.make("nb", 20279004, small("nb"))
    first, last = m5.windows(1040)["train"][0][0], m5.windows(1040)["train"][-1][1]
    assert (first, last) == (265, 444)
    units = m.sales.panel.y[:, :, first - 1:last].sum(axis=(1, 2))
    ranked = [m.volume[i] for i in np.argsort(-units, kind="stable")]
    assert ranked == sorted(ranked) and [ranked.count(g) for g in range(1, 6)] == [5] * 5


def test_an_item_that_the_rule_leaves_out_takes_its_stockouts_with_it(tmp_path):
    """Expected, 19 (D-0405). Protocol 3.4 leaves out an item that sold on fewer than a tenth of its train days, and the set has its
    stockouts all the same. The first count stopped at one. The others' stockouts stay where they are, and no row is missing."""
    c, seed = small("zinb", level_mean=0.1, stockout_share=1.0), 20279321
    c["sets"]["common"]["items"] = dict.fromkeys(("FOODS_1", "FOODS_2", "FOODS_3"), 10)
    truth = simulate.generate("zinb", {**c["sets"]["common"], **c["sets"]["zinb"], "seed": seed}, tmp_path)["truth"]
    first = rates.first_part("zinb", seed, c)
    m = rates.make("zinb", seed, c)
    items, stores = m.sales.panel.items, m.sales.panel.stores
    assert {x["item"] for x in truth["items"]} - set(items) == {"FOODS_1_005"} and len(items) == 29 and sum(x["item"] == "FOODS_1_005" for x in truth["stockouts"]) == 12
    empty = np.zeros(m.record.y.shape, dtype=bool)
    for x in truth["stockouts"]:
        if x["item"] in items:
            empty[6 * items.index(x["item"]) + stores.index(x["store"]), x["first_day"] - 1:x["first_day"] - 1 + x["days"]] = True
    assert np.array_equal(np.broadcast_to(m.data.pi, empty.shape) == 1, empty) and empty.any(axis=1).all() and not m.record.y[empty].any()
    five = [f"volume group {g}" for g in range(1, 6)]
    assert first["rows"] == {"daily_sales": five, "zero_days": five, "weekdays": ["FOODS_1", "FOODS_2", "FOODS_3"], "prices": ["drawn from the data"], "high_days": five}
    second = rates.second_part(first, c)
    assert "failed" not in second and all(second["verdicts"]["right", values, None][name, row] for values in ("fitted", "true") for name, of in first["rows"].items() for row in of)


# ---------------------------------------------------------------- the planted faults
def test_what_each_fault_does_to_the_simulator():
    _, s = made(seed=3, items=10, stores=6, zero_share=0.2)
    n, size = 60, np.full((60, 1), 0.4)
    z = lambda x: x.pi + (1 - x.pi) * x.p0
    put = {name: f.put for name, f in rates.FAULTS.items()}
    assert put["k too small"](s, 5 * size, None).k == pytest.approx(s.k / 2) and put["tail too light"](s, 5 * size, None).k == pytest.approx(s.k * 2)
    assert put["k too small"](s, 1e9 * size, None).k.max() == 0.01 and put["tail too light"](s, 1e9 * size, None).k.min() == 1e6  # the simulator's bounds
    many, few = put["too many zero days"](s, size, None), put["too few zero days"](s, size, None)
    assert 1 - z(many) == pytest.approx(0.6 * (1 - z(s))) and z(few) == pytest.approx(0.6 * z(s))
    for x in (many, few):  # a day with a sale sells as before
        assert x.lam is not None and np.array_equal(x.k, s.k) and x.lam == pytest.approx(s.lam)
    strong, weak = put["response too strong"](s, 5 * size, None), put["response too weak"](s, 5 * size, None)
    assert strong.b == pytest.approx(2 * s.b) and weak.b == pytest.approx(s.b / 2)
    late = put["weekdays late"](s, np.ones((n, 1)), np.full((n, 420), 0.25))
    assert late.log_mean == pytest.approx(s.log_mean + 0.25) and {f.comparison for f in rates.FAULTS.values()} == set(compare.COMPARISONS)


def test_moved_all_the_way_the_weekday_effects_come_a_day_late():
    m = rates.make("nb", 20279005, small("nb"))
    late = rates.FAULTS["weekdays late"].put(m.right, np.ones((150, 1)), m.shift).log_mean - m.right.log_mean
    effects = np.array(CONFIG["sets"]["common"]["weekday"])
    for j, dept in ((0, m.depts[0]), (149, m.depts[-1])):
        for d in range(500, 507):
            wd = m.sales.calendar.dates[d].weekday()
            assert late[j, d] == pytest.approx(CONFIG["sets"]["common"]["weekday_scale"][dept] * (effects[wd - 1] - effects[wd]))


def test_the_sizes_reach_the_limit_and_twice_the_limit():
    """The true difference of the simulator with each fault, from the true values by scipy's distribution where it is short to
    write, and in units of the limit everywhere."""
    m = rates.make("nb", 20279006, small("nb"))
    found, groups = rates.sizes(m), rates.groups_of(m, m.sources)
    assert set(found) == set(rates.FAULTS) and all(set(x) == {"the limit", "twice the limit"} for x in found.values())
    on = slice(-180, None)
    for name, by_times in found.items():
        for times, by_row in by_times.items():
            t = {"the limit": 1, "twice the limit": 2}[times]
            assert set(by_row) == set(rates.planned(groups, m.record)[rates.FAULTS[name].comparison])
            assert all(x["difference"] == pytest.approx(t, abs=2e-3) for x in by_row.values() if x["size"] is not None)
    size = lambda name, times, row: found[name][times][row]["size"]
    # 2.4: f is divided by the number that the elasticities are multiplied by. The right simulator's lies just below 1, because
    # the data's long runs without a sale are left out of its expected sales, and they are rarer in cheap weeks
    f = rates.true_rows(m, m.right, {"prices": groups["prices"]})[0]["estimate"]
    assert 0.98 < f < 1
    for name, by_times in found.items():  # without a fault this simulator is the sales' own demand, but for that
        already = {"response too strong": -3 * math.log(f, 3), "response too weak": 3 * math.log(f, 3)}.get(name, 0)
        assert all(x["without"] == pytest.approx(already, abs=1e-9) for by_row in by_times.values() for x in by_row.values())
    for t in (1, 2):
        times = ("the limit", "twice the limit")[t - 1]
        assert size("response too strong", times, "drawn from the data") == pytest.approx(f * 3 ** (t / 3), rel=1e-3)
        assert size("response too weak", times, "drawn from the data") == pytest.approx(3 ** (t / 3) / f, rel=1e-3)
    # 2.5: at twice the limit the recorded share is twice the simulated one, at the limit 1.5 times
    mine = groups["high_days"]["volume group 1"]
    lam, k = m.data.lam[mine][:, on], m.data.k[mine]
    k2 = k * size("tail too light", "twice the limit", "volume group 1")
    c = nbinom.ppf(0.95, k2, k2 / (k2 + lam))
    assert nbinom.sf(c, k, k / (k + lam)).mean() / nbinom.sf(c, k2, k2 / (k2 + lam)).mean() == pytest.approx(2, abs=0.01)
    # 2.2: with no stockout, too many zero days over all days are a share of the selling days, worked out by hand
    mine = groups["zero_days"]["volume group 2"]
    zero = nbinom.pmf(0, m.data.k[mine], m.data.k[mine] / (m.data.k[mine] + m.data.lam[mine][:, on])).mean()
    limit = compare.compare(m.record, m.right, {"zero_days": {"volume group 2": mine}})[0]["limit"]
    assert size("too many zero days", "the limit", "volume group 2") == pytest.approx(limit / (1 - zero), rel=2e-3)


def test_a_row_that_no_size_can_move_far_enough_has_none():
    """The slowest sellers' tail cannot be made too light by twice the limit: the Poisson's is not that much lighter."""
    m = rates.make("nb", 20279007, small("nb", level_mean=-0.6))
    slow = rates.sizes(m)["tail too light"]["twice the limit"]["volume group 5"]
    assert slow == {"size": None, "difference": None, "without": pytest.approx(0, abs=1e-9)}


def test_a_fault_of_the_zero_days_is_sized_by_the_limit_that_the_report_will_use():
    """2.2's limit comes from the recorded sales, not from what was to be expected of them. At this level the group's share of
    zero days sets the limit, and neither its floor nor its cap does."""
    m = rates.make("nb", 20279009, small("nb", level_mean=1.4))
    row, mine = "volume group 3", rates.groups_of(m, m.sources)["zero_days"]["volume group 3"]
    limit = compare.compare(m.record, m.right, {"zero_days": {row: mine}})[0]["limit"]
    expected = compare.compare(m.record, m.right, {"zero_days": {row: mine}}, seen=compare.Simulated(m.record, m.data))[0]["limit"]
    assert 0.01 < limit < 0.05 and abs(limit / expected - 1) > 0.01
    x = rates.sizes(m)["too few zero days"]["the limit"][row]["size"]
    wrong = rates.FAULTS["too few zero days"].put(m.right, np.full((150, 1), x), None)
    truth = compare.compare(m.record, wrong, {"zero_days": {row: mine}}, seen=compare.Simulated(m.record, m.data))[0]
    assert truth["after_the_rule"]["estimate"] == pytest.approx(-limit, rel=2e-3)


def test_a_simulators_own_difference():
    """In units of the limit and in the direction of the fault: the right one's is what the sizes call `without`, and one that is made
    wrong by the limit's size is off by the limit there. The opposite fault sees it the other way, and less of it the slower the
    group sells, because its zero days then stand in long runs, which the rule leaves out (2.2)."""
    m = rates.make("nb", 20279010, small("nb"))
    groups, found = rates.groups_of(m, m.sources), rates.sizes(m)
    right = rates.own_differences(m, m.right, groups)
    assert set(right) == set(rates.FAULTS)
    for name, by_row in right.items():
        assert by_row == pytest.approx({row: x["without"] for row, x in found[name]["the limit"].items()}, abs=1e-9)
    size = rates.at_each(m, rates.FAULTS["too many zero days"], {row: x["size"] for row, x in found["too many zero days"]["the limit"].items()})
    wrong = rates.own_differences(m, rates.FAULTS["too many zero days"].put(m.right, size, None), groups)
    few = list(wrong["too few zero days"].values())
    assert list(wrong["too many zero days"].values()) == pytest.approx([1.0] * 5, abs=2e-3) and few[0] == pytest.approx(-1, abs=0.01) and few == sorted(few) and few[-1] < -0.5
    two_items = {**groups, "prices": {row: mine[:12] for row, mine in groups["prices"].items()}}
    assert rates.own_differences(m, m.right, two_items)["response too weak"] == {"drawn from the data": None}


# ---------------------------------------------------------------- 1.4, in the count too
def test_the_sets_own_list_price_takes_no_day_away():
    """The count goes through the report's code, with the set's list price as the worlds' (event 3591, A2), and its rows are what they
    were. With a list price that is far too high for one item, days go, on both sides, and are counted. A set's record has the fitted
    simulator's own difference, not the true one's."""
    m, c = rates.make("nb", 20279011, small("nb")), small("nb")
    window, listed = slice(-180, None), m.record.listed[:, -180:]
    fitted = sides.held_out(m.sales, m.spec, m.bands, 8.0)
    ours, true, lost = rates.one_set_of_days(m, fitted)
    assert lost == 0 and np.array_equal(ours.side.inside[:, window] & listed, fitted.side.inside[:, window] & listed) and np.array_equal(true.right.inside[:, window], ours.side.inside[:, window])
    groups = rates.groups_of(m, [x["source"] for x in fitted.items])
    draws = compare.draws(int(m.record.week[-1]) + 1)
    few = compare.Draws(draws.weeks[:50], lambda n: draws.items(n)[:50])
    assert compare.compare(m.record, ours.side, groups, few) == compare.compare(m.record, fitted.side, groups, few)
    cents = sides.flat(m.sales.panel.cents)
    moved = replace(m, right=replace(m.right, inside=rules.chargeable(cents, np.where(np.arange(150)[:, None] < 6, np.rint(cents.max(axis=1, keepdims=True) * 1.9), cents.max(axis=1, keepdims=True)).astype(np.int64))))
    ours, true, lost = rates.one_set_of_days(moved, fitted)
    both = moved.right.inside[:, window] & fitted.side.inside[:, window]
    assert lost == (listed & fitted.side.inside[:, window] & ~both).sum() > 0 and np.array_equal(ours.side.inside[:, window], both) and np.array_equal(true.right.inside[:, window], both)
    second = rates.second_part(rates.first_part("nb", 20279011, c), c)
    assert second["days_lost"] == 0
    assert second["own"] == rates.own_differences(m, fitted.side, groups) != rates.own_differences(m, m.right, rates.groups_of(m, m.sources))


def test_the_days_of_a_set_are_asked_around_its_list_price():
    """As the worlds' are (1.4). In these sets no promotion is deeper than 0.8 and no price lies above the list price, so all are in."""
    m = rates.make("edges", 20279605, small("edges"))
    cents, listed = sides.flat(m.sales.panel.cents), m.record.listed
    regular = cents.max(axis=1, keepdims=True)
    assert np.array_equal(m.right.inside, rules.chargeable(cents, np.broadcast_to(regular, cents.shape))) and m.right.inside[listed].all()


def test_every_simulator_in_the_count_has_its_own_threshold_and_limit(monkeypatch):
    """2.5 in the count (event 3591, A1): a wrong simulator is never held against the right one's."""
    m, held_against, real = rates.make("nb", 20279012, small("nb")), [], compare.compare
    fitted = sides.held_out(m.sales, m.spec, m.bands, 8.0)
    monkeypatch.setattr(compare, "RESAMPLES", 50)
    compare.draws.cache_clear()
    monkeypatch.setattr(compare, "compare", lambda *a, **k: held_against.append(k.get("standard")) or real(*a, **k))
    got = rates.verdicts(m, fitted, rates.sizes(m))
    compare.draws.cache_clear()
    assert len(held_against) > 20 and set(held_against) == {None}
    assert all(x is None or len(x) == 3 and x[1] >= (x[0] == "unlike") for rows in got.values() for x in rows.values())
    assert {x[2] is None for at, x in got["right", "fitted", None].items() if x and at[0] == "prices"} == {True}


# ---------------------------------------------------------------- the count
def verdicts(n, **cells):
    """n sets of kind nb. cells: {look: {row: how many sets say so, by verdict}}, the rest "not settled". Only "unlike" has a
    difference, and no weeks hang together."""
    out = []
    for k in range(n):
        looks = {}
        for look, rows in cells.items():
            simulator, values, fault = look.split("|")
            for row, counts in rows.items():
                at, verdict = 0, "not settled"
                for v, c in counts.items():
                    if at <= k < at + c:
                        verdict = None if v == "none" else v
                    at += c
                looks.setdefault((simulator, values, fault or None), {})[tuple(row.split("|"))] = verdict and (verdict, verdict == "unlike", False)
        out.append({"kind": "nb", "seed": k, "verdicts": looks})
    return out


def count(sets, planned):
    return {(x["simulator"], x["fault"], x["row"]): x for x in rates.judged(sets, planned, CONFIG)}


def test_a_mark_is_missed_from_its_count_on():
    row = "daily_sales|volume group 1"
    planned = [{"kind": "nb", "simulator": s, "values": v, "fault": f, "comparison": "daily_sales", "row": "volume group 1"} for s, v, f in
               (("right", "fitted", None), ("twice the limit", "fitted", "k too small"), ("the limit", "true", "k too small"))]
    for unlike, found, within, expected in ((21, 142, 21, "holds"), (22, 141, 22, "missed")):
        sets = verdicts(200, **{"right|fitted|": {row: {"unlike": unlike}}, "twice the limit|fitted|k too small": {row: {"unlike": found}}, "the limit|true|k too small": {row: {"within the limit": within}}})
        got = count(sets, planned)
        assert {x["mark"] for x in got.values()} == {expected} and {x["sets"] for x in got.values()} == {200}
        assert got["right", None, "volume group 1"]["count"] == unlike and got["right", None, "volume group 1"]["fails_at"] == 22


def test_a_row_is_judged_over_the_sets_that_have_a_result_if_they_are_enough():
    row = "daily_sales|volume group 1"
    planned = [{"kind": "nb", "simulator": "right", "values": "fitted", "fault": None, "comparison": "daily_sales", "row": "volume group 1"}]
    for none, unlike, expected, fails in ((100, 13, "holds", 14), (100, 14, "missed", 14), (101, 0, "not tested", None)):
        got = count(verdicts(200, **{"right|fitted|": {row: {"none": none, "unlike": unlike}}}), planned)["right", None, "volume group 1"]
        assert (got["sets"], got["count"], got["mark"], got["fails_at"]) == (200 - none, unlike, expected, fails)


def test_a_difference_and_linked_weeks_are_counted_beside_the_verdicts():
    """The rate behind "a difference is there" (prof-stats r1) and how often chance passes 0.4 (definitions 4): over the sets with a
    result, and without a mark. 2.4 has no link between weeks, so it has no count of them."""
    said = [("within the limit", True, False)] * 5 + [("not settled", True, True)] * 3 + [("unlike", True, False)] * 2 + [("not settled", False, True)] * 4 + [None] * 6
    sets = [{"kind": "nb", "seed": n, "verdicts": {("right", "fitted", None): {("daily_sales", "volume group 1"): x, ("prices", "drawn from the data"): x and (*x[:2], None)}}} for n, x in enumerate(said)]
    got = count(sets, [])
    a, b = got["right", None, "volume group 1"], got["right", None, "drawn from the data"]
    assert [a[x] for x in ("sets", "unlike", "within the limit", "not settled", "a difference is there", "weeks hang together", "no result")] == [14, 2, 5, 7, 10, 7, 6]
    assert (b["a difference is there"], b["weeks hang together"], a["mark"], b["mark"]) == (10, None, None, None)


def test_what_the_right_simulator_is_itself_off_by():
    """The median of the sets, with the lines of the fault that it is measured against (prof-stats' first question)."""
    sets = verdicts(3, **{"the limit|fitted|k too small": {"daily_sales|volume group 1": {"unlike": 1}}, "the limit|true|k too small": {"daily_sales|volume group 1": {"unlike": 1}}})
    for s, x in zip(sets, (0.5, 0.1, None), strict=True):
        s["own"] = {"k too small": {"volume group 1": x}}
    lines = {x["values"]: x for x in rates.judged(sets, [], CONFIG)}
    assert lines["fitted"]["right_fitted_is_off_by"] == pytest.approx(0.3) and lines["true"]["right_fitted_is_off_by"] is None


def test_any_row_at_all_is_counted_over_every_set():
    a, b = "daily_sales|volume group 1", "zero_days|volume group 2"
    planned = [{"kind": "nb", "simulator": "right", "values": "fitted", "fault": None, "comparison": None, "row": "any row at all"}]
    sets = verdicts(200, **{"right|fitted|": {a: {"unlike": 30, "none": 170}, b: {"not settled": 20, "unlike": 38}}})  # sets 1 to 30, and 21 to 58
    got = count(sets, planned)["right", None, "any row at all"]
    assert (got["sets"], got["count"], got["fails_at"], got["mark"]) == (200, 58, 59, "holds")


def test_a_set_without_a_fit_has_no_result_and_is_named():
    sets = verdicts(200, **{"right|fitted|": {"daily_sales|volume group 1": {"unlike": 0}}})
    sets[7] = {"kind": "nb", "seed": 7, "verdicts": {}, "failed": "the fit did not converge"}
    planned = [{"kind": "nb", "simulator": "right", "values": "fitted", "fault": None, "comparison": "daily_sales", "row": "volume group 1"}]
    got = count(sets, [*planned, {**planned[0], "comparison": None, "row": rates.ANY}])
    assert got["right", None, "volume group 1"]["sets"] == 199 and rates.failed(sets) == [{"kind": "nb", "seed": 7, "why": "the fit did not converge"}]
    assert got["right", None, rates.ANY]["sets"] == 200  # this mark always counts over every set (event 3156, point 9)


def test_the_number_of_marks_is_the_files():
    """20 for the right simulator and 25 for each size of fault; in edges 22 and 29, because only there the edge groups have one."""
    for kind, right, each in (("nb", 20, 25), ("zinb", 20, 25), ("edges", 22, 29)):
        rows = {**{c: [f"volume group {g}" for g in range(1, 6)] for c in ("daily_sales", "zero_days", "high_days")}, "weekdays": ["FOODS_1", "FOODS_2", "FOODS_3"], "prices": list(sides.SOURCES)[:3 if kind == "edges" else 1]}
        marks = rates.marks_of(kind, rows, CONFIG)
        assert len(marks) == right + 2 * each == CONFIG["marks"][kind] and sum(m["simulator"] == "right" for m in marks) == right
        assert len({tuple(m.values()) for m in marks}) == len(marks)
    assert sum(CONFIG["marks"].values()) == 220


# ---------------------------------------------------------------- the program
def test_an_uncommitted_config_is_refused(monkeypatch, tmp_path):
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    monkeypatch.setattr(rates.recovery, "last_commit", lambda path: (_ for _ in ()).throw(SystemExit(f"{path.name} has uncommitted changes")))
    monkeypatch.setattr(rates, "make", None)
    with pytest.raises(SystemExit, match=r"rates\.json has uncommitted changes"):
        rates.main([])
    assert not list(tmp_path.iterdir())


@pytest.fixture
def program(monkeypatch, tmp_path):
    """The program on small sets of one kind, with 500 resamples, in this process."""
    def call(argv, c):
        path = tmp_path / "rates.json"
        path.write_text(json.dumps(c))
        out = tmp_path / "out"
        out.mkdir()
        monkeypatch.setenv("HARNESS_RUN_DIR", str(out))
        monkeypatch.setattr(rates, "CONFIG", path)
        monkeypatch.setattr(rates.recovery, "last_commit", lambda p: "c0ffee")
        monkeypatch.setattr(rates, "KINDS", ("nb",))
        monkeypatch.setattr(compare, "RESAMPLES", 500)
        compare.draws.cache_clear()
        rates.main(argv)
        return out
    yield call
    compare.draws.cache_clear()


def table(out, name):
    with open(out / "tables" / f"{name}.csv") as f:
        return list(csv.DictReader(f))


def test_it_stops_before_the_first_fit_if_a_fault_has_no_row(program, monkeypatch):
    rows = lambda m, fault: rates.planned(rates.groups_of(m, m.sources), m.record)[fault.comparison]
    none = lambda m: {name: {times: {row: {"size": None, "difference": None, "without": 0.0} for row in rows(m, fault)} for times in rates.TIMES} for name, fault in rates.FAULTS.items()}
    monkeypatch.setattr(rates, "sizes", none)
    monkeypatch.setattr(rates.sides, "held_out", None)
    with pytest.raises(SystemExit, match="k too small"):
        program([], small("nb"))


def test_from_the_config_to_the_marks(program):
    """Two sets, counted: every table and number of the results, with marks that two sets are enough for."""
    c = small("nb") | {"marks": {"nb": 70}}
    out = program(["--workers", "1"], c)
    before, result = (json.loads((out / name).read_text()) for name in ("marks_before_the_count.json", "result.json"))
    assert before["marks"] == 70 and before["with_a_size_in_enough_sets"] + len(before["without"]) == 70
    m = result["metrics"]
    assert m["marks"] == 70 == m["hold"] + m["missed"] + m["not_tested"] and m["sets"] == 2 and result["data_origin"] == "simulated"
    assert result["config"] == {"path": "rates.json", "commit": "c0ffee", "sha256": fit.sha256(rates.CONFIG)} and result["count"] == "the count"
    rows = table(out, "rates")
    assert len(rows) == len(result["rates"]) and {r["mark"] for r in rows} <= {"holds", "missed", "not tested", ""}
    ours = [r for r in result["rates"] if r["simulator"] == "right" and r["values"] == "fitted" and r["comparison"] == "zero_days"]
    assert len(ours) == 5 and all(r["sets"] == 2 == r["unlike"] + r["within the limit"] + r["not settled"] for r in ours)
    assert m["days_that_the_list_price_takes_away"] == 0
    sizes = table(out, "sizes")
    assert {int(r["seed"]) for r in sizes} == {20279101, 20279102} and len(sizes) == 2 * 2 * 25 and all(r["without"] and r["right_fitted"] for r in sizes)
    seen = table(out, "verdicts")
    assert {int(r["seed"]) for r in seen} == {20279101, 20279102} and len(seen) == 2 * (2 + 7 * 3)
    for r in result["rates"]:  # every number of a line is there to be counted again
        if r["row"] == rates.ANY:
            continue
        said = [x[f"{r['comparison']}, {r['row']}"].split("; ") for x in seen if (x["simulator"], x["values"], x["fault"]) == (r["simulator"], r["values"], r["fault"] or "")]
        said = [x for x in said if x not in (["no result"], [""])]
        assert [len(said), *(sum(word in x for x in said) for word in (*rates.VERDICTS, "a difference is there"))] == [r[k] for k in ("sets", *rates.VERDICTS, "a difference is there")]
        assert r["weeks hang together"] == (None if r["comparison"] == "prices" else sum("weeks hang together" in x for x in said))
    own = [float(x["right_fitted"]) for x in sizes if (x["fault"], x["times"], x["row"]) == ("too many zero days", "the limit", "volume group 5")]
    line = next(r for r in result["rates"] if (r["simulator"], r["values"], r["fault"], r["row"]) == ("the limit", "fitted", "too many zero days", "volume group 5"))
    assert line["right_fitted_is_off_by"] == pytest.approx(sum(own) / 2) and len(own) == 2
    assert result["bounds_on_k"].keys() == {"the fitting code", "storegym"} and result["code"]["realism"]["compare.py"] == fit.sha256(sides.HERE / "compare.py")
    read_back = report.counted(out)  # as T2.10's program reads it
    assert (read_back["run"], read_back["marks"], read_back["missed"], read_back["not_tested"]) == ("out", 70, m["missed"], m["not_tested"]) and read_back["says"]


def test_development_judges_nothing_and_uses_its_own_seeds(program):
    out = program(["--development", "1"], small("nb"))
    result = json.loads((out / "result.json").read_text())
    assert result["count"] == "development: no mark is judged" and result["metrics"]["sets"] == 1 and "missed" not in result["metrics"]
    assert {r["seed"] for r in table(out, "verdicts")} == {"20279001"} and all(r["mark"] is None for r in result["rates"])


def test_the_code_is_hashed_before_it_runs(monkeypatch, tmp_path):
    """A file edited while a long run goes on must not pass for the one that ran."""
    code, config = tmp_path / "compare.py", tmp_path / "rates.json"
    code.write_text("as it ran")
    config.write_text(rates.CONFIG.read_text())
    then = fit.sha256(code), fit.sha256(config)
    monkeypatch.setattr(sides, "HERE", tmp_path)
    monkeypatch.setattr(rates, "CONFIG", config)

    def edited():
        for file in (code, config):
            file.write_text(file.read_text() + " ")
    result = json.loads((write_count(tmp_path / "count", edited) / "result.json").read_text())
    assert (result["code"]["realism"], result["config"]["sha256"]) == ({"compare.py": then[0]}, then[1]) and then[0] != fit.sha256(code) and then[1] != fit.sha256(config)


def test_the_faults_that_leave_the_price_rows_alone_are_not_fitted_again():
    """k has no part in 2.4. The verdict that is taken over is the one that would be worked out."""
    m = rates.make("nb", 20279008, small("nb"))
    groups = rates.groups_of(m, m.sources)
    base = compare.compare(m.record, m.right, {"prices": groups["prices"]})
    k = rates.FAULTS["k too small"].put(m.right, np.full((150, 1), 4.0), None)
    assert compare.compare(m.record, k, {"prices": groups["prices"]}) == base and rates.same_prices(k, m.right)
    assert not any(rates.same_prices(rates.FAULTS[f].put(m.right, np.full((150, 1), 0.5), m.shift), m.right) for f in ("too few zero days", "weekdays late", "response too weak"))
    assert not rates.same_prices(replace(m.right, cap=2.0), m.right)
