"""How often does the realism report call a right simulator unlike the data, and how often does it find a wrong one? Counted on
simulated sales whose truth is known (section 4 of docs/review_responses/T2.10a-definitions.md; "2.4" and the like are its sections).

  ./h run exec --actor <you> --arm calibration --kind dev --config analysis/realism/rates.json --task T2.10a -- \\
      env PYTHONPYCACHEPREFIX=/var/empty uv run --locked --no-editable python -m analysis.realism.rates [--workers N] [--development SETS]

With that folder, which stays empty, no compiled file of older code can be in force (D-0382).
rates.json holds the sets, seeds, faults, targets and marks, and the program refuses to start while it has uncommitted changes.
Without --development this is the count: every set of every kind. With it, a few sets with other seeds, and no mark is judged.
1. Every set is made, and before any fit each fault gets a size for each row of its own comparison: the one at which the true
   difference is the limit, or twice the limit. marks_before_the_count.json then says how many marks there are.
2. Every set is fitted as the report does it, and the verdict of every row is taken for the right simulator and for each fault.
   Without a mark it is also counted how often the row shows a difference, and how often its weeks hang together (1.5).
3. result.json has the counts and marks. A missed mark is a finding and not an error: the exit status is 0.
tables/: rates.csv, a line for each simulator and row; sizes.csv and verdicts.csv, every set and seed. In sizes.csv `difference`
is the true one with the fault, `without` the one that the right simulator has by itself, and `right_fitted` the one that it has
once it is fitted, in units of the limit and in the direction of the fault. rates.csv has the last one's median.

What each simulator is built on: "fitted", the selection fit to the set's sales, as in the report; "true", the set's true values.
What a fault of twice the limit does to the rows of other comparisons is counted too, without a mark.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import tempfile
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.optimize import elementwise
from scipy.stats import binom

from analysis.calibration import fit, m5, model, recovery, rules, simulate
from analysis.realism import compare, sides

CONFIG = sides.HERE / "rates.json"
KINDS = ("nb", "zinb", "edges")
TIMES = {"the limit": 1.0, "twice the limit": 2.0}
VERDICTS = ("unlike", "within the limit", "not settled")
THERE, LINKED = "a difference is there", "weeks hang together"
ANY = "any row at all"
WHOLE = "the count"  # what result.json calls a run over every set
CLOSE = 1e-4  # a size is found when the true difference is this near its target, in units of the limit


# ---------------------------------------------------------------- the planted faults
def held(k) -> np.ndarray:
    """k within the simulator's bounds."""
    return np.clip(k, *sides.BOUNDS)


@dataclass(frozen=True)
class Fault:
    comparison: str           # whose rows it is sized and judged in
    put: Callable             # (side, size by item-store, the shift of a late weekday) -> the side with the fault
    worth: Callable           # (a row, 2.2's limit) -> its difference in units of the limit; it rises with the size
    size: Callable = lambda place: place  # from a place between 0, no fault, and 1, the largest: a share, or a factor from 1 on


of_factor = lambda f: math.log(f) / math.log(compare.PRICE_LIMITS[1]) if f > 0 else math.nan
FAULTS = {
    "k too small": Fault("daily_sales", lambda s, x, _: replace(s, k=held(s.k / x)), lambda r, _: abs(r["estimate"]) / r["limit"], lambda place: 100.0**place),
    "too many zero days": Fault("zero_days", lambda s, x, _: replace(s, pi=1 - (1 - x) * (1 - s.pi)), lambda r, limit: r["over_all_days"]["estimate"] / limit),
    # P(0) = pi + (1 - pi) p0 falls to (1 - x) of itself, and a day with a sale sells as before
    "too few zero days": Fault("zero_days", lambda s, x, _: replace(s, pi=s.pi - x * (s.pi + (1 - s.pi) * s.p0) / (1 - s.p0)), lambda r, limit: -r["after_the_rule"]["estimate"] / limit),
    "weekdays late": Fault("weekdays", lambda s, x, late: replace(s, log_mean=s.log_mean + x * late), lambda r, _: abs(r["estimate"]) / r["limit"]),
    "response too strong": Fault("prices", lambda s, x, _: replace(s, b=s.b * x), lambda r, _: -of_factor(r["estimate"]), lambda place: 10.0**place),
    "response too weak": Fault("prices", lambda s, x, _: replace(s, b=s.b / x), lambda r, _: of_factor(r["estimate"]), lambda place: 10.0**place),
    "tail too light": Fault("high_days", lambda s, x, _: replace(s, k=held(s.k * x)), lambda r, _: -r["estimate"] / r["limit"], lambda place: 1 / (1 - place)),  # up to the ceiling on k
}


# ---------------------------------------------------------------- a set and its truth
@dataclass(frozen=True)
class Made:
    """One simulated set, read as the report reads the data, and the truth behind it."""
    sales: sides.Sales
    record: compare.Record
    spec: model.Spec
    bands: dict               # each item's margin band
    volume: list[int]
    depts: list[str]
    sources: list[str]        # where the true elasticities lie
    data: compare.Side        # the demand behind the sales. In a stockout nothing sells
    right: compare.Side       # the simulator with the set's true values: at an edge of its band an elasticity is the edge
    shift: np.ndarray         # what the log mean changes by when the weekday effects come a day late, item-stores x days


def make(kind: str, seed: int, config: dict) -> Made:
    s, win, cap = {**config["sets"]["common"], **config["sets"][kind], "seed": seed}, m5.windows(config["T"]), config["cap_on_the_price_lift"]
    with tempfile.TemporaryDirectory() as folder:
        truth, files = recovery.Truth(simulate.generate(kind, s, folder)), m5.Files(folder, simulated=True)
        dept_of, stores, first, last = {i: d for i, d, *_ in files.series}, sorted(files.states), win["train"][0][0], win["train"][-1][1]
        y = files.sales(list(dept_of), stores, first, last, "the volume groups")  # as T2.4 forms them, protocol 3.4
        volume = m5.choose_items(list(dept_of), *(dict(zip(dept_of, x, strict=True)) for x in (y.sum(axis=(1, 2)), (y > 0).mean(axis=(1, 2)))))
        items = list(volume)
        depts = [dept_of[i] for i in items]
        sales = sides.read(m5.Files(folder, simulated=True), items, depts, stores, win["last_fit_day"], win["last_dev_day"])
    bands = json.loads(fit.OPERATING.read_text())["classification_band"]
    bands = {i: rules.band_of(c, bands) for i, c in zip(items, rules.shelf_classes(items), strict=True)}
    p, cal, spec, days = sales.panel, sales.calendar, model.Spec(**s["spec"]), s["days"]

    pairs, day = [(i, t) for i in items for t in stores], np.arange(1, days + 1)
    columns = {state: model.shared_columns(cal.dates, cal.events, cal.snap[state], spec) for state in set(p.states)}
    common = {(d, state): (x @ [truth.effect(d, c) for c in names])[:days] for state, (names, x) in columns.items() for d in set(depts)}
    level = lambda i, t: truth.level(i, t, day, truth.items[i]["list_cents"])
    log_mean = np.array([level(i, t) + common[dept_of[i], files.states[t]] for i, t in pairs])
    listed, regular = sides.flat(p.cents) > 0, np.array([[truth.items[i]["list_cents"]] for i, _ in pairs])
    q = np.log(np.where(listed, sides.flat(p.cents), regular) / regular)
    column = lambda values: np.array(values, dtype=float)[:, None]
    k, share = (column([truth.item_stores[x][name] for x in pairs]) for name in ("k", "zero_share"))
    beta = {i: truth.items[i]["elasticity"] for i in items}
    own = {i: rules.source_of(beta[i], 0.0, bands[i]) for i in items}
    empty = np.zeros(log_mean.shape, dtype=bool)
    for x in (x for x in truth.values["stockouts"] if x["item"] in volume):  # the set has those of an item that protocol 3.4 leaves out too
        empty[pairs.index((x["item"], x["store"])), x["first_day"] - 1:x["first_day"] - 1 + x["days"]] = True
    inside = rules.chargeable(sides.flat(p.cents), regular)  # by the set's list price, as the worlds go by theirs (1.4)
    side = lambda b, pi: compare.Side(log_mean, q, column([b[i] for i, _ in pairs]), cap, k, pi, inside)
    weekday, effects = np.array([d.weekday() for d in cal.dates[:days]]), {d: np.array(truth.values["effects"][d]["weekday"]) for d in set(depts)}
    return Made(sales, sides.record(sales), spec, bands, list(volume.values()), depts, [own[i]["source"] for i in items],
                data=side({i: -beta[i] for i in items}, np.where(empty, 1.0, share) if empty.any() else share), right=side({i: own[i]["b_hat"] for i in items}, share),
                shift=np.array([(effects[dept_of[i]][weekday - 1] - effects[dept_of[i]][weekday]) for i, _ in pairs]))


def groups_of(m: Made, sources) -> dict:
    return sides.groups(m.volume, m.depts, sources, len(m.sales.panel.stores))


def planned(groups: dict, r: compare.Record) -> dict[str, list[str]]:
    """The rows that have the items a result needs, by comparison."""
    return {name: [row for row, mine in rows.items() if len(np.unique(r.item[mine])) >= compare.FEW] for name, rows in groups.items()}


# ---------------------------------------------------------------- 1. the sizes, from the true values
def at_each(m: Made, fault: Fault, by_row: dict) -> np.ndarray:
    """by_row: {row: its place}, as a column by item-store: 0 outside these rows."""
    out = np.zeros((len(m.record.item), 1))
    for row, place in by_row.items():
        out[groups_of(m, m.sources)[fault.comparison][row]] = place
    return out


def true_rows(m: Made, side: compare.Side, groups: dict, expected: compare.Simulated | None = None) -> list[dict]:
    """The comparisons of a simulator with what was to be expected of the sales. There is no noise in it, so no resample."""
    weeks = int(m.record.week[-1]) + 1
    return compare.compare(m.record, side, groups, compare.Draws(np.ones((1, weeks)), lambda n: np.ones((1, n))), expected or compare.Simulated(m.record, m.data))


def own_differences(m: Made, side: compare.Side, groups: dict) -> dict:
    """{fault: {row: what this simulator is off by without a planted fault}}, as `without` below: a true difference, in units of the
    limit and in the direction of the fault. None where it has no result."""
    found, limit = {(r["comparison"], r["row"]): r for r in true_rows(m, side, groups)}, limits(m)
    out, rows = {}, planned(groups_of(m, m.sources), m.record)
    for name, fault in FAULTS.items():
        own = {row: found[fault.comparison, row] for row in rows[fault.comparison]}
        own = {row: fault.worth(r, limit.get(row)) if r["verdict"] else math.nan for row, r in own.items()}
        out[name] = {row: float(x) if math.isfinite(x) else None for row, x in own.items()}
    return out


def limits(m: Made) -> dict[str, float]:
    """2.2's limit in each row, from the recorded sales, as the report will set it."""
    zero_days = groups_of(m, m.sources)["zero_days"]
    seen = compare.Recorded(m.record)
    window = slice(-len(m.record.week), None)
    kept = m.record.listed[:, window] * (1 - seen.suspect)
    return {row: compare.zero_limit(float((seen.zero * kept)[mine].sum() / kept[mine].sum())) for row, mine in zero_days.items()}


def sizes(m: Made) -> dict:
    """{fault: {times: {row: {"size", "difference", "without"}}}}. `difference` is the true one with this size and `without`
    the one that the right simulator has by itself, both in units of the limit. No size and no difference where none is that large."""
    groups, limit, expected, out = groups_of(m, m.sources), limits(m), compare.Simulated(m.record, m.data), {}
    for name, fault in FAULTS.items():
        rows = planned(groups, m.record)[fault.comparison]

        def true(mine, fault=fault):
            """The true differences with these places. mine: {row: its place}."""
            with np.errstate(divide="ignore", invalid="ignore"):  # the largest size may be infinite, or leave no day to compare
                wrong = fault.put(m.right, fault.size(at_each(m, fault, mine)), m.shift)
                found = {r["row"]: r for r in true_rows(m, wrong, {fault.comparison: {row: groups[fault.comparison][row] for row in mine}}, expected)}
            return np.array([fault.worth(found[row], limit.get(row)) if found[row]["verdict"] else math.nan for row in mine])
        beyond = lambda place, k, target, rows=rows, true=true: true({rows[n]: x for n, x in zip(k, place, strict=True)}) - target
        out[name], without = {}, dict(zip(rows, true(dict.fromkeys(rows, 0.0)).tolist(), strict=True))
        for times, target in TIMES.items():
            ends = np.zeros(len(rows)), np.ones(len(rows))
            root = elementwise.find_root(beyond, ends, args=(np.arange(len(rows)), target), tolerances={"fatol": CLOSE, "xatol": 1e-9})
            out[name][times] = {row: {"size": float(fault.size(x)) if ok else None, "difference": float(target + d) if ok else None, "without": without[row] + 0.0}
                                for row, x, d, ok in zip(rows, root.x, root.f_x, root.success, strict=True)}
    return out


# ---------------------------------------------------------------- 2. the verdicts
def same_prices(a: compare.Side, b: compare.Side) -> bool:
    """Whether 2.4 sees the same simulator: k has no part in it."""
    return a.cap == b.cap and all(np.array_equal(getattr(a, x), getattr(b, x)) for x in ("log_mean", "q", "b", "pi", "inside"))


def one_set_of_days(m: Made, fitted: sides.HeldOut) -> tuple[sides.HeldOut, Made, int]:
    """Both simulators on the days that count in the report (1.4), with the set's list price as the worlds', and how many of the
    fitted one's days that takes away."""
    days = len(m.record.week)
    ours, right = sides.same_days(fitted.side, m.right, days)
    lost = m.record.listed[:, -days:] & fitted.side.inside[:, -days:] & ~ours.inside[:, -days:]
    return replace(fitted, side=ours), replace(m, right=right), int(lost.sum())


def kept(row: dict) -> tuple | None:
    """What is counted of a row: its verdict, whether a difference is there, and whether its weeks hang together, on which the
    price response has no number (1.5). None without a result."""
    return row["verdict"] and (row["verdict"], row["a_difference_is_there"], None if row["comparison"] == "prices" else compare.linked(row))


def verdicts(m: Made, fitted: sides.HeldOut, found: dict) -> dict:
    """{(simulator, values, fault): {(comparison, row): kept()'s}}. None: no result, or no size for the row. Each simulator is held
    against its own threshold and limit (2.5), a wrong one too."""
    seen, out = compare.Recorded(m.record), {}
    simulators = {"fitted": (fitted.side, groups_of(m, [x["source"] for x in fitted.items])), "true": (m.right, groups_of(m, m.sources))}
    for values, (right, groups) in simulators.items():
        look = lambda side, groups: {(r["comparison"], r["row"]): kept(r) for r in compare.compare(m.record, side, groups, seen=seen)}
        base = out["right", values, None] = look(right, groups)
        for name, fault in FAULTS.items():
            for times, by_row in found[name].items():
                if times == "twice the limit" and values == "true":
                    continue  # section 4 asks for the limit's size alone with the true values
                size = {row: x["size"] for row, x in by_row.items()}
                place = np.full((len(m.record.item), 1), fault.size(0.0))
                for row, mine in groups_of(m, m.sources)[fault.comparison].items():
                    place[mine] = fault.size(0.0) if size.get(row) is None else size[row]
                wrong = fault.put(right, place, m.shift)
                rows = groups if times == "twice the limit" else {fault.comparison: groups[fault.comparison]}
                again = same_prices(wrong, right)
                got = look(wrong, {name: of for name, of in rows.items() if not (again and name == "prices")})
                got |= {at: v for at, v in base.items() if again and at[0] == "prices" and "prices" in rows}
                out[times, values, name] = {at: None if at[0] == fault.comparison and size.get(at[1]) is None else v for at, v in got.items()}
    return out


# ---------------------------------------------------------------- 3. the count
def fails_at(n: int, target: dict, chance: float) -> int:
    """The count from which on a mark is missed: a rate at the target gives it, or a worse one, with probability below `chance`."""
    if "at_most" in target:
        return next(c for c in range(n + 2) if binom.sf(c - 1, n, target["at_most"]) < chance)
    return next(c for c in range(n, -2, -1) if binom.cdf(c, n, target["at_least"]) < chance)


def marks_of(kind: str, rows: dict[str, list[str]], config: dict) -> list[dict]:
    """Every mark of a kind of set. rows: planned()'s."""
    out = []
    for t in config["targets"]:
        mark = lambda fault, comparison, row, t=t: {"kind": kind, "simulator": t["simulator"], "values": t["values"], "fault": fault, "comparison": comparison, "row": row}
        if t["rows"] == "any":
            out.append(mark(None, None, ANY))
        elif t["simulator"] == "right":
            out += [mark(None, name, row) for name, of in rows.items() for row in of]
        else:
            out += [mark(fault, f.comparison, row) for fault, f in FAULTS.items() for row in rows[f.comparison]]
    return out


def judged(sets: list[dict], marks: list[dict], config: dict, judge: bool = True) -> list[dict]:
    """One line for each simulator and row: in how many sets it has a result, how many times it has each verdict, a difference and
    weeks that hang together, and for a mark, whether it holds. Lines without a mark are printed beside the others."""
    has_mark = {tuple(m.values()) for m in marks}
    lines = dict.fromkeys(tuple(m.values()) for m in marks)
    lines |= dict.fromkeys((s["kind"], *look, *at) for s in sets for look, rows in s["verdicts"].items() for at in rows)
    out = []
    for line in lines:
        kind, simulator, values, fault, comparison, row = line
        of_kind = [s for s in sets if s["kind"] == kind]
        mine = [s["verdicts"].get((simulator, values, fault), {}) for s in of_kind]
        x = {"kind": kind, "simulator": simulator, "values": values, "fault": fault, "comparison": comparison, "row": row}
        if row == ANY:
            x |= {"sets": len(mine), "unlike": sum(any(v and v[0] == "unlike" for v in rows.values()) for rows in mine)}
        else:
            has = [v for rows in mine if (v := rows.get((comparison, row)))]
            counts = Counter(verdict for verdict, *_ in has)
            x |= {"sets": len(has), **{v: counts[v] for v in VERDICTS}, THERE: sum(there for _, there, _ in has),
                  LINKED: None if comparison == "prices" else sum(linked for *_, linked in has), "no result": len(mine) - len(has)}
            own = [v for s in of_kind if (v := s.get("own", {}).get(fault, {}).get(row)) is not None]
            x["right_fitted_is_off_by"] = float(np.median(own)) if own and (simulator, values) == ("the limit", "fitted") else None
        x |= {"counted": None, "count": None, "fails_at": None, "mark": None}
        if line in has_mark:
            t = next(t for t in config["targets"] if (t["simulator"], t["values"], t["rows"]) == (simulator, values, "any" if row == ANY else "each"))
            x |= {"counted": t["counted"], "count": x[t["counted"]], "target": t.get("at_most", t.get("at_least"))}
            if judge and x["sets"] >= config["least_sets"]:
                x["fails_at"] = c = fails_at(x["sets"], t, config["a_mark_fails_on_a_count_less_likely_than"])
                x["mark"] = "missed" if (x["count"] >= c if "at_most" in t else x["count"] <= c) else "holds"
            elif judge:
                x["mark"] = "not tested"
        out.append(x)
    return out


def in_words(v: tuple | None) -> str:
    """kept()'s, for the table of every set."""
    return "; ".join([v[0], *[word for word, yes in ((THERE, v[1]), (LINKED, v[2])) if yes]]) if v else "no result"


def failed(sets: list[dict]) -> list[dict]:
    return [{"kind": s["kind"], "seed": s["seed"], "why": s["failed"]} for s in sets if "failed" in s]


# ---------------------------------------------------------------- the run
def first_part(kind: str, seed: int, config: dict) -> dict:
    begin = time.perf_counter()
    m = make(kind, seed, config)
    return {"kind": kind, "seed": seed, "rows": planned(groups_of(m, m.sources), m.record), "sizes": sizes(m), "seconds": time.perf_counter() - begin}


def second_part(first: dict, config: dict) -> dict:
    begin, out = time.perf_counter(), {"kind": first["kind"], "seed": first["seed"], "verdicts": {}}
    m = make(first["kind"], first["seed"], config)
    try:
        fitted = sides.held_out(m.sales, m.spec, m.bands, config["cap_on_the_price_lift"])
    except RuntimeError as e:  # a fit that does not converge would stop the report too. The set has no result in any row, and is named
        return out | {"failed": str(e), "seconds": time.perf_counter() - begin}
    fitted, m, lost = one_set_of_days(m, fitted)
    own = own_differences(m, fitted.side, groups_of(m, [x["source"] for x in fitted.items]))
    return out | {"verdicts": verdicts(m, fitted, first["sizes"]), "own": own, "days_lost": lost, "seconds": time.perf_counter() - begin}


def write_csv(path: Path, columns, rows) -> None:
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, columns, restval="")
        w.writeheader()
        w.writerows(rows)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.realism.rates", description="How often is a right simulator called unlike the data, and a wrong one found?")
    p.add_argument("--workers", type=int, default=1, choices=range(1, 11), help="processes")
    p.add_argument("--development", type=int, metavar="SETS", help="this many sets of each kind, with the development seeds; no mark is judged")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    out, begin, config, code = Path(out), time.perf_counter(), json.loads(CONFIG.read_text()), sides.code_version()
    config_file = {"path": CONFIG.name, "commit": recovery.last_commit(CONFIG), "sha256": fit.sha256(CONFIG)}
    if set(config["faults"]) != set(FAULTS):
        sys.exit(f"the faults of {CONFIG.name} are not this program's: {sorted(set(config['faults']) ^ set(FAULTS))}")
    for name in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ.setdefault(name, "1")  # for the workers, which start later
    n, seeds = (config["sets_of_each_kind"], config["first_seed"]) if a.development is None else (a.development, config["first_development_seed"])
    kinds, which, configs = zip(*((kind, seeds[kind] + k, config) for kind in KINDS for k in range(n)), strict=True)
    write = lambda name, x: (out / name).write_text(json.dumps(x, indent=1, allow_nan=False) + "\n")
    said = lambda part, x: print(f"{part}: {x['kind']} {x['seed']}, {x['seconds']:.1f} s{', ' + x['failed'] if 'failed' in x else ''}", flush=True) or x

    with fit.workers(a.workers) as go:
        first = [said("sizes", x) for x in go(first_part, kinds, which, configs)]
        rows = {kind: next(x["rows"] for x in first if x["kind"] == kind) for kind in KINDS}
        if any(x["rows"] != rows[x["kind"]] for x in first):
            sys.exit("the sets of one kind do not have the same rows")
        marks = [m for kind in KINDS for m in marks_of(kind, rows[kind], config)]
        if (count := Counter(m["kind"] for m in marks)) != {kind: config["marks"][kind] for kind in KINDS}:
            sys.exit(f"there are {dict(count)} marks, and {CONFIG.name} has {config['marks']}")
        least = min(config["least_sets"], n)
        size = lambda x, m: x["sizes"][m["fault"]][m["simulator"]][m["row"]]["size"]
        sized = [m for m in marks if m["fault"] is None or sum(size(x, m) is not None for x in first if x["kind"] == m["kind"]) >= least]
        if none := sorted({(m["kind"], m["fault"], m["simulator"]) for m in marks if m["fault"]} - {(m["kind"], m["fault"], m["simulator"]) for m in sized}):
            sys.exit(f"no row in {least} sets or more has a size for {none}, so this test would say nothing about it. Nothing was fitted")
        before = {"marks": len(marks), "with_a_size_in_enough_sets": len(sized), "enough": least, "without": [m for m in marks if m not in sized]}
        write("marks_before_the_count.json", before)
        print(f"before the count: {len(marks)} marks, {len(sized)} of them with a size in at least {least} sets", flush=True)
        sets = [said("verdicts", x) for x in go(second_part, first, configs)]

    lines = judged(sets, marks, config, judge=a.development is None)
    of = Counter(x["mark"] for x in lines)
    memory, cpu = fit.usage(a.workers)
    result = {
        "metrics": {"sets": len(sets), "sets_without_a_fit": len(failed(sets)), "marks": len(marks), "days_that_the_list_price_takes_away": sum(s.get("days_lost", 0) for s in sets)} | ({"hold": of["holds"], "missed": of["missed"], "not_tested": of["not tested"]} if a.development is None else {}),
        "count": WHOLE if a.development is None else "development: no mark is judged", "data_origin": "simulated",
        "note": "Simulated sales against simulators made from them. Nothing here is a result about M5.",
        "kinds": {kind: config["sets"][kind]["use"] for kind in KINDS}, "sets_of_each_kind": n,
        **{k: config[k] for k in ("a_mark_fails_on_a_count_less_likely_than", "least_sets")},
        "missed": [x for x in lines if x["mark"] == "missed"], "not_tested": [x for x in lines if x["mark"] == "not tested"], "sets_without_a_fit": failed(sets), "before_the_count": before,
        "seeds": {kind: [seeds[kind], seeds[kind] + n - 1] for kind in KINDS}, "bounds_on_k": sides.bounds_on_k(check=False),
        "config": config_file, "code": code,
        "cost": {"workers": a.workers, "seconds": time.perf_counter() - begin, "cpu_seconds": cpu, "peak_bytes": memory,
                 "median_seconds_of_a_set": {kind: {part: float(np.median([x["seconds"] for x in xs if x["kind"] == kind])) for part, xs in (("sizes", first), ("verdicts", sets))} for kind in KINDS}},
        "rates": lines}
    write_csv(out / "tables" / "rates.csv", list(dict.fromkeys(k for x in lines for k in x)), lines)
    write_csv(out / "tables" / "sizes.csv", ("kind", "seed", "fault", "times", "row", "size", "difference", "without", "right_fitted"),
              [{"kind": x["kind"], "seed": x["seed"], "fault": f, "times": t, "row": row, **y, "right_fitted": s.get("own", {}).get(f, {}).get(row)}
               for x, s in zip(first, sets, strict=True) for f, by in x["sizes"].items() for t, of in by.items() for row, y in of.items()])
    every = list(dict.fromkeys(f"{at[0]}, {at[1]}" for s in sets for rows in s["verdicts"].values() for at in rows))
    write_csv(out / "tables" / "verdicts.csv", ("kind", "seed", "simulator", "values", "fault", *every),
              [{"kind": s["kind"], "seed": s["seed"], "simulator": look[0], "values": look[1], "fault": look[2], **{f"{at[0]}, {at[1]}": in_words(v) for at, v in rows.items()}}
               for s in sets for look, rows in s["verdicts"].items()])
    write("result.json", result)
    print(json.dumps(result["metrics"]), flush=True)


if __name__ == "__main__":
    main()
