"""Reading files in M5's layout, and protocol 3.1 to 3.4's rules for stores, windows and items.

The folder is an argument and has no default. Simulated files carry a marker (MARK, below) in every file, and
Files refuses them unless it is told to read simulated files; told so, it refuses files without the marker.
Names and identifiers are read for every series. A sales value or a price is converted only when a call asks for its
item, store and day, and Files.reads lists what each call converted: the split test of protocol 3.5 reads that list (no
reserve store, no test store in a chain-wide quantity, nothing after the last dev day).

An error message goes into a run's log, which is public. It therefore names the purpose of the read, the store, the file
and the rule, and neither an item nor a value (D-0307; V6 of docs/review_responses/T2.6c-words.md).
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np

MARK = "SIM_"             # first characters of every store ID and event name in a simulated file
NOTE = "SIMULATED.json"   # the note a simulated folder also carries
CALENDAR, SALES, PRICES = "calendar.csv", "sales_train_evaluation.csv", "sell_prices.csv"
ID_FIELDS = ["id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]
R_REF = 26                # P08, weeks behind the regular price
WINDOW = 180              # protocol 3.3
N_ITEMS, STRATA = 50, 5   # protocol 3.4


def prereg_hash(label: str, x: str) -> str:
    """Protocol 3.1: h(L, x)."""
    return hashlib.sha256(f"prereg-v1|{label}|{x}".encode()).hexdigest()


def hash_order(label: str, ids) -> list[str]:
    return sorted(ids, key=lambda x: prereg_hash(label, x))


def split_stores(states: dict[str, str]) -> dict:
    """Protocol 3.2. The first store of each state in hash order is a test store; the second of the state with
    the most stores (ties: the first state alphabetically) is the reserve; the rest are train and dev."""
    by_state = {st: hash_order("store", [s for s in states if states[s] == st]) for st in sorted(set(states.values()))}
    count = Counter(states.values())
    largest = min(by_state, key=lambda st: (-count[st], st))
    test, reserve = [v[0] for v in by_state.values()], by_state[largest][1]
    return {"test": test, "reserve": reserve, "train_dev": sorted(set(states) - set(test) - {reserve})}


def windows(T: int) -> dict:
    """Protocol 3.3: first and last day of each window, counted from 1, and the last day each fit may use."""
    train = []
    while (start := T - 775 - WINDOW * len(train)) > 7 * R_REF:
        train.append((start, start + WINDOW - 1))
    if not train:
        raise ValueError(f"{T} days leave no train window with {R_REF} weeks of prices before it (protocol 3.3)")
    return {"test": [(T - 359, T - 180), (T - 179, T)], "dev": (T - 567, T - 388), "train": train[::-1],
            "last_fit_day": T - 568, "last_dev_day": T - 388}


def listed_throughout(listed, week_of_day, first_window: int, last_day: int):
    """Protocol 3.4 item 2: the items with a price record in every week that overlaps the days from 7 R_ref
    before the first train window to the last day, in every store given. listed: items x stores x weeks."""
    weeks = np.unique(np.asarray(week_of_day)[first_window - 7 * R_REF - 1:last_day])
    return listed[:, :, weeks].all(axis=(1, 2))


def choose_items(items, volume: dict, nonzero_share: dict) -> dict[str, int]:
    """Protocol 3.4 items 3 to 5, for items already known to be Foods listed throughout: the chosen items in their
    positions' order, each with its volume group, 1 for the best sellers. With fewer than 50 eligible items all are
    chosen, and the shortfall is a deviation."""
    eligible = [x for x in hash_order("sku", items) if nonzero_share[x] >= 0.10]
    ranked = sorted(eligible, key=lambda x: -volume[x])  # stable: equal volumes keep their hash order
    group = {str(x): k for k, part in enumerate(np.array_split(ranked, STRATA), 1) for x in part}
    if len(eligible) >= N_ITEMS:
        eligible = [x for k in range(1, STRATA + 1) for x in [x for x in eligible if group[x] == k][:N_ITEMS // STRATA]]
    return {x: group[x] for x in hash_order("sku", eligible)}


@dataclass(frozen=True)
class Calendar:
    """By day, from the calendar's first to its last."""
    dates: list[dt.date]
    events: list[list[tuple[str, str]]]  # (name, type) of each event
    snap: dict[str, np.ndarray]          # by state
    week: np.ndarray                     # the price week's place in `weeks`
    weeks: list[str]                     # the price weeks' IDs, in calendar order


def check_marker(path, values, simulated: bool) -> None:
    marked = [str(v).startswith(MARK) for v in values]
    if any(marked) and not simulated:
        raise ValueError(f"{path} carries the marker {MARK!r}: simulated sales are never read as M5's")
    if not all(marked) and simulated:
        raise ValueError(f"{path} lacks the marker {MARK!r}: it is not a simulated file")


def read_calendar(path, simulated: bool) -> Calendar:
    """The calendar file. No other file is opened, so T2.6's world generator can use this."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    dates = [dt.date.fromisoformat(r["date"]) for r in rows]
    if [(d - dates[0]).days for d in dates] != list(range(len(rows))):
        raise ValueError(f"{path}: the dates are not consecutive days")
    weeks = list(dict.fromkeys(r["wm_yr_wk"] for r in rows))
    at = {w: i for i, w in enumerate(weeks)}
    events = [[(r[f"event_name_{j}"], r[f"event_type_{j}"]) for j in (1, 2) if r[f"event_name_{j}"]] for r in rows]
    check_marker(path, {name for day in events for name, _ in day}, simulated)
    snap = {c.removeprefix("snap_"): np.array([int(r[c]) for r in rows]) for c in rows[0] if c.startswith("snap_")}
    return Calendar(dates, events, snap, np.array([at[r["wm_yr_wk"]] for r in rows]), weeks)


class Files:
    """The three files T2.4 reads. `simulated` says which kind of file is expected; the other kind is refused.
    Days are counted from 1, and every read names its first and last day and its purpose."""

    def __init__(self, folder, simulated: bool):
        self.folder, self.simulated = Path(folder), simulated
        self.reads: list[dict] = []
        if simulated != (self.folder / NOTE).is_file():
            raise ValueError(f"{self.folder}: {NOTE} is {'missing, so these are not simulated files' if simulated else 'there, so these are simulated files, never read as M5'}")
        self.calendar = read_calendar(self.folder / CALENDAR, simulated)
        with open(self.folder / SALES, encoding="utf-8", newline="") as f:
            header = f.readline().rstrip("\r\n").split(",")
            self.T = len(header) - len(ID_FIELDS)
            if header != ID_FIELDS + [f"d_{i}" for i in range(1, self.T + 1)]:
                raise ValueError(f"{SALES}: the header is not {ID_FIELDS} and d_1..d_T")
            self.series = [tuple(line.split(",", len(ID_FIELDS))[1:len(ID_FIELDS)]) for line in f]
        self.states = {store: state for *_, store, state in self.series}
        self.counts = {"series": len(self.series), "items": len({s[0] for s in self.series}), "stores": len(self.states), "days": self.T,
                       "calendar_days": len(self.calendar.dates)}
        check_marker(self.folder / SALES, self.states, simulated)

    def _record(self, purpose: str, table: str, rows: Counter, first_day: int, last_day: int) -> None:
        """rows: how many rows were converted, by (item, store)."""
        items, stores = ({x[k] for x in rows} for k in (0, 1))
        self.reads.append({"purpose": purpose, "table": table, "stores": sorted(stores), "items": len(items), "rows": rows.total(),
                           "first_day": first_day, "last_day": last_day})

    def sales(self, items, stores, first_day: int, last_day: int, purpose: str) -> np.ndarray:
        """Unit sales, items x stores x days."""
        at = {(i, s): (a, b) for a, i in enumerate(items) for b, s in enumerate(stores)}
        refused = "{}, read for {}: an item at store {} has no complete row of whole sales of 0 or more"
        out, rows = np.full((len(items), len(stores), last_day - first_day + 1), -1, dtype=np.int64), Counter()
        first, end = len(ID_FIELDS) + first_day - 1, len(ID_FIELDS) + last_day
        with open(self.folder / SALES, encoding="utf-8", newline="") as f:
            f.readline()
            for line, (item, _, _, store, _) in zip(f, self.series, strict=True):
                if (item, store) in at:
                    try:
                        out[at[item, store]] = np.array(line.rstrip("\r\n").split(",", end)[first:end], dtype=np.int64)
                    except ValueError:
                        raise ValueError(refused.format(SALES, purpose, store)) from None
                    rows[item, store] += 1
        if (out < 0).any():
            raise ValueError(refused.format(SALES, purpose, stores[np.argwhere(out < 0)[0][1]]))
        self._record(purpose, "sales", rows, first_day, last_day)
        return out

    def _price_rows(self, items, stores, first_day: int, last_day: int, purpose: str):
        """The price records of these items and stores in the weeks that hold a day from first_day to last_day: the
        places of item, store and week, and the price as it is written."""
        item_at, store_at, week_at = ({x: k for k, x in enumerate(v)} for v in (items, stores, self.calendar.weeks))
        first, last = self.calendar.week[first_day - 1], self.calendar.week[last_day - 1]
        rows, everywhere = Counter(), Counter()
        with open(self.folder / PRICES, encoding="utf-8", newline="") as f:
            if f.readline().rstrip("\r\n").split(",") != ["store_id", "item_id", "wm_yr_wk", "sell_price"]:
                raise ValueError(f"{PRICES}: unexpected header")
            for line in f:
                store, item, week, price = line.split(",")
                everywhere[store] += 1
                if item in item_at and store in store_at and first <= week_at[week] <= last:
                    rows[item, store] += 1
                    yield item_at[item], store_at[store], week_at[week], price
        check_marker(self.folder / PRICES, everywhere, self.simulated)
        self.counts["price_rows"] = everywhere.total()
        self._record(purpose, "prices", rows, first_day, last_day)

    def prices(self, items, stores, first_day: int, last_day: int, purpose: str) -> np.ndarray:
        """Weekly prices in whole cents, items x stores x weeks of the calendar; 0 where there is no record, and in the
        weeks not asked for."""
        out, not_whole = np.zeros((len(items), len(stores), len(self.calendar.weeks)), dtype=np.int64), 0
        for i, s, w, price in self._price_rows(items, stores, first_day, last_day, purpose):
            try:
                x = 100 * float(price)
                cents = round(x)
            except (ValueError, OverflowError):
                cents = 0
            if cents <= 0:
                raise ValueError(f"{PRICES}, read for {purpose}: a sell_price at store {stores[s]} is not a number of cents above 0") from None
            not_whole += abs(x - cents) > 1e-6
            out[i, s, w] = cents
        self.reads[-1]["not_whole_cents"] = int(not_whole)
        return out

    def listed(self, items, stores, first_day: int, last_day: int, purpose: str) -> np.ndarray:
        """Whether there is a price record, in the form of prices(). No price is converted."""
        out = np.zeros((len(items), len(stores), len(self.calendar.weeks)), dtype=bool)
        for i, s, w, _ in self._price_rows(items, stores, first_day, last_day, purpose):
            out[i, s, w] = True
        return out
