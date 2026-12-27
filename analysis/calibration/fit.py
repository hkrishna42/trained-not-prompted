"""T2.4's run: the demand model fitted to the sales files of one folder, and the parameter file for the worlds.
The rules are env_spec 5.1 to 5.3 and protocol 3 and 8.2, as D-0304 settles them ("E n" is its item n).

  uv run --locked --no-editable python -m analysis.calibration.fit <folder> [--simulated] [--params FILE] [--jobs N]

The folder is an argument and has no default. The output goes to $HARNESS_RUN_DIR:
- result.json: everything T2.4 reports, except the test stores' estimates.
- estimates.json: every estimate with its standard error, for the fits on the train-and-dev stores, and each fit's
  levels at the middle of every window.
- parameters.json: the parameter file. It holds the chain-wide quantities and what train and dev worlds need.
- test_store_parameters.json: the test stores' own quantities, for test and shift worlds only (protocol 3.5, L2, L3).

THE PARAMETER FILE is the operating parameters' file with the source of each DATA row filled in, so that
storegym.params.load accepts it, and two more entries. "data_origin" is "simulated" or "public-real". "fitted" is:

  specification  {"zero_inflated": bool, "harmonics": K_s, "events": "event_type" or "event_name", "leads": E}
  windows        [{"split": "train" or "dev", "first_day", "last_day", "start_date"}]; day 1 is the calendar's first
  skus           in SKU position order (protocol 3.4):
                 item, dept, shelf_class ("short", "medium", "non_perishable"), volume_group (1 sells most, 5 least),
                 beta_tilde (signed), s (standard error of its log), loading (w_i), source, b_hat, margin (1 / b_hat;
                 at a band edge the band's own decimal, so that a cost's half cent is exact), mu_bar (P22)
  departments    in ascending dept_id: dept, beta_d, s_d, m_lo and m_hi (P19, P20, in hundredths of the reference
                 price), price_range ([lowest, highest] allowed index of the price grid), effects
  item_stores    item, store, state, trend (per year), k_hat, k (k_hat or 0.01, whichever is larger; worlds use k),
                 zero_share (0 for the negative binomial), and three lists with one entry per window:
                 list_price_cents, level, level_se
  envelope       {"elasticity": {"drawn_skus": n, "up", "down"}, "level": {"up", "down"}}: protocol 8.2's ends as
                 factors on the nominal value, up >= 1 >= down. A down of 0 lies beyond every level. With no drawn
                 SKU both elasticity ends are null: the family has no envelope
  inputs         [{"quantity", "table": "sales" or "prices", "stores", "first_day", "last_day"}]: the rows behind
                 each group of values, for the split test

test_store_parameters.json has data_origin, specification, windows ("test"), departments (dept, effects),
item_stores and inputs, all in the same form; "report" holds what T2.4 reports of that fit.

A WORLD'S LOG MEAN at its list price, on day t of its window (t = 0 on the first day, negative before it):

  level + trend (t - 89) / 365.25 + effects on that day

  effects: "weekday": seven values, Monday first; "snap": on SNAP days of the store's state; "season": one [sine,
  cosine] pair per harmonic k, of 2 pi k doy / 365.25; "events": one value per event column. The columns' names and
  their 0/1 values are model.shared_columns' ("event <name>", and with leads "run-up <name>" for the three days
  before it). A column on no fitted day has the value 0.

"level" already holds the reference-price term of E1 for the world's list price, so nothing is added for it. A
world's level draw multiplies the mean by a ratio whose log is rules.log_ratio(level_se, 0, ..., LIMITS["level"]).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import platform
import resource
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from functools import partial
from pathlib import Path

import numpy as np
import scipy
from scipy.special import betainc, expit

from analysis.calibration import m5, model, rules
from storegym.assign import CLASSES
from storegym.env import quantile
from storegym.world import GRID_PCT, K_MIN, LIST, SOURCES

ROOT = Path(__file__).resolve().parents[2]
CODE = "analysis/calibration"
OPERATING = ROOT / "configs" / "params" / "operating_t25.json"
KINDS = ("primary", "keeps_suspect_days", "unpooled")  # 5.3 items 2 and 3; the first gives the parameter file
MARGIN = 0.001            # 5.3 item 5, nats per observation
CRITERION = {"rule": "env_spec 5.3 item 5: the highest mean log predictive probability per holdout observation; within 0.001 nats of it the fewest parameters, then the higher score",
             "decisions": [{"decision": "D-0093", "ledger_seq": 485}, {"decision": "D-0099", "ledger_seq": 522}, {"decision": "D-0304", "ledger_seq": 2825}]}
MIDDLE = 89               # E3: a world's level is the one on day 89 of its window, the first day being 0
LIFT_CAP = 8.0            # P25, for the reports only: there is no cap in the fit (E5)
DEEP = {"0.50 to 0.70": (50, 70), "below 0.50": (0, 49)}  # E11, in hundredths of the reference price
DEEP_DAYS = 28            # E11: fewer such days are left out
WIDE_SE = 5.0             # E2: an estimate whose standard error is above this is named
SHARES = {"overall": CLASSES, "perishable": ("short", "medium"), "non_perishable": ("non_perishable",)}  # of 5.2's 50% test
LAGS = (1, 7, 28)         # days, for the residuals' autocorrelation
INTERVALS = {"0.5": (0.25, 0.75), "0.8": (0.1, 0.9)}  # central predictive intervals, by their probability
PIT_POINTS = sorted({i / 10 for i in range(11)} | {u for pair in INTERVALS.values() for u in pair})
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
class Calendar:
    """By day, from the calendar's first to its last."""
    dates: list[dt.date]
    events: list[list[tuple[str, str]]]  # (name, type) of each event
    snap: dict[str, np.ndarray]          # by state
    week: np.ndarray                     # the price week's place in the calendar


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

    def __init__(self, panel: Panel, cal: Calendar, dept: str, spec: model.Spec, last: int):
        i = [k for k, d in enumerate(panel.depts) if d == dept]
        self.items, self.stores, self.spec, self.last = [panel.items[k] for k in i], panel.stores, spec, last
        flat = lambda a: a[i].reshape(len(i) * len(panel.stores), -1)
        y, self.cents, self.reference = flat(panel.y), flat(panel.cents), flat(panel.reference)
        days, self.mid = y.shape[1], (last + 1) // 2  # the reference date, counted from day 1 (E3)
        self.listed, at_mid = self.cents > 0, self.reference[:, [self.mid - 1]]
        if not at_mid.all():
            raise ValueError(f"{dept}: an item-store has no price on day {self.mid}, the fit's reference date")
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
    try:
        return model.fit(s.data, mask, s.spec.zero_inflated, **how)
    except RuntimeError as e:
        raise RuntimeError(f"{what} of {s.items[0].rsplit('_', 1)[0]}, {s.spec}: {e}. This stops the run (env_spec 5.3; E2)") from None


def predict(s: Sample, f: model.Fit) -> tuple:
    """(log lambda, ln k, logit pi or None) of every item-store day."""
    p = model.Problem(s.data, s.mask(), s.spec.zero_inflated, "department" in f.at, None if "elasticity" in f.at else f.elasticity)
    return p.linear(f.theta), f.theta[f.at["log_k"]], f.theta[f.at["logit_pi"]] if "logit_pi" in f.at else None


def score_candidate(panel: Panel, cal: Calendar, dept: str, spec: model.Spec, last_fit_day: int) -> dict:
    """5.3 items 3 to 5: fitted on days 1 to last_fit_day; the log probability of the later days, at the estimates."""
    s = Sample(panel, cal, dept, spec, last_fit_day)
    f, hold = make_fit(s, s.mask(), "the selection fit"), s.holdout()
    ll = model.log_probability(s.data.y, *predict(s, f))
    return {"days": int(hold.sum()), "sum": float(ll[hold].sum()), "fit": f, "items": s.items, "told": told(s, f), **elasticities(f)}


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


def told(s: Sample, f: model.Fit) -> dict:
    """What is said of every fit: how it converged, omega at its floor, what the data say little about (E2) and the
    columns on no fitted day (E8)."""
    e = estimates(s, f)
    named = {f"{part} {x['item']} {x['store']}": v for x in e["item_stores"] for part, v in x.items() if isinstance(v, list)}
    named |= e["effects"] | {"reference price": e["reference"]} | {f"elasticity {i}": v for i, v in e.get("elasticity", {}).items()}
    named |= {"department elasticity": e["department"]} if "department" in e else {}
    return {"half_decrement": f.half_decrement, "spread_moved": f.spread_moved, "iterations": f.iterations, "omega": f.omega,
            "omega_at_floor": f.omega == model.OMEGA_MIN, "columns_on_no_fitted_day": f.unused,
            "standard_error_above_5": [k for k, (_, se) in named.items() if se > WIDE_SE and k not in f.unused]}


def window_levels(s: Sample, f: model.Fit, windows) -> list[dict]:
    """E3, for each window: the item-stores' list prices, and their log levels at its middle at those prices, with
    standard errors and, by store, the mean correlation between two items' level estimates."""
    out = []
    for w in windows:
        price = s.reference[:, w["first_day"] - 1]
        level, cov = model.level_at(f, (w["first_day"] + MIDDLE - s.mid) / 365.25, np.log(price / s.reference[:, s.mid - 1]))
        se, n, k = np.sqrt(np.diag(cov)), len(s.items), len(s.stores)
        corr = cov / np.outer(se, se)
        mean = [(corr[j::k, j::k].sum() - n) / (n * (n - 1)) if n > 1 else None for j in range(k)]
        out.append({"list_price_cents": price, "level": level, "se": se, "mean_pairwise": mean})
    return out


def refit(panel: Panel, cal: Calendar, windows, spec: model.Spec, last: int, kind: str, dept: str, elasticity=None) -> dict:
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
    e["window_levels"] = [{"item": i, "store": t, "levels": [[w["level"][j], w["se"][j]] for w in levels]} for j, (i, t) in enumerate(s.names())]
    columns = s.data.columns
    effects = f.theta[f.at["effects"]]
    out = {"items": s.items, "estimates": e, "told": told(s, f), "levels": levels,
           "listed": s.by_item(listed), "suspect": s.by_item(s.suspect), "outside_span": s.by_item(listed & ~s.suspect & ~s.inside), "fitted": n,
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
def holdout_sums(panel: Panel, cal: Calendar, dept: str, spec: model.Spec, last_fit_day: int) -> dict:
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
    return out | {"floored": low.sum(), "floored_days": on[low].sum(), "at_k_hat": score(log_k), "at_k_min": score(np.full(len(log_k), math.log(K_MIN)))}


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
    return checks, {"item_stores": total("floored"), "days": days, "score_at_k_min": total("at_k_min") / days if days else None,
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
    """SKUs by shelf-life class and source."""
    out = {c: dict.fromkeys(SOURCES, 0) for c in CLASSES}
    for c, source in zip(classes, sources, strict=True):
        out[c][source] = out[c].get(source, 0) + 1
    return out


def by_dept(depts, parts, key) -> dict:
    return dict(zip(depts, (p[key] for p in parts), strict=True))


@dataclass
class Choice:
    """The items that protocol 3.4 picks, in SKU position order, with their weekly prices at every store but the reserve."""
    items: list[str]
    depts: list[str]
    groups: list[int]        # volume groups, 1 to 5
    mu_bar: list[float]      # P22
    stores: list[str]        # of the two arrays: the train-and-dev stores, then the test stores
    cents: np.ndarray        # items x stores x weeks of the calendar
    reference: np.ndarray
    counts: dict


def choose(files: m5.Files, split: dict, win: dict) -> Choice:
    """Prices are read for every store but the reserve, sales for the train windows of the train-and-dev stores only."""
    first, last = win["train"][0][0], win["train"][-1][1]
    foods, stores = {item: dept for item, dept, cat, *_ in files.series if cat == "FOODS"}, split["train_dev"] + split["test"]
    cents = files.prices(foods, stores)
    whole = m5.listed_throughout(cents > 0, files.week_of_day, first, files.T)
    listed = [i for i, w in zip(foods, whole, strict=True) if w]
    y = files.sales(listed, split["train_dev"], last, "SKU rule and P22")[:, :, first - 1:]  # each of these days is a listed day
    groups = m5.choose_items(listed, dict(zip(listed, y.sum(axis=(1, 2)), strict=True)), dict(zip(listed, (y > 0).mean(axis=(1, 2)), strict=True)))
    items = list(groups)
    cents = cents[[list(foods).index(i) for i in items]]
    return Choice(items, [foods[i] for i in items], list(groups.values()), [float(y[listed.index(i)].mean()) for i in items], stores,
                  cents, rules.reference_price(cents), {"foods": len(foods), "listed_throughout": len(listed), "chosen": len(items), "shortfall": m5.N_ITEMS - len(items)})


def panel_of(files: m5.Files, c: Choice, stores: list[str], last: int, why: str) -> Panel:
    j, week = [c.stores.index(s) for s in stores], files.week_of_day[:last]
    return Panel(c.items, c.depts, stores, [files.states[s] for s in stores], files.sales(c.items, stores, last, why),
                 c.cents[:, j][:, :, week], c.reference[:, j][:, :, week])


def compare(go, panel: Panel, cal: Calendar, depts, last_fit_day: int, classes, bands) -> list[dict]:
    """The 24 candidates: scores, parameters, sources, and what is said of each fit. A row per candidate."""
    specs, rows = model.candidates(), []
    got = go(partial(score_candidate, panel, cal, last_fit_day=last_fit_day), depts * len(specs), [c for c in specs for _ in depts])
    for spec in specs:
        parts = [next(got) for _ in depts]
        days = sum(p["days"] for p in parts)
        rows.append({"spec": asdict(spec), "score": sum(p["sum"] for p in parts) / days, "holdout_days": days,
                     "parameters": sum(p["fit"].n_parameters for p in parts), "fits": by_dept(depts, parts, "told"),
                     "source_counts": count_sources(classes, sources(panel.items, parts, bands))})
    return rows


def sources(items, parts, bands) -> list[str]:
    return [rules.source_of(b, s, g)["source"] for b, s, g in zip(joined(items, parts, "beta"), joined(items, parts, "s"), bands, strict=True)]


def price_reports(files: m5.Files, c: Choice, n_stores: int, win: dict) -> dict:
    """By department, on the train-and-dev stores: P19 and P20 and what they allow (E6), from the train windows' days;
    and the share of days off the reference price in two parts (E1), to the last dev day."""
    cents, reference = c.cents[:, :n_stores], c.reference[:, :n_stores]
    train = files.week_of_day[win["train"][0][0] - 1:win["train"][-1][1]]
    h = rules.hundredths(cents, reference)[:, :, train].reshape(len(c.items), -1)
    days = np.bincount(files.week_of_day[:win["last_dev_day"]])  # days of each week that lie before the end
    cents, reference = cents[:, :, :len(days)], reference[:, :, :len(days)]
    lasting, other = rules.off_reference(cents, reference)
    out = {}
    for dept in sorted(set(c.depts)):
        mine = np.array(c.depts) == dept
        lo, hi = rules.price_bounds(h[mine][h[mine] > 0])
        a, b = rules.price_range(lo, hi)
        listed = ((cents[mine] > 0) * days).sum()
        out[dept] = {"m_lo": lo, "m_hi": hi, "price_range": [a, b], "allowed_multipliers": (GRID_PCT[a:b + 1] / 100).tolist(),
                     "items_at_or_beyond": {"m_lo": sum(((x > 0) & (x <= lo)).any() for x in h[mine]), "m_hi": sum((x >= hi).any() for x in h[mine])},
                     "share_off_reference": {"lasting": (lasting[mine] * days).sum() / listed, "other": (other[mine] * days).sum() / listed}}
    return out


def as_factors(end: dict) -> dict:
    """An envelope's widths, which are logs, as factors on the nominal value: up >= 1 >= down."""
    return {side: {k: None if end[side][k] is None else math.exp(sign * end[side][k]) for k in ("median", "p80", "max")} for side, sign in (("up", 1), ("down", -1))}


def level_envelope(fits: dict, dev: int) -> dict:
    """E4: over the item-stores, at the middle of the dev window. Levels are logs, so a difference is a log ratio."""
    of = lambda kind, key: np.concatenate([p["levels"][dev][key] for p in fits[kind]])
    level = of("primary", "level")
    return as_factors(rules.envelope(of("primary", "se"), [of(kind, "level") - level for kind in KINDS[1:]]))


def sku_records(c: Choice, fits: dict, classes, bands) -> tuple[list[dict], list[dict], dict]:
    """(the parameter file's SKUs, the report's SKUs, the elasticity envelope)."""
    first = {key: joined(c.items, fits["primary"], key) for key in ("beta", "s", "loading", "own_weight", "s_clustered", "outside_span", "lift_above_cap", "moved", "sd_log_price_ratio")}
    beta_d = {i: p["beta_d"] for p in fits["primary"] for i in p["items"]}
    kept, own = joined(c.items, fits["keeps_suspect_days"], "beta"), joined(c.items, fits["unpooled"], "beta")
    own = [b if moved else math.nan for b, moved in zip(own, first["moved"], strict=True)]  # E4: judged from the prices
    alternatives = [rules.log_ratio_to(x, np.array(first["beta"])) for x in (kept, own, [beta_d[i] for i in c.items])]
    width = rules.envelope(first["s"], alternatives)
    mass = rules.truncated_mass(first["s"], rules.LIMITS["elasticity"])
    skus, report = [], []
    for k, i in enumerate(c.items):
        x = {key: v[k] for key, v in first.items()}
        head = {"item": i, "dept": c.depts[k], "shelf_class": classes[k]}
        skus.append({**head, "volume_group": c.groups[k], "beta_tilde": x["beta"], "s": x["s"], "loading": x["loading"],
                     **rules.source_of(x["beta"], x["s"], bands[k]), "mu_bar": c.mu_bar[k]})
        report.append({**head, "source": skus[-1]["source"], "beta_tilde": x["beta"], "s": x["s"], "s_clustered": x["s_clustered"], "loading": x["loading"],
                       "truncated_mass": mass[k], "beta_keeps_suspect_days": kept[k], "beta_own_item": None if math.isnan(own[k]) else own[k], "beta_department": beta_d[i],
                       "envelope": {"up": math.exp(width["up"]["each"][k]), "down": math.exp(-width["down"]["each"][k])},
                       "own_weight": x["own_weight"], "rests_on": "own" if x["own_weight"] >= 0.5 else "department",
                       "fitted_days_off_reference": x["moved"], "sd_log_price_ratio": x["sd_log_price_ratio"],
                       "days_set_aside_by_price": x["outside_span"], "days_with_a_lift_above_8": x["lift_above_cap"]})
    drawn = [k for k, x in enumerate(skus) if x["source"] in ("data", "weak")]
    ends = as_factors(rules.envelope(np.array(first["s"])[drawn], [a[drawn] for a in alternatives]))
    label = {} if drawn else {"label": "no statistical calibration envelope: no SKU's elasticity is drawn"}
    return skus, report, {"drawn_skus": len(drawn), **ends, **label}


def item_stores(panel: Panel, parts) -> list[dict]:
    """The parameter file's item-stores, in the items' order and then the stores'."""
    out = {}
    for p in parts:
        for j, (i, k) in enumerate((i, k) for i in p["items"] for k in range(len(panel.stores))):
            out[i, k] = {"item": i, "store": panel.stores[k], "state": panel.states[k], "trend": p["trend"][j], "k_hat": p["k_hat"][j], "k": max(p["k_hat"][j], K_MIN),
                         "zero_share": p["zero_share"][j], **{name: [w[key][j] for w in p["levels"]] for name, key in
                                                              (("list_price_cents", "list_price_cents"), ("level", "level"), ("level_se", "se"))}}
    return [out[i, k] for i in panel.items for k in range(len(panel.stores))]


def level_correlation(panel: Panel, depts, parts) -> dict:
    """E3: the mean correlation between two items' level estimates, by store and department, for each window."""
    rows = [{"dept": d, "store": s, "mean_pairwise": [w["mean_pairwise"][k] for w in p["levels"]]} for d, p in zip(depts, parts, strict=True) for k, s in enumerate(panel.stores)]
    return {"by_store_and_department": rows, "largest": max((v for r in rows for v in r["mean_pairwise"] if v is not None), default=None)}


def day_counts(items, classes, parts) -> dict:
    """How the listed days divide: suspect, then set aside for their price, then fitted (5.3 item 6; E5)."""
    keys = ("listed", "suspect", "outside_span", "fitted")
    value = {k: joined(items, parts, k) for k in keys}
    out = {k: sum(value[k]) for k in keys}
    by_class = {c: {k: sum(v for v, x in zip(value[k], classes, strict=True) if x == c) for k in keys} for c in CLASSES}
    return {**out, "suspect_share": out["suspect"] / out["listed"], "by_class": {c: {**v, "suspect_share": v["suspect"] / v["listed"] if v["listed"] else None} for c, v in by_class.items()},
            "item_stores_with_no_sale": sum(p["no_sale"] for p in parts)}


def deep_report(items, parts) -> dict:
    """E11: by range, how many items have enough such days, their median lift, and the largest."""
    out = {}
    for name in DEEP:
        each = [{key: p["deep"][name][key][k] for key in ("days", "units", "expected")} | {"item": i} for p in parts for k, i in enumerate(p["items"])]
        lifts = sorted(({"item": x["item"], "lift": x["units"] / x["expected"], "days": x["days"], "units_expected": x["expected"]} for x in each if x["days"] >= DEEP_DAYS), key=lambda x: x["lift"])
        out[name] = {"items": len(lifts), "median_lift": float(np.median([x["lift"] for x in lifts])) if lifts else None, "largest": lifts[-1] if lifts else None}
        if not lifts:
            out[name]["says"] = "the data hold no comparison"
    return out


def run(folder, params_path, out, simulated: bool, jobs: int) -> None:
    started, folder, out = time.perf_counter(), Path(folder), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    operating = json.loads(Path(params_path).read_text())
    files = m5.Files(folder, simulated)
    split, win = m5.split_stores(files.states), m5.windows(files.T)
    c = choose(files, split, win)
    stores, last_dev = split["train_dev"], win["last_dev_day"]
    ours = panel_of(files, c, stores, last_dev, "chain-wide quantities; train and dev worlds")
    theirs = panel_of(files, c, split["test"], files.T, "test and shift worlds")
    cal = Calendar(files.dates, files.events, files.snap, files.week_of_day)
    depts, classes = sorted(set(c.depts)), rules.shelf_classes(c.items)
    bands = [rules.band_of(x, operating["classification_band"]) for x in classes]
    window = lambda split_name, spans: [{"split": split_name, "first_day": a, "last_day": b, "start_date": str(files.dates[a - 1])} for a, b in spans]
    windows, test_windows = window("train", win["train"]) + window("dev", [win["dev"]]), window("test", win["test"])
    seconds = {"reading": time.perf_counter() - started}

    with workers(jobs) as go:
        rows = compare(go, ours, cal, depts, win["last_fit_day"], classes, bands)
        chosen = select(rows)
        spec = model.Spec(**chosen["spec"])
        checks, floored = holdout_checks(list(go(partial(holdout_sums, ours, cal, spec=spec, last_fit_day=win["last_fit_day"]), depts)))
        seconds["candidates"] = time.perf_counter() - started - seconds["reading"]
        got = go(partial(refit, ours, cal, windows, spec, last_dev), [k for k in KINDS for _ in depts], depts * len(KINDS))
        fits = {kind: [next(got) for _ in depts] for kind in KINDS}
        tests = list(go(partial(refit, theirs, cal, test_windows, spec, files.T, "test stores"), depts, [p["beta"] for p in fits["primary"]]))
        seconds["refits"] = time.perf_counter() - started - sum(seconds.values())
    memory, cpu = usage()  # once the workers have ended, and before git is called

    skus, sku_report, envelope = sku_records(c, fits, classes, bands)
    levels, prices = level_envelope(fits, len(windows) - 1), price_reports(files, c, len(stores), win)
    counts = {kind: count_sources(classes, sources(c.items, fits[kind], bands)) for kind in KINDS}
    counts["unpooled"] = count_sources(classes, [s if x["beta_own_item"] is not None else "no_estimate" for s, x in zip(sources(c.items, fits["unpooled"], bands), sku_report, strict=True)])
    not_data = {name: 1 - sum(counts["primary"][k]["data"] for k in part) / n if (n := sum(classes.count(k) for k in part)) else None for name, part in SHARES.items()}
    listed_only = sum(x != "non_perishable" and prices[d]["price_range"][0] == LIST for x, d in zip(classes, c.depts, strict=True))
    perishable = sum(x != "non_perishable" for x in classes)
    data_origin = "simulated" if simulated else "public-real"
    fitted = {"specification": asdict(spec), "windows": windows, "skus": skus,
              "departments": [{"dept": d, "beta_d": p["beta_d"], "s_d": p["s_d"], **{k: prices[d][k] for k in ("m_lo", "m_hi", "price_range")}, "effects": p["effects"]}
                              for d, p in zip(depts, fits["primary"], strict=True)],
              "item_stores": item_stores(ours, fits["primary"]),
              "envelope": {"elasticity": {"drawn_skus": envelope["drawn_skus"], "up": envelope["up"]["median"], "down": envelope["down"]["median"]},
                           "level": {"up": levels["up"]["median"], "down": levels["down"]["median"]}},
              "inputs": input_rows(split, win, files.T)}
    test_stores = {"data_origin": data_origin, "specification": asdict(spec), "windows": test_windows,
                   "departments": [{"dept": d, "effects": p["effects"]} for d, p in zip(depts, tests, strict=True)], "item_stores": item_stores(theirs, tests),
                   "inputs": [{"quantity": "item-store quantities and department effects of test and shift worlds", "table": t, "stores": split["test"], "first_day": 1, "last_day": files.T}
                              for t in ("sales", "prices")],
                   "report": {"estimates": by_dept(depts, tests, "estimates"), "fits": by_dept(depts, tests, "told"), "days": day_counts(c.items, classes, tests),
                              "level_correlation": level_correlation(theirs, depts, tests)}}
    low = {name: {"item_stores": len(t["item_stores"]), "floored": sum(x["k_hat"] < K_MIN for x in t["item_stores"])} for name, t in (("train_and_dev", fitted), ("test", test_stores))}
    result = {
        "metrics": {"skus": len(c.items), "data_skus": sum(x["source"] == "data" for x in skus), "drawn_skus": envelope["drawn_skus"], "selected_score": chosen["score"]},
        "data_origin": data_origin,
        "code": code_version(), "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "inputs": {"folder": shown(folder), "sha256": {f.name: sha256(f) for f in [*sorted(folder.iterdir()), Path(params_path)] if f.is_file()},
                   "counts": files.counts, "sales_reads": files.reads, "prices_not_in_whole_cents": files.not_whole_cents},
        "stores": split, "windows": windows + test_windows, "items": c.counts,
        "classification_band": operating["classification_band"], "criterion": CRITERION,
        "candidates": [{k: v for k, v in r.items() if k != "source_counts"} for r in rows],
        "selected": {k: chosen[k] for k in ("spec", "score", "parameters")}, "holdout_checks": checks,
        "fits": {kind: by_dept(depts, fits[kind], "told") for kind in KINDS}, "days": day_counts(c.items, classes, fits["primary"]),
        "source_counts": {"candidates": [r["source_counts"] for r in rows], **counts}, "not_data_share": not_data,
        "data_skus": {"count": sum(x["source"] == "data" for x in skus), "rest_on_the_department": sum(x["source"] == "data" and x["rests_on"] == "department" for x in sku_report)},
        "items_with_no_own_estimate": sum(x["beta_own_item"] is None for x in sku_report), "loadings_floored_at_0": sum(p["loadings_floored"] for p in fits["primary"]),
        "skus": sku_report, "envelope": {"elasticity": envelope, "level": levels},
        "departments": [{"dept": d, "items": len(p["items"]), "beta_d": p["beta_d"], "s_d": p["s_d"], "omega": p["omega"],
                         "reference_effect": {kind: {"rho": f["estimates"]["reference"][0], "se": f["estimates"]["reference"][1], "beta_d": f.get("beta_d")}
                                              for kind in KINDS for f in [fits[kind][k]]}, **{key: v for key, v in prices[d].items() if key != "price_range"}}
                        for k, (d, p) in enumerate(zip(depts, fits["primary"], strict=True))],
        "level_correlation": level_correlation(ours, depts, fits["primary"]), "deep_discounts": deep_report(c.items, fits["primary"]),
        "perishables_without_a_markdown": {"skus": listed_only, "perishable_skus": perishable}, "dispersion_floor": {**low, "holdout": floored},
        "questions_for_hari": {"sources": max(v for v in not_data.values() if v is not None) > 0.5,
                               "dispersion": low["train_and_dev"]["floored"] > 0.05 * low["train_and_dev"]["item_stores"], "markdowns": listed_only > perishable / 2},
        "jobs": jobs, "seconds": {**seconds, "total": time.perf_counter() - started, "cpu": cpu}, "memory_bytes": memory}
    file = {**operating, "file": "The parameter file T2.4's code wrote: the operating parameters as they were, the DATA rows' sources, and the fitted values (format: analysis/calibration/fit.py)",
            "status": f"written by {CODE}/fit.py in run {os.environ.get('HARNESS_RUN_ID', 'none')}", "data_origin": data_origin, "fitted": fitted,
            "parameters": [_with_source(row, folder) for row in operating["parameters"]]}
    for name, content in (("result", result), ("parameters", file), ("test_store_parameters", test_stores), ("estimates", {kind: by_dept(depts, fits[kind], "estimates") for kind in KINDS})):
        (out / f"{name}.json").write_text(json.dumps(content, indent=1, allow_nan=False, default=plain) + "\n")


def input_rows(split: dict, win: dict, T: int) -> list[dict]:
    """The rows behind the parameter file, for protocol 3.5's split test. A reference price reads the R_ref weeks before its day."""
    first, last, back = win["train"][0][0], win["train"][-1][1], 7 * m5.R_REF
    ours, all_but_reserve = split["train_dev"], split["train_dev"] + split["test"]
    rows = [("SKU rule: listed throughout", "prices", all_but_reserve, first - back, T),
            ("SKU rule: sold often enough, and the volume groups", "sales", ours, first, last),
            ("P22, mean daily sales", "sales", ours, first, last),
            ("P19 and P20, the price bounds", "prices", ours, first - back, last),
            *(("elasticities, department effects, and levels, trends and dispersions of train and dev worlds", t, ours, 1, win["last_dev_day"]) for t in ("sales", "prices"))]
    return [dict(zip(("quantity", "table", "stores", "first_day", "last_day"), r, strict=True)) for r in rows]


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


def code_version() -> dict:
    """The hash that ./h freeze would give this folder, and the commit it was run from."""
    h, files = hashlib.sha256(), sorted(f for f in (ROOT / CODE).rglob("*") if f.is_file() and "__pycache__" not in f.parts)
    for f in files:
        h.update(f"{f.relative_to(ROOT).as_posix()}\0{sha256(f)}\n".encode())
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    return {"path": CODE, "tree": h.hexdigest(), "files": len(files), "commit": git("rev-parse", "HEAD"), "uncommitted_changes": bool(git("status", "--porcelain", "--", CODE))}


def usage() -> tuple[dict, float]:
    """(the largest resident size of this process and of any one worker that has ended, in bytes; CPU seconds of all)."""
    unit = 1 if sys.platform == "darwin" else 1024
    main, workers = (resource.getrusage(who) for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN))
    return {"main_process": main.ru_maxrss * unit, "largest_worker": workers.ru_maxrss * unit}, sum(x.ru_utime + x.ru_stime for x in (main, workers))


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
