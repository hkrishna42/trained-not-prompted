"""Simulated sales in M5's file layout, to test the fit. NOT DATA: nothing here was measured in a store.

  uv run --locked --no-editable python -m analysis.calibration.simulate <set> <folder>

A set is an entry of configs/calibration/simulated_sets.json. Demand is storegym's: env_spec 5.1's mean, and
storegym.env.quantile, the simulator's own inverse CDF, at a uniform per item-store and day. The true values are
drawn from the set's distributions with its seed. The folder gets the three files T2.4 reads and SIMULATED.json,
which holds the set, the true values and the files' sha256. Every store ID and event name starts with SIM_, which
the loader refuses unless it is told to read simulated files.

The covariates and the reference price are built here on their own, not with the fit's code, so that an error in
either shows up when the fit is compared with the truth.

A set may also hold what D-0304 made the fit deal with, drawn from a random stream of its own, so that no other set
changes:
- "run_up_effect": the days before an event have an effect of their own, with the event's sign reversed (E8);
- "list_changes" and "reference_effect": an item's list price changes for good, and the log level moves by the
  department's reference effect times the log change of the reference price (E1);
- "odd_weeks": now and then a week's price lies outside 0.50 to 1.20 of the reference price, and sales are "lift"
  times those at the reference price, whatever the elasticity (E5).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from analysis.calibration.m5 import CALENDAR, MARK, NOTE, PRICES, R_REF, SALES
from storegym.env import quantile, season_of

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "configs" / "calibration" / "simulated_sets.json"
QUIET_WEEKS = 4  # an item's first weeks carry no promotion, so its regular price is seen first


def load_set(name: str) -> dict:
    return json.loads(CONFIG.read_text())["sets"][name]


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def generate(name: str, s: dict, folder) -> dict:
    """Write the set's files to `folder` and return its note."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    truth_rng, price_rng, demand_rng, change_rng = (np.random.default_rng(np.random.SeedSequence([s["seed"], k])) for k in range(4))
    first = dt.date.fromisoformat(s["start_date"])
    dates = [first + dt.timedelta(days=i) for i in range(s["calendar_days"])]
    stores = [(f"{MARK}{state}_{i + 1}", state) for state, n in s["stores"].items() for i in range(n)]
    items = [(f"{dept}_{i + 1:03d}", dept) for dept, n in s["items"].items() for i in range(n)]
    events, snap = _calendar(s, dates, folder)
    truth, log_base = _truth(s, truth_rng, change_rng, items, stores, dates[:s["days"]], events, snap)
    cents, reference, odd = _prices(s, price_rng, change_rng, truth, items, stores, folder)
    _sales(s, demand_rng, truth, items, stores, log_base, cents, reference, odd, folder)
    note = {"origin": "simulated", "generator": "analysis/calibration/simulate.py", "name": name, "set": s, "truth": truth,
            "files": {f: sha256(folder / f) for f in (CALENDAR, SALES, PRICES)}}
    (folder / NOTE).write_text(json.dumps(note, indent=1) + "\n")
    return json.loads(json.dumps(note))


def _calendar(s, dates, folder):
    """Every event falls on the same date each year, the dates spread evenly; types take turns. A state's ten SNAP
    days are every second day of the month from its own first day."""
    n, states = s["event_names"], list(s["stores"])
    when = {10 + e * 350 // n: (f"{MARK}event{e + 1:02d}", f"{MARK}type{e % s['event_types'] + 1}") for e in range(n)}
    events = [when.get(d.timetuple().tm_yday) for d in dates]
    snap = {st: [int(d.day in range(1 + 2 * b, 21 + 2 * b, 2)) for d in dates] for b, st in enumerate(states)}
    lines = ["date,wm_yr_wk,weekday,wday,month,year,d,event_name_1,event_type_1,event_name_2,event_type_2," + ",".join(f"snap_{x}" for x in states)]
    for i, d in enumerate(dates):
        name, kind = events[i] or ("", "")
        lines.append(f"{d},{10001 + i // 7},{d:%A},{i % 7 + 1},{d.month},{d.year},d_{i + 1},{name},{kind},,," + ",".join(str(snap[x][i]) for x in states))
    (folder / CALENDAR).write_text("\n".join(lines) + "\n")
    return events, snap


def _truth(s, rng, change_rng, items, stores, dates, events, snap):
    """The true values, and each item-store's log mean at list price by day."""
    spec, days, key = s["spec"], len(dates), ("event_name", "event_type").index(s["spec"]["events"])
    kinds = sorted({e[key] for e in events if e})
    effects, by_day = {}, {}
    weekday, season = np.array([d.weekday() for d in dates]), np.array([season_of(d.timetuple().tm_yday, spec["harmonics"]) for d in dates])
    for dept in s["items"]:
        size = rng.uniform(*s["event_effect"], len(kinds)) * rng.choice([-1, 1], len(kinds))
        e = effects[dept] = {"weekday": [s["weekday_scale"][dept] * w for w in s["weekday"]], "snap": s["snap"][dept],
                             "season": s["season"][dept], "events": dict(zip(kinds, size.tolist(), strict=True))}
        if "run_up_effect" in s:
            size = change_rng.uniform(*s["run_up_effect"], len(kinds))
            e["run_ups"] = {k: math.copysign(x, -e["events"][k]) for k, x in zip(kinds, size.tolist(), strict=True)}
        if "reference_effect" in s:
            e["reference"] = s["reference_effect"][dept]
        common = np.array(e["weekday"])[weekday] + season.reshape(days, -1) @ np.array(e["season"][:2 * spec["harmonics"]])
        for kind in kinds:
            day_of = {t for t, x in enumerate(events) if x and x[key] == kind}
            before = {t - lead for t in day_of for lead in range(1, spec["leads"] + 1)}
            for on, effect in ((day_of, e["events"][kind]), (before, e.get("run_ups", e["events"])[kind])):
                common[[t for t in on if 0 <= t < days]] += effect
        by_day[dept] = {st: common + e["snap"] * np.array(snap[st][:days]) for st in snap}
    truth = {"trend_zero": str(dates[0]), "elasticity_mean": s["elasticity_mean"], "elasticity_sd": s["elasticity_sd"],
             "effects": effects, "items": [], "item_stores": [], "stockouts": []}
    years, rows = np.arange(days) / 365.25, []
    for item, dept in items:
        beta = min(rng.normal(s["elasticity_mean"][dept], s["elasticity_sd"]), -0.1)  # storegym takes no positive elasticity
        truth["items"].append({"item": item, "dept": dept, "elasticity": beta, "list_cents": int(rng.integers(100 * s["list_price"][0], 100 * s["list_price"][1] + 1))})
        level = rng.normal(s["level_mean"], s["level_item_sd"])
        for store, state in stores:
            r = {"item": item, "store": store, "level": level + rng.normal(0, s["level_store_sd"]), "trend": rng.normal(0, s["trend_sd"]),
                 "k": math.exp(rng.normal(s["log_k_mean"], s["log_k_sd"])), "zero_share": rng.uniform(*s["zero_share"]) if s["zero_share"] else 0.0}
            truth["item_stores"].append(r)
            rows.append((r["level"] + r["trend"] * years + by_day[dept][state]).astype(np.float32))
    return truth, np.array(rows)


def _reference(back) -> int:
    """P12: the most frequent of the last weeks' prices, the latest charged among equally frequent ones."""
    back = [c for c in back if c]
    return max(reversed(back), key=Counter(back).__getitem__)


def _list_prices(s, rng, sku, weeks) -> np.ndarray:
    """An item's list price by week. Its changes are at least weeks_apart weeks from each other and from both ends."""
    out = np.full(weeks, sku["list_cents"], dtype=np.int64)
    if "list_changes" in s:
        c, sku["list_changes"] = s["list_changes"], []
        n = int(rng.integers(c["per_item"][0], c["per_item"][1] + 1))
        at = np.sort(rng.integers(0, weeks - c["weeks_apart"] * (n + 1) + 1, n)) + c["weeks_apart"] * np.arange(1, n + 1)
        for w in at.tolist():
            out[w:] = (int(out[w]) * round(100 * float(rng.choice(c["steps"]))) + 50) // 100
            sku["list_changes"].append([w, int(out[w])])
    return out


def _prices(s, rng, change_rng, truth, items, stores, folder):
    """Weekly prices in cents, item-stores x weeks: the item's list price with promotions of one or two weeks. With
    them the reference prices, and which weeks are odd. Without list changes the reference price is the list price."""
    n, weeks = len(items) * len(stores), math.ceil(s["calendar_days"] / 7)
    late = [i for i, (_, dept) in enumerate(items) if dept.startswith("FOODS")][:s["late_items"]]
    start = np.repeat(rng.integers(0, 12, len(items)), len(stores))  # listed by day 84 (protocol 3.4 item 2)
    for m, i in enumerate(late):
        start[i * len(stores):(i + 1) * len(stores)] = 60 + 5 * m
    if s["price_rows"]:
        missing = n * weeks - s["price_rows"]
        odd = np.arange(n) // len(stores) % 2 == 1  # every second item is listed later, store by store, and
        start[~odd] = 0                             # these share the missing rows; the others start in week 0
        other = np.flatnonzero(odd)
        start[other] = np.minimum(rng.integers(0, 2 * missing // len(other) + 1, len(other)), weeks - 1)
        while gap := missing - int(start.sum()):
            free = other[(start[other] < weeks - 1) if gap > 0 else (start[other] > 0)]
            start[free[:abs(gap)]] += np.sign(gap)
    rate = np.repeat(rng.uniform(*s["promotion_rate"], len(items)), len(stores))
    depth = np.array([round(100 * x) for x in s["promotion_depth"]])
    lists = [_list_prices(s, change_rng, sku, weeks) for sku in truth["items"]]
    cents, reference, odd = np.zeros((n, weeks), dtype=np.int64), np.repeat(lists, len(stores), axis=0), np.zeros((n, weeks), dtype=bool)
    changing = "list_changes" in s or "odd_weeks" in s
    for j in range(n):
        cents[j, start[j]:] = lists[j // len(stores)][start[j]:]
        for w in np.flatnonzero(rng.random(weeks) < rate[j]):
            if w >= start[j] + QUIET_WEEKS:
                percent = int(rng.choice(depth))
                on = slice(w, w + int(rng.choice(s["promotion_weeks"])))
                cents[j, on] = (lists[j // len(stores)][on] * percent + 50) // 100
        if "odd_weeks" in s:
            odd[j] = (change_rng.random(weeks) < s["odd_weeks"]["rate"]) & (np.arange(weeks) >= start[j] + QUIET_WEEKS)
            truth.setdefault("odd_weeks", []).append({"item": items[j // len(stores)][0], "store": stores[j % len(stores)][0], "weeks": np.flatnonzero(odd[j]).tolist()})
        for w in range(start[j] + 1, weeks) if changing else ():
            reference[j, w] = _reference(cents[j, max(0, w - R_REF):w].tolist())
            if odd[j, w]:
                cents[j, w] = (int(reference[j, w]) * round(100 * float(change_rng.choice(s["odd_weeks"]["ratios"]))) + 50) // 100
    with open(folder / PRICES, "w") as f:
        f.write("store_id,item_id,wm_yr_wk,sell_price\n")
        for j in range(n):
            head = f"{stores[j % len(stores)][0]},{items[j // len(stores)][0]},"
            f.writelines(f"{head}{10001 + w},{cents[j, w] / 100:.2f}\n" for w in range(start[j], weeks))
    return cents, reference, odd


def _sales(s, rng, truth, items, stores, log_base, cents, reference, odd, folder):
    days = s["days"]
    week = np.arange(days) // 7
    with open(folder / SALES, "w") as f:
        f.write("id,item_id,dept_id,cat_id,store_id,state_id," + ",".join(f"d_{t + 1}" for t in range(days)) + "\n")
        for j, r in enumerate(truth["item_stores"]):
            (item, dept), (store, state) = items[j // len(stores)], stores[j % len(stores)]
            sku, regular = truth["items"][j // len(stores)], reference[j, week]
            listed, price = cents[j, week] > 0, np.where(cents[j, week] > 0, cents[j, week], regular)
            lift = np.minimum((price / regular) ** sku["elasticity"], 8.0)
            if odd[j].any():
                lift[odd[j, week]] = s["odd_weeks"]["lift"]
            lam = np.exp(log_base[j].astype(float)) * lift
            if "reference_effect" in s:
                lam *= (regular / sku["list_cents"]) ** s["reference_effect"][dept]
            y = np.where(listed, quantile(rng.random(days), lam, r["k"], r["zero_share"]), 0).astype(np.int64)
            if rng.random() < s["stockout_share"] and listed.any():  # a series can be listed only after the last sales day
                mean = (1 - r["zero_share"]) * lam[listed].mean()
                length = math.ceil(s["stockout_length"] * max(7, math.ceil(math.log(100) / mean)))
                for _ in range(s["stockout_runs"]):
                    a = int(rng.integers(np.argmax(listed), max(np.argmax(listed) + 1, days - length)))
                    y[a:a + length] = 0
                    truth["stockouts"].append({"item": item, "store": store, "first_day": a + 1, "days": min(length, days - a)})
            f.write(f"{item}_{store}_simulated,{item},{dept},{dept.rsplit('_', 1)[0]},{store},{state}," + ",".join(map(str, y.tolist())) + "\n")


def main(argv) -> None:
    if len(argv) != 2:
        sys.exit("usage: python -m analysis.calibration.simulate <set> <folder>")
    name, folder = argv
    config, note = sha256(CONFIG), generate(name, load_set(name), folder)
    out = {"metrics": {"item_stores": len(note["truth"]["item_stores"]), "days": note["set"]["days"], "stockouts": len(note["truth"]["stockouts"])},
           "data_origin": "simulated", "set": name, "seed": note["set"]["seed"], "folder": str(folder), "config_sha256": config,
           "files": {**note["files"], NOTE: sha256(Path(folder) / NOTE)}, "bytes": {f.name: f.stat().st_size for f in sorted(Path(folder).iterdir())}}
    print(json.dumps(out, indent=1))
    if run_dir := os.environ.get("HARNESS_RUN_DIR"):
        Path(run_dir, "result.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
