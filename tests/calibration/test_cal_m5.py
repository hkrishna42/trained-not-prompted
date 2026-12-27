"""The reading side of T2.4's code: protocol 3.1 to 3.4's rules and the files in M5's layout.

Each expected value is worked out here from the protocol's text, never by calling the code under test."""
import hashlib
import inspect
import json

import numpy as np
import pytest
from calkit import write

from analysis.calibration import m5


def h(label, x):  # protocol 3.1, written out again
    return hashlib.sha256(f"prereg-v1|{label}|{x}".encode()).hexdigest()


# ---------------------------------------------------------------- protocol 3.1 to 3.3
def test_hash_is_the_one_shasum_gives():
    # printf 'prereg-v1|sku|FOODS_1_001' | shasum -a 256
    assert m5.prereg_hash("sku", "FOODS_1_001") == "fe947e6e8152d8061ea3d90bdf5e67ba246aee347911fd89b31cf983b5a8aaf2"


def test_store_split_takes_first_of_each_state_and_second_of_the_largest():
    states = {**{f"A{i}": "AA" for i in range(3)}, **{f"B{i}": "BB" for i in range(4)}, **{f"C{i}": "CC" for i in range(3)}}
    got = m5.split_stores(states)
    ordered = {st: sorted((s for s in states if states[s] == st), key=lambda s: h("store", s)) for st in ("AA", "BB", "CC")}
    assert got["test"] == [ordered["AA"][0], ordered["BB"][0], ordered["CC"][0]]
    assert got["reserve"] == ordered["BB"][1]
    assert sorted(got["train_dev"]) == sorted(set(states) - set(got["test"]) - {got["reserve"]})
    assert len(got["train_dev"]) == 6


def test_reserve_comes_from_the_first_state_alphabetically_on_a_tie():
    states = {"Z1": "ZZ", "Z2": "ZZ", "A1": "AA", "A2": "AA"}
    assert m5.split_stores(states)["reserve"] == sorted(["A1", "A2"], key=lambda s: h("store", s))[1]


def test_windows_are_the_protocol_table_at_1941_days():
    w = m5.windows(1941)
    assert w["test"] == [(1582, 1761), (1762, 1941)]
    assert w["dev"] == (1374, 1553)
    assert w["train"] == [(266, 445), (446, 625), (626, 805), (806, 985), (986, 1165), (1166, 1345)]
    assert (w["last_fit_day"], w["last_dev_day"]) == (1373, 1553)


def test_windows_need_one_train_window():
    assert m5.windows(958)["train"] == [(183, 362)]
    with pytest.raises(ValueError, match="no train window"):
        m5.windows(957)


# ---------------------------------------------------------------- protocol 3.4
def test_sku_rule_takes_ten_smallest_hashes_from_each_volume_fifth():
    items = [f"I{i:03d}" for i in range(73)]
    volume = {x: 1000 - 7 * i for i, x in enumerate(items)}
    share = {x: 0.10 for x in items}
    share["I000"] = 0.0999  # just below the rule's 10%
    got = m5.choose_items(items, volume, share)
    fifths = np.array_split(items[1:], 5)
    want = {x: k for k, g in enumerate(fifths, 1) for x in sorted(g, key=lambda s: h("sku", s))[:10]}
    assert list(got) == sorted(want, key=lambda s: h("sku", s))  # and positions are in hash order
    assert len(got) == 50 and got == want  # with each item's volume group, 1 for the best sellers


def test_sku_rule_uses_every_eligible_item_when_there_are_fewer_than_fifty():
    items = [f"I{i:02d}" for i in range(12)]
    got = m5.choose_items(items, {x: -i for i, x in enumerate(items)}, dict.fromkeys(items, 1.0))
    assert list(got) == sorted(items, key=lambda s: h("sku", s))
    assert [got[x] for x in items] == [1, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 5]


def test_equal_volumes_keep_their_hash_order():
    items = [f"I{i:02d}" for i in range(60)]
    got = m5.choose_items(items, dict.fromkeys(items, 5), dict.fromkeys(items, 1.0))
    ranked = sorted(items, key=lambda s: h("sku", s))
    want = [x for g in np.array_split(ranked, 5) for x in g[:10]]
    assert list(got) == sorted(want, key=lambda s: h("sku", s))


def test_listed_throughout_covers_every_week_from_182_days_before_the_first_window():
    # 30 weeks of 7 days; the first window starts on day 190, so the span is days 8 to 210: weeks 1 to 29.
    listed = np.ones((3, 2, 30), dtype=bool)
    listed[0, 0, 0] = False   # week 0 lies before the span: allowed
    listed[1, 1, 1] = False   # week 1 holds day 8: not allowed
    listed[2, 0, 29] = False  # the last week: not allowed
    week_of_day = np.arange(210) // 7
    assert m5.listed_throughout(listed, week_of_day, first_window=190, last_day=210).tolist() == [True, False, False]


# ---------------------------------------------------------------- the files
SERIES = [("F1", "FOODS_1", "FOODS", "SIM_CA_1", "CA"), ("F1", "FOODS_1", "FOODS", "SIM_CA_2", "CA"),
          ("F2", "FOODS_1", "FOODS", "SIM_CA_1", "CA"), ("H1", "OTHER_1", "OTHER", "SIM_CA_1", "CA")]


def folder(tmp_path, **kw):
    sales = {s: [i + 1, i + 2, i + 3, "?"] for i, s in enumerate(SERIES)}
    prices = [("SIM_CA_1", "F1", 1, "2.50"), ("SIM_CA_1", "F1", 0, "2.98"), ("SIM_CA_2", "F1", 0, "3"), ("SIM_CA_1", "F2", 0, "1.005")]
    return write(tmp_path / "files", **{"sales": sales, "prices": prices, "days": 4, "calendar_days": 14,
                                        "events": [(2, "SIM_e1", "SIM_t1"), (2, "SIM_e2", "SIM_t2")], "snap": {("CA", 3)}, **kw})


def test_reader_gives_series_days_and_calendar(tmp_path):
    d = m5.Files(folder(tmp_path), simulated=True)
    assert d.T == 4
    assert d.series == SERIES
    assert d.states == {"SIM_CA_1": "CA", "SIM_CA_2": "CA"}
    assert [x.isoformat() for x in d.dates[:2]] == ["2011-01-29", "2011-01-30"]
    assert d.week_of_day.tolist() == [0] * 7 + [1] * 7
    assert d.events[1] == [("SIM_e1", "SIM_t1"), ("SIM_e2", "SIM_t2")]
    assert d.events[0] == []
    assert d.snap["CA"][:4].tolist() == [0, 0, 1, 0]


def test_calendar_columns_are_found_by_name(tmp_path):
    order = ["d", "snap_TX", "snap_CA", "event_type_1", "event_name_1", "event_type_2", "event_name_2", "wm_yr_wk",
             "weekday", "wday", "month", "year", "date"]
    a, b = m5.Files(folder(tmp_path / "a"), simulated=True), m5.Files(folder(tmp_path / "b", calendar_order=order), simulated=True)
    assert a.dates == b.dates and a.events == b.events and a.snap["CA"].tolist() == b.snap["CA"].tolist()


def test_sales_parse_only_the_rows_and_days_asked_for(tmp_path):
    """The other rows' values, and every day past the last one asked for, are '?', which no number parser takes."""
    sales = {SERIES[0]: [5, 0, 7, "?"], SERIES[1]: ["?"] * 4, SERIES[2]: ["?"] * 4, SERIES[3]: ["?"] * 4}
    d = m5.Files(folder(tmp_path, sales=sales), simulated=True)
    got = d.sales(["F1"], ["SIM_CA_1"], last_day=3, why="test")
    assert got.tolist() == [[[5, 0, 7]]]
    assert d.reads == [{"why": "test", "stores": ["SIM_CA_1"], "items": 1, "rows": 1, "first_day": 1, "last_day": 3}]
    with pytest.raises(ValueError):
        d.sales(["F1"], ["SIM_CA_1", "SIM_CA_2"], last_day=3, why="the '?' row is parsed now")


def test_a_missing_series_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="F2.*SIM_CA_2"):
        m5.Files(folder(tmp_path), simulated=True).sales(["F2"], ["SIM_CA_2"], last_day=3, why="no such row")


def test_prices_are_whole_cents_by_week_and_zero_where_unlisted(tmp_path):
    d = m5.Files(folder(tmp_path), simulated=True)
    got = d.prices(["F1", "F2"], ["SIM_CA_1", "SIM_CA_2"])
    assert got[0].tolist() == [[298, 250], [300, 0]]
    assert got[1, 0].tolist() == [100, 0]  # 1.005 is not whole cents; it is rounded and counted
    assert d.not_whole_cents == 1


# ---------------------------------------------------------------- the marker
def test_simulated_files_are_refused_as_m5s(tmp_path):
    with pytest.raises(ValueError, match="simulated"):
        m5.Files(folder(tmp_path), simulated=False)


@pytest.mark.parametrize("name", ["calendar.csv", "sales_train_evaluation.csv", "sell_prices.csv", "SIMULATED.json"])
def test_each_simulated_file_is_refused_on_its_own(tmp_path, name):
    """One simulated file among unmarked ones is enough: it can never pass inside a folder of real files."""
    marked = folder(tmp_path / "marked")
    plain = [(i, d, c, s.removeprefix("SIM_"), st) for i, d, c, s, st in SERIES]
    real = folder(tmp_path / "plain", marked=False, sales={s: [1, 2, 3, 4] for s in plain}, events=[(2, "e1", "t1")],
                  prices=[("CA_1", "F1", 0, "2.98")])
    assert m5.Files(real, simulated=False).prices(["F1"], ["CA_1"]).tolist() == [[[298, 0]]]  # unmarked files are read
    (real / name).write_bytes((marked / name).read_bytes())
    with pytest.raises(ValueError, match="simulated"):
        m5.Files(real, simulated=False).prices(["F1"], ["CA_1"])


def test_unmarked_files_are_refused_as_simulated(tmp_path):
    plain = [(i, d, c, s.removeprefix("SIM_"), st) for i, d, c, s, st in SERIES]
    real = folder(tmp_path, marked=False, sales={s: [1, 2, 3, 4] for s in plain}, prices=[("CA_1", "F1", 0, "2.98")])
    with pytest.raises(ValueError, match="simulated"):
        m5.Files(real, simulated=True)
    (real / "SIMULATED.json").write_text(json.dumps({"origin": "simulated"}))  # the note alone is not enough
    with pytest.raises(ValueError, match="simulated"):
        m5.Files(real, simulated=True)


def test_folder_is_an_argument_without_a_default():
    p = inspect.signature(m5.Files.__init__).parameters
    assert p["folder"].default is inspect.Parameter.empty and p["simulated"].default is inspect.Parameter.empty
