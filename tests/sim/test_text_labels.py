"""T2.7a, D-0183: each label the text wrapper prints means what section 10 says its field means (test-engineer).

T2.2's parity tests (test_text_wrapper.py) read the text back with storegym.text.parse_observation, so a
label that render and the parser get wrong in the same way passes them (test-engineer's T2.7 r1, third
major; prof-or's T2.3d r1 on the regime word). These tests never call parse_observation. They read the
text with their own patterns, written from the mapping in text.py's module docstring (env_spec 14.2's
table), and compare it with the world dict (book values, the calendar, the regime) and with the episode
record (what happened each day), neither of which the wrapper reads:

  history rows   "sold", "price multiplier", "sold out", "spoiled", oldest first: column H-1-j of o_t is
                 day t-1-j's sales, P06 multiplier of the charged level, sold-out flag and write-offs
  on order       "<k>: <units>" is units ordered k days ago (k >= 1), not yet arrived
  on hand        "<a>: <units>" is units of age a; age 0 arrived this morning; "<A-1>+" is the last bin
  store terms    the world's order fee, holding rate, disposal rate, and the regime's own word
  SKU line       S<i+1>, department dept+1, and that SKU's book list price, unit cost, case pack, lead
                 time, shelf life ("(never spoils)" for 0) and capacity
  allowed prices "[j] <grid price of level j> (x<P06 multiplier j>)" for j from lo to hi
  calendar       "day +k (<weekday of day t+k>)": the events and SNAP flag of calendar row t+k
Each test is shown to catch a deliberate break, made in both render and the parser, by
tests/sim/breaks_t27a.py.
"""
import datetime as dt
import re

import numpy as np
import simkit as K

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
NAMES = ["Christmas", "SuperBowl"]


def _render(obs, event_names=None):
    return K.sg().text.render(obs, event_names=event_names)


def _blocks(text):
    """The text of each SKU, by its label: from its "S<nn>, department" line to the next one."""
    parts = re.split(r"^(?=S\d{2}, department )", text, flags=re.MULTILINE)[1:]
    return {p[:3]: p for p in parts}


def _cells(block, label):
    """The "<key>: <units>" cells of a bins line, as {key: units}; {} for "none"."""
    line = re.search(rf"^  {label}: (.*)$", block, re.MULTILINE)[1]
    return {} if line == "none" else {k: float(v) for k, v in (c.split(": ") for c in line.split(", "))}


def _row(block, label):
    return [float(v) for v in re.search(rf"^    {label}: (.*)$", block, re.MULTILINE)[1].split()]


def _orders(obs, t):
    """1 to 3 cases of every SKU every day, so that orders of different days differ."""
    return {"price": np.full(len(obs["list_price"]), K.LIST), "order": np.full(len(obs["list_price"]), 1 + t % 3)}


HIST_ROWS = {"sold": "sales", "price multiplier": "price_index", "sold out": "soldout", "spoiled": "spoiled"}


def test_history_rows_are_the_days_they_name_oldest_first():
    """D-0183, oldest first. Column H-1-j of o_t's row is day t-1-j: "sold" its sales, "price multiplier"
    P06's multiplier of the level charged, "sold out" its flag, "spoiled" its write-offs, each from the
    episode record, for every SKU and every day the record holds."""
    w = K.make_world(n=3, t=14, sku={"shelf_life": [2, 0, 3]})
    ep = K.rollout(K.env_for(w), K.random_policy(5), 3, 14)
    r, H = ep.record, w["H"]
    assert r["spoiled"].sum() > 0 and r["soldout"].any() and len(set(r["price_index"].ravel())) > 2
    for t, obs in enumerate(ep.obs):
        blocks = _blocks(_render(obs))
        for i in range(3):
            for label, key in HIST_ROWS.items():
                row = _row(blocks[f"S{i + 1:02d}"], label)
                assert len(row) == H, (t, i, label)
                for j in range(min(t, H)):
                    v = r[key][t - 1 - j][i]
                    want = K.GRID[v] if key == "price_index" else float(v)
                    assert row[H - 1 - j] == want, (t, i, label, j, row, want)


def test_on_order_cells_are_units_by_days_since_ordered():
    """D-0183, the pipeline's offset. A cell "<k>: <u>" of o_t is the units ordered on day t-k (the
    record's order_placed times the case pack) while k is below the lead time; no cell is "0: ...",
    since an order is placed after the morning's observation; every day of an episode with orders of
    changing size and lead times 2 to 4."""
    w = K.make_world(n=3, t=10, sku={"lead_time": [3, 2, 4]})
    ep = K.rollout(K.env_for(w), _orders, 0, 10)
    r, pack, L = ep.record, w["skus"]["case_pack"], w["skus"]["lead_time"]
    shown = 0
    for t, obs in enumerate(ep.obs):
        blocks = _blocks(_render(obs))
        for i in range(3):
            cells = _cells(blocks[f"S{i + 1:02d}"], "on order by days since ordered")
            assert "0" not in cells, (t, i, cells)
            for k in range(1, t + 1):
                want = r["order_placed"][t - k][i] * pack[i] if k < L[i] else 0
                assert cells.get(str(k), 0) == want, (t, i, k, cells, want)
                shown += want > 0 and k >= 2
    assert shown > 0


def test_on_hand_cells_are_units_by_age_with_age_0_on_arrival():
    """D-0183, age 0 on arrival. On o_t the cell "0: <u>" is day t's arrivals in the record, and the cells
    of age 1 or more on o_{t+1} sum to the record's stock at the end of day t; only the last bin,
    A-1 = 3 here, is marked "+", and the non-perishable's old stock does reach it."""
    w = K.make_world(n=3, t=10, age_bins=4, sku={"shelf_life": [3, 0, 2]})
    ep = K.rollout(K.env_for(w), _orders, 1, 10)
    r = ep.record
    assert r["arrivals"].sum() > 0
    plus = 0
    for t, obs in enumerate(ep.obs):
        blocks = _blocks(_render(obs))
        for i in range(3):
            cells = _cells(blocks[f"S{i + 1:02d}"], "on hand by age in days")
            for key in cells:
                assert key in [str(a) for a in range(3)] + ["3+"], (t, i, cells)
            plus += "3+" in cells
            if t < w["T"]:
                assert cells.get("0", 0) == r["arrivals"][t][i], (t, i, cells)
            if t > 0:
                old = sum(v for k, v in cells.items() if k != "0")
                assert old == r["on_hand_end"][t - 1][i], (t, i, cells)
    assert plus > 0


def test_store_terms_are_the_worlds_and_the_regime_word_is_its_own():
    """D-0183 and prof-or's T2.3d r1, the regime word. The "Store terms:" line names the world's order
    fee, holding rate and disposal rate under their own labels, and "pricing regime constrained" exactly
    in a constrained world and "pricing regime free" in a free one, on every observation."""
    for regime in ("free", "constrained"):
        w = K.make_world(n=2, t=3, order_fee=1.5, holding_rate=0.4, disposal_rate=0.08, pricing_regime=regime)
        ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 1), 0, 3)
        for obs in ep.obs:
            line = re.search(r"^Store terms: (.*)$", _render(obs), re.MULTILINE)[1]
            assert float(re.search(r"order fee (\S+) per order line;", line)[1]) == 1.5, line
            assert float(re.search(r"holding cost rate (\S+) of unit cost per year;", line)[1]) == 0.4, line
            assert float(re.search(r"disposal cost (\S+) of unit cost per written-off unit;", line)[1]) == 0.08, line
            assert re.search(r"pricing regime (\w+)\.$", line)[1] == regime, line


SKUS = {"dept": [2, 0, 1, 2], "list_price": [2.49, 13.07, 0.35, 5.0], "unit_cost": [1.11, 9.8, 0.21, 3.33],
        "case_pack": [4, 12, 1, 6], "lead_time": [2, 5, 1, 3], "shelf_life": [3, 0, 7, 1],
        "price_range": [[0, 7], [3, 6], [5, 5], [2, 7]]}


def test_each_sku_line_carries_its_own_skus_book_values():
    """The line labelled S<i+1> is SKU i's: department dept_i + 1 (the one-hot index + 1), and its book list
    price, unit cost, case pack, lead time and shelf life from the world, each under its own label, "(never
    spoils)" exactly for shelf life 0, and its capacity, on every observation."""
    w = K.make_world(n=4, t=3, n_dept=3, sku=SKUS)
    ep = K.rollout(K.env_for(w), K.random_policy(2), 0, 3)
    s = w["skus"]
    for obs in ep.obs:
        blocks = _blocks(_render(obs))
        assert sorted(blocks) == ["S01", "S02", "S03", "S04"]
        for i in range(4):
            line = blocks[f"S{i + 1:02d}"].splitlines()[0]
            assert line.startswith(f"S{i + 1:02d}, department {s['dept'][i] + 1}: "), line
            assert re.search(r"list price (\d+\.\d\d),", line)[1] == f"{s['list_price'][i]:.2f}", line
            assert re.search(r"unit cost (\d+\.\d\d),", line)[1] == f"{s['unit_cost'][i]:.2f}", line
            assert int(re.search(r"case pack (\d+) units", line)[1]) == s["case_pack"][i], line
            assert int(re.search(r"lead time (\d+) days", line)[1]) == s["lead_time"][i], line
            shelf = re.search(r"shelf life (\d+) days( \(never spoils\))?,", line)
            assert int(shelf[1]) == s["shelf_life"][i] and bool(shelf[2]) == (s["shelf_life"][i] == 0), line
            assert int(re.search(r"capacity (\d+) units\.", line)[1]) == obs["capacity"][i], line


def test_allowed_prices_list_each_allowed_levels_grid_price_and_multiplier():
    """14.2 and section 6: the line lists the levels lo..hi of the world's range, each as "[j] <price>
    (x<multiplier>)" with section 6's integer-cent grid price of level j and P06's multiplier j."""
    w = K.make_world(n=4, t=1, n_dept=3, sku=SKUS)
    obs, _ = K.env_for(w).reset(seed=0)
    blocks = _blocks(_render(obs))
    for i in range(4):
        line = re.search(r"^  allowed prices: (.*)$", blocks[f"S{i + 1:02d}"], re.MULTILINE)[1]
        cells = re.findall(r"\[(\d)\] (\d+\.\d\d) \(x(\d\.\d\d)\)", line)
        assert ", ".join(f"[{j}] {p} (x{m})" for j, p, m in cells) == line, line
        lo, hi = SKUS["price_range"][i]
        assert [int(j) for j, _, _ in cells] == list(range(lo, hi + 1)), line
        for j, p, m in cells:
            c = K.grid_price_cents(SKUS["list_price"][i], int(j))
            assert p == f"{c // 100}.{c % 100:02d}" and m == f"{K.GRID[int(j)]:.2f}", (i, j, p, m)


def test_calendar_lines_name_each_days_weekday_events_and_snap():
    """14.2: "day +k (<weekday>)" on o_t is the weekday of day t+k and carries calendar row t+k's events,
    each by its name in the fixed list at its own column (D-0143), or "none", and its SNAP flag."""
    events = [[int(d % 3 == 0), int(d % 4 == 1)] for d in range(12)]
    snap = [int(d % 5 < 2) for d in range(12)]
    w = K.make_world(n=2, t=8, f=4, start_date="2013-03-01", calendar={"events": events, "snap": snap})
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST), 0, 8)
    for t, obs in enumerate(ep.obs):
        lines = re.findall(r"^  day \+(\d+) \((\w+)\): events (.*); SNAP (\S+)$", _render(obs, NAMES), re.MULTILINE)
        assert [int(k) for k, *_ in lines] == list(range(4)), lines
        for k, day, marked, s in lines:
            d = t + int(k)
            assert day == WEEKDAYS[(dt.date(2013, 3, 1) + dt.timedelta(days=d)).weekday()], (t, k, day)
            assert marked == (", ".join(n for n, e in zip(NAMES, events[d], strict=True) if e) or "none"), (t, k, marked)
            assert float(s) == snap[d], (t, k, s)
