"""T2.4's run: the demand model fitted to the sales files of one folder, and the parameter file for the worlds.
The rules are env_spec 5.1 to 5.3 and protocol 3 and 8.2, as D-0304 settles them ("E n" is its item n).

  uv run --locked --no-editable python -m analysis.calibration.fit <folder> [--simulated] [--params FILE] [--jobs N]

The folder is an argument and has no default. The output goes to $HARNESS_RUN_DIR:
- result.json: what T2.4 reports, pooled over a department, a shelf-life class, a source or all SKUs. Like the run's
  log it is committed, and the repository is public. So neither has a value of an item or a table by item (D-0307, for
  Hari's answer to Q-020), nor any number of a test store: only the test stores' names and windows, and that their fit
  passed (V6 of docs/review_responses/T2.6c-words.md). A table with a number of "items" is about that many chosen items.
  With fewer than five it gives their number and no value, and the tables beside it nothing from which that value would
  follow (D-0329; `published`). Days of one kind are a table about the items that have such a day, with their share to
  three decimals and never their number (D-0409). "by_kind" says how many items stand behind a share, and how many behind
  its rest. The one number of days is that of the scored holdout; "items_with_an_unscored_holdout_day" is how many items
  lack some of it.
- blobs/, which git ignores and the harness hashes:
  - result_with_small_groups.json: the same record with every group's values and all numbers of days, and without the
    time and memory used.
  - skus.json: the report by SKU, in position order.
  - estimates.json: every estimate as [value, standard error], for the fits on the train-and-dev stores; and at the
    middle of every window each item-store's level, its log of expected demand and the standard error of the latter.
  - weak_estimates.json: the names of the estimates with a standard error above 5, for those fits and the 24 candidates.
  - parameters.json: the parameter file. It holds the chain-wide quantities and what train and dev worlds need.
  - test_store_parameters.json: the test stores' own quantities, for test and shift worlds only (protocol 3.5, L2, L3).
    Only programs read it, until V6 lets it be opened.

THE PARAMETER FILE is the operating parameters' file with the source of each DATA row filled in, so that
storegym.params.load accepts it, and three more entries. "operating_parameters_from" has that file's path and sha256, and
the task, spec and protocol it names: its rows rest on those texts, and the fit does not. "data_origin" is "simulated" or
"fitted-M5". "fitted" is:

  specification  {"zero_inflated": bool, "harmonics": K_s, "events": "event_type" or "event_name", "leads": E}
  stores         {store: state} of every store in the files, the reserve store's too, in ascending order
  windows        [{"split": "train" or "dev", "first_day", "last_day", "start_date"}]; day 1 is the calendar's first
  skus           in SKU position order (protocol 3.4):
                 item, dept, shelf_class ("short", "medium", "non_perishable"), volume_group (1 sells most, 5 least),
                 beta_tilde (signed), s (standard error of its log), loading (w_i, already floored at 0), source,
                 b_hat, margin (1 / b_hat; at a band edge the band's own decimal, so that a cost's half cent is
                 exact), mu_bar (P22)
  departments    in ascending dept_id: dept, beta_d, s_d, m_lo and m_hi (P19, P20, in hundredths of the reference
                 price), price_range ([lowest, highest] allowed index of the price grid), effects
  item_stores    item, store, state, trend (per year), k_hat, k (k_hat held between 0.01 and 1,000,000; worlds use k),
                 zero_share (0 for the negative binomial), and three lists with one entry per window, in the order of
                 "windows": list_price_cents, level, level_se
  envelope       {"elasticity": {"drawn_skus": n, "up", "down"}, "level": {"up", "down"}}: protocol 8.2's ends as
                 factors on the nominal value, up >= 1 >= down. A down of 0 lies beyond every level. With no drawn
                 SKU both elasticity ends are null: the family has no envelope
  inputs         the reads that were made, taken from the rows converted (m5.Files.reads), for the split test:
                 [{"purpose", "table": "sales" or "prices", "stores", "items", "rows", "first_day", "last_day"}]. A
                 price holds for a week, and the weeks read are those of these days. The purposes are
                   sku_rule  which Foods items are listed throughout (no price is converted), and how they sell
                   P22       mean daily sales, for the case packs
                   P19_P20   the price bounds, with the 26 weeks before the first day for the reference prices
                   fit       every estimate for the train and dev worlds, and every chain-wide one
                   test_fit  the test stores' own quantities (in test_store_parameters.json only)
  calendar_sha256  of the calendar file the fit read

test_store_parameters.json has data_origin, specification, windows ("test"), departments (dept, effects),
item_stores and inputs, all in the same form; "parameters_sha256", of the parameters.json that the same run wrote, so
that no other pair is used; and "report", what T2.4 reports of that fit. The same input files give the same bytes of
every file in blobs/.

A WORLD'S LOG MEAN at its list price, on day t of its window (t = 0 on the first day, negative before it):

  level + trend (t - 89) / 365.25 + effects on that day

  effects: "weekday": seven values, Monday first; "snap": on SNAP days of the store's state; "season": one [sine,
  cosine] pair per harmonic k, of 2 pi k doy / 365.25; "events": {column name: value} for the event columns of the
  whole calendar, whatever a window holds: "event <name>" in ascending order of name, by character code, and with
  leads each followed by its "run-up <name>" for the three days before it. model.shared_columns gives the columns'
  0/1 values. A column on no fitted day has the value 0.

"level" already holds the reference-price term of E1 for the world's list price, so nothing is added for it. A
world's level draw multiplies the mean by a ratio whose log is rules.log_ratio(level_se, 0, ..., LIMITS["level"]), and
zero_share stays. level_se is therefore the standard error of the log of expected demand, level + ln(1 - zero_share).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import resource
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from functools import partial
from pathlib import Path

import numpy as np
import scipy
from scipy.special import betainc, expit

import storegym
from analysis.calibration import m5, model, rules
from storegym.assign import CLASSES
from storegym.env import quantile
from storegym.world import GRID_PCT, K_MIN, LIST, SOURCES

ROOT = Path(__file__).resolve().parents[2]
CODE = "analysis/calibration"
RESTS_ON = (*(f"src/storegym/{m}.py" for m in ("assign", "env", "params", "world")), "uv.lock")  # what CODE imports
OPERATING = ROOT / "configs" / "params" / "operating_t25.json"
DRAWN = ("data", "weak")  # 5.2 step 4: the sources whose elasticity is drawn in each world
KINDS = ("primary", "keeps_suspect_days", "unpooled")  # 5.3 items 2 and 3; the first gives the parameter file
PARTS = ("1.96 s", "suspect days", "pooling", "pooling")  # 8.2's three, by the row of rules.envelope: the third has two alternatives
MARGIN = 0.001            # 5.3 item 5, nats per observation
CRITERION = {"rule": "env_spec 5.3 item 5: the highest mean log predictive probability per holdout observation; within 0.001 nats of it the fewest parameters, then the higher score",
             "decisions": [{"decision": "D-0093", "ledger_seq": 485}, {"decision": "D-0099", "ledger_seq": 522}, {"decision": "D-0304", "ledger_seq": 2825}]}
K_MAX = 1_000_000.0       # 5.1's ceiling (event 2929, point 4): above it storegym's draw loses its precision
ORIGIN = {True: "simulated", False: "fitted-M5"}  # by --simulated. "public-real" is the harness's word for the raw files
MIDDLE = 89               # E3: a world's level is the one on day 89 of its window, the first day being 0
LIFT_CAP = 8.0            # P25, for the reports only: there is no cap in the fit (E5)
DEEP = {"0.50 to 0.70": (50, 70), "below 0.50": (0, 49)}  # E11, in hundredths of the reference price
DEEP_DAYS = 28            # E11: fewer such days are left out
WIDE_SE = 5.0             # E2: an estimate whose standard error is above this is named
LAGS = (1, 7, 28)         # days, for the residuals' autocorrelation
INTERVALS = {"0.5": (0.25, 0.75), "0.8": (0.1, 0.9)}  # central predictive intervals, by their probability
PIT_POINTS = sorted({i / 10 for i in range(11)} | {u for pair in INTERVALS.values() for u in pair})
HUGE = 700.0              # e to this power is still a number
# env_spec 15.1, the source of each DATA parameter, and where this program puts the value
DATA_ROWS = {
    "P10": (m5.SALES, "d_1..d_T, by item_id and store_id", "item_stores[].level"),
    "P11": (m5.PRICES, "sell_price by store_id, item_id and wm_yr_wk, with the daily sales", "skus[].b_hat where source is data"),
    "P12": (m5.PRICES, "sell_price by store_id, item_id and wm_yr_wk", "item_stores[].list_price_cents"),
    "P13": (m5.CALENDAR, "date, with the daily sales", "departments[].effects.weekday"),
    "P14": (m5.CALENDAR, "event_name_1, event_type_1, event_name_2, event_type_2, with the daily sales", "departments[].effects.events"),
    "P15": (m5.CALENDAR, "snap_<state>, with the daily sales", "departments[].effects.snap"),
    "P16": (m5.SALES, "d_1..d_T, dated by the calendar's date", "item_stores[].trend"),
    "P17": (m5.SALES, "d_1..d_T, by item_id and store_id", "item_stores[].k"),
    "P18": (m5.SALES, "d_1..d_T, by item_id and store_id", "item_stores[].zero_share"),
    "P19": (m5.PRICES, "sell_price over its reference price, by dept_id", "departments[].m_lo"),
    "P20": (m5.PRICES, "sell_price over its reference price, by dept_id", "departments[].m_hi"),
    "P22": (m5.SALES, "d_1..d_T, by item_id, on listed days", "skus[].mu_bar"),
    "P26": (m5.CALENDAR, "date, with the daily sales", "departments[].effects.season"),
    "P28": (m5.SALES, "the same fit as P10 and P11: its covariance", "skus[].s and loading, departments[].s_d, item_stores[].level_se"),
}


@dataclass(frozen=True)
class Panel:
    """Some items at some stores on days 1 to n. The arrays are items x stores x days."""
    items: list[str]
    depts: list[str]       # of each item
    stores: list[str]
    states: list[str]      # of each store
    y: np.ndarray          # unit sales
    cents: np.ndarray      # the price charged, 0 on an unlisted day
    reference: np.ndarray  # its reference price (P12)


# ---------------------------------------------------------------- one department, one specification
class Sample:
    """One department of a panel, made ready for a fit to days 1 to `last`. Suspect runs, and the mean sales behind
    them, are looked for within those days (E11) and before any day is set aside for its price (E5)."""

    def __init__(self, panel: Panel, cal: m5.Calendar, dept: str, spec: model.Spec, last: int):
        i = [k for k, d in enumerate(panel.depts) if d == dept]
        self.dept, self.items, self.stores, self.spec, self.last = dept, [panel.items[k] for k in i], panel.stores, spec, last
        flat = lambda a: a[i].reshape(len(i) * len(panel.stores), -1)
        y, self.cents, self.reference = flat(panel.y), flat(panel.cents), flat(panel.reference)
        days, self.mid = y.shape[1], (last + 1) // 2  # the reference date, counted from day 1 (E3)
        self.listed, at_mid = self.cents > 0, self.reference[:, [self.mid - 1]]
        if not at_mid.all():
            raise ValueError(f"{dept} at {', '.join(panel.stores)}: an item has no price on day {self.mid}, the fit's reference date")
        reference = np.where(self.listed, self.reference, at_mid)
        states = sorted(set(panel.states))
        columns = [model.shared_columns(cal.dates, cal.events, cal.snap[s], spec) for s in states]
        self.data = model.Department(
            y=y, q=np.log(np.where(self.listed, self.cents, reference) / reference), r=np.log(reference / at_mid),
            item=np.repeat(np.arange(len(i)), len(panel.stores)), state=np.tile([states.index(s) for s in panel.states], len(i)),
            columns=columns[0][0], x=[x[:days] for _, x in columns], years=model.years_since(cal.dates[:days], cal.dates[self.mid - 1]))
        self.week, self.fitting = cal.week[:days], np.arange(1, days + 1) <= last
        self.inside = rules.chargeable(self.cents, self.reference)
        self.mu_bar = rules.mean_listed(y, self.listed & self.fitting)
        self.suspect = rules.suspect_days(y, self.listed & self.fitting, self.mu_bar)

    def mask(self, keep_suspect: bool = False) -> np.ndarray:
        """The item-store days a fit uses."""
        return self.listed & self.fitting & self.inside & (keep_suspect | ~self.suspect)

    def holdout(self) -> np.ndarray:
        """The days after `last` that are scored. A run that began earlier keeps its length (E11)."""
        return self.listed & ~self.fitting & self.inside & ~rules.suspect_days(self.data.y, self.listed, self.mu_bar)

    def names(self) -> list[tuple[str, str]]:
        """(item, store) of each item-store, in the arrays' order."""
        return [(i, t) for i in self.items for t in self.stores]

    def by_item(self, a) -> np.ndarray:
        return a.reshape(len(self.items), len(self.stores), -1).sum(axis=(1, 2))


def make_fit(s: Sample, mask, what: str, **how) -> model.Fit:
    test_stores = how.get("elasticity") is not None  # E7. No number of theirs may stand in the log
    if not test_stores and not s.data.q[mask].any():
        raise ValueError(f"no price of {s.dept} leaves its reference price on a day of {what}, so nothing says how demand answers prices. No rule covers this: what is done is a decision")
    try:
        return model.fit(s.data, mask, s.spec.zero_inflated, **how)
    except RuntimeError as e:
        raise RuntimeError(f"{what} of {s.dept}, {s.spec}, did not converge{'' if test_stores else f' ({e})'}. This stops the run (E2)") from None


def predict(s: Sample, f: model.Fit) -> tuple:
    """(log lambda, ln k, logit pi or None) of every item-store day."""
    p = model.Problem(s.data, s.mask(), s.spec.zero_inflated, "department" in f.at, None if "elasticity" in f.at else f.elasticity)
    return p.linear(f.theta), f.theta[f.at["log_k"]], f.theta[f.at["logit_pi"]] if "logit_pi" in f.at else None


def score_candidate(panel: Panel, cal: m5.Calendar, dept: str, spec: model.Spec, last_fit_day: int) -> dict:
    """5.3 items 3 to 5: fitted on days 1 to last_fit_day; the log probability of the later days, at the estimates."""
    s = Sample(panel, cal, dept, spec, last_fit_day)
    f, hold = make_fit(s, s.mask(), "the selection fit"), s.holdout()
    ll = model.log_probability(s.data.y, *predict(s, f))
    return {"days": int(hold.sum()), "sum": float(ll[hold].sum()), "fit": f, "items": s.items, "told": told(s, f), "weak": weak(s, f), **elasticities(f)}


def elasticities(f: model.Fit) -> dict:
    """5.2 step 1, by item: the signed estimate and the standard error of its log; with pooling the loading too, and
    the weight of the item's own prices; and the department's own two."""
    b = f.at["elasticity"]
    beta, var = f.theta[b], np.diag(f.cov)[b]
    if "department" not in f.at:
        with np.errstate(divide="ignore"):  # an item whose price never moved has the estimate 0
            return {"beta": beta, "s": np.sqrt(var) / np.abs(beta)}
    d = f.at["department"][0]
    s, loading, floored = rules.delta(beta, var, f.theta[d], f.cov[d, d], f.cov[b, d])
    return {"beta": beta, "s": s, "loading": loading, "own_weight": model.own_weight(f), "loadings_floored": floored,
            "beta_d": float(f.theta[d]), "s_d": float(math.sqrt(f.cov[d, d]) / abs(f.theta[d])), "omega": f.omega}


def estimates(s: Sample, f: model.Fit) -> dict:
    """Every coefficient as [estimate, standard error], by name. A level is the one on the reference day, at the
    reference price of that day."""
    pairs = {name: np.column_stack([f.theta[at], f.se(name)]).tolist() for name, at in f.at.items()}
    parts = [n for n in ("level", "trend", "log_k", "logit_pi") if n in pairs]
    out = {"days": f.n_days, "log_likelihood": f.log_likelihood, "parameters": f.n_parameters, "reference_day": s.mid,
           "item_stores": [{"item": i, "store": t, "reference_cents": int(s.reference[j, s.mid - 1]), **{n: pairs[n][j] for n in parts}}
                           for j, (i, t) in enumerate(s.names())],
           "effects": dict(zip(s.data.columns, pairs["effects"], strict=True)), "reference": pairs["reference"][0]}
    if "elasticity" in pairs:
        out["elasticity"] = dict(zip(s.items, pairs["elasticity"], strict=True))
    if "department" in pairs:
        out |= {"department": pairs["department"][0], "omega": f.omega}
    return out


def weak(s: Sample, f: model.Fit) -> list[str]:
    """E2: the names of the estimates whose standard error is above 5. There the data say little."""
    e = estimates(s, f)
    named = {f"{part} {x['item']} {x['store']}": v for x in e["item_stores"] for part, v in x.items() if isinstance(v, list)}
    named |= {f"elasticity {i}": v for i, v in e.get("elasticity", {}).items()} | e["effects"] | {"reference price": e["reference"]}
    named |= {"department elasticity": e["department"]} if "department" in e else {}
    return [k for k, (_, se) in named.items() if se > WIDE_SE and k not in f.unused]


def told(s: Sample, f: model.Fit) -> dict:
    """What the record says of a fit: how it converged, omega at its floor, the columns on no fitted day (E8), and of the
    weak estimates the department's by name and the items' by number."""
    common, names = {*s.data.columns, "reference price", "department elasticity"}, weak(s, f)
    return {"items": len(s.items), "half_decrement": f.half_decrement, "spread_moved": f.spread_moved, "spread_gap": f.spread_gap, "iterations": f.iterations, "omega": f.omega,
            "omega_at_floor": f.omega == model.OMEGA_MIN, "columns_on_no_fitted_day": f.unused,
            "standard_error_above_5": {"of_the_department": [k for k in names if k in common], "of_items": Counter(k.split()[0] for k in names if k not in common)}}


def window_levels(s: Sample, f: model.Fit, windows) -> list[dict]:
    """E3, for each window: the item-stores' list prices; their log levels at its middle at those prices; the logs of
    expected demand there, which are lower with zero inflation; and the latter's standard errors and, by store, mean
    correlation between two items (model.level_at)."""
    out = []
    for w in windows:
        price = s.reference[:, w["first_day"] - 1]
        level, demand, cov = model.level_at(f, (w["first_day"] + MIDDLE - s.mid) / 365.25, np.log(price / s.reference[:, s.mid - 1]))
        se, n, k = np.sqrt(np.diag(cov)), len(s.items), len(s.stores)
        corr = cov / np.outer(se, se)
        mean = [(corr[j::k, j::k].sum() - n) / (n * (n - 1)) if n > 1 else None for j in range(k)]
        out.append({"list_price_cents": price, "level": level, "log_expected_demand": demand, "se": se, "mean_pairwise": mean})
    return out


def refit(panel: Panel, cal: m5.Calendar, windows, spec: model.Spec, last: int, kind: str, dept: str, elasticity=None) -> dict:
    """One department's fit of one kind to days 1 to `last`, and what the reports and the parameter file take from it.
    kind is one of KINDS, or "test stores" with the items' elasticities given (E7)."""
    s = Sample(panel, cal, dept, spec, last)
    mask = s.mask(keep_suspect=kind == "keeps_suspect_days")
    f = make_fit(s, mask, f"the fit '{kind}'", pooled=kind != "unpooled", elasticity=elasticity)
    listed = s.listed & s.fitting
    lift, moved = np.exp(f.elasticity[s.data.item][:, None] * s.data.q), mask & (s.cents != s.reference)
    n = s.by_item(mask)
    spread = np.sqrt(s.by_item(mask * s.data.q**2) / n - (s.by_item(mask * s.data.q) / n) ** 2)
    e, levels = estimates(s, f), window_levels(s, f, windows)
    e["window_levels"] = [{"item": i, "store": t, **{k: [w[k][j] for w in levels] for k in ("level", "log_expected_demand", "se")}} for j, (i, t) in enumerate(s.names())]
    columns = s.data.columns
    effects = f.theta[f.at["effects"]]
    out = {"items": s.items, "estimates": e, "told": told(s, f), "weak": weak(s, f), "levels": levels,
           "listed": s.by_item(listed), "suspect": s.by_item(s.suspect), "outside_span": s.by_item(listed & ~s.suspect & ~s.inside),
           "no_sale": int((s.mu_bar == 0).sum()), "moved": s.by_item(moved), "sd_log_price_ratio": np.where(s.by_item(moved) > 0, spread, 0.0),
           "lift_above_cap": s.by_item(mask & (lift > LIFT_CAP)),
           "trend": f.theta[f.at["trend"]], "k_hat": np.exp(f.theta[f.at["log_k"]]),
           "zero_share": expit(f.theta[f.at["logit_pi"]]) if spec.zero_inflated else np.zeros(len(s.data.item)),
           "effects": {"weekday": model.weekday_effects(columns, effects).tolist(), "snap": e["effects"]["snap"][0],
                       "season": [[e["effects"][f"{wave} {k}"][0] for wave in ("sin", "cos")] for k in range(1, spec.harmonics + 1)],
                       "events": {c: v[0] for c, v in e["effects"].items() if c.startswith(("event ", "run-up "))}}}
    if elasticity is None:
        out |= elasticities(f)
    if kind == "primary":
        b = f.at["elasticity"]
        out["s_clustered"] = np.sqrt(np.diag(model.clustered(s.data, mask, f, s.week))[b]) / np.abs(f.theta[b])
        out["deep"] = deep_discounts(s, f)
    return out


def deep_discounts(s: Sample, f: model.Fit) -> dict:
    """E11, by item and range: the listed, non-suspect days in it, the units sold on them, and the units the fit
    expects on the same days at the reference price."""
    eta, _, logit_pi = predict(s, f)
    at_reference = np.exp(eta - f.elasticity[s.data.item][:, None] * s.data.q) * (1 - (0 if logit_pi is None else expit(logit_pi)[:, None]))
    h, days = rules.hundredths(s.cents, s.reference), s.listed & s.fitting & ~s.suspect
    ranges = {name: days & (lo <= h) & (h <= hi) for name, (lo, hi) in DEEP.items()}
    return {name: {"days": s.by_item(on), "units": s.by_item(on * s.data.y), "expected": s.by_item(on * at_reference)} for name, on in ranges.items()}


# ---------------------------------------------------------------- the holdout, looked at more closely
def holdout_sums(panel: Panel, cal: m5.Calendar, dept: str, spec: model.Spec, last_fit_day: int) -> dict:
    """What holdout_checks adds up over the departments, from the selected specification's selection fit."""
    s = Sample(panel, cal, dept, spec, last_fit_day)
    f, on = make_fit(s, s.mask(), "the selection fit"), s.holdout()
    eta, log_k, logit_pi = predict(s, f)
    each = lambda v: np.broadcast_to(v[:, None], on.shape)[on]  # an item-store's value on each of its scored days
    y, mu, k = s.data.y[on], np.exp(eta[on]), each(np.exp(log_k))
    pi = each(np.zeros(len(log_k)) if logit_pi is None else expit(logit_pi))
    cdf = lambda v: np.where(v < 0, 0.0, pi + (1 - pi) * betainc(k, np.maximum(v, 0) + 1.0, k / (k + mu)))
    upto, before = cdf(y), cdf(y - 1)
    out = {"days": len(y), "pit": {u: np.clip((u - before) / np.maximum(upto - before, 1e-300), 0, 1).sum() for u in PIT_POINTS}, "inside": {}, "expected": {}}
    for level, (a, b) in INTERVALS.items():
        lo, hi = quantile(a, mu, k, pi), quantile(b, mu, k, pi)
        out["inside"][level], out["expected"][level] = ((lo <= y) & (y <= hi)).sum(), (cdf(hi) - cdf(lo - 1)).sum()
    mean, e = (1 - pi) * mu, np.zeros(on.shape)
    e[on] = (y - mean) / np.sqrt(mean * (1 + mu / k + pi * mu))
    out |= {"squares": (e**2).sum(), "residuals": e.sum(), "lags": {}}
    e = np.where(on, e - (e.sum(axis=1) / np.maximum(on.sum(axis=1), 1))[:, None], 0.0)  # each item-store's mean taken out
    for lag in LAGS:
        both = on[:, lag:] & on[:, :-lag]
        now, then = e[:, lag:][both], e[:, :-lag][both]
        out["lags"][lag] = np.array([now @ then, now @ now, then @ then])
    low = np.exp(log_k) < K_MIN
    score = lambda lk: model.log_probability(s.data.y, eta, lk, logit_pi)[low][on[low]].sum()
    return out | {"items_with_an_unscored_day": (s.by_item(~s.fitting & ~on) > 0).sum(), "floored": low.sum(), "floored_items": len(set(s.data.item[low])), "floored_days": on[low].sum(), "at_k_hat": score(log_k), "at_k_min": score(np.full(len(log_k), math.log(K_MIN)))}


def holdout_checks(parts: list[dict]) -> tuple[dict, dict]:
    """How well the selected specification is calibrated on the holdout; and the score of the floored item-stores (E7).
    coverage_by_pit is that of the interval between two quantiles, with the count's jump at each end shared out in
    proportion (the non-randomised PIT). It has the interval's probability when the model is right.
    coverage_by_interval counts the days inside whole-number intervals from quantile to quantile. Their own
    probability is larger than the nominal one; coverage_by_interval_expected gives it."""
    total = lambda *keys: sum(_at(p, keys) for p in parts)
    n, pit = total("days"), {u: total("pit", u) / total("days") for u in PIT_POINTS}
    lags = {lag: total("lags", lag) for lag in LAGS}
    checks = {"days": n,
              "coverage_by_pit": {k: pit[b] - pit[a] for k, (a, b) in INTERVALS.items()},
              "coverage_by_interval": {k: total("inside", k) / n for k in INTERVALS},
              "coverage_by_interval_expected": {k: total("expected", k) / n for k in INTERVALS},
              "pit_histogram": [pit[(i + 1) / 10] - pit[i / 10] for i in range(10)],
              "pearson_dispersion": total("squares") / n, "mean_pearson_residual": total("residuals") / n,
              "residual_autocorrelation": {str(lag): a / math.sqrt(b * c) for lag, (a, b, c) in lags.items()}}
    days = total("floored_days")
    return checks, {"items": total("floored_items"), "item_stores": total("floored"), "score_at_k_min": total("at_k_min") / days if days else None,
                    "score_at_k_hat": total("at_k_hat") / days if days else None}


def _at(tree, keys):
    for k in keys:
        tree = tree[k]
    return tree


def select(rows: list[dict]) -> dict:
    """5.3 item 5: among the candidates within MARGIN of the best score, the one with the fewest parameters; if
    several have the fewest, the one with the higher score (E8)."""
    best = max(r["score"] for r in rows)
    return min((r for r in rows if r["score"] >= best - MARGIN), key=lambda r: (r["parameters"], -r["score"]))


# ---------------------------------------------------------------- the whole run
@contextmanager
def workers(jobs: int):
    """map, over `jobs` processes or in this one."""
    if jobs == 1:
        yield map
    else:
        with ProcessPoolExecutor(jobs) as pool:
            yield pool.map


def joined(items, parts, key) -> list:
    """A by-item value of every department, in the items' order."""
    value = {i: v for p in parts for i, v in zip(p["items"], p[key], strict=True)}
    return [value[i] for i in items]


def count_sources(classes, sources) -> dict:
    """The SKUs of each source, over all and by shelf-life class."""
    count = lambda found: {"items": len(found), **dict.fromkeys(SOURCES, 0), **Counter(found)}
    return {**count(sources), "by_class": {c: count([s for s, x in zip(sources, classes, strict=True) if x == c]) for c in CLASSES}}


def not_data_share(counts: dict, sku_report) -> dict:
    """Of 5.2's 50% test: the share of the SKUs whose source is not `data`, over all and by the two classes of that test. And
    counted again, which sets nothing (event 3349): the share if the `data` SKUs that rest on their department count as not
    `data` too. That is said of the `data` SKUs, a group of their own: of fewer than five it would tell what single ones do."""
    of, on_dept = counts["by_class"], Counter(x["shelf_class"] for x in sku_report if x["source"] == "data" and x["rests_on"] == "department")

    def share(*classes):
        n, data, on = (sum(v) for v in zip(*((of[c]["items"], of[c]["data"], on_dept[c]) for c in classes), strict=True))
        without = lambda left: 1 - left / n if n else None
        return {"items": n, "share": without(data), "data_skus": {"items": data, "rest_on_the_department": on, "share_if_these_count_too": without(data - on)}}

    return {**share(*CLASSES), "by_class": {"perishable": share("short", "medium"), "non_perishable": share("non_perishable")}}


def fits_sources(items, classes, bands, fits, sku_report) -> dict:
    """The SKUs of each source under every fit to all days, and those that the refit's clustered standard errors would
    have led to, which set nothing (E2, E11). They take omega as known too, so they do not show an s that is too small for
    that reason (event 3349). An item whose price never moves has no unpooled estimate (E4)."""
    found = {kind: sources(items, fits[kind], bands) for kind in KINDS}
    found["unpooled"] = [s if x["beta_own_item"] is not None else "no_estimate" for s, x in zip(found["unpooled"], sku_report, strict=True)]
    found["primary_clustered"] = sources(items, fits["primary"], bands, "s_clustered")
    return {name: count_sources(classes, s) for name, s in found.items()}


def some_days(by_item, of) -> dict:
    """One kind of days, from how many each item has, and their share of `of` days. Its "items" are those that have such a day
    (D-0409)."""
    n = int(np.sum(by_item))
    return {"items": int(np.count_nonzero(by_item)), "days": n, "share": n / of if of else 0.0}


def by_dept(depts, parts, key) -> dict:
    return dict(zip(depts, (p[key] for p in parts), strict=True))


@dataclass
class Choice:
    """The items that protocol 3.4 picks, in SKU position order."""
    items: list[str]
    depts: list[str]
    groups: list[int]        # volume groups, 1 to 5
    mu_bar: list[float]      # P22
    counts: dict


def choose(files: m5.Files, split: dict, win: dict) -> Choice:
    """Which items are listed throughout is asked at every store but the reserve, and no price is converted for it. Sales
    are read for the train windows of the train-and-dev stores only."""
    first, last, ours = win["train"][0][0], win["train"][-1][1], split["train_dev"]
    foods = {item: dept for item, dept, cat, *_ in files.series if cat == "FOODS"}
    listed = files.listed(foods, ours + split["test"], first - 7 * m5.R_REF, files.T, "sku_rule")
    throughout = [i for i, whole in zip(foods, m5.listed_throughout(listed, files.calendar.week, first, files.T), strict=True) if whole]
    y = files.sales(throughout, ours, first, last, "sku_rule")  # each of these days is a listed day
    groups = m5.choose_items(throughout, dict(zip(throughout, y.sum(axis=(1, 2)), strict=True)), dict(zip(throughout, (y > 0).mean(axis=(1, 2)), strict=True)))
    if not groups:
        raise ValueError("no item passes the rule of protocol 3.4")
    items = list(groups)
    return Choice(items, [foods[i] for i in items], list(groups.values()), files.sales(items, ours, first, last, "P22").mean(axis=(1, 2)).tolist(),
                  {"foods": len(foods), "listed_throughout": len(throughout), "chosen": len(items), "shortfall": m5.N_ITEMS - len(items)})


def panel_of(files: m5.Files, c: Choice, stores: list[str], last: int, purpose: str) -> Panel:
    y, cents = (read(c.items, stores, 1, last, purpose) for read in (files.sales, files.prices))
    week, reference = files.calendar.week[:last], rules.reference_price(cents)
    return Panel(c.items, c.depts, stores, [files.states[s] for s in stores], y, cents[:, :, week], reference[:, :, week])


def compare(go, panel: Panel, cal: m5.Calendar, depts, last_fit_day: int, classes, bands) -> list[dict]:
    """The 24 candidates: scores, parameters, sources, and what is said of each fit. A row per candidate."""
    specs, rows = model.candidates(), []
    got = go(partial(score_candidate, panel, cal, last_fit_day=last_fit_day), depts * len(specs), [c for c in specs for _ in depts])
    for spec in specs:
        parts = [next(got) for _ in depts]
        days = sum(p["days"] for p in parts)
        rows.append({"spec": asdict(spec), "score": sum(p["sum"] for p in parts) / days, "holdout_days": days,
                     "parameters": sum(p["fit"].n_parameters for p in parts), "fits": by_dept(depts, parts, "told"), "weak": by_dept(depts, parts, "weak"),
                     "source_counts": count_sources(classes, sources(panel.items, parts, bands))})
    return rows


def sources(items, parts, bands, se="s") -> list[str]:
    return [rules.source_of(b, s, g)["source"] for b, s, g in zip(joined(items, parts, "beta"), joined(items, parts, se), bands, strict=True)]


def price_reports(files: m5.Files, panel: Panel, win: dict) -> dict:
    """By department, on the train-and-dev stores: P19 and P20 and what they allow (E6), from a read of the train windows
    and the weeks before them; how the days off the reference price divide (E1), up to the last dev day; and the share of
    lasting changes among the train windows' days at or beyond each allowed level (prof-or's review of E6)."""
    first, last = win["train"][0][0], win["train"][-1][1]
    cents = files.prices(panel.items, panel.stores, first - 7 * m5.R_REF, last, "P19_P20")
    h = rules.hundredths(cents, rules.reference_price(cents))[:, :, files.calendar.week[first - 1:last]]
    lasting, other = rules.off_reference(panel.cents, panel.reference)
    out, share, having = {}, lambda on, of: some_days(on.sum(axis=(1, 2)), of.sum()), lambda on: {"items": on.any(axis=(1, 2)).sum()}
    for dept in sorted(set(panel.depts)):
        mine = np.array(panel.depts) == dept
        x, changed, listed = h[mine], lasting[mine], panel.cents[mine] > 0
        lo, hi = rules.price_bounds(x[x > 0])
        a, b = rules.price_range(lo, hi)
        train = changed[:, :, first - 1:last]
        beyond = {int(m): x >= m if m > GRID_PCT[LIST] else (x > 0) & (x <= m) for m in GRID_PCT[a:b + 1] if m != GRID_PCT[LIST]}
        out[dept] = {"m_lo": lo, "m_hi": hi, "price_range": [a, b], "allowed_multipliers": (GRID_PCT[a:b + 1] / 100).tolist(),
                     "items_at_or_beyond": {"m_lo": ((x > 0) & (x <= lo)).any(axis=(1, 2)).sum(), "m_hi": (x >= hi).any(axis=(1, 2)).sum()},
                     "share_off_reference": {"lasting": share(changed, listed), "other": share(other[mine], listed)},
                     "lasting_share_at_level": {str(m / 100): {**share(on & train, on), **having(on), "by_kind": {"lasting": having(on & train), "other": having(on & ~train)}} for m, on in beyond.items()}}
    return out


def factor(x: float) -> float:
    return math.exp(min(x, HUGE))


def as_factors(end: dict) -> dict:
    """An envelope's widths, which are logs, as factors on the nominal value: up >= 1 >= down."""
    return {side: {k: None if end[side][k] is None else factor(sign * end[side][k]) for k in ("median", "p80", "max")} for side, sign in (("up", 1), ("down", -1))}


def level_envelope(fits: dict, dev: int) -> dict:
    """E4: over the item-stores, at the middle of the dev window. All three parts are read from the log of expected demand:
    zeros of suspect days that a fit keeps go into the zero share, and the level alone would not show them (event 2877)."""
    of = lambda kind, key: np.concatenate([p["levels"][dev][key] for p in fits[kind]])
    demand = of("primary", "log_expected_demand")
    return as_factors(rules.envelope(of("primary", "se"), [of(kind, "log_expected_demand") - demand for kind in KINDS[1:]]))


def sku_records(c: Choice, fits: dict, classes, bands) -> tuple[list[dict], list[dict], dict, dict]:
    """(the parameter file's SKUs, the report's SKUs, the elasticity envelope over the drawn SKUs, and its ends over those of
    them that rest on their own prices and over those that rest on their department, for event 3349)."""
    first = {key: joined(c.items, fits["primary"], key) for key in ("beta", "s", "loading", "own_weight", "s_clustered", "outside_span", "lift_above_cap", "moved", "sd_log_price_ratio")}
    beta_d = {i: p["beta_d"] for p in fits["primary"] for i in p["items"]}
    kept, own = joined(c.items, fits["keeps_suspect_days"], "beta"), joined(c.items, fits["unpooled"], "beta")
    own = [b if moved else math.nan for b, moved in zip(own, first["moved"], strict=True)]  # E4: judged from the prices
    alternatives = [rules.log_ratio_to(x, np.array(first["beta"])) for x in (kept, own, [beta_d[i] for i in c.items])]
    width = rules.envelope(first["s"], alternatives)
    mass = rules.truncated_mass(first["s"], rules.LIMITS["elasticity"])
    deep = {i: {name: {key: v[k] for key, v in d.items()} for name, d in p["deep"].items()} for p in fits["primary"] for k, i in enumerate(p["items"])}
    skus, report = [], []
    for k, i in enumerate(c.items):
        x = {key: v[k] for key, v in first.items()}
        head = {"item": i, "dept": c.depts[k], "shelf_class": classes[k]}
        skus.append({**head, "volume_group": c.groups[k], "beta_tilde": x["beta"], "s": x["s"], "loading": x["loading"],
                     **rules.source_of(x["beta"], x["s"], bands[k]), "mu_bar": c.mu_bar[k]})
        report.append({**head, "source": skus[-1]["source"], "beta_tilde": x["beta"], "s": x["s"], "s_clustered": x["s_clustered"], "loading": x["loading"],
                       "truncated_mass": mass[k], "beta_keeps_suspect_days": kept[k], "beta_own_item": None if math.isnan(own[k]) else own[k], "beta_department": beta_d[i],
                       "envelope": {"up": factor(width["up"]["each"][k]), "down": factor(-width["down"]["each"][k])},
                       "envelope_set_by": {side: PARTS[width[side]["set_by"][k]] for side in ("up", "down")},
                       "own_weight": x["own_weight"], "rests_on": "own" if x["own_weight"] >= 0.5 else "department",
                       "fitted_days_off_reference": x["moved"], "sd_log_price_ratio": x["sd_log_price_ratio"],
                       "days_set_aside_by_price": x["outside_span"], "days_with_a_lift_above_8": x["lift_above_cap"], "deep_discounts": deep[i]})

    def ends(chosen):
        e = rules.envelope(np.array(first["s"])[chosen], [a[chosen] for a in alternatives])
        return {"items": len(chosen), **as_factors(e), "set_by": {side: dict.fromkeys(PARTS, 0) | Counter(PARTS[row] for row in e[side]["set_by"]) for side in ("up", "down")}}

    drawn = [k for k, x in enumerate(skus) if x["source"] in DRAWN]
    apart = {name: ends([k for k in drawn if report[k]["rests_on"] == name]) for name in ("own", "department")}
    label = {} if drawn else {"label": "no statistical calibration envelope: no SKU's elasticity is drawn"}
    more = 2 * apart["department"]["items"] > len(drawn)
    return skus, report, {**ends(drawn), "more_than_half_rest_on_the_department": more, **label}, apart


def drawn_report(depts, parts, sku_report, ends_apart) -> dict:
    """8.2 with event 3188: how many of the drawn SKUs rest on their department, over all and by source; and how many are in
    a department with omega at its floor. One of fewer than five items does not say so, and is counted elsewhere. With
    them stand the envelope's ends apart by what a SKU rests on (event 3349). Their numbers of SKUs are the first count
    again, so where `published` leaves that out these go with it."""
    def count(*names):
        mine = [x for x in sku_report if x["source"] in names]
        return {"items": len(mine), "rest_on_the_department": sum(x["rests_on"] == "department" for x in mine)}

    floored = {d for d, p in zip(depts, parts, strict=True) if p["told"]["omega_at_floor"] and p["told"]["items"] >= FEW}
    sources = {name: [x["source"] for x in sku_report if (x["dept"] in floored) == at] for name, at in (("at_its_floor", True), ("elsewhere", False))}
    return {"drawn_skus": {**count(*DRAWN), "by_source": {s: count(s) for s in DRAWN}, "by_rests_on": ends_apart},
            "drawn_skus_by_omega": {"by_dept": {name: {"items": len(x), "drawn_skus": sum(s in DRAWN for s in x)} for name, x in sources.items()}}}


def item_stores(panel: Panel, parts) -> list[dict]:
    """The parameter file's item-stores, in the items' order and then the stores'."""
    out = {}
    for p in parts:
        for j, (i, k) in enumerate((i, k) for i in p["items"] for k in range(len(panel.stores))):
            out[i, k] = {"item": i, "store": panel.stores[k], "state": panel.states[k], "trend": p["trend"][j], "k_hat": p["k_hat"][j], "k": min(max(p["k_hat"][j], K_MIN), K_MAX),
                         "zero_share": p["zero_share"][j], **{name: [w[key][j] for w in p["levels"]] for name, key in
                                                              (("list_price_cents", "list_price_cents"), ("level", "level"), ("level_se", "se"))}}
    return [out[i, k] for i in panel.items for k in range(len(panel.stores))]


def dispersion_limits(rows) -> dict:
    """5.1: how many item-stores have the floor or the ceiling as their k. The ceiling's count triggers nothing, and it does
    not say where sales vary no more than Poisson counts: the prior on ln k holds k_hat down there."""
    return {"item_stores": len(rows), "floored": sum(x["k_hat"] < K_MIN for x in rows), "capped": sum(x["k_hat"] > K_MAX for x in rows)}


def level_correlation(panel: Panel, depts, parts) -> dict:
    """E3: by department and store, the mean correlation between two items' level estimates for each window; and the
    department's largest."""
    out = {}
    for d, p in zip(depts, parts, strict=True):
        mean = {s: [w["mean_pairwise"][k] for w in p["levels"]] for k, s in enumerate(panel.stores)}
        out[d] = {"items": len(p["items"]), "mean_pairwise": mean, "largest": max((v for row in mean.values() for v in row if v is not None), default=None)}
    return out


def day_counts(items, classes, parts) -> dict:
    """The listed days that the fit leaves out, over all items and by shelf-life class: suspect, or else set aside for their
    price (5.3 items 1, 2 and 6; E5)."""
    listed, *kinds = (np.array(joined(items, parts, k)) for k in ("listed", "suspect", "outside_span"))
    shares = lambda mine: {k: some_days(v[mine], listed[mine].sum()) for k, v in zip(("suspect", "outside_span"), kinds, strict=True)}
    return {**shares(slice(None)), "by_class": {c: {"items": classes.count(c), **shares(np.array(classes) == c)} for c in CLASSES},
            "item_stores_with_no_sale": sum(p["no_sale"] for p in parts)}


def without_a_markdown(classes, depts, prices) -> dict:
    """E6: by department, its perishable SKUs and how many of them have no price level below list, which is all or none."""
    out = {}
    for d in sorted(set(depts)):
        perishable = sum(x != "non_perishable" for x, dept in zip(classes, depts, strict=True) if dept == d)
        out[d] = {"items": depts.count(d), "perishable_skus": perishable, "without_a_markdown": perishable if prices[d]["price_range"][0] == LIST else 0}
    return {"by_dept": out}


def questions(record: dict) -> dict:
    """What the lead asks Hari before G2, small groups counted. The record has no count of a test store.
    - sources, dispersion, markdowns: 5.2's 50% test, E7 and E6.
    - sources_counted_again: the 50% test has another answer, over all or in a class, if the `data` SKUs that rest on their
      department count as not `data` (event 3349).
    - drawn_skus: more than half of them rest on their department, or one is in a department with omega at its floor (event
      3349); or there are one to four (D-0334)."""
    held, markdowns, not_data = record["dispersion_limits"]["train_and_dev"], record["perishables_without_a_markdown"]["by_dept"].values(), record["not_data_share"]
    tables = [x for x in (not_data, *not_data["by_class"].values()) if x["items"]]
    first, again = [x["share"] > 0.5 for x in tables], [x["data_skus"]["share_if_these_count_too"] > 0.5 for x in tables]
    drawn, at_floor = record["envelope"]["elasticity"], record["drawn_skus_by_omega"]["by_dept"]["at_its_floor"]["drawn_skus"]
    return {"sources": any(first), "sources_counted_again": first != again,
            "drawn_skus": 0 < drawn["items"] < FEW or drawn["more_than_half_rest_on_the_department"] or at_floor > 0,
            "dispersion": held["floored"] > 0.05 * held["item_stores"],
            "markdowns": sum(x["without_a_markdown"] for x in markdowns) > sum(x["perishable_skus"] for x in markdowns) / 2}


FEW, WHOLE = 5, "result_with_small_groups.json"
# said of larger groups beside such a one too, and of their sum
TOO_FEW = f"values not shown, so that no value of a group of fewer than five items can be read or worked out (D-0329); they are in blobs/{WHOLE}"


def published(x):
    """D-0329: what a record, or a part of it, may show in git. A group is a table with a number of "items". One with one to
    four of them keeps its name and that number, and gives no value.
    Nothing left out may be found by subtraction. The columns of a table "by_class", "by_dept" or "by_rests_on" add up to
    totals that are printed, there or elsewhere, so if one of its groups is too small it gives no group's; nor, if a group
    inside one of them is, that of any other. Beside a table "by_source" it is the sum that is left out, with all that would
    give it, since 5.2's fixed sentence needs the number of the `data` SKUs (event 3188). In a list of
    departments only the numbers of items inside them add up, as those of the drawn SKUs do and of the SKUs whose price
    moved, so beside a small one the others leave these out.
    D-0409: a table of days (some_days) keeps its share, without the number of days and without the digits that would give it
    and what it is a share of. From two such numbers others follow, such as the days before a few items were first listed.
    A share tells of its rest too. So a table with a "by_kind" gives nothing if the items of one kind are too few."""
    small = lambda table: isinstance(table, dict) and table.get("items") in range(1, FEW)
    if isinstance(x, list):
        unnumbered = lambda v: {k: unnumbered(w) for k, w in v.items() if k != "items"} if isinstance(v, dict) else v
        return [{k: unnumbered(v) for k, v in published(group).items()} for group in x] if any(map(small, x)) else [published(v) for v in x]
    if not isinstance(x, dict):
        return x
    if small(x):
        return {**{k: x[k] for k in ("dept", "items") if k in x}, "says": TOO_FEW}
    closed = lambda table: {"items": table["items"], "says": TOO_FEW}
    if any(map(small, x.get("by_kind", {}).values())):
        return {"items": x["items"], "by_kind": {name: closed(v) for name, v in x["by_kind"].items()}}
    if x.keys() >= {"days", "share"}:
        return {**{k: v for k, v in x.items() if k != "days"}, "share": round(x["share"], 3)}
    for by in ("by_class", "by_dept", "by_rests_on"):
        groups = x.get(by, {})
        inside = {k for v in groups.values() for k, w in v.items() if small(w)}
        if any(map(small, groups.values())):
            x = {**x, by: {name: closed(v) for name, v in groups.items()}}
        elif inside:
            x = {**x, by: {name: {k: closed(w) if k in inside else w for k, w in v.items()} for name, v in groups.items()}}
    if any(map(small, x.get("by_source", {}).values())):
        x = {"items": x["items"], "says": TOO_FEW, "by_source": x["by_source"]}
    return {k: published(v) for k, v in x.items()}


def write(path, content) -> None:
    Path(path).write_text(json.dumps(content, indent=1, allow_nan=False, default=plain) + "\n")


def write_records(out, record: dict, **beside) -> None:
    """The record with its small groups under blobs/, and what may be published of it as result.json."""
    write(Path(out) / "blobs" / WHOLE, record)
    write(Path(out) / "result.json", published(json.loads(json.dumps(record, default=plain))) | beside)


def lifts_above_the_cap(sku_report) -> dict:
    """E5: by source, the SKUs, and those with fitted days whose fitted lift is above 8. The days are in skus.json (D-0409)."""
    days = {source: [x["days_with_a_lift_above_8"] for x in sku_report if x["source"] == source] for source in SOURCES}
    return {source: {"items": len(each), "skus_with_such_days": sum(v > 0 for v in each)} for source, each in days.items()}


def deep_report(sku_report) -> dict:
    """E11.2: by range, how many items have enough such days, their median lift, and the largest with its days, the units
    sold on them and the units expected. Those three are one item's, a group of its own."""
    out, lift = {}, lambda x: x["units"] / x["expected"]
    for name in DEEP:
        rows = [{"items": 1, "item": sku["item"], **sku["deep_discounts"][name]} for sku in sku_report if sku["deep_discounts"][name]["days"] >= DEEP_DAYS]
        out[name] = {"items": len(rows), "median_lift": np.median([*map(lift, rows)]), "largest_lift": max(map(lift, rows)), "the_largest": max(rows, key=lift)} if rows else {
            "items": 0, "says": "the data hold no comparison"}
    return out


def summary(values, items: int | None = None) -> dict:
    """A group's distribution. `items` is how many items stand behind the values, if not one each. Of five values it gives the
    median only: five quantiles would give them all (event 3917). A mean would give the sum, a few items' own if the others
    have nothing to add."""
    v = np.asarray(values, dtype=float)
    q = {"p10": 0.1, "p25": 0.25, "median": 0.5, "p75": 0.75, "p90": 0.9} if len(v) > FEW else {"median": 0.5}
    return {"items": len(v) if items is None else items, **(dict(zip(q, np.quantile(v, [*q.values()]), strict=True)) if len(v) else {})}


def run(folder, params_path, out, simulated: bool, jobs: int) -> None:
    refuse_stale_files(ORIGIN[simulated])
    code = code_version()  # not at the end: a file edited while the run goes on is not the one that runs
    started, folder, closed = time.perf_counter(), Path(folder), Path(out) / "blobs"
    closed.mkdir(parents=True, exist_ok=True)
    operating = json.loads(Path(params_path).read_text())
    hashes = {f.name: sha256(f) for f in (*(folder / name for name in (m5.CALENDAR, m5.SALES, m5.PRICES, m5.NOTE)), Path(params_path)) if f.is_file()}
    files = m5.Files(folder, simulated)
    cal, split, win = files.calendar, m5.split_stores(files.states), m5.windows(files.T)
    c, last_dev = choose(files, split, win), win["last_dev_day"]
    if len(c.items) < FEW:
        raise ValueError(f"{len(c.items)} items pass the rule of protocol 3.4. No number of so few may be published (D-0329), so there is no record to write")
    ours, theirs = panel_of(files, c, split["train_dev"], last_dev, "fit"), panel_of(files, c, split["test"], files.T, "test_fit")
    prices = price_reports(files, ours, win)
    depts, classes = sorted(set(c.depts)), rules.shelf_classes(c.items)
    bands = [rules.band_of(x, operating["classification_band"]) for x in classes]
    window = lambda split_name, spans: [{"split": split_name, "first_day": a, "last_day": b, "start_date": str(cal.dates[a - 1])} for a, b in spans]
    windows, test_windows = window("train", win["train"]) + window("dev", [win["dev"]]), window("test", win["test"])
    seconds = {"reading": time.perf_counter() - started}

    with workers(jobs) as go:
        rows = compare(go, ours, cal, depts, win["last_fit_day"], classes, bands)
        chosen = select(rows)
        spec = model.Spec(**chosen["spec"])
        sums = list(go(partial(holdout_sums, ours, cal, spec=spec, last_fit_day=win["last_fit_day"]), depts))
        checks, holdout_floor = holdout_checks(sums)
        seconds["candidates"] = time.perf_counter() - started - seconds["reading"]
        got = go(partial(refit, ours, cal, windows, spec, last_dev), [k for k in KINDS for _ in depts], depts * len(KINDS))
        fits = {kind: [next(got) for _ in depts] for kind in KINDS}
        tests = list(go(partial(refit, theirs, cal, test_windows, spec, files.T, "test stores"), depts, [p["beta"] for p in fits["primary"]]))
        seconds["refits"] = time.perf_counter() - started - sum(seconds.values())
    memory, cpu = usage(jobs)  # once the workers have ended

    skus, sku_report, envelope, ends_apart = sku_records(c, fits, classes, bands)
    levels = level_envelope(fits, len(windows) - 1)
    counts = fits_sources(c.items, classes, bands, fits, sku_report)
    ours_read, theirs_read = ([r for r in files.reads if (r["purpose"] == "test_fit") == test_stores] for test_stores in (False, True))
    fitted = {"specification": asdict(spec), "stores": dict(sorted(files.states.items())), "windows": windows, "skus": skus,
              "departments": [{"dept": d, "beta_d": p["beta_d"], "s_d": p["s_d"], **{k: prices[d][k] for k in ("m_lo", "m_hi", "price_range")}, "effects": p["effects"]}
                              for d, p in zip(depts, fits["primary"], strict=True)],
              "item_stores": item_stores(ours, fits["primary"]),
              "envelope": {"elasticity": {"drawn_skus": envelope["items"], "up": envelope["up"]["median"], "down": envelope["down"]["median"]},
                           "level": {"up": levels["up"]["median"], "down": levels["down"]["median"]}},
              "inputs": ours_read, "calendar_sha256": hashes[m5.CALENDAR]}
    test_stores = {"data_origin": ORIGIN[simulated], "specification": asdict(spec), "windows": test_windows,
                   "departments": [{"dept": d, "effects": p["effects"]} for d, p in zip(depts, tests, strict=True)], "item_stores": item_stores(theirs, tests),
                   "inputs": theirs_read,
                   "report": {"estimates": by_dept(depts, tests, "estimates"), "fits": by_dept(depts, tests, "told"), "weak_estimates": by_dept(depts, tests, "weak"),
                              "days": day_counts(c.items, classes, tests), "level_correlation": level_correlation(theirs, depts, tests)}}
    test_stores["report"]["dispersion_limits"], held = dispersion_limits(test_stores["item_stores"]), dispersion_limits(fitted["item_stores"])
    result = {
        "metrics": {"skus": len(c.items), "data_skus": sum(x["source"] == "data" for x in skus), "drawn_skus": envelope["items"], "selected_score": chosen["score"]},
        "data_origin": ORIGIN[simulated],
        "code": code, "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "inputs": {"folder": shown(folder), "sha256": hashes, "counts": files.counts, "reads": [{k: r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")} for r in files.reads],
                   "prices_not_in_whole_cents": sum(r["not_whole_cents"] for r in ours_read if r["purpose"] == "fit" and r["table"] == "prices")},
        "stores": split, "windows": windows + test_windows, "items": c.counts,
        "classification_band": operating["classification_band"], "criterion": CRITERION,
        "candidates": [{k: v for k, v in r.items() if k not in ("source_counts", "weak")} for r in rows],
        "selected": {k: chosen[k] for k in ("spec", "score", "parameters")}, "holdout_checks": checks,
        "fits": {kind: by_dept(depts, fits[kind], "told") for kind in KINDS}, "test_stores_fit": "passed",  # or the run had stopped
        "days": {**day_counts(c.items, classes, fits["primary"]), "items_with_an_unscored_holdout_day": sum(p["items_with_an_unscored_day"] for p in sums)},
        "source_counts": {"candidates": [r["source_counts"] for r in rows], **counts}, "not_data_share": not_data_share(counts["primary"], sku_report),
        **drawn_report(depts, fits["primary"], sku_report, ends_apart),
        "items_with_no_own_estimate": sum(x["beta_own_item"] is None for x in sku_report), "loadings_floored_at_0": sum(p["loadings_floored"] for p in fits["primary"]),
        "envelope": {"elasticity": envelope, "level": levels},
        "departments": [{"dept": d, "items": len(p["items"]), "beta_d": p["beta_d"], "s_d": p["s_d"], "omega": p["omega"],
                         "reference_effect": {kind: {"rho": f["estimates"]["reference"][0], "se": f["estimates"]["reference"][1], "beta_d": f.get("beta_d")}
                                              for kind in KINDS for f in [fits[kind][k]]}, **{key: v for key, v in prices[d].items() if key != "price_range"},
                         # of the items whose price left its reference: beside the others' zeros the quantiles would give a few items' own
                         "price_variation": {name: summary(p[key][p["moved"] > 0]) for name, key in (("fitted_days_off_reference", "moved"), ("sd_log_price_ratio", "sd_log_price_ratio"))}}
                        for k, (d, p) in enumerate(zip(depts, fits["primary"], strict=True))],
        "level_correlation": level_correlation(ours, depts, fits["primary"]), "deep_discounts": deep_report(sku_report),
        "lift_above_8": lifts_above_the_cap(sku_report),
        "perishables_without_a_markdown": without_a_markdown(classes, c.depts, prices), "dispersion_limits": {"train_and_dev": held, "holdout": holdout_floor}}
    result["questions_for_hari"] = questions(result)
    rest_on = {k: operating.pop(k, None) for k in ("task", "spec", "protocol")}
    file = {**operating, "file": "The parameter file T2.4's code wrote: the operating parameters as they were, the DATA rows' sources, and the fitted values (format: analysis/calibration/fit.py)",
            "operating_parameters_from": {"path": shown(params_path), "sha256": hashes[Path(params_path).name], **rest_on},
            "status": f"written by {CODE}/fit.py; the ledger has its sha256 under the run that wrote it", "data_origin": ORIGIN[simulated], "fitted": fitted,
            "parameters": [_with_source(row, folder) for row in operating["parameters"]]}
    of_fits = lambda key: {kind: by_dept(depts, fits[kind], key) for kind in KINDS}
    write(closed / "skus.json", sku_report)
    write(closed / "estimates.json", of_fits("estimates"))
    write(closed / "weak_estimates.json", {"candidates": [r["weak"] for r in rows], **of_fits("weak")})
    write(closed / "parameters.json", file)
    write(closed / "test_store_parameters.json", {**test_stores, "parameters_sha256": sha256(closed / "parameters.json")})
    write_records(out, result, jobs=jobs, seconds={**seconds, "total": time.perf_counter() - started, "cpu": cpu}, memory_bytes=memory)


def _with_source(row: dict, folder: Path) -> dict:
    if row["label"] != "DATA":
        return row
    name, field, place = DATA_ROWS[row["id"]]
    return {**row, "source": {**row["source"], "registered_data_file": shown(folder / name), "field": field}, "status": "fitted", "value_at": f"fitted.{place}"}


def shown(path) -> str:
    """A path as the records name it: from the repository's root if it lies inside."""
    path = Path(path).resolve()
    return str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)


def plain(x):
    if isinstance(x, (np.ndarray, np.generic)):
        return x.tolist()
    raise TypeError(f"{type(x)} is not JSON")


def sha256(path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def stale_files() -> list[str]:
    """The files in which the storegym that runs differs from src/storegym, whose hashes code_version gives. What runs is the
    installed copy, and a command that skips uv's sync can leave an old one there."""
    installed, source = ({f.relative_to(d).as_posix(): f.read_bytes() for f in d.rglob("*.py")} for d in (Path(storegym.__file__).parent, ROOT / "src" / "storegym"))
    return sorted(f for f in installed.keys() | source.keys() if installed.get(f) != source.get(f))


def refuse_stale_files(data_origin: str) -> None:
    """Such a copy stops whatever rests on real data. On simulated sales the record names its files (code_version)."""
    if data_origin != ORIGIN[True] and (stale := stale_files()):
        raise RuntimeError(f"the installed storegym is not the one in src/storegym, whose hashes the record gives. They differ in {', '.join(stale)}. Start the command with uv run --locked --no-editable")


def code_version() -> dict:
    """The hash that ./h freeze would give this folder, the hashes of what it imports, whether that is what ran, and the
    commit it was run from."""
    h, files = hashlib.sha256(), sorted(f for f in (ROOT / CODE).rglob("*") if f.is_file() and "__pycache__" not in f.parts)
    for f in files:
        h.update(f"{f.relative_to(ROOT).as_posix()}\0{sha256(f)}\n".encode())
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    return {"path": CODE, "tree": h.hexdigest(), "files": len(files), "rests_on": {name: sha256(ROOT / name) for name in RESTS_ON}, "stale_files": stale_files(),
            "commit": git("rev-parse", "HEAD"), "uncommitted_changes": bool(git("status", "--porcelain", "--", CODE, *RESTS_ON))}


def usage(jobs: int) -> tuple[dict, float]:
    """(the largest resident size of this process and of any one worker that has ended, in bytes; CPU seconds of all).
    The system counts every program this process ever started. With one job none of them is a worker, and with more the two
    short calls of git in code_version are among them."""
    unit = 1 if sys.platform == "darwin" else 1024
    main, children = (resource.getrusage(who) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    seconds = lambda x: x.ru_utime + x.ru_stime
    return {"main_process": main.ru_maxrss * unit, "largest_worker": children.ru_maxrss * unit if jobs > 1 else 0}, seconds(main) + (seconds(children) if jobs > 1 else 0)


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.calibration.fit", description="Fit the demand model to the sales files of one folder.")
    p.add_argument("folder", help="the folder that holds the calendar, sales and price files; there is no default")
    p.add_argument("--simulated", action="store_true", help="the folder holds simulated sales, which are refused without this flag")
    p.add_argument("--params", default=OPERATING, help="the operating parameters' file")
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=4, help="processes")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    run(a.folder, a.params, out, a.simulated, a.jobs)


if __name__ == "__main__":
    main(sys.argv[1:])
