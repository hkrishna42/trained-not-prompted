"""Resolved worlds (D-0109): validation, the seal (env_spec 14.7), book and true values (section 12).

load_world raises ValueError for a malformed world or one that exceeds its shapes (section 4), and
PermissionError when the seal refuses it. The World it returns keeps book values, which the observation
may show, apart from true values, which only the dynamics read.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np

from storegym.assign import DEFAULTS

# The seal reads the run's declaration once, when storegym is imported (D-0110 (8); protocol 4.1). A
# process that changes these variables afterwards neither opens the seal nor closes it.
_RUN_KIND = os.environ.get("HARNESS_RUN_KIND") or None
_DECLARED = os.environ.get("HARNESS_WORLDS") or None

GRID = (0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20)  # P06, the only grid any world may use (D-0139)
GRID_PCT = np.array([50, 60, 70, 80, 90, 100, 110, 120], dtype=np.int64)  # 100 M_j, exact integers
LIST = 5                                                 # index of list price, always allowed (section 6)
K_MIN = 0.01  # 5.1 (D-0157): the dispersion floor, a design value for computation; below it a draw may not finish
FAMILIES = ("train", "dev", "test", "shift", "variant", "small")
SOURCES = ("data", "weak", "edge_inelastic", "edge_elastic", "wrong_sign")
EDGE = ("edge_inelastic", "edge_elastic", "wrong_sign")
SHIFT_OK = {"s_b": lambda v: v > 0, "s_D": lambda v: v > -1, "d_L": lambda v: v == int(v),
            "f_S": lambda v: v > 0, "s_c": lambda v: v > -1}
# Variants (12.1): the book field each moves, and the parameter's closed range (15.3). P42's value is the
# perishable pack_min: range-checked and recorded only, its packs resolved by T2.6 (D-0110 (7)).
VARIANTS = {"P31": ("holding_rate", 0.10, 0.40), "P32": ("order_fee", 0.0, 1.00),
            "P45": ("disposal_rate", 0.0, 0.10), "P42": (None, 1, 12)}


def declared() -> str:
    """The run's HARNESS_WORLDS as read at import, or "none" (14.3)."""
    return _DECLARED or "none"


def _seal(family: str) -> None:
    """14.7's table. A non-official run that declares test or shift matches no row, so it gets nothing."""
    d, official = _DECLARED, _RUN_KIND == "official"
    if d in (None, "train", "dev"):
        ok = family in ("train", "dev", "small")
    elif d == "test":
        ok = official and family == "test"
    elif d == "shift":
        ok = official and family in ("shift", "variant")
    else:
        ok = False
    if not ok:
        raise PermissionError(f"the seal refuses a {family!r} world to a run that declared worlds "
                              f"{d or 'none'!r} with kind {_RUN_KIND or 'none'!r} (env_spec 14.7)")


def _need(ok, msg: str) -> None:
    if not ok:
        raise ValueError(f"world: {msg}")


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def grid_cents(cents) -> np.ndarray:
    """Section 6 (D-0138): grid prices in whole cents, floor((P m_j + 50) / 100), a half cent rounding up.
    `cents` holds list prices in whole cents (P = 100 p_ref); the result has one more axis, of length 8."""
    return (np.asarray(cents, dtype=np.int64)[..., None] * GRID_PCT + 50) // 100


@dataclass(frozen=True)
class World:
    raw: dict                # the validated input: identity, shift and variants go to the record
    book: SimpleNamespace    # what the observation may show
    true: SimpleNamespace    # what the dynamics read; never passed to the observation


def load_world(world) -> World:
    try:
        w = json.loads(json.dumps(world, allow_nan=False))  # a private copy, and D-0109's JSON-native contract
    except (TypeError, ValueError) as e:
        raise ValueError(f"world: not JSON-native ({e})") from None
    _need(isinstance(w, dict) and w.get("family") in FAMILIES, f"family must be one of {FAMILIES}")
    family = w["family"]
    _seal(family)

    def num(key, lo=-math.inf, hi=math.inf, integer=False):
        x = w.get(key)
        _need(_is_num(x) and lo <= x <= hi and (not integer or x == int(x)), f"{key} must be a number in [{lo}, {hi}]")
        return int(x) if integer else float(x)

    N, T, W, H, F = (num(k, 1, integer=True) for k in ("N", "T", "W", "H", "F"))
    A, P = num("age_bins", 2, integer=True), num("pipeline_bins", 1, integer=True)
    n_dept, K_s = num("n_dept", 1, integer=True), num("season_k", 0, 2, integer=True)
    q_max, j_init, n_min = num("q_max", 1, integer=True), num("j_init", 0, integer=True), num("n_min", 1, integer=True)
    _need(H <= W, "H must be at most W (P04)")
    key = w.get("world_key")
    _need(isinstance(key, int) and not isinstance(key, bool) and key >= 0, "world_key must be a non-negative integer (13)")
    _need(isinstance(w.get("world_id"), str) and (w.get("base_world_id") is None or isinstance(w["base_world_id"], str)),
          "world_id must be a string and base_world_id a string or null")
    grid = w.get("price_grid")
    _need(isinstance(grid, list) and all(_is_num(x) for x in grid) and [float(x) for x in grid] == list(GRID),
          "price_grid must be P06's grid in P06's order; no world varies it (section 6, D-0139)")
    _need(w.get("pricing_regime") in ("free", "constrained"), "pricing_regime must be free or constrained (P47)")
    try:
        start = dt.date.fromisoformat(w["start_date"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("world: start_date must be an ISO date") from None
    s = w.get("skus")
    _need(isinstance(s, dict), "skus must map each per-SKU field to a list in position order")

    def sku(name, shape=(N,), lo=-math.inf, hi=math.inf, integer=False):
        try:
            a = np.asarray(s[name], dtype=np.float64)
        except (KeyError, TypeError, ValueError):
            raise ValueError(f"world: skus.{name} is missing or not numeric") from None
        _need(a.shape == shape and np.all(np.isfinite(a)) and np.all((a >= lo) & (a <= hi))
              and (not integer or np.all(a == np.rint(a))), f"skus.{name} must have shape {shape}, values in [{lo}, {hi}]")
        return a.astype(np.int64) if integer else a

    def whole_cents(name):
        a = sku(name, lo=0.01)
        cents = np.rint(a * 100)
        _need(np.all(np.abs(a * 100 - cents) < 1e-6), f"skus.{name} must be whole cents (section 16 item 18)")
        return cents.astype(np.int64)

    dept = sku("dept", lo=0, hi=n_dept - 1, integer=True)
    p_cents, c_cents = whole_cents("list_price"), whole_cents("unit_cost")
    pack = sku("case_pack", lo=1, integer=True)
    L_book, S_book = sku("lead_time", lo=1, integer=True), sku("shelf_life", lo=0, integer=True)
    pr = sku("price_range", (N, 2), 0, len(GRID) - 1, integer=True)
    _need(np.all((pr[:, 0] <= LIST) & (LIST <= pr[:, 1])), "every price range must hold list, index 5 (section 6)")
    log_base = sku("log_base", (W + T, N))
    beta, k = sku("elasticity", hi=0.0), sku("dispersion", lo=K_MIN)
    pi, draw_r = sku("zero_share", lo=0.0, hi=1 - 1e-12), sku("draw_r", lo=1e-12)
    source = s.get("source")
    _need(isinstance(source, list) and len(source) == N and all(x in SOURCES for x in source),
          f"skus.source must give each SKU one of {SOURCES} (5.2)")
    _need(all(r == 1.0 for x, r in zip(source, draw_r, strict=True) if x in EDGE),
          "edge and wrong-sign SKUs have r = 1 in every world (5.2 step 4)")
    cal = w.get("calendar") if isinstance(w.get("calendar"), dict) else {}
    try:
        events = np.asarray(cal.get("events"), dtype=np.float64)
        snap = np.asarray(cal.get("snap"), dtype=np.float64)
    except (TypeError, ValueError):
        raise ValueError("world: calendar.events and calendar.snap must be numeric") from None
    _need(events.ndim == 2 and events.shape[0] == T + F and snap.shape == (T + F,)
          and np.isin(events, (0, 1)).all() and np.isin(snap, (0, 1)).all(),
          "calendar must hold T+F rows of 0/1, row r for day r (sections 9, 10)")

    shift, variants = w.get("shift"), w.get("variants")
    fac = val = None
    if shift is not None:
        _need(isinstance(shift, dict) and set(shift) == {"factor", "value"} and shift["factor"] in SHIFT_OK
              and _is_num(shift["value"]) and SHIFT_OK[shift["factor"]](shift["value"]),
              f"shift must be null or a valid {{factor, value}} with factor in {sorted(SHIFT_OK)} (section 12)")
        fac, val = shift["factor"], float(shift["value"])
    _need(isinstance(variants, list) and len(variants) <= 1, "variants must be a list of at most one variant (12.1)")
    _need(not (variants and shift), "a variant cannot be combined with a shift (12.1)")
    # Sections 12, 12.1 and 14.7: a shifted test world is a shift world and a variant on a test base is a
    # variant world, so the family the seal reads always says what the world is.
    _need(family != "test" or not (shift or variants), "a test world carries no shift or variant; use family shift or variant")
    _need(family != "shift" or shift, "a shift world carries a shift factor (section 12)")
    _need(family != "variant" or variants, "a variant world carries one variant (12.1)")
    terms = {name: num(name, 0) for name in ("holding_rate", "order_fee", "disposal_rate")}
    for v in variants:
        _need(isinstance(v, dict) and set(v) == {"param", "value"} and v["param"] in VARIANTS,
              f"a variant is {{param, value}} with param one of {sorted(VARIANTS)} (12.1)")
        name, lo, hi = VARIANTS[v["param"]]
        x = v["value"]
        _need(_is_num(x) and lo <= x <= hi, f"variant {v['param']} must lie in [{lo}, {hi}] (15.3, 12.1)")
        if name:
            terms[name] = float(x)  # 12.1: book and true both take the value
        else:
            _need(x in DEFAULTS["case_pack_grid"], "P42's value must be a case-pack grid value (P33, P42)")

    # Section 12: true values. Book values never move.
    perish = S_book > 0
    S = np.where(perish, np.maximum(1, np.floor(S_book / val + 0.5)), 0).astype(np.int64) if fac == "f_S" else S_book
    L = L_book + (int(val) if fac == "d_L" else 0)
    _need(L.min() >= 1, "true lead times must be at least 1 day (section 12)")
    _need(np.all(S[perish] <= A - 1), f"a true shelf life exceeds the age bins: S_true <= A - 1 = {A - 1} (section 4)")
    _need(L.max() <= P - 1, f"a true lead time exceeds the pipeline bins: L_true <= P - 1 = {P - 1} (section 4)")
    J = np.where(perish, np.minimum(j_init, S - 1), j_init)  # section 8 step 4
    _need(W >= max(int(L.max()), int(J.max())), "W must cover the longest true lead time and J_init (section 8)")
    cost = c_cents / 100.0
    # shortcut: L14, the unit cost is constant within an episode (no volume discounts, supplier promotions
    # or price changes); matters for any policy that would time purchases
    c = cost * (1 + val) if fac == "s_c" else cost
    lam_scale = 1.0 + (val if fac == "s_D" else 0.0)

    book = SimpleNamespace(N=N, T=T, W=W, H=H, F=F, A=A, P=P, E=events.shape[1], n_dept=n_dept, K_s=K_s,
                           start=start, q_max=q_max, regime=w["pricing_regime"], events=events, snap=snap,
                           dept=dept, p_ref=p_cents / 100.0, cost=cost, pack=pack, lead=L_book, shelf=S_book,
                           lo=pr[:, 0], hi=pr[:, 1], cents=grid_cents(p_cents), **terms)
    true = SimpleNamespace(L=L, S=S, J=J, perish=perish, c=c, h=terms["holding_rate"] * c / 365.0,
                           beta=beta * (val if fac == "s_b" else 1.0), lam_scale=lam_scale,
                           log_mean=log_base + np.log(lam_scale), k=k, pi=pi, K=terms["order_fee"],
                           d=terms["disposal_rate"], pi_L=num("lost_sale_penalty", 0), v_T=num("terminal_value", 0, 1),
                           phi=num("picking_share", 0, 1), lambda_max=num("lambda_max", 1), d_cap=num("d_cap", 0),
                           n_min=n_min, j_init=j_init, pack=pack, source=list(source), draw_r=draw_r, key=key)
    return World(raw=w, book=book, true=true)
