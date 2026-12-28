"""The world generator (T2.6): every train, dev, test, constrained-regime, shift and variant world of the study, made from the
two files that analysis/calibration/fit.py wrote. What a world is comes from env_spec 5, 10, 12, 12.1 and 13; which worlds
there are, and at which levels, from protocol 3.2 to 3.5, 7.5, 8.1 and 8.2. "V n" is an item of
docs/review_responses/T2.6c-words.md, from V18 on of T2.9a-words.md. Part 2 of docs/review_responses/T2.6c-gaps.md describes
every file and key ("2.5" below is its section 2.5).

  uv run --locked --no-editable python -m scripts.worlds --params F --test-params F --operating F --calendar F \\
      --secret F --secret-sha256 HASH (--out DIR | --against DIR) [--simulated]
  uv run --locked --no-editable python -m scripts.worlds --check DIR

--out DIR      writes the set into DIR, which is new or empty: .gitignore first, then the worlds and the records, which are
               read back and checked (V5), and index.json last. A folder without index.json is no complete set.
--against DIR  makes the set once more, in a temporary folder that is deleted whatever the result, and compares its index with
               DIR's. It opens no other file of DIR (protocol 10.10, row T2.6). An error, Ctrl-C, SIGTERM, SIGHUP and SIGQUIT
               end in the same deletion. Any other signal that ends it, SIGKILL above all, leaves worlds-* in TMPDIR, and
               whoever started the run deletes that unopened.
--check DIR    asks whether every name, ID and hash in DIR agrees with DIR's index. It writes nothing.

  open/        train/, dev/, record.json, and arms.json, the one of these files that an arm's author reads (protocol 4.8)
  sealed/      test/, constrained/, shift/, variant/ and record.json. No person or agent opens them (protocol 3.5, L3)
  index.json   IDs, levels and hashes and no fitted value: the one file for git (D-0307), which .gitignore sees to

Exit status: 0; 1 if a written world is refused, a folder fails its check or two sets differ; 2 if the command or its inputs are
refused, and then nothing was written; 3 for an error that nobody foresaw; 128 and its number for a signal. What is printed is
public, and so is $HARNESS_RUN_DIR/result.json. Both give counts, names and hashes. A refusal names the file or the world, the
field and the rule, and never a value; an unforeseen error shows its type and its place in the code, since its text could quote
one.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import traceback
from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
from itertools import chain, pairwise, product
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import scipy

import storegym.params
import storegym.world
from analysis.calibration import fit, m5, model, rules
from storegym import assign
from storegym.world import EDGE, FITTED, GRID, K_MAX, K_MIN, moved, true_shelf

ROOT = Path(__file__).resolve().parents[1]
CODE = ("src", "analysis", "scripts", "configs/params", "uv.lock")  # what is committed before a world of the study is written
INPUTS = ("params", "test_params", "operating", "calendar", "secret")
AGE_BINS, PIPELINE_BINS = 61, 12  # env_spec 4; no file holds them
GITIGNORE = "*\n!/.gitignore\n!/index.json\n"
RECORDS = {"open": "open/record.json", "sealed": "sealed/record.json", "arms": "open/arms.json"}

STATISTICAL, ASSUMED = "the statistical calibration envelope", "the assumed range"  # protocol 8.2's two kinds
FAMILY = {"s_b": "elasticity", "s_D": "level", "d_L": None, "f_S": None, "s_c": None}  # the fit's envelope, for the two that have one
ROOTS = {"s_b": 3, "s_D": 2, "f_S": 2, "s_c": 10 / 7}  # protocol 8.1: level k is the root to the power k / 3
LESS_ONE = ("s_D", "s_c")                              # and these two are written as a relative change
SIZE = {"d_L": lambda days: days, "f_S": lambda days: -math.log(days), "s_c": lambda margin: math.log(1 - margin)}  # a shift adds its x to this
TIE = 1e-12  # every range is closed (D-0129), and a logarithm may miss an end by its last bit
EVERY, STORE, POSITION = "every position", "store", "position"  # the scopes of a fixed input (2.6)


class Refusal(ValueError):
    """What 2.8 refuses. The text is this program's own, so it can be printed."""


def need(ok, what: str) -> None:
    if not ok:
        raise Refusal(what)


def passed_on(what: str, reader, *args):
    """reader(*args), where the text of the reader's own refusal is fit for a public log."""
    try:
        return reader(*args)
    except (ValueError, RuntimeError) as e:
        raise Refusal(f"{what}: {e}") from None


def read_json(path: Path):
    """A JSON file. Python's own reader would also take NaN and Infinity, which JSON does not have."""
    def refuse(_):
        raise ValueError("holds a number that is not finite")
    return json.loads(path.read_text(), parse_constant=refuse)


# ---------------------------------------------------------------- env_spec 13
def world_key(store: str, first_day: int, draw: int, secret: str) -> int:
    return int(m5.prereg_hash("world", f"{secret}|{store}|{first_day}|{draw}")[:12], 16)


def world_id(store: str, first_day: int, draw: int) -> str:
    return f"{store}-{first_day}-{draw}"


def parts_of(name: str) -> tuple[str, int, int, str]:
    """(store, first day, draw, suffix) of a world ID. The suffix of a base world is empty."""
    base, _, suffix = name.partition(".")
    store, first_day, draw = base.rsplit("-", 2)
    return store, int(first_day), int(draw), suffix


def normals(key: int, n_dept: int, n_skus: int) -> list[np.ndarray]:
    """V3: z by department, e by SKU, and the level's score by department (unused) and by item-store."""
    rng = np.random.default_rng(np.random.SeedSequence([key, int.from_bytes(b"params", "big")]))
    return np.split(rng.standard_normal(2 * (n_dept + n_skus)), np.cumsum([n_dept, n_skus, n_dept]))


def content_sha256(world: dict) -> str:
    """The hash of a world without what says which one it is, so that a sealed world is found under another name (2.5)."""
    without = {"family", "world_id", "base_world_id", "shift", "variants", "pricing_regime", "data_origin"}
    text = json.dumps({k: v for k, v in world.items() if k not in without}, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256_of(text)


def sha256_of(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


# ---------------------------------------------------------------- protocol 8.1 and 8.2: the levels and their labels
def value_at(factor: str, k: int) -> float:
    """8.1's level k, below 0 on the way down."""
    if factor == "d_L":
        return k
    return ROOTS[factor] ** (k / 3) - 1 if factor in LESS_ONE else ROOTS[factor] ** (k / 3)


def distance(factor: str, value: float) -> float:
    """A value's shift size x, below 0 on the way down."""
    if factor == "d_L":
        return value
    return math.log(1 + value if factor in LESS_ONE else value)


def endpoints(factor: str, operating: dict) -> list[tuple]:
    """(class, nominal value, lowest, highest) of every number that the factor's assumed range is about: P38's lead times,
    both ends of P35's and P36's shelf lives, both edges of P30's margin bands."""
    row = {r["id"]: r for r in operating["parameters"]}
    if factor == "d_L":
        return [(c, row["P38"]["default"][c], *row["P38"]["range"][c]) for c in assign.CLASSES]
    if factor == "f_S":
        return [(c, day, *row[p]["range"][end]) for c, p in (("short", "P35"), ("medium", "P36"))
                for day, end in zip(row[p]["default"], ("lower_end", "upper_end"), strict=True)]
    return [(c, g, *row["P30"]["range"][c][end]) for c in ("perishable", "non_perishable")
            for g, end in zip(row["P30"]["default"][c], ("g_lo", "g_hi"), strict=True)]


def ends(factor: str, envelope: dict, operating: dict) -> dict:
    """The envelope's end each way, in x: "infinite", or null without one. An assumed range ends where its widest endpoint
    does. A class's own end is that of its nearest endpoint, which its label goes by."""
    if FAMILY[factor]:
        e = envelope[FAMILY[factor]]
        return {"down": {"end": None if e["down"] is None else "infinite" if e["down"] == 0 else -math.log(e["down"])},
                "up": {"end": None if e["up"] is None else math.log(e["up"])}}
    out, size = {}, SIZE[factor]
    for way, sign in (("down", -1), ("up", 1)):
        reach = [(c, max(sign * (size(end) - size(nominal)) for end in (lo, hi))) for c, nominal, lo, hi in endpoints(factor, operating)]
        out[way] = {"end": max(x for _, x in reach) or None, "by_class": {c: min(x for other, x in reach if other == c) or None for c, _ in reach}}
    return out


def label(factor: str, value: float, envelope: dict, operating: dict) -> tuple[str, list[str]]:
    """8.2's label of any value of a factor, a location between two levels too, and the classes that it lies beyond."""
    x = distance(factor, value)
    if FAMILY[factor]:
        end = ends(factor, envelope, operating)["up" if x > 0 else "down"]["end"]
        if end is None:
            return "no statistical calibration envelope: no SKU's elasticity is drawn", []
        return f"{'inside' if end == 'infinite' or abs(x) <= end + TIE else 'beyond'} {STATISTICAL}", []

    def inside(nominal, lo, hi) -> bool:
        if factor == "f_S":  # in whole days, as env_spec 12 rounds them
            return lo <= true_shelf(nominal, value) <= hi
        low, high = sorted((SIZE[factor](lo), SIZE[factor](hi)))
        return low - TIE <= SIZE[factor](nominal) + x <= high + TIE

    rows = endpoints(factor, operating)
    classes = list(dict.fromkeys(c for c, *_ in rows))
    beyond = [c for c in classes if not all(inside(*row[1:]) for row in rows if row[0] == c)]
    if beyond in ([], classes):
        return f"{'beyond' if beyond else 'inside'} {ASSUMED}", beyond
    return f"beyond {ASSUMED} for {' and '.join(beyond).replace('_', '-')} SKUs", beyond


def levels(envelope: dict, operating: dict) -> tuple[list[dict], dict]:
    """8.1's levels with those that 8.2's extension rule adds, numbered outwards (V15), and each envelope's kind and ends.
    `envelope` is the parameter file's, and `operating` gives the ranges."""
    out, record = [], {}
    for factor, fitted in FAMILY.items():
        found = ends(factor, envelope, operating)
        record[factor] = {"kind": STATISTICAL if fitted else ASSUMED, **found}
        for way, sign in (("down", -1), ("up", 1)):
            if (factor, way) == ("d_L", "down"):
                continue  # no class's lead time can be shortened (8.1)
            registered, end = 4 if factor == "d_L" else 3, found[way]["end"]
            end = 0 if end is None else math.inf if end == "infinite" else end - TIE
            value = {k: value_at(factor, sign * k) for k in range(1, registered + 4)}
            x = {k: abs(distance(factor, v)) for k, v in value.items()}
            last = next((k for k in range(registered, registered + 3) if x[k] >= end), registered + 3)  # the first level at or beyond the end
            for k in range(1, last + 1):
                text, beyond = label(factor, value[k], envelope, operating)
                out.append({"name": f"{factor}.{way}{k}", "factor": factor, "direction": way, "level": k, "value": value[k], "x": x[k], "added": k > registered,
                            "label": text, "beyond": beyond, "grid_label": "the envelope extends beyond the grid" if k == last and x[k] < end else None})
    return out, record


def spread(train, test, log_shift: float = 0.0) -> tuple[int, str]:
    """V2: how many of the test worlds' values, moved by log_shift, lie in the closed range of the train worlds', and the label."""
    n = sum(min(train) <= x + log_shift <= max(train) for x in test)
    return n, "inside" if n == len(test) else f"inside for {n} of {len(test)} test worlds" if n else "outside"


# ---------------------------------------------------------------- 2.8: the inputs
def constants(params: dict) -> dict:
    """{ID: value} of the rows. P02 to P07 and P25, which no run varies, have theirs as text."""
    return {r["id"]: r.get("default", r.get("spec_default")) for r in params["parameters"]}


def columns(calendar: m5.Calendar, state: str, spec: model.Spec) -> tuple[list[str], np.ndarray]:
    """The fit's columns of the whole calendar in one state, by name and day, but for the six weekday contrasts that stand
    first there: a parameter file gives all seven weekday effects."""
    names, x = model.shared_columns(calendar.dates, calendar.events, calendar.snap[state], spec)
    return names[6:], x[:, 6:]


def by_column(effects: dict) -> dict[str, float]:
    """A department's effects under these names."""
    season = {f"{wave} {k}": v for k, pair in enumerate(effects["season"], 1) for wave, v in zip(("sin", "cos"), pair, strict=True)}
    return {**season, **effects["events"], "snap": effects["snap"]}


def event_columns(calendar: m5.Calendar, spec: model.Spec) -> tuple[list[str], np.ndarray]:
    """The names of the event columns in V8's order, and their 0 and 1 by day. They are the same in every state."""
    names, x = columns(calendar, min(calendar.snap), spec)
    at = [k for k, name in enumerate(names) if name.startswith(("event ", "run-up "))]
    return [names[k] for k in at], x[:, at].astype(int)


def check_inputs(params: dict, test_params: dict, operating: dict, calendar: m5.Calendar) -> tuple[dict, dict]:
    """Every file agrees with the others, and with what the functions that the fit ran give for the same inputs. It returns
    protocol 3.2's stores by role and 3.3's windows."""
    fitted, band = params["fitted"], params["classification_band"]
    states, skus, spec = fitted["stores"], fitted["skus"], model.Spec(**fitted["specification"])
    roles, items, depts = m5.split_stores(states), [x["item"] for x in skus], sorted({x["dept"] for x in skus})
    both = (("params", fitted, roles["train_dev"]), ("test_params", test_params, roles["test"]))

    # the files with each other
    need(test_params["data_origin"] == params["data_origin"], "test_params: data_origin must be that of params")
    need(test_params["specification"] == fitted["specification"], "test_params: specification must be that of params")
    ours, theirs = ({r["id"]: [r.get(k) for k in ("label", "default", "range", "spec_default", "spec_range")] for r in t["parameters"]} for t in (operating, params))
    differ = sorted(p for p in ours.keys() | theirs.keys() if ours.get(p) != theirs.get(p))
    need(not differ, f"operating: {', '.join(differ)}: label, default and range must be those of params")
    need(operating["classification_band"] == band, "operating: classification_band must be that of params")

    # The shared code has constants for these five rows. P06 and P27 say in words what GRID and rules.source_of are, and P50 to P54 that there is no shift.
    at, shares = constants(params), [(b - a) / 10 for a, b in pairwise((0, *rules.TENTHS, 10))]
    typed = {"P01": str(m5.N_ITEMS), "P02": str(m5.WINDOW), "P08": str(m5.R_REF), "P21": f"{1 / rules.ONE_IN}, {1 - 1 / rules.ONE_IN}", "P37": dict(zip(assign.CLASSES, shares, strict=True))}
    differ = [p for p, value in typed.items() if at[p] != value]
    need(not differ, f"operating: {', '.join(differ)}: must be the value that the code behind the fit has typed in, since no other would be followed")

    # the days
    last_day = max((w["last_day"] for w in test_params["windows"]), default=0)
    win, ahead = passed_on("test_params: windows", m5.windows, last_day), int(at["P05"]) + 3
    need(len(calendar.dates) >= last_day + ahead, f"calendar: must reach {ahead} days past the last test day, F and a run-up's three (env_spec 10)")
    for name, table, splits in (("params", fitted, {"train": win["train"], "dev": [win["dev"]]}), ("test_params", test_params, {"test": win["test"]})):
        want = [{"split": split, "first_day": a, "last_day": b, "start_date": str(calendar.dates[a - 1])} for split, spans in splits.items() for a, b in spans]
        need(table["windows"] == want, f"{name}: windows: must be protocol 3.3's, each once, with the calendar's date as start_date")
    need(set(states.values()) <= set(calendar.snap), "calendar: must have the SNAP days of every store's state")
    names = set(columns(calendar, min(calendar.snap), spec)[0])
    for name, table, _ in both:
        need(all(by_column(d["effects"]).keys() == names and len(d["effects"]["weekday"]) == 7 for d in table["departments"]),
             f"{name}: departments: effects must be seven weekdays' and those of the specification's columns, each event of the calendar's among them")

    # the SKUs and their departments
    need(items == m5.hash_order("sku", set(items)), "params: skus: must stand in position order, that of h(sku, item) (protocol 3.4)")
    need([x["shelf_class"] for x in skus] == rules.shelf_classes(items), "params: skus: shelf_class must be P37's, by h(shelf, item)")
    for x in skus:
        for key, value in rules.source_of(x["beta_tilde"], x["s"], rules.band_of(x["shelf_class"], band)).items():
            need(x[key] == value, f"params: skus: {key} must be what env_spec 5.2, step 2, gives for beta_tilde and s")
    drawn, ends_of = sum(x["source"] not in EDGE for x in skus), fitted["envelope"]
    need(ends_of["elasticity"]["drawn_skus"] == drawn and [ends_of[f][way] is None for f in ("elasticity", "level") for way in ("up", "down")] == [not drawn] * 2 + [False] * 2,
         "params: envelope: must count the SKUs whose elasticity is drawn and have both its ends, or neither for elasticities if none is drawn (protocol 8.2)")
    for name, table, _ in both:
        need([d["dept"] for d in table["departments"]] == depts, f"{name}: departments: must be the SKUs', in ascending dept_id")
    for d in fitted["departments"]:
        need(d["price_range"] == list(rules.price_range(d["m_lo"], d["m_hi"])), "params: departments: price_range must be the grid's levels within m_lo and m_hi (env_spec 6)")

    # the item-stores
    for name, table, stores in both:
        rows = table["item_stores"]
        need(Counter((r["item"], r["store"]) for r in rows) == Counter(product(items, stores)), f"{name}: item_stores: must hold each item once at each of the file's stores (protocol 3.2)")
        need(all(r["state"] == states[r["store"]] for r in rows), f"{name}: item_stores: state must be the store's")
        for key in ("list_price_cents", "level", "level_se"):
            need(all(len(r[key]) == len(table["windows"]) for r in rows), f"{name}: item_stores: {key} must have one entry per window")
        need(all(K_MIN <= r["k"] <= K_MAX for r in rows), f"{name}: item_stores: k must lie in [{K_MIN}, {K_MAX}] (env_spec 5.1)")
    return roles, win


# ---------------------------------------------------------------- env_spec 5: the base worlds
@dataclass(frozen=True)
class Base:
    """A train, dev or test world, and what the records say of it."""
    world: dict
    draws: dict           # V3's numbers, ln r, and the log of the level's ratio
    statistic: dict       # V2's, by the factor that moves it
    level_mass: list      # V9, by SKU: the per cent of its demand level's uncertainty that lies beyond the limit


def calendar_effects(departments: list[dict], calendar: m5.Calendar, state: str, spec: model.Spec) -> np.ndarray:
    """Days x departments: what the calendar adds to the log mean in one state (fit.py's formula)."""
    names, x = columns(calendar, state, spec)
    weekday, out = np.array([d.weekday() for d in calendar.dates]), []
    for effects in (d["effects"] for d in departments):
        of = by_column(effects)
        # added one by one and not as a matrix product, whose last bits would hang on the library behind NumPy
        out.append(np.array(effects["weekday"])[weekday] + sum(of[name] * column for name, column in zip(names, x.T, strict=True)))
    return np.column_stack(out)


def base_worlds(params: dict, test_params: dict, calendar: m5.Calendar, roles: dict, secret: str) -> dict[str, list[Base]]:
    """Protocol 3.5: for each split its worlds by ascending ID, one draw in a train or dev store-window and two in a test one.
    A test store's worlds take everything that belongs to an item-store or a day from its own fit (L2)."""
    fitted, rows = params["fitted"], {r["id"]: r for r in params["parameters"]}
    skus, spec, at = fitted["skus"], model.Spec(**fitted["specification"]), constants(params)
    T, W, H, F = (int(at[p]) for p in ("P02", "P03", "P04", "P05"))
    depts, assigned = sorted({x["dept"] for x in skus}), storegym.params.assign_params(rows)
    mu_bar, classes = ([x[k] for x in skus] for k in ("mu_bar", "shelf_class"))
    allowed = {d["dept"]: d["price_range"] for d in fitted["departments"]}
    dept, bands = np.array([depts.index(x["dept"]) for x in skus]), [rules.band_of(c, params["classification_band"]) for c in classes]
    every_world = {
        "N": len(skus), "n_dept": len(depts), "season_k": spec.harmonics, "T": T, "W": W, "H": H, "F": F, "q_max": int(at["P07"]), "lambda_max": int(at["P25"]),
        "price_grid": list(GRID), "age_bins": AGE_BINS, "pipeline_bins": PIPELINE_BINS, "holding_rate": at["P31"], "order_fee": at["P32"], "d_cap": at["P39"],
        "n_min": at["P40"], "j_init": at["P41"], "picking_share": at["P43"], "lost_sale_penalty": at["P44"], "disposal_rate": at["P45"],
        "terminal_value": at["P46"], "pricing_regime": at["P47"], "shift": None, "variants": []}
    every_position = {
        "dept": dept.tolist(), "case_pack": assign.case_packs(mu_bar, classes, assigned).tolist(), "lead_time": assign.book_lead_times(classes, assigned).tolist(),
        "shelf_life": assign.shelf_lives(mu_bar, classes, assigned).tolist(), "price_range": [allowed[x["dept"]] for x in skus], "source": [x["source"] for x in skus]}
    s, loading, b_hat = (np.array([x[k] for x in skus], dtype=np.float64) for k in ("s", "loading", "b_hat"))
    drawn, limit, days, events = np.array([x["source"] not in EDGE for x in skus]), rules.LIMITS, np.arange(-W, T), event_columns(calendar, spec)[1]

    made, names = {"train": [], "dev": [], "test": []}, set()
    for table, stores in ((fitted, roles["train_dev"]), (test_params, roles["test"])):
        for store in stores:
            state, by_item = fitted["stores"][store], {r["item"]: r for r in table["item_stores"] if r["store"] == store}
            here, effects = [by_item[x["item"]] for x in skus], calendar_effects(table["departments"], calendar, state, spec)[:, dept]
            trend, zero_share = (np.array([r[k] for r in here], dtype=np.float64) for k in ("trend", "zero_share"))
            for w, window in enumerate(table["windows"]):
                split, first = window["split"], window["first_day"]
                level, level_se = (np.array([r[k][w] for r in here], dtype=np.float64) for k in ("level", "level_se"))
                log_mean = level + trend * (days[:, None] - fit.MIDDLE) / 365.25 + effects[first - 1 + days]
                cents, shown = [r["list_price_cents"][w] for r in here], slice(first - 1, first - 1 + T + F)
                calendar_seen = {"events": events[shown].tolist(), "snap": calendar.snap[state][shown].tolist()}
                cost = [rules.unit_cost_cents(*x) / 100 for x in zip(cents, skus, bands, strict=True)]
                for draw in (1, 2) if split == "test" else (1,):
                    name, key = world_id(store, first, draw), world_key(store, first, draw, secret)
                    need(name not in names, f"world {name}: world_id: another base world has the same (env_spec 13)")
                    names.add(name)
                    # shortcut: L25, only elasticities and demand levels are drawn, and trends, calendar effects, dispersion and zero shares
                    # stay at the fit's estimates; matters to whoever wants worlds that differ by all of the calibration's uncertainty
                    z_dept, e_sku, z_level, e_level = normals(key, len(depts), len(skus))
                    log_r = np.where(drawn, rules.log_ratio(s, loading, z_dept[dept], e_sku, limit["elasticity"]), 0.0)
                    log_level_ratio = rules.log_ratio(level_se, 0, 0, e_level, limit["level"])
                    r = np.exp(log_r)
                    world = {"data_origin": params["data_origin"], "family": split, "world_id": name, "base_world_id": None, "world_key": key, **every_world,
                             "start_date": window["start_date"], "calendar": calendar_seen,
                             "skus": {**every_position, "list_price": [c / 100 for c in cents], "unit_cost": cost, "draw_r": r.tolist(), "elasticity": (-b_hat * r).tolist(),
                                      "log_base": (log_mean + log_level_ratio).tolist(), "dispersion": [x["k"] for x in here], "zero_share": zero_share.tolist()}}
                    numbers = {"z_dept": z_dept, "e_sku": e_sku, "z_level": z_level, "e_level": e_level, "log_r": log_r, "log_level_ratio": log_level_ratio}
                    made[split].append(Base(world, {k: x.tolist() for k, x in numbers.items()},
                                            {"s_b": float(np.mean(np.log(b_hat) + log_r)), "s_D": float(np.mean(level + log_level_ratio + np.log1p(-zero_share)))},
                                            (100 * rules.truncated_mass(level_se, limit["level"])).tolist()))
    return {split: sorted(bases, key=lambda b: b.world["world_id"]) for split, bases in made.items()}


# ---------------------------------------------------------------- protocol 3.5: the split test
def as_fitted(table: dict, params: dict, calendar: m5.Calendar, store: str) -> dict[int, tuple[dict, np.ndarray]]:
    """{first day: (four of the fields that a world has by SKU, env_spec 5.1's log mean by day and SKU)} for a store's windows in
    one fit's file. The split test holds the worlds of base_worlds against it, so a mix-up of the two fits or of two windows
    shows. It shares calendar_effects, fit.MIDDLE and rules.unit_cost_cents (with rules.band_of) with base_worlds, so a fault in
    one of these does not. tests/worlds/test_gen_worlds.py is there for that: it works out log_base and the cost without them."""
    fitted, at = params["fitted"], constants(params)
    skus, rows = fitted["skus"], {r["item"]: r for r in table["item_stores"] if r["store"] == store}
    days, effects = np.arange(-int(at["P03"]), int(at["P02"])), calendar_effects(table["departments"], calendar, fitted["stores"][store], model.Spec(**fitted["specification"]))
    of_dept, out = {d["dept"]: effects[:, n] for n, d in enumerate(table["departments"])}, {}
    for k, window in enumerate(table["windows"]):
        here = [(x, rows[x["item"]]) for x in skus]
        log_mean = [r["level"][k] + r["trend"] * (days - fit.MIDDLE) / 365.25 + of_dept[x["dept"]][window["first_day"] - 1 + days] for x, r in here]
        cost = [rules.unit_cost_cents(r["list_price_cents"][k], x, rules.band_of(x["shelf_class"], params["classification_band"])) / 100 for x, r in here]
        copied = {"list_price": [r["list_price_cents"][k] / 100 for _, r in here], "unit_cost": cost, "dispersion": [r["k"] for _, r in here], "zero_share": [r["zero_share"] for _, r in here]}
        out[window["first_day"]] = copied, np.column_stack(log_mean)
    return out


POINTS = {
    1: "no store-window is both an open and a sealed world's: the open ones, of the families train and dev, are at train-and-dev stores, and the sealed ones, of the other "
       "families, at test stores, and at no store do they share a day; the base worlds' keys all differ, and a moved world has its base's",
    2: "by the worlds' own dates, train and dev days are disjoint and every window keeps protocol 3.3's gaps",
    3: "the reserve store is in no world and in no read",
    4: "every world's list prices, the unit costs that follow from them, dispersions, zero shares and demand levels are its store's and window's in the file of its role; that "
       "file's reads fit, P22, P19_P20 and test_fit keep to its stores and to their days, and there is no other read",
    5: "the read sku_rule keeps to its stores and to their days, and none of its sales is a test store's",
    6: "every draw, read back from the elasticities and demand levels that the worlds play with, lies strictly inside its limit, and draw_r is that of the elasticity"}


def split_test(worlds: dict, bases: list[Base], reads: list[dict], params: dict, test_params: dict, calendar: m5.Calendar, roles: dict, win: dict) -> dict:
    """Its six points, asked of the worlds as they were made and of the reads as m5.py recorded them, never of a plan. A world's
    store and window are those of its ID, its days those of start_date and T, and its draws those in elasticity and log_base."""
    ours, theirs, wrong = set(roles["train_dev"]), set(roles["test"]), {n: set() for n in POINTS}  # wrong: the worlds and reads that a point fails for
    b_hat = np.array([x["b_hat"] for x in params["fitted"]["skus"]])

    # the worlds
    role = {"open": (params["fitted"], ours), "sealed": (test_params, theirs)}
    given = {(top, store): as_fitted(table, params, calendar, store) for top, (table, stores) in role.items() for store in stores}
    day, level_draw = {str(d): n for n, d in enumerate(calendar.dates, 1)}, {b.world["world_id"]: b.draws["log_level_ratio"] for b in bases}
    keys, windows = {w["world_id"]: w["world_key"] for w in worlds.values() if w["base_world_id"] is None}, {"train": set(), "dev": set(), "test": set()}
    played = {"open": set(), "sealed": set()}  # each day of each store
    for path, w in worlds.items():
        top, name, base, skus = path.partition("/")[0], w["world_id"], w["base_world_id"] or w["world_id"], w["skus"]
        store, first, _, _ = parts_of(name)
        split, begins = w["family"] if w["family"] in ("train", "dev") else "test", day.get(w["start_date"], 0)
        windows[split].add((begins, begins + w["T"] - 1))
        played[top] |= {(store, d) for d in range(begins, begins + w["T"])}
        copied, log_mean = given.get((top, store), {}).get(first, ({"list_price": None}, math.nan))
        level = np.array(skus["log_base"]) - log_mean  # by day and SKU, and not a number where that file has no such store-window
        r = np.array(skus["elasticity"]) / -b_hat
        holds = {
            1: store in role[top][1] and (split == "test") == (top == "sealed") and w["world_key"] == keys.get(base),
            2: begins == first,
            3: store != roles["reserve"],
            4: all(skus[key] == x for key, x in copied.items()) and np.abs(level - level_draw.get(base, math.nan)).max() <= TIE,
            6: np.abs(np.log(r)).max() < rules.LIMITS["elasticity"] - TIE and np.abs(r - skus["draw_r"]).max() <= TIE and np.abs(level).max() < rules.LIMITS["level"] - TIE}
        for n, yes in holds.items():
            if not yes:
                wrong[n].add(name)
    shared, spans, n_train = Counter(keys.values()), [span for found in windows.values() for span in sorted(found)], len(win["train"])
    wrong[1] |= {name for name, key in keys.items() if shared[key] > 1} | {store for store, _ in played["open"] & played["sealed"]}
    if [len(found) for found in windows.values()] != [n_train, 1, 2] or [b[0] - a[1] - 1 for a, b in pairwise(spans)] != [0] * (n_train - 1) + [28, 28, 0]:
        wrong[2].add("the days between the windows")

    # the reads
    first, train_end, dev_end, last_day = win["train"][0][0], win["train"][-1][1], win["dev"][1], win["test"][-1][1]
    weeks_before = first - 7 * m5.R_REF  # what the first train day's reference price looks back on
    allowed = {("params", "sku_rule", "prices"): (ours | theirs, weeks_before, last_day), ("params", "sku_rule", "sales"): (ours, first, train_end),
               ("params", "P22", "sales"): (ours, first, train_end), ("params", "P19_P20", "prices"): (ours, weeks_before, train_end),
               ("params", "fit", "sales"): (ours, 1, dev_end), ("params", "fit", "prices"): (ours, 1, dev_end),
               ("test_params", "test_fit", "sales"): (theirs, 1, last_day), ("test_params", "test_fit", "prices"): (theirs, 1, last_day)}
    made = [((r["file"], r["purpose"], r["table"]), r) for r in reads]
    refused = {k for k, _ in made} ^ allowed.keys()  # a read for another purpose, and one that is missing
    refused |= {k for k, r in made if k in allowed and not (set(r["stores"]) <= allowed[k][0] and allowed[k][1] <= r["first_day"] and r["last_day"] <= allowed[k][2])}
    for k in refused:
        wrong[5 if k[1] == "sku_rule" else 4].add(" ".join(k))
    wrong[3] |= {" ".join(k) for k, r in made if roles["reserve"] in r["stores"]}

    named = lambda names: ", ".join(sorted(n for n in names if n.partition(".")[0] not in names - {n}))  # a base world stands for those moved from it
    need(not any(wrong.values()), "; ".join(f"split test (protocol 3.5): point {n} ({POINTS[n]}) does not hold: {named(names)}" for n, names in wrong.items() if names))
    return {str(n): {"compared": what, "holds": True} for n, what in POINTS.items()}


# ---------------------------------------------------------------- protocol 4.3 and 10.10: the inputs that never move
def fixed_inputs(world: dict, moved_by: dict) -> list[dict]:
    """The inputs that env_spec's rules fix in a base world, whatever is done in it, and at which value (2.6)."""
    N, D, skus, lives = world["N"], world["n_dept"], world["skus"], world["skus"]["shelf_life"]
    need(set(skus["lead_time"]) == {1}, "operating: P38: the list of fixed inputs is written for a book lead time of 1 day (protocol 4.3)")
    rows = (
        ("pipeline", list(range(world["pipeline_bins"])), EVERY, 0, "at a true lead time of 1 day an order arrives before the next observation (env_spec 3, steps 1 and 2)"),
        ("lead_time", [0], EVERY, 1, "the book lead time is 1 day for every class (env_spec 15.3, P38), and a shift leaves it (12)"),
        ("order_fee", [0], STORE, world["order_fee"], "P32's nominal value (env_spec 15.3)"),
        ("holding_rate", [0], STORE, world["holding_rate"], "P31's nominal value (env_spec 15.3)"),
        ("disposal_rate", [0], STORE, world["disposal_rate"], "P45's nominal value (env_spec 15.3)"),
        ("pricing_regime", [0], STORE, int(world["pricing_regime"] == "constrained"), "P47's nominal value, 0 for free (env_spec 6 and 10)"),
        ("case_pack", [[0]] * N, POSITION, skus["case_pack"], "P34 and P42 on chain-wide sales (env_spec 15.3)"),
        ("shelf_life", [[0]] * N, POSITION, lives, "P35 to P37 on chain-wide sales (env_spec 15.3), and a shift leaves the book value (12)"),
        ("category", [list(range(D))] * N, POSITION, [[int(d == k) for k in range(D)] for d in skus["dept"]], "a position is the same item in every world (env_spec 10)"),
        ("price_range", [[0, 1]] * N, POSITION, skus["price_range"], "P19 and P20 are chain-wide (env_spec 6)"),
        ("price_hist", [list(range(world["H"])) if a == b else [] for a, b in skus["price_range"]], POSITION, [GRID[a] if a == b else None for a, b in skus["price_range"]],
         "with list price as the only allowed level every price is clipped to it, and the prehistory had it too (env_spec 6 and 8)"),
        ("on_hand", [list(range(x, world["age_bins"])) if x else [] for x in lives], POSITION, [0 if x else None for x in lives],
         "a perishable unit is written off on the last day of its shelf life (env_spec 3, step 8)"),
        ("spoiled_hist", [[] if x else list(range(world["H"])) for x in lives], POSITION, [None if x else 0 for x in lives], "a non-perishable never spoils (env_spec 3, step 8)"))
    return [{"field": field, "columns": columns, "scope": scope, "value": value, "rule": rule, "moved_by": moved_by.get(field, {})} for field, columns, scope, value, rule in rows]


def constant_events(worlds: list[dict]) -> dict[int, int]:
    """{event column: its value} for those with one value on every day that these worlds show."""
    shown = np.concatenate([w["calendar"]["events"] for w in worlds])
    return {int(c): int(shown[0, c]) for c in np.flatnonzero((shown == shown[0]).all(axis=0))}


# ---------------------------------------------------------------- the set
def three(values: list) -> dict:
    """V9's numbers, null without a value."""
    return {"mean": math.fsum(values) / len(values), "smallest": min(values), "largest": max(values)} if values else dict.fromkeys(("mean", "smallest", "largest"))


def unique_items(world: dict) -> int:
    """Protocol 11.2: how many SKUs have a book tuple that no other SKU of the world has."""
    book = zip(*(world["skus"][k] for k in ("dept", "list_price", "unit_cost", "case_pack", "lead_time", "shelf_life")), strict=True)
    return sum(n == 1 for n in Counter(book).values())


def spread_labels(factor: str, grid: list[dict], train: list[Base], test: list[Base]) -> dict:
    """V2 for each level of a factor, with the count at zero shift beside them."""
    names = {v["name"]: distance(factor, v["value"]) for v in grid if v["factor"] == factor}
    if not FAMILY[factor]:
        return {"levels": {name: {"label": "outside"} for name in names}}  # always, since nothing but a shift moves it (protocol 3.5)
    ours, theirs = ([b.statistic[factor] for b in bases] for bases in (train, test))
    return {"train_range": [min(ours), max(ours)], "test": {b.world["world_id"]: b.statistic[factor] for b in test}, "unshifted": spread(ours, theirs)[0],
            "levels": {name: dict(zip(("inside", "label"), spread(ours, theirs, x), strict=True)) for name, x in names.items()}}


def build(params: dict, test_params: dict, operating: dict, calendar: m5.Calendar, secret: str) -> SimpleNamespace:
    """The set in memory: `worlds` by path in the index's order, `open_record`, `sealed_record`, `arms`, and `index` without
    the hashes of files. The first three arguments are parsed files, and `calendar` is what m5.read_calendar returned."""
    roles, win = check_inputs(params, test_params, operating, calendar)
    fitted, rows, origin = params["fitted"], {r["id"]: r for r in params["parameters"]}, {"data_origin": params["data_origin"]}
    grid, envelope = levels(fitted["envelope"], operating)
    base = base_worlds(params, test_params, calendar, roles, secret)
    opened, tests, bases = base["train"] + base["dev"], [b.world for b in base["test"]], [b for split in base.values() for b in split]

    # the moved worlds: S8, protocol 8.1's levels, and S9 at the upper ends of the ranges (7.5)
    top = {p: rows[p]["range"]["perishable"][1] if p == "P42" else rows[p]["range"][1] for p in ("P31", "P32", "P42", "P45")}
    skus, assigned = fitted["skus"], storegym.params.assign_params(rows)
    more = assign.case_packs([x["mu_bar"] for x in skus], [x["shelf_class"] for x in skus], {**assigned, "pack_min": {**assigned["pack_min"], "perishable": top["P42"]}}).tolist()
    folders = {
        "open/train": [b.world for b in base["train"]], "open/dev": [b.world for b in base["dev"]], "sealed/test": tests,
        "sealed/constrained": [moved(w, "constrained", pricing_regime="constrained") for w in tests],
        "sealed/shift": [moved(w, v["name"], shift={"factor": v["factor"], "value": v["value"]}) for w in tests for v in grid],
        "sealed/variant": [moved(w, p, variant={"param": p, "value": value}, case_pack=more if p == "P42" else None) for w in tests for p, value in top.items()]}
    worlds = {f"{folder}/{w['world_id']}.json": w for folder, members in folders.items() for w in members}

    # the list of fixed inputs, and which change can move each
    packs, lives = tests[0]["skus"]["case_pack"], tests[0]["skus"]["shelf_life"]
    shelf_life = {v["name"]: {"book": lives, "true": true_shelf(lives, v["value"]).astype(int).tolist()} for v in grid if v["factor"] == "f_S"}
    moved_by = {
        "pipeline": {v["name"]: list(range(v["value"])) for v in grid if v["factor"] == "d_L"}, "pricing_regime": {"constrained": [0]},
        "holding_rate": {"P31": [0]}, "order_fee": {"P32": [0]}, "disposal_rate": {"P45": [0]}, "case_pack": {"P42": [[0] if a != b else [] for a, b in zip(packs, more, strict=True)]},
        "on_hand": {v["name"]: [list(range(*x)) for x in zip(lives, shelf_life[v["name"]]["true"], strict=True)] for v in grid if v["factor"] == "f_S" and v["direction"] == "down"}}
    fixed = fixed_inputs(tests[0], moved_by)
    for b in bases:
        differ = [e["field"] for e, x in zip(fixed, fixed_inputs(b.world, moved_by), strict=True) if e != x]
        need(not differ, f"world {b.world['world_id']}: {', '.join(differ)}: env_spec's rules fix this input at one value for every base world, and here it has another (protocol 10.10)")
    constant, here = constant_events([b.world for b in opened]), constant_events(tests)
    entries = lambda found: [{"field": "cal_events", "columns": list(found), "value": list(found.values())}] if found else []

    # the records
    by_window = lambda bases: {b.world["world_id"].rpartition("-")[0]: b.level_mass for b in bases}  # two draws of a store-window share one entry
    masses, theirs = by_window(opened), by_window(base["test"])
    by_sku = [None if x["source"] in EDGE else 100 * float(rules.truncated_mass(x["s"], rules.LIMITS["elasticity"])) for x in skus]
    drawn = [m for m in by_sku if m is not None]
    kinds = {"event": "{}", "run-up": "{} run-up"}  # V8's names for the fit's "event <name>" and "run-up <name>"
    reads = [{"file": name, **{k: r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")}} for name, table in (("params", fitted), ("test_params", test_params)) for r in table["inputs"]]
    open_record = {
        **origin, "limits": dict(rules.LIMITS), "drawn_skus": len(drawn), "envelope": envelope, "shelf_life": shelf_life,
        "event_names": [kinds[kind].format(name) for kind, _, name in (n.partition(" ") for n in event_columns(calendar, model.Spec(**fitted["specification"]))[0])],
        "fixed_inputs": fixed, "held": {e["field"]: e["value"] for e in fixed if e["scope"] != POSITION}, "constant_in_files": entries(constant), "fixed_inputs_hold_in_test_worlds": True,
        "truncated_mass": {"elasticity": {"by_sku": by_sku, **three(drawn)}, "level": {"by_window": masses, **three([*chain(*masses.values())])}},
        "draws": {b.world["world_id"]: b.draws for b in opened}, "unique_items": {b.world["world_id"]: unique_items(b.world) for b in opened},
        "split_test": split_test(worlds, bases, reads, params, test_params, calendar, roles, win)}
    sealed_record = {
        **origin, "draws": {b.world["world_id"]: b.draws for b in base["test"]}, "unique_items": {w["world_id"]: unique_items(w) for w in tests},
        "truncated_mass": {"level": {"by_window": theirs, **three([*chain(*masses.values(), *theirs.values())])}},
        "spread": {factor: spread_labels(factor, grid, base["train"], base["test"]) for factor in FAMILY},
        "not_constant_here": entries({c: v for c, v in constant.items() if here.get(c) != v})}
    role = {**dict.fromkeys(roles["train_dev"], "train_dev"), **dict.fromkeys(roles["test"], "test"), roles["reserve"]: "reserve"}
    index = {
        **origin, "numpy": np.__version__, "scipy": scipy.__version__, "inputs": {}, "records": {},
        "stores": {store: {"state": fitted["stores"][store], "role": role[store], "hash": m5.prereg_hash("store", store)} for store in sorted(role)},
        "stores_per_state": dict(sorted(Counter(fitted["stores"].values()).items())), "windows": fitted["windows"] + test_params["windows"], "levels": grid, "reads": reads}
    arms = {**origin, "levels": grid, **{k: open_record[k] for k in ("fixed_inputs", "held", "constant_in_files", "event_names")}}
    return SimpleNamespace(worlds=worlds, index=index, open_record=open_record, sealed_record=sealed_record, arms=arms)


# ---------------------------------------------------------------- the files
def write(built: SimpleNamespace, inputs: dict, folder: Path) -> str | None:
    """The whole set into a folder. All files but the index are written first, so that one decision can repair everything that is
    refused. Then each is read back and compared, and each world is given to check_world (V5). It returns the index's text, or
    None if something was refused, and prints every refusal."""
    contents = {**built.worlds, RECORDS["open"]: built.open_record, RECORDS["sealed"]: built.sealed_record, RECORDS["arms"]: built.arms}
    folder.mkdir(parents=True, exist_ok=True)
    (folder / ".gitignore").write_text(GITIGNORE)  # before any world, so that none ever lies open to git add
    for path, content in contents.items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(json.dumps(content, indent=None if path in built.worlds else 1) + "\n")

    refused, hashes, entries = [], {}, []
    for path, content in contents.items():
        hashes[path] = fit.sha256(folder / path)
        try:
            found = read_json(folder / path)  # which refuses a number that is not finite
            need(found == content, "does not read back as it was built")
            if path not in built.worlds:
                continue
            need(Path(path).stem == found["world_id"], "its name is not the ID inside it (env_spec 13)")
            storegym.world.check_world(found)
        except ValueError as e:
            refused.append(f"{path}: {e}")
            continue
        store, first_day, draw, suffix = parts_of(found["world_id"])
        entries.append({"path": path, "world_id": found["world_id"], "family": found["family"], "store": store, "first_day": first_day, "draw": draw,
                        "base_world_id": found["base_world_id"], "level": suffix or None, "sha256": hashes[path], "content_sha256": content_sha256(found)})
    if refused:
        print("\n".join([*refused, f"{len(refused)} of {len(contents)} files refused, so there is no index"]))
        return None
    index = {**built.index, "inputs": inputs, "records": {name: hashes[path] for name, path in RECORDS.items()}, "worlds": []}
    lines = ",\n".join(f"  {json.dumps(e)}" for e in entries)  # one for each world, so that a diff of two indexes names worlds
    text = json.dumps(index, indent=1, allow_nan=False).replace('"worlds": []', f'"worlds": [\n{lines}\n ]') + "\n"
    (folder / "index.json").write_text(text)
    return text


def listed_in(index_text: str) -> dict[str, str]:
    """{path: sha256} of a whole set, from its index: the index itself, the records and every world."""
    index = json.loads(index_text)
    return {"index.json": sha256_of(index_text), **{path: index["records"][name] for name, path in RECORDS.items()}, **{w["path"]: w["sha256"] for w in index["worlds"]}}


def check(folder: Path) -> int:
    """V1's check for T2.12: names, IDs and hashes, and no file too many or too few. It gives no world to check_world."""
    if not (folder / "index.json").is_file():
        print("index.json is missing, so this is no complete set")
        return 1
    text = (folder / "index.json").read_text()
    want = {**listed_in(text), ".gitignore": sha256_of(GITIGNORE)}
    have = {p.relative_to(folder).as_posix(): fit.sha256(p) for p in folder.rglob("*") if p.is_file()}
    bad = {path for path in want.keys() | have.keys() if want.get(path) != have.get(path)}
    for e in json.loads(text)["worlds"]:
        if e["path"] not in bad:
            world = json.loads((folder / e["path"]).read_text())
            if not Path(e["path"]).stem == e["world_id"] == world["world_id"] or content_sha256(world) != e["content_sha256"]:
                bad.add(e["path"])
    print("\n".join([*sorted(bad), f"{len(have)} files, and {len(bad)} do not agree with index.json"]))
    return 1 if bad else 0


# ---------------------------------------------------------------- the command
def uncommitted() -> list[str]:
    """The files under CODE that git shows as changed, new or gone. Outside a repository git fails, and so does this."""
    done = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--", *CODE], cwd=ROOT, capture_output=True, text=True, check=True)
    return [line[3:] for line in done.stdout.splitlines()]


def unregistered(*kinds: str) -> list[str]:
    """The HARNESS_ variables by which this process is in no registered run of one of these kinds. ./h run exec sets them all,
    and HARNESS_MOCK to 0 in a run that counts."""
    names = ("HARNESS_RUN_KIND", "HARNESS_RUN_ID", "HARNESS_RUN_DIR", "HARNESS_MOCK")
    kind, run_id, run_dir, trial = (os.environ.get(name) or None for name in names)
    right = (kind in kinds, run_id, run_dir and Path(run_dir).is_dir(), trial in (None, "0"))
    return [name for name, yes in zip(names, right, strict=True) if not yes]


def may_write(origin, simulated: bool) -> None:
    """2.2's table: V11 for the study's worlds, V16 for simulated ones."""
    kind = os.environ.get("HARNESS_RUN_KIND") or None
    need(origin == ("simulated" if simulated else FITTED), f'params: data_origin must be "simulated" with --simulated, and "{FITTED}" without it')
    if simulated:
        need(kind in (None, "smoke"), f"simulated worlds are written outside of a registered run or in a smoke run, and this is a {kind} run (env_spec 14.7)")
        return
    bad = unregistered("dev", "tune", "official", "analysis")
    need(not bad, f"{', '.join(bad)}: the study's worlds are written in a registered run only, with its ID and its folder, and not in one for smoke or trial (protocol 3.5)")
    changed = uncommitted()
    need(not changed, f"the study's worlds come from committed code only (protocol 3.5), and git shows a change in {', '.join(changed)}")
    passed_on("storegym", fit.refuse_stale_files, origin)  # git speaks of src/storegym, and what runs is the installed copy


def read_secret(path: Path, sha256: str) -> str:
    """The secret part of the world key (env_spec 13). It goes into the keys and nowhere else."""
    content = path.read_bytes()
    need(hashlib.sha256(content).hexdigest() == sha256, "secret: the file does not have the hash that --secret-sha256 gives")
    need(re.fullmatch(rb"[0-9a-f]{64}", content), "secret: the file must hold 64 hexadecimal digits and nothing else")
    return content.decode()


def result_of(built: SimpleNamespace, index_text: str) -> dict:
    """What a registered run that wrote a set tells the public (2.2)."""
    index, record = json.loads(index_text), built.open_record
    mass, n_skus = record["truncated_mass"], len(record["truncated_mass"]["elasticity"]["by_sku"])
    pooled = lambda x, skus: {"skus": skus, **({k: x[k] for k in ("mean", "smallest", "largest")} if skus >= fit.FEW else {})}  # event 2914
    pairs = {name: Counter(p for p in zip(x["book"], x["true"], strict=True) if p[0]) for name, x in record["shelf_life"].items()}
    return {
        "metrics": {"worlds": len(built.worlds), "checked": len(built.worlds), "data_origin": index["data_origin"],
                    "worlds_by_family": dict(Counter(w["family"] for w in built.worlds.values()))},
        "code": {**fit.code_version(), "generator": fit.sha256(__file__)}, "index_sha256": sha256_of(index_text), "index": {k: v for k, v in index.items() if k != "worlds"},
        "truncated_mass": {"elasticity": pooled(mass["elasticity"], record["drawn_skus"]), "level": pooled(mass["level"], n_skus)},
        "shelf_life_pairs": {name: [{"book": book, "true": true, "skus": n} for (book, true), n in sorted(c.items())] for name, c in pairs.items()},
        "fewest_unique_items": {split: min(record["unique_items"][w["world_id"]] for w in built.worlds.values() if w["family"] == split) for split in ("train", "dev")},
        "split_test": record["split_test"]}


@contextmanager
def temporary_folder():
    """A folder for sealed worlds, which goes however this program ends, except by a signal that it cannot catch or does not
    name here, SIGKILL above all, or with the machine. Python by itself ends on SIGTERM, SIGHUP and SIGQUIT without any
    clean-up."""
    folder = None

    def end(number, _):
        for s in before:
            signal.signal(s, signal.SIG_IGN)  # a second one must not stop the deletion
        if folder and Path(folder).exists():
            shutil.rmtree(folder)
        sys.exit(128 + number)

    caught = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT)
    before = {s: h for s in caught if (h := signal.getsignal(s)) != signal.SIG_IGN}  # one ignored at the start stays ignored, as SIGHUP under nohup
    for s in before:
        signal.signal(s, end)
    try:
        with tempfile.TemporaryDirectory(prefix="worlds-") as folder:
            yield Path(folder)
    finally:
        for s, handler in before.items():
            signal.signal(s, handler)


def make(a: argparse.Namespace) -> int:
    """--out and --against, which make the set in the same way."""
    params = passed_on("params", read_json, a.params)
    may_write(params.get("data_origin"), a.simulated)
    if a.out:
        need(not a.out.exists() or a.out.is_dir() and not any(a.out.iterdir()), "--out: DIR must be new or empty")
    else:
        need((a.against / "index.json").is_file(), "--against: DIR has no index.json, so it is no complete set")
        theirs = listed_in((a.against / "index.json").read_text())
    passed_on("params", storegym.params.load, a.params)
    inputs, test_params = {name: fit.sha256(getattr(a, name)) for name in INPUTS}, passed_on("test_params", read_json, a.test_params)
    need(test_params.get("parameters_sha256") == inputs["params"], "test_params: parameters_sha256 is not the hash of params, so the two are no pair of one fit")
    need(params["fitted"].get("calendar_sha256") == inputs["calendar"], "calendar: not the file that the fit read, by params' calendar_sha256")
    operating, calendar = passed_on("operating", read_json, a.operating), passed_on("calendar", m5.read_calendar, a.calendar, a.simulated)
    built = build(params, test_params, operating, calendar, read_secret(a.secret, a.secret_sha256))

    if a.out:
        text = write(built, inputs, a.out)
    else:
        with temporary_folder() as folder:
            text = write(built, inputs, folder)
    if text is None:
        return 1
    print("\n".join(f"{folder}: {n} worlds" for folder, n in Counter(path.rpartition("/")[0] for path in built.worlds).items()))
    print(f"{len(built.worlds)} worlds written, read back and checked; data_origin {params['data_origin']}; index.json {sha256_of(text)}")
    run_dir, status = os.environ.get("HARNESS_RUN_DIR"), 0
    if a.against:
        ours = listed_in(text)
        differ = sorted(path for path in ours.keys() | theirs.keys() if ours.get(path) != theirs.get(path))
        print("\n".join([*differ, f"{len(differ)} of {len(ours.keys() | theirs.keys())} files differ from DIR's"]))
        status = 1 if differ else 0
    if run_dir:
        result = {"theirs": theirs, "ours": ours, "match": not differ} if a.against else result_of(built, text)
        Path(run_dir, "result.json").write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    return status


def existing(path: str) -> Path:
    if not Path(path).is_file():
        raise argparse.ArgumentTypeError("no such file")
    return Path(path)


def main(argv) -> int:
    p = argparse.ArgumentParser(prog="python -m scripts.worlds", description="Write the study's worlds, compare a second set with them, or check their folder.", allow_abbrev=False)
    for name in INPUTS:
        p.add_argument(f"--{name.replace('_', '-')}", type=existing, metavar="FILE")
    p.add_argument("--secret-sha256", metavar="HASH", help="the hash of the --secret file, from the decision that records its draw")
    p.add_argument("--simulated", action="store_true", help="the inputs are simulated, which is refused without this flag")
    what = p.add_mutually_exclusive_group(required=True)
    what.add_argument("--out", type=Path, metavar="DIR", help="write the set into this folder, new or empty")
    what.add_argument("--against", type=Path, metavar="DIR", help="make the set once more in a temporary folder and compare it with this one")
    what.add_argument("--check", type=Path, metavar="DIR", help="check the names, IDs and hashes of this folder, and nothing else")
    a = p.parse_args(argv)
    if not a.check and (missing := [f"--{name.replace('_', '-')}" for name in (*INPUTS, "secret_sha256") if not getattr(a, name)]):
        p.error(f"the following arguments are required: {', '.join(missing)}")
    try:
        return check(a.check) if a.check else make(a)
    except Refusal as e:
        print(f"refused: {e}")
        return 2
    except Exception as e:  # noqa: BLE001 - whatever it is, its text could quote a value, and this log is public
        print(f"stopped by {type(e).__name__} at " + ", called from ".join(f"{Path(f.filename).name}:{f.lineno}" for f in reversed(traceback.extract_tb(e.__traceback__))))
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
