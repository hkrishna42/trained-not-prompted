"""The recorded sales and the simulator's demand for the same items, stores and days, made from files. "1.4" and the like are
sections of docs/review_responses/T2.10a-definitions.md.

- the recorded sales: at the train-and-dev stores, from day 1 to the last dev day, and nothing else (section 5);
- the held-out side: the selected specification fitted once more to the days before the dev window, with T2.4's functions,
  and with the simulator's own rules for k, the elasticity and the price lift (1.2);
- the in-sample side: the dev worlds as scripts/worlds.py wrote them.

Only this module takes numbers from T2.4's code; analysis/realism/__init__.py lists what it relies on.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.special import expit

import storegym.world
from analysis.calibration import fit, m5, model, rules
from analysis.realism import compare

HERE = Path(__file__).resolve().parent
PURPOSE = "realism report"
BOUNDS = [0.01, 1_000_000]  # on k, by env_spec 5.1
SOURCES = {"drawn from the data": ("data", "weak"), "set at the low edge": ("edge_inelastic", "wrong_sign"), "set at the high edge": ("edge_elastic",)}  # 2.4


class Refused(Exception):
    """An input that the report may not use (section 5)."""


def need(ok, what: str) -> None:
    if not ok:
        raise Refused(what)


def bounds_on_k(check: bool = True) -> dict:
    """What the fitting code and the simulator hold k between. The report stops unless both are env_spec's (1.2)."""
    out = {"the fitting code": [fit.K_MIN, fit.K_MAX], "storegym": [storegym.world.K_MIN, storegym.world.K_MAX]}
    need(not check or all(x == BOUNDS for x in out.values()), f"the bounds on k are {out}, and env_spec 5.1 has {BOUNDS}")
    return out


def code_version() -> dict:
    """The code of a run. Both programs ask before they start, so that a file edited meanwhile does not pass for the one that ran.
    What runs of storegym is the installed copy, so they stop if that is not the one whose hashes stand here."""
    out = {"calibration": fit.code_version(), "realism": {f.name: fit.sha256(f) for f in sorted(HERE.glob("*.py"))}}
    stale = out["calibration"]["stale_files"]
    need(not stale, f"the installed storegym is not the one in src/storegym. They differ in {', '.join(stale)}. Start the command with uv run --locked --no-editable")
    return out


# ---------------------------------------------------------------- the recorded sales
@dataclass(frozen=True)
class Sales:
    """Days 1 to the last dev day. Every day after `last_fit` is in the window."""
    panel: fit.Panel
    calendar: m5.Calendar
    last_fit: int


def flat(a) -> np.ndarray:
    """Items x stores x days as item-stores x days."""
    return a.reshape(-1, a.shape[-1])


def read(files: m5.Files, items, depts, stores, last_fit: int, last: int) -> Sales:
    """The reader's own list of what it converted is compared with what the report may see, before anything is computed."""
    y = files.sales(items, stores, 1, last, PURPOSE)
    cents = files.prices(items, stores, 1, last, PURPOSE)
    made = [{k: r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")} for r in files.reads]
    want = [{"purpose": PURPOSE, "table": table, "stores": sorted(stores), "first_day": 1, "last_day": last} for table in ("sales", "prices")]
    need(made == want, f"the reads made are {made}, and the report may make {want}")
    week, reference = files.calendar.week[:last], rules.reference_price(cents)
    return Sales(fit.Panel(items, depts, stores, [files.states[s] for s in stores], y, cents[:, :, week], reference[:, :, week]), files.calendar, last_fit)


def record(sales: Sales) -> compare.Record:
    p, cal = sales.panel, sales.calendar
    y, listed = flat(p.y), flat(p.cents) > 0
    days = y.shape[1]
    mu, window = rules.mean_listed(y, listed & (np.arange(days) < sales.last_fit)), slice(sales.last_fit, days)
    return compare.Record(
        y=y, listed=listed, suspect=rules.suspect_days(y, listed, mu), run=compare.run_length(mu), item=np.repeat(np.arange(len(p.items)), len(p.stores)),
        week=cal.week[window] - cal.week[sales.last_fit], weekday=np.array([d.weekday() for d in cal.dates[window]]), event=np.array([bool(e) for e in cal.events[window]]))


# ---------------------------------------------------------------- 1.2: the held-out side
@dataclass(frozen=True)
class HeldOut:
    side: compare.Side
    items: list[dict]     # by item: beta_tilde, s, source, b_hat
    k_hat: np.ndarray     # by item-store, before the bounds
    days: int             # T2.4's scored days of the window, and its score of them
    score: float


def held_out(sales: Sales, spec: model.Spec, bands: dict, cap: float) -> HeldOut:
    """bands: each item's margin band."""
    p, n = sales.panel, len(sales.panel.stores)
    shape = flat(p.y).shape
    log_mean, q, inside = np.empty(shape), np.empty(shape), np.empty(shape, dtype=bool)
    k_hat, pi, items, days, total = np.empty(shape[0]), np.zeros(shape[0]), {}, 0, 0.0
    for dept in sorted(set(p.depts)):
        s = fit.Sample(p, sales.calendar, dept, spec, sales.last_fit)
        f, on = fit.make_fit(s, s.mask(), "the selection fit"), s.holdout()
        eta, log_k, logit_pi = fit.predict(s, f)
        days, total = days + int(on.sum()), total + float(model.log_probability(s.data.y, eta, log_k, logit_pi)[on].sum())
        mine = np.concatenate([np.arange(n) + n * p.items.index(i) for i in s.items])
        log_mean[mine] = eta - f.elasticity[s.data.item][:, None] * s.data.q  # so the swap to b_hat turns about the reference price
        q[mine], inside[mine], k_hat[mine], e = s.data.q, s.inside, np.exp(log_k), fit.elasticities(f)
        if logit_pi is not None:
            pi[mine] = expit(logit_pi)
        for i, beta, se in zip(s.items, e["beta"].tolist(), e["s"].tolist(), strict=True):
            own = rules.source_of(beta, se, bands[i])
            items[i] = {"item": i, "dept": dept, "beta_tilde": beta, "s": se, "source": own["source"], "b_hat": own["b_hat"]}
    items = [items[i] for i in p.items]
    b = np.repeat([x["b_hat"] for x in items], n)
    side = compare.Side(log_mean, q, b[:, None], cap, np.clip(k_hat, fit.K_MIN, fit.K_MAX)[:, None], pi[:, None], inside)
    return HeldOut(side, items, k_hat, days, total / days)


# ---------------------------------------------------------------- 1.2: the in-sample side
def read_worlds(folder, parameters, stores, first_day: int) -> list[storegym.world.World]:
    """The dev worlds of a set that scripts/worlds.py wrote, one for each store and in the stores' order. Nothing else in the
    folder is opened but its index."""
    folder = Path(folder)
    index = json.loads((folder / "index.json").read_text())
    need(index["inputs"]["params"] == fit.sha256(parameters), "the worlds were not made from this fit's parameter file")
    dev = {e["store"]: e for e in index["worlds"] if e["family"] == "dev"}
    need(sorted(e["store"] for e in index["worlds"] if e["family"] == "dev") == sorted(stores) and {e["first_day"] for e in dev.values()} == {first_day},
         "the set's dev worlds are not one for each train-and-dev store at the dev window")
    out = []
    for e in (dev[s] for s in stores):
        path = folder / e["path"]
        need(e["path"].startswith("open/dev/") and fit.sha256(path) == e["sha256"], f"world {e['world_id']}: not the open file that the index names")
        w = storegym.world.load_world(json.loads(path.read_text()))
        need(w.raw["family"] == "dev" and not w.raw["shift"] and not w.raw["variants"], f"world {e['world_id']}: not a nominal dev world")
        out.append(w)
    return out


def in_sample(sales: Sales, worlds, cap: float) -> compare.Side:
    """The worlds' demand at the prices that the data charged. worlds: one for each store, in the panel's order. The side begins
    with the worlds' days of history."""
    first, days = str(sales.calendar.dates[sales.last_fit]), sales.panel.y.shape[-1] - sales.last_fit
    need({(w.raw["start_date"], w.raw["T"]) for w in worlds} == {(first, days)}, f"the worlds do not cover the {days} days from {first}")
    need({w.true.lambda_max for w in worlds} == {cap}, "the worlds' cap on the price lift is not the parameter file's P25")
    by_store = lambda values: flat(np.stack([np.asarray(v).reshape(len(v), -1) for v in values], axis=1))
    log_mean = by_store([w.true.log_mean.T for w in worlds])
    list_cents = by_store([np.rint(100 * np.asarray(w.book.p_ref)) for w in worlds]).astype(np.int64)
    cents = flat(sales.panel.cents)[:, -log_mean.shape[1]:]
    b, k, pi = (by_store([getattr(w.true, name) for w in worlds]) for name in ("beta", "k", "pi"))
    return compare.Side(log_mean, np.log(np.where(cents > 0, cents, list_cents) / list_cents), -b, cap, k, pi, rules.chargeable(cents, list_cents))


# ---------------------------------------------------------------- 1.4: one set of days for both sides
def same_days(held: compare.Side, worlds: compare.Side, days: int) -> tuple[compare.Side, compare.Side]:
    """Both sides, with a day of the window (the last `days`) only where each of them can charge its price. What was recorded is
    then one number on both, and no open file gives an item's sales as the difference between two (section 5)."""
    both = held.inside[:, -days:] & worlds.inside[:, -days:]
    held, worlds = (replace(s, inside=np.hstack([s.inside[:, :-days], both])) for s in (held, worlds))
    return held, worlds


# ---------------------------------------------------------------- 2: the groups
def groups(volume_groups, depts, sources, stores: int) -> dict[str, dict[str, np.ndarray]]:
    """{comparison: {row: its item-stores}}, from each item's volume group, department and elasticity source."""
    of = lambda labels, rows: {row: np.flatnonzero(np.repeat([x in members for x in labels], stores)) for row, members in rows.items()}
    volume = of(volume_groups, {f"volume group {g}": (g,) for g in range(1, m5.STRATA + 1)})
    by_dept, by_source = of(depts, {d: (d,) for d in sorted(set(depts))}), of(sources, SOURCES)
    return dict(zip(compare.COMPARISONS, (volume, volume, by_dept, by_source, volume), strict=True))
