"""The kit of the world generator's tests (T2.6c). It was written before scripts/worlds.py existed.

What the tests are written from, and never from the generator's code:
- docs/review_responses/T2.6c-gaps.md, Part 2, the interface. "2.5" in a comment is its section 2.5.
- docs/review_responses/T2.6c-words.md, V1 to V17 (D-0308), and T2.9a-words.md, V18 to V20 (the secret part of the world
  key, k's ceiling, the book cost). Where the interface differs from the words, the words hold.
- env_spec and the protocol as the first amendment leaves them (T1.11's draft with T2.4b's text). "env_spec 5.2" and
  "protocol 8.2" are their sections.

EVERY INPUT HERE IS SIMULATED. The numbers were chosen for these tests on 27 December 2026, before any program had read
them, so that each rule meets each of its cases. None is taken from M5 or from a published M5 figure. Store IDs and event
names start with SIM_ (m5.MARK). No test may use the ID of a real store, or work out a key, a hash or a draw for one (V6).

Two sets of inputs:
- FULL is the frozen set. write_inputs(folder) writes its five files, whose bytes never change (test_worldkit.py holds
  their SHA-256). The decision that freezes the generator names the SHA-256 of the index made from them, and an equal
  one after a later change shows that no world changed (2.9). By hand: python tests/worlds/worldkit.py <folder>
- TINY is smaller, for the tests that change an input: another specification (negative binomial, event types, no
  run-ups, one harmonic), one state, and one SKU of each source.

Expected values are typed, or worked out here or in a test from the documents' formulas, one field at a time.

NAMES THAT THE TESTS CHOSE, because neither the words nor the interface give them (test-engineer's report lists them):
the arguments --secret and --secret-sha256; `secret` as the last argument of world_key() and build(), and as the key of the
file's SHA-256 in the index's inputs; open/arms.json with its keys; scripts/draw_secret.py with its option --decision for
the script that draws the secret part. Each stands in one place, here or in test_draw_secret.py.

TWO OF THE GENERATOR'S OWN NAMES that the tests replace, though no interface gives them: uncommitted(), which either script
asks for the uncommitted files, so that a test need not run from a clean tree; and base_worlds(params, test_params, calendar,
roles, secret), which makes the train, dev and test worlds, because only there can a fault be put into a world that the split
test then has to find.
"""
from __future__ import annotations

import contextlib
import copy
import datetime as dt
import hashlib
import importlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace
from typing import NamedTuple
from unittest import mock

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "configs" / "params" / "operating_t25.json"  # the study's own operating file, read only
START = dt.date(2003, 3, 1)  # day 1. FULL's first train window then holds 29 February 2004
SECRET = "5e1f0c9a7b3d2846e0f1a2b3c4d5e6f7089a1b2c3d4e5f60718293a4b5c6d7e8"  # V18's r. Typed here, so this one hides nothing
LIMIT = {"elasticity": math.log(3) / 3, "level": math.log(2) / 3}  # protocol 3.5, on the log scale
FOLDERS = ["open/train", "open/dev", "sealed/test", "sealed/constrained", "sealed/shift", "sealed/variant"]  # 2.5's order
ARMS = "open/arms.json"  # for the arms' authors, who may open neither a world nor a record: no draw and no fitted value
ARMS_KEYS = {"data_origin", "fixed_inputs", "held", "constant_in_files", "event_names", "levels"}
VARIANTS = {"P31": ("holding_rate", 0.40), "P32": ("order_fee", 1.00), "P42": (None, 12), "P45": ("disposal_rate", 0.10)}  # protocol 7.5, S9


# ---------------------------------------------------------------- the two sets
class Sku(NamedTuple):
    item: str
    dept: str
    shelf: str       # the class
    group: int       # volume group
    beta: float      # beta_tilde, signed
    s: float
    loading: float
    source: str
    mu: float        # mu_bar
    pack: int        # by hand from env_spec 15.3, P34 and P42; not in the parameter file
    life: int        # the book shelf life, by hand from P35 to P37; not in the parameter file


@dataclass(frozen=True)
class Shape:
    """One set. What the documents' rules give for it is typed beside it, and the tests hold the generator to that."""
    name: str
    T: int
    windows: dict       # protocol 3.3 at this T, by hand
    stores: dict        # {store: (state, role)}. The roles are protocol 3.2's, from the order of h(store, id)
    skus: list          # in the order of h(sku, item), which is that of the SKU positions
    departments: dict   # {dept: (beta_d, s_d, m_lo, m_hi, price_range)}, the last by hand from P06
    spec: dict
    events: dict        # {day: [(name, type), ...]}
    columns: list       # the events' names (or types, where the specification says so) in V8's order, typed
    envelope: dict
    prices: list        # cents by SKU, before _price moves them

    def of_role(self, role) -> list[str]:
        return [s for s, (_, r) in self.stores.items() if r == role]


FULL = Shape(
    name="full", T=1180,
    windows={"train": [(225, 404), (405, 584)], "dev": [(613, 792)], "test": [(821, 1000), (1001, 1180)]},
    stores={"SIM_A1": ("AA", "test"), "SIM_A2": ("AA", "reserve"), "SIM_A3": ("AA", "train_dev"),
            "SIM_B1": ("BB", "train_dev"), "SIM_B2": ("BB", "test"), "SIM_C1": ("CC", "test")},
    skus=[Sku("SIM_item_08", "SIM_DEPT_B", "non_perishable", 2, -2.9, 0.21, 0.60, "data", 6.1, 12, 0),
          Sku("SIM_item_01", "SIM_DEPT_A", "non_perishable", 1, -7.9, 0.30, 0.40, "edge_elastic", 13.0, 24, 0),
          Sku("SIM_item_05", "SIM_DEPT_A", "medium", 1, -3.2, 0.34, 0.55, "data", 8.05, 16, 12),
          Sku("SIM_item_04", "SIM_DEPT_B", "non_perishable", 5, -1.3, 0.45, 0.20, "edge_inelastic", 0.3, 12, 0),
          Sku("SIM_item_02", "SIM_DEPT_C", "medium", 4, -2.7, 0.62, 0.00, "weak", 1.5, 4, 21),
          Sku("SIM_item_09", "SIM_DEPT_B", "medium", 4, 0.4, 0.90, 0.10, "wrong_sign", 2.0, 4, 17),
          Sku("SIM_item_10", "SIM_DEPT_A", "short", 3, -3.6, 0.12, 0.70, "data", 4.0, 8, 6),
          Sku("SIM_item_06", "SIM_DEPT_C", "short", 5, -2.5, 0.47, 0.30, "data", 1.5, 4, 7),
          Sku("SIM_item_03", "SIM_DEPT_B", "short", 3, -3.9, 0.80, 0.50, "weak", 4.0, 8, 4),
          Sku("SIM_item_07", "SIM_DEPT_A", "non_perishable", 2, -5.5, 0.05, 0.65, "data", 8.0, 16, 0)],
    departments={"SIM_DEPT_A": (-4.2, 0.15, 62, 108, [2, 5]), "SIM_DEPT_B": (-3.0, 0.18, 50, 120, [0, 7]),
                 "SIM_DEPT_C": (-2.6, 0.25, 88, 111, [4, 6])},
    spec={"zero_inflated": True, "harmonics": 2, "events": "event_name", "leads": 3},
    # Two events on day 500. SIM_Gap is seen by no window, though its run-up and its day fall into the dev window's
    # prehistory. SIM_Test only falls into test windows alone. SIM_End lies on the calendar's last day, 17 days after the
    # last test day, so only its run-up is seen, and only on the last row that a world holds.
    events={100: [("SIM_Fair", "SIM_kind 1")], 300: [("SIM_Fair", "SIM_kind 1")], 301: [("SIM_Fair day", "SIM_kind 2")],
            470: [("SIM_Fair", "SIM_kind 1")], 500: [("SIM_Zeta", "SIM_kind 1"), ("SIM_alpha", "SIM_kind 2")],
            608: [("SIM_Gap", "SIM_kind 1")], 650: [("SIM_Fair day", "SIM_kind 2")], 700: [("SIM_Fair", "SIM_kind 1")],
            760: [("SIM_alpha", "SIM_kind 2")], 860: [("SIM_Zeta", "SIM_kind 1")], 900: [("SIM_Fair", "SIM_kind 1")],
            950: [("SIM_Test only", "SIM_kind 2")], 1010: [("SIM_Test only", "SIM_kind 2")], 1013: [("SIM_Fair day", "SIM_kind 2")],
            1050: [("SIM_alpha", "SIM_kind 2")], 1100: [("SIM_Fair", "SIM_kind 1")], 1190: [("SIM_Zeta", "SIM_kind 1")],
            1197: [("SIM_End", "SIM_kind 1")]},
    columns=["SIM_End", "SIM_Fair", "SIM_Fair day", "SIM_Gap", "SIM_Test only", "SIM_Zeta", "SIM_alpha"],
    # one level is added above for the elasticity and three below, where the end is infinite; none for the demand level
    envelope={"elasticity": {"drawn_skus": 7, "up": 3.2, "down": 0.0}, "level": {"up": 1.5, "down": 0.7}},
    prices=[299, 210, 455, 130, 689, 230, 189, 349, 799, 515])

TINY = Shape(
    name="tiny", T=1000,
    windows={"train": [(225, 404)], "dev": [(433, 612)], "test": [(641, 820), (821, 1000)]},
    stores={"SIM_C1": ("CC", "train_dev"), "SIM_C2": ("CC", "reserve"), "SIM_C3": ("CC", "test")},
    skus=[Sku("SIM_item_01", "SIM_DEPT_B", "non_perishable", 2, -4.0, 0.30, 0.50, "data", 6.0, 12, 0),
          Sku("SIM_item_05", "SIM_DEPT_A", "short", 3, -3.1, 0.70, 0.40, "weak", 3.0, 6, 5),
          Sku("SIM_item_04", "SIM_DEPT_A", "non_perishable", 1, -8.0, 0.20, 0.30, "edge_elastic", 12.0, 24, 0),
          Sku("SIM_item_02", "SIM_DEPT_B", "medium", 5, -1.1, 0.50, 0.20, "edge_inelastic", 1.0, 4, 21),
          Sku("SIM_item_03", "SIM_DEPT_A", "short", 4, 0.3, 0.90, 0.10, "wrong_sign", 2.0, 4, 7)],
    departments={"SIM_DEPT_A": (-3.4, 0.22, 74, 121, [3, 7]), "SIM_DEPT_B": (-2.8, 0.19, 95, 99, [5, 5])},
    spec={"zero_inflated": False, "harmonics": 1, "events": "event_type", "leads": 0},
    # Day 300 has two events of one type, which count once (env_spec 5.1). SIM_Quarter falls into a test window alone.
    events={300: [("SIM_Fair", "SIM_area"), ("SIM_Fair day", "SIM_area")], 310: [("SIM_Zeta", "SIM_Zone")], 500: [("SIM_Fair", "SIM_area")],
            560: [("SIM_Zeta", "SIM_Zone")], 700: [("SIM_Fair", "SIM_area")], 760: [("SIM_Once", "SIM_Quarter")], 900: [("SIM_Zeta", "SIM_Zone")],
            1005: [("SIM_Fair", "SIM_area")]},
    columns=["SIM_Quarter", "SIM_Zone", "SIM_area"],
    envelope={"elasticity": {"drawn_skus": 2, "up": 1.9, "down": 0.6}, "level": {"up": 1.4, "down": 0.8}},
    prices=[249, 319, 410, 170, 270])


# ---------------------------------------------------------------- the operating parameters' file
DATA = ("P10", "P11", "P12", "P13", "P14", "P15", "P16", "P17", "P18", "P19", "P20", "P22", "P26", "P28")
TEXT = {  # env_spec 15.2: these rows give their value as text only
    "P01": ("50", "20 to 100"), "P02": ("180", "90 to 365"), "P03": ("28", "14 to 56"), "P04": ("28", "14 to 56, at most W"),
    "P05": ("14", "11 to 28, and at least E"), "P06": ("0.50, 0.60, ..., 1.00, 1.10, 1.20 (8 levels)", "5 to 12 levels within 0.40 to 1.30"),
    "P07": ("64", "32 to 128"), "P08": ("26", "8 to 52"), "P21": ("0.01, 0.99", "0.005 to 0.05; 0.95 to 0.995"), "P25": ("8", "4 to 20"),
    "P50": ("1", "Protocol 8.1, 8.2"), "P51": ("0", "Protocol 8.1, 8.2"), "P52": ("0", "Protocol 8.1, 8.2"),
    "P53": ("1", "Protocol 8.1, 8.2"), "P54": ("0", "Protocol 8.1, 8.2")}
CHOSEN = {  # env_spec 15.3: (default, range)
    "P27": ({"inelastic_edge_and_wrong_sign": "1/g_hi", "elastic_edge": "1/g_lo", "weak": "the point estimate"}, {"follows": "P30's range"}),
    "P30": ({"perishable": [0.25, 0.45], "non_perishable": [0.15, 0.35]},
            {"perishable": {"g_lo": [0.15, 0.3], "g_hi": [0.4, 0.55]}, "non_perishable": {"g_lo": [0.1, 0.2], "g_hi": [0.3, 0.45]}}),
    "P31": (0.25, [0.1, 0.4]), "P32": (0.25, [0.0, 1.0]), "P33": ([1, 2, 3, 4, 6, 8, 12, 16, 24], {"largest_pack": [12, 48]}), "P34": (2.0, [0.5, 14]),
    "P35": ([3, 7], {"lower_end": [2, 4], "upper_end": [5, 10]}), "P36": ([8, 21], {"lower_end": [6, 10], "upper_end": [14, 30]}),
    "P37": ({"short": 0.3, "medium": 0.3, "non_perishable": 0.4}, {"each": [0.1, 0.6], "sum": 1}),
    "P38": ({"short": 1, "medium": 1, "non_perishable": 1}, {"short": [1, 2], "medium": [1, 4], "non_perishable": [1, 7]}),
    "P39": (21, [7, 42]), "P40": (2, [1, 4]), "P41": (3, [1, 7]),
    "P42": ({"perishable": 4, "non_perishable": 12}, {"perishable": [1, 12], "non_perishable": [1, 24]}),
    "P43": (0, [0, 1]), "P44": (0, [0, 0.5]), "P45": (0, [0, 0.1]), "P46": (1.0, [0.5, 1.0]), "P47": ("free", ["free", "constrained"])}


def operating_file() -> dict:
    """The study's operating file in short: its header, and its 48 rows with the keys that storegym.params.load and the
    generator read. The values are env_spec 15's defaults and ranges, which are assumptions and no data."""
    source = {"spec_row": "env_spec 15.1", "registered_data_file": None, "field": None}
    rows = [{"id": p, "label": "DATA", "source": dict(source)} for p in DATA]
    rows += [{"id": p, "label": "ASSUMPTION", "spec_default": a, "spec_range": b} for p, (a, b) in TEXT.items()]
    rows += [{"id": p, "label": "ASSUMPTION", "spec_default": str(a), "spec_range": str(b), "default": copy.deepcopy(a), "range": copy.deepcopy(b)} for p, (a, b) in CHOSEN.items()]
    lead = next(r for r in rows if r["id"] == "P38")
    lead |= {"label": "CITED", "cited": [{"ref": "a simulated reference", "locator": "none", "classes": ["short", "medium", "non_perishable"], "decision": "D-0124"}],
             "range_basis": {"label": "ASSUMPTION", "decision": "D-0116"}}
    text = {"path": "a simulated path", "version": "none", "commit": "none", "sha256": "none"}
    return {"file": "simulated: the operating parameters of the generator's tests", "task": "none", "status": "for tests only", "spec": dict(text), "protocol": dict(text),
            "classification_band": {"parameter": "P30", "basis": "G1 default", "decision": "D-0107", "ledger_seq": 569, **copy.deepcopy(CHOSEN["P30"][0])},
            "conventions": "a simulated note on the rows", "parameters": rows}


# ---------------------------------------------------------------- the tables of a set
@dataclass
class Tables:
    """The contents of the five input files. write() puts in the hashes that tie them together."""
    operating: dict
    params: dict
    test_params: dict
    calendar: list
    secret: str = SECRET


def _jump(*place) -> int:
    """A whole number from 0 to 1008 that jumps about with the place, so that two entries of a table rarely agree."""
    n = 0
    for x in place:
        n = (n * 131 + 577 * x + 29) % 1009
    return n


def _price(shape, i, store, window) -> int:
    """List price in cents. The steps of 10 give costs with a half cent at each of the three band edges. In FULL two SKUs
    of one department share price, cost, pack, lead time and shelf life in one train and in one test window (unique_items)."""
    if shape is FULL and i in (0, 3) and (store, window) in (("SIM_A3", (405, 584)), ("SIM_A1", (821, 1000))):
        return 130
    return shape.prices[i] + 10 * ((i + list(shape.stores).index(store) + window[0] // 90) % 3)


def margin(sku: Sku) -> float:
    """1 / b_hat, or the band's own decimal where the source sets the SKU at a band edge (env_spec 5.2, steps 2 and 3)."""
    lo, hi = CHOSEN["P30"][0]["non_perishable" if sku.shelf == "non_perishable" else "perishable"]
    return {"edge_elastic": lo, "edge_inelastic": hi, "wrong_sign": hi}.get(sku.source, 1 / abs(sku.beta))


def b_hat(sku: Sku) -> float:
    return abs(sku.beta) if sku.source in ("data", "weak") else 1 / margin(sku)


def days_on(shape) -> dict:
    """{column: its days}, in V8's order: each event's days, and with leads the three days before them as its run-up."""
    kind, out = ("event_name", "event_type").index(shape.spec["events"]), {}
    for name in shape.columns:
        out[f"event {name}"] = days = {d for d, today in shape.events.items() if name in [e[kind] for e in today]}
        if shape.spec["leads"]:
            out[f"run-up {name}"] = {d - k for d in days for k in (1, 2, 3)}
    return out


def _fit(shape, stores, windows, number, last) -> tuple[list, list]:
    """(departments' effects, item-stores) of one of the two fits, on days 1 to `last`."""
    effects = []
    for d, dept in enumerate(shape.departments):
        scale = 1 + 0.25 * d + 0.5 * number
        events = {c: round((_jump(6, d, number, k) - 500) / 2500, 4) if any(day <= last for day in days) else 0.0 for k, (c, days) in enumerate(days_on(shape).items())}
        effects.append({"dept": dept, "effects": {
            "weekday": [round(scale * x, 6) for x in (-0.12, -0.15, -0.08, -0.02, 0.07, 0.17, 0.13)], "snap": round(0.08 * scale, 6),
            "season": [[round(0.11 * scale / k, 6), round(-0.07 * scale / k, 6)] for k in range(1, shape.spec["harmonics"] + 1)], "events": events}})
    rows = []
    for i, sku in enumerate(shape.skus):
        for store in stores:
            j = list(shape.stores).index(store)
            k_hat = 0.004 if (sku.item, store) == ("SIM_item_02", "SIM_A3") else round((_jump(2, i, j) + 40) / 100, 2)
            rows.append({"item": sku.item, "store": store, "state": shape.stores[store][0], "trend": round((_jump(1, i, j) % 401 - 200) / 1000, 3),
                         "k_hat": k_hat, "k": max(k_hat, 0.01), "zero_share": round((_jump(3, i, j) % 350) / 1000, 3) if shape.spec["zero_inflated"] else 0.0,
                         "list_price_cents": [_price(shape, i, store, w) for w in windows],
                         "level": [round((3 * _jump(4, i, j, w[0]) - 500) / 1000, 3) for w in windows],
                         "level_se": [round((_jump(5, i, j, w[0]) % 480 + 20) / 1000, 3) for w in windows]})
    return effects, rows


def date_of(day: int) -> dt.date:
    return START + dt.timedelta(days=day - 1)


def snap_on(state: str, day: int) -> int:
    """SNAP days, a rule of its own for each state."""
    d = date_of(day).day
    return int({"AA": d <= 10, "BB": d <= 15 and d % 2 == 1, "CC": 11 <= d <= 20}[state])


def _calendar(shape) -> list[dict]:
    states, rows = sorted({st for st, _ in shape.stores.values()}), []
    for day in range(1, shape.T + 17 + 1):  # to the last day that a run-up can ask for (env_spec 10) and no further
        d, today = date_of(day), shape.events.get(day, []) + [("", ""), ("", "")]
        rows.append({"date": d.isoformat(), "wm_yr_wk": 5001 + (day - 1) // 7, "weekday": d.strftime("%A"), "wday": (day - 1) % 7 + 1, "month": d.month, "year": d.year,
                     "d": f"d_{day}", "event_name_1": today[0][0], "event_type_1": today[0][1], "event_name_2": today[1][0], "event_type_2": today[1][1],
                     **{f"snap_{st}": snap_on(st, day) for st in states}})
    return rows


def tables(shape) -> Tables:
    ours, theirs, n = shape.of_role("train_dev"), shape.of_role("test"), len(shape.skus)
    (first, _), last, last_dev = shape.windows["train"][0], shape.windows["train"][-1][1], shape.windows["dev"][0][1]
    window = lambda split: [{"split": split, "first_day": a, "last_day": b, "start_date": date_of(a).isoformat()} for a, b in shape.windows[split]]

    def read(purpose, table, stores, a, b):
        weeks = (b - 1) // 7 - (a - 1) // 7 + 1
        return {"purpose": purpose, "table": table, "stores": sorted(stores), "items": n, "rows": n * len(stores) * (weeks if table == "prices" else 1), "first_day": a, "last_day": b,
                **({"not_whole_cents": 0} if table == "prices" and purpose != "sku_rule" else {})}  # that read converts no price

    effects, rows = _fit(shape, ours, shape.windows["train"] + shape.windows["dev"], 0, last_dev)
    test_effects, test_rows = _fit(shape, theirs, shape.windows["test"], 1, shape.T)
    operating = operating_file()
    fitted = {
        "specification": dict(shape.spec), "stores": {s: state for s, (state, _) in shape.stores.items()}, "windows": window("train") + window("dev"),
        "skus": [{"item": x.item, "dept": x.dept, "shelf_class": x.shelf, "volume_group": x.group, "beta_tilde": x.beta, "s": x.s, "loading": x.loading, "source": x.source,
                  "b_hat": b_hat(x), "margin": margin(x), "mu_bar": x.mu} for x in shape.skus],
        "departments": [{"dept": d, "beta_d": b, "s_d": s, "m_lo": lo, "m_hi": hi, "price_range": list(r), "effects": e["effects"]}
                        for (d, (b, s, lo, hi, r)), e in zip(shape.departments.items(), effects, strict=True)],
        "item_stores": rows, "envelope": copy.deepcopy(shape.envelope),
        "inputs": [read("sku_rule", "prices", ours + theirs, first - 182, shape.T), read("sku_rule", "sales", ours, first, last), read("P22", "sales", ours, first, last),
                   read("fit", "sales", ours, 1, last_dev), read("fit", "prices", ours, 1, last_dev), read("P19_P20", "prices", ours, first - 182, last)]}
    params = {**copy.deepcopy(operating), "file": "simulated: a parameter file for the generator's tests"}
    rest_on = {k: params.pop(k) for k in ("task", "spec", "protocol")}  # fit.py moves these three
    params |= {"operating_parameters_from": {"path": "a simulated path", "sha256": None, **rest_on}, "data_origin": "simulated", "fitted": fitted}
    for row in params["parameters"]:
        if row["label"] == "DATA":
            row["source"] |= {"registered_data_file": "a simulated file", "field": "a simulated field"}
            row |= {"status": "fitted", "value_at": "a simulated place"}
    test_params = {"data_origin": "simulated", "specification": dict(shape.spec), "windows": window("test"), "departments": test_effects, "item_stores": test_rows,
                   "inputs": [read("test_fit", "sales", theirs, 1, shape.T), read("test_fit", "prices", theirs, 1, shape.T)], "report": {"note": "simulated"}}
    return Tables(operating, params, test_params, _calendar(shape))


def row_of(table: dict, parameter: str) -> dict:
    return next(r for r in table["parameters"] if r["id"] == parameter)


def set_parameter(t: Tables, parameter: str, **values) -> None:
    """The same change in the operating file and in the parameter file."""
    for table in (t.operating, t.params):
        row_of(table, parameter).update(copy.deepcopy(values))


NAMES = {"params": "parameters.json", "test_params": "test_store_parameters.json", "operating": "operating.json", "calendar": "calendar.csv", "secret": "world-secret.txt"}


def sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(folder, t: Tables) -> Path:
    """The five files. The hashes of the operating file and the calendar go into the parameter file, and that file's into the
    test stores' (2.4). The secret part is "the only content" of its file (V18), so no line feed follows it."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    put = lambda key, content: (folder / NAMES[key]).write_text(json.dumps(content, indent=1, allow_nan=False) + "\n")
    lines = [",".join(t.calendar[0]), *(",".join(map(str, row.values())) for row in t.calendar)]
    (folder / NAMES["calendar"]).write_text("\n".join(lines) + "\n")
    put("operating", t.operating)
    put("params", {**t.params, "operating_parameters_from": {**t.params["operating_parameters_from"], "sha256": sha256(folder / NAMES["operating"])},
                   "fitted": {**t.params["fitted"], "calendar_sha256": sha256(folder / NAMES["calendar"])}})
    put("test_params", {**t.test_params, "parameters_sha256": sha256(folder / NAMES["params"])})
    (folder / NAMES["secret"]).write_text(t.secret)
    return folder


def write_inputs(folder) -> Path:
    """The frozen set. Its bytes never change."""
    return write(folder, tables(FULL))


# ---------------------------------------------------------------- the generator, as the tests reach it
def gen():
    """The generator, imported inside each test, so that before it exists every test fails on its own."""
    return importlib.import_module("scripts.worlds")


def argv(folder, out, *more) -> list[str]:
    """The command's arguments (2.2). One place, so that one more input is one change."""
    folder = Path(folder)
    return [str(x) for x in ("--params", folder / NAMES["params"], "--test-params", folder / NAMES["test_params"], "--operating", folder / NAMES["operating"],
                             "--calendar", folder / NAMES["calendar"], "--secret", folder / NAMES["secret"], "--secret-sha256", sha256(folder / NAMES["secret"]),
                             "--out", out, *more)]


def drawing():
    """The script that draws the secret part of the world key (V18), imported inside each test for the same reason. The
    words give it no name; this one is the tests' choice."""
    return importlib.import_module("scripts.draw_secret")


def command(*args, main=None) -> SimpleNamespace:
    """scripts.worlds.main, or another script's, in this process: its exit status, and all it printed."""
    main, out = main or gen().main, io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            status = main([str(a) for a in args])
        except SystemExit as stop:  # argparse ends a wrong command line this way
            status = stop.code
    return SimpleNamespace(status=status, text=out.getvalue())


def build(folder, t: Tables):
    """scripts.worlds.build on these tables, which go through files so that the calendar comes from m5.read_calendar. That
    reader asks whether the events are marked as simulated, which is one matter, and data_origin is another."""
    from analysis.calibration import m5
    folder = write(folder, t)
    read = lambda key: json.loads((folder / NAMES[key]).read_text())
    calendar = m5.read_calendar(folder / NAMES["calendar"], simulated=any(row["event_name_1"].startswith(m5.MARK) for row in t.calendar))
    return gen().build(read("params"), read("test_params"), read("operating"), calendar, t.secret)


def run_variables(kind: str, folder, **other) -> dict[str, str]:
    """What ./h run exec sets for a run of this kind with this folder (tools/harness.py, c_run). `other` gives one of them
    another value, RUN_ID="..." for HARNESS_RUN_ID, and None leaves it out."""
    names = {"RUN_ID": Path(folder).name, "RUN_DIR": str(folder), "RUN_KIND": kind, "WORLDS": "", "SEED": "", "CONFIG": "", "MOCK": "0", "INPUTS": "", **other}
    return {f"HARNESS_{name}": value for name, value in names.items() if value is not None}


@contextlib.contextmanager
def registered(kind: str, folder, **other):
    """Within it this process is in a registered run of this kind with this folder, as ./h run exec would start it. The
    generator reads the kind when its command starts, and storegym when it is imported, so both are set."""
    import storegym.world
    Path(folder).mkdir(parents=True, exist_ok=True)
    with mock.patch.dict(os.environ, run_variables(kind, folder, **other)), mock.patch.object(storegym.world, "_RUN_KIND", kind):
        yield


def environment(*path, **more) -> dict[str, str]:
    """The variables of a real process that a test starts: this one's without git's, the harness's and Python's search path,
    which is `path`, then nobody's settings for git, and `more`."""
    mine = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "HARNESS_", "PYTHONPATH"))}
    return {**mine, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": os.pathsep.join(map(str, path)), **more}


def repository(folder) -> Path:
    """A git repository of its own with a copy of the code that the two scripts rest on, and two files beside it. All of it is
    committed."""
    folder = Path(folder)
    for part in ("src/storegym", "analysis/calibration", "scripts", "configs/params"):
        shutil.copytree(ROOT / part, folder / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "uv.lock", folder / "uv.lock")
    for place in ("docs/a.md", "tests/a.py"):
        (folder / place).parent.mkdir()
        (folder / place).write_text("beside the code\n")
    for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=nobody", "-c", "user.email=nobody", "commit", "-qm", "all"]):
        subprocess.run(["git", *args], cwd=folder, env=environment(), check=True)
    return folder


def labelled_as_fitted(t: Tables) -> Tables:
    """The set under the study's label (simkit.FITTED says why a test needs that), without the marks on its events, since
    m5.read_calendar refuses them in a file that is not marked as simulated. The stores keep theirs: no real store's name
    stands in any test."""
    # imported here, so that the frozen set can be written without the simulator's kit
    from simkit import FITTED
    t.params["data_origin"] = t.test_params["data_origin"] = FITTED
    for row in t.calendar:
        row["event_name_1"], row["event_name_2"] = (row[f"event_name_{k}"].replace("SIM_", "") for k in (1, 2))
    return t


class Run:
    """The command on one set, made at its first use inside a test, and what it wrote. With `kind` it is a registered run."""

    def __init__(self, folder, shape, kind=None):
        self.shape, self.folder, self.kind = shape, Path(folder), kind
        self.inputs, self.out, self.run_dir = self.folder / "inputs", self.folder / "out", self.folder / "R-simulated"

    @cached_property
    def tables(self) -> Tables:
        return tables(self.shape)

    @cached_property
    def done(self) -> SimpleNamespace:
        gen()  # before the files, so that without a generator each test says so at once
        write(self.inputs, self.tables)
        with registered(self.kind, self.run_dir) if self.kind else contextlib.nullcontext():
            return command(*argv(self.inputs, self.out, "--simulated"))

    def read(self, name):
        assert self.done.status == 0, f"the generator refused the kit's own inputs:\n{self.done.text}"
        return json.loads((self.out / name).read_text())

    @cached_property
    def index(self) -> dict:
        return self.read("index.json")

    @cached_property
    def open_record(self) -> dict:
        return self.read("open/record.json")

    @cached_property
    def sealed_record(self) -> dict:
        return self.read("sealed/record.json")

    @cached_property
    def arms(self) -> dict:
        return self.read(ARMS)

    @cached_property
    def worlds(self) -> dict:
        """{path: world}, read from the files, in the index's order."""
        return {e["path"]: self.read(e["path"]) for e in self.index["worlds"]}

    def pairs(self, *folders) -> list[tuple[dict, dict]]:
        """(index entry, world) of every world file in these folders."""
        return [(e, self.worlds[e["path"]]) for e in self.index["worlds"] if e["path"].rpartition("/")[0] in folders]

    @property
    def base(self) -> list[tuple[dict, dict]]:
        return self.pairs("open/train", "open/dev", "sealed/test")

    @property
    def moved(self) -> list[tuple[dict, dict]]:
        return self.pairs("sealed/constrained", "sealed/shift", "sealed/variant")

    def fit_of(self, store) -> dict:
        """The departments' effects, windows and item-stores of the fit that this store's worlds come from."""
        return self.tables.params["fitted"] if store in self.shape.of_role("train_dev") else self.tables.test_params

    def item_stores(self, entry) -> tuple[list[dict], int]:
        """(the item-stores of a world in position order, its window's place in their lists)."""
        fit = self.fit_of(entry["store"])
        at = [w["first_day"] for w in fit["windows"]].index(entry["first_day"])
        rows = {r["item"]: r for r in fit["item_stores"] if r["store"] == entry["store"]}
        return [rows[x.item] for x in self.shape.skus], at


# ---------------------------------------------------------------- single expected values, from the documents
def h(label: str, x: str) -> str:
    """Protocol 3.1."""
    return hashlib.sha256(f"prereg-v1|{label}|{x}".encode()).hexdigest()


def world_key(store: str, first_day: int, draw: int, secret: str = SECRET) -> int:
    """env_spec 13 with V18: the first 12 hexadecimal digits of h(world, r|x), as an integer, with x = <store>|<first
    day>|<draw>. The one place of the formula in the tests."""
    return int(h("world", f"{secret}|{store}|{first_day}|{draw}")[:12], 16)


def generated_key(store: str, first_day: int, draw: int, secret: str = SECRET) -> int:
    """The generator's own. The one place of its call."""
    return gen().world_key(store, first_day, draw, secret)


PARAMS_STREAM = 0x706172616D73  # "params" in ASCII, most significant byte first (env_spec 13)


def normals(key: int, n_dept: int, n_skus: int) -> tuple:
    """V3: one call, cut into z_dept, e_sku, z_level and e_level."""
    x = np.random.default_rng(np.random.SeedSequence([key, PARAMS_STREAM])).standard_normal(2 * (n_dept + n_skus))
    return x[:n_dept], x[n_dept:n_dept + n_skus], x[n_dept + n_skus:2 * n_dept + n_skus], x[2 * n_dept + n_skus:]


def below(x: float) -> float:
    """The standard normal distribution function, exact far down in the lower tail."""
    return math.erfc(-x / math.sqrt(2)) / 2


def log_ratio(s: float, z: float, limit: float) -> float:
    """env_spec 5.2, step 4.3: the normal with standard deviation s, cut to (-limit, limit), at the score z. The upper
    half is taken from the lower one, where nothing is lost to rounding."""
    if s == 0:
        return 0.0
    if z > 0:
        return -log_ratio(s, -z, limit)
    return s * NormalDist().inv_cdf(below(-limit / s) + below(z) * (below(limit / s) - below(-limit / s)))


def content_sha256(world: dict) -> str:
    """2.5's second hash."""
    without = {"family", "world_id", "base_world_id", "shift", "variants", "pricing_regime", "data_origin"}
    text = json.dumps({k: v for k, v in world.items() if k not in without}, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(text.encode()).hexdigest()


def decimals_in(text: str) -> set[str]:
    """Every number with a decimal point in a text, as it is written there and without its sign."""
    return set(re.findall(r"\d+\.\d+(?:[eE][-+]?\d+)?", text))


def fitted_shown(t: Tables, text: str) -> list[str]:
    """The fitted values that this text shows. None may."""
    return sorted(fitted_numbers(t) & decimals_in(text))


def fitted_numbers(t: Tables) -> set[str]:
    """Every number with three decimals or more in the two parameter files, as it is written there."""
    found = set()

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, float) and len(repr(x).partition(".")[2]) >= 3:
            found.add(repr(x).lstrip("-"))
    walk([t.params["fitted"], t.test_params])
    return found


if __name__ == "__main__":
    print(write_inputs(sys.argv[1]))
