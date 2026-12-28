"""Resolved worlds (D-0109): the rules each one keeps (check_world), the seal (env_spec 14.7), the one change that makes a
shift, variant or constrained-regime world of a base world (moved), and book and true values (section 12).

load_world raises PermissionError when the seal refuses a world, and otherwise check_world's ValueError for one that is
malformed or exceeds its shapes (section 4). The World it returns keeps book values, which the observation may show, apart
from true values, which only the dynamics read.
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
K_MAX = 1_000_000  # 5.1 (D-0309): its ceiling, also for computation; there a count is all but a Poisson one
FITTED = "fitted-M5"  # 14.7 (D-0308): the data_origin of a world whose parameters were fitted on M5's public data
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


def _refuse(world, field: str, rule: str):
    """The one form of an error (14.7). It gives neither the value nor the SKU's position, since T2.6 checks worlds that
    nobody may look at."""
    name = world.get("world_id") if isinstance(world, dict) else None
    raise ValueError(f"world {name if isinstance(name, str) else 'unnamed'}: {field}: {rule}") from None


def _as_json(world) -> str:
    try:
        return json.dumps(world, allow_nan=False)
    except (TypeError, ValueError):
        _refuse(world, "the world itself", "must be JSON-native, without NaN, infinity or NumPy values (D-0109)")


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _floats(x) -> np.ndarray:
    """x as an array, or one without entries if x holds something else than numbers. No rule accepts that one."""
    try:
        return np.asarray(x, dtype=np.float64)
    except (TypeError, ValueError):
        return np.empty(0)


def grid_cents(cents) -> np.ndarray:
    """Section 6 (D-0138): grid prices in whole cents, floor((P m_j + 50) / 100), a half cent rounding up.
    `cents` holds list prices in whole cents (P = 100 p_ref); the result has one more axis, of length 8."""
    return (np.asarray(cents, dtype=np.int64)[..., None] * GRID_PCT + 50) // 100


def true_shelf(shelf, f_S: float) -> np.ndarray:
    """Section 12: a perishable's book shelf life over f_S, to the nearest day with a half up, and at least 1 day. A
    non-perishable's 0 stays. Floats, since a small f_S gives a life that no integer holds."""
    shelf = np.asarray(shelf, dtype=np.float64)
    return np.where(shelf > 0, np.maximum(1.0, np.floor(shelf / f_S + 0.5)), 0.0)


def _sizes(w: dict) -> tuple:
    """(true lead times, true shelf lives, days of opening stock): section 12, and section 8 step 4. Floats, as above."""
    lead, shelf = (np.asarray(w["skus"][name], dtype=np.float64) for name in ("lead_time", "shelf_life"))
    shift = w.get("shift") or {"factor": None, "value": None}
    L = lead + (shift["value"] if shift["factor"] == "d_L" else 0)
    S = true_shelf(shelf, shift["value"]) if shift["factor"] == "f_S" else shelf
    return L, S, np.where(shelf > 0, np.minimum(w["j_init"], S - 1), w["j_init"])


def check_world(world) -> None:
    """Every rule of the loader but the seal's table, for a world of any family (env_spec 14.7). It returns nothing and
    leaves the world as it is. An error reads `world <world_id>: <field>: <rule>`."""
    def need(ok, field, rule):
        if not ok:
            _refuse(world, field, rule)

    _as_json(world)
    need(isinstance(world, dict), "the world itself", "must map each field to its value (env_spec 14.7)")
    w = world
    need(isinstance(w.get("world_id"), str), "world_id", "must be text (env_spec 13)")
    family = w.get("family")
    need(family in FAMILIES, "family", f"must be one of {', '.join(FAMILIES)} (env_spec 14.7)")
    need(family == "small" or _RUN_KIND in (None, "smoke") or w.get("data_origin") == FITTED, "data_origin",
         f'must be "{FITTED}" in every registered run but a smoke run (env_spec 14.7)')
    need(w.get("base_world_id") is None or isinstance(w["base_world_id"], str), "base_world_id", "must be text or null (env_spec 13)")
    need(type(w.get("world_key")) is int and w["world_key"] >= 0, "world_key", "must be a whole number of at least 0 (env_spec 13)")

    def num(name, section, lo, hi=math.inf, whole=False):
        x = w.get(name)
        need(_is_num(x) and lo <= x <= hi and (not whole or x == int(x)), name,
             f"must be a {'whole ' if whole else ''}number in [{lo}, {hi}] (env_spec {section})")
        return x

    N, T, W, H, F = (num(name, "15.2", 1, whole=True) for name in ("N", "T", "W", "H", "F"))
    A, P, n_dept = num("age_bins", "4", 2, whole=True), num("pipeline_bins", "4", 1, whole=True), num("n_dept", "10", 1, whole=True)
    need(H <= W, "H", "must be at most W (env_spec 15.2, P04)")
    num("season_k", "5.1", 0, 2, whole=True)
    num("lambda_max", "5.1", 1)
    num("q_max", "6", 1, whole=True)
    for name in ("holding_rate", "order_fee", "disposal_rate", "lost_sale_penalty"):
        num(name, "7", 0)
    num("terminal_value", "7", 0, 1)
    num("picking_share", "3", 0, 1)
    num("d_cap", "8", 0)
    num("n_min", "8", 1, whole=True)
    num("j_init", "8", 0, whole=True)
    need(w.get("price_grid") == list(GRID), "price_grid", "must be P06's grid in P06's order; no world varies it (env_spec 6, D-0139)")
    need(w.get("pricing_regime") in ("free", "constrained"), "pricing_regime", "must be free or constrained (env_spec 6)")
    try:
        dt.date.fromisoformat(w.get("start_date"))
    except (TypeError, ValueError):
        _refuse(world, "start_date", "must be an ISO date (env_spec 10)")

    s = w.get("skus")
    need(isinstance(s, dict), "skus", "must map each per-SKU field to a list in position order (env_spec 2)")
    shapes = {"N": (N,), "N x 2": (N, 2), "(W + T) x N": (W + T, N)}

    def sku(name, section, lo=-math.inf, hi=math.inf, whole=False, size="N"):
        a = _floats(s.get(name))
        need(a.shape == shapes[size] and np.all(np.isfinite(a)) and np.all((a >= lo) & (a <= hi)) and (not whole or np.all(a == np.rint(a))),
             f"skus.{name}", f"must hold {size} {'whole ' if whole else ''}numbers in [{lo}, {hi}] (env_spec {section})")
        return a

    need(np.all(sku("dept", "10", 0, whole=True) < n_dept), "skus.dept", "must lie below n_dept (env_spec 10)")
    cents = {}
    for name in ("list_price", "unit_cost"):
        a = sku(name, "16 item 18", 0.01) * 100
        cents[name] = np.rint(a)
        need(np.all(np.abs(a - cents[name]) < 1e-6), f"skus.{name}", "must be whole cents (env_spec 16 item 18)")
    need(np.all(cents["unit_cost"] <= cents["list_price"]), "skus.unit_cost", "must not lie above the SKU's list price (env_spec 0)")
    sku("case_pack", "15.3", 1, whole=True)
    sku("lead_time", "12", 1, whole=True)
    sku("shelf_life", "10", 0, whole=True)
    pr = sku("price_range", "6", 0, len(GRID) - 1, whole=True, size="N x 2")
    need(np.all((pr[:, 0] <= LIST) & (LIST <= pr[:, 1])), "skus.price_range", "must hold list, index 5, for each SKU (env_spec 6)")
    sku("log_base", "5.1", size="(W + T) x N")
    sku("elasticity", "5.2", hi=0)
    sku("dispersion", "5.1", K_MIN, K_MAX)
    sku("zero_share", "5.1", 0, 1 - 1e-12)
    draw_r, source = sku("draw_r", "5.2", 1e-12), s.get("source")
    need(isinstance(source, list) and len(source) == N and all(x in SOURCES for x in source), "skus.source",
         f"must give each SKU one of {', '.join(SOURCES)} (env_spec 5.2)")
    need(all(r == 1.0 for x, r in zip(source, draw_r, strict=True) if x in EDGE), "skus.draw_r",
         "must be 1 for an edge or wrong-sign SKU, in every world (env_spec 5.2 step 4)")
    calendar = w.get("calendar") if isinstance(w.get("calendar"), dict) else {}
    for name, dims in (("events", 2), ("snap", 1)):
        a = _floats(calendar.get(name))
        need(a.ndim == dims and len(a) == T + F and np.isin(a, (0, 1)).all(), f"calendar.{name}",
             "must hold T + F rows of 0/1, row r for day r (env_spec 9 and 10)")

    shift, variants = w.get("shift"), w.get("variants")
    need(shift is None or isinstance(shift, dict) and set(shift) == {"factor", "value"} and shift["factor"] in list(SHIFT_OK)
         and _is_num(shift["value"]) and SHIFT_OK[shift["factor"]](shift["value"]), "shift",
         "must be null, or a factor and its value: s_b or f_S above 0, s_D or s_c above -1, d_L in whole days (env_spec 12)")
    need(isinstance(variants, list) and len(variants) <= 1, "variants", "must be a list of at most one variant (env_spec 12.1)")
    need(not (variants and shift), "variants", "cannot be combined with a shift (env_spec 12.1)")
    # Sections 12, 12.1 and 14.7: a shifted test world is a shift world and a variant on a test base is a
    # variant world, so the family the seal reads always says what the world is.
    need(family != "test" or not (shift or variants), "family", "a test world carries no shift or variant; use family shift or variant (env_spec 14.7)")
    need(family != "shift" or shift, "family", "a shift world carries a shift factor (env_spec 12)")
    need(family != "variant" or variants, "family", "a variant world carries one variant (env_spec 12.1)")
    for v in variants:
        need(isinstance(v, dict) and set(v) == {"param", "value"} and v["param"] in list(VARIANTS), "variants",
             f"must be a param of {', '.join(VARIANTS)} and its value (env_spec 12.1)")
        _, lo, hi = VARIANTS[v["param"]]
        need(_is_num(v["value"]) and lo <= v["value"] <= hi, "variants", f"{v['param']} must lie in [{lo}, {hi}] (env_spec 12.1 and 15.3)")
        need(v["param"] != "P42" or v["value"] in DEFAULTS["case_pack_grid"], "variants", "P42 must be a case pack of P33's grid (env_spec 15.3)")

    L, S, J = _sizes(w)
    need(L.min() >= 1, "skus.lead_time", "every true lead time must be at least 1 day (env_spec 12)")
    need(L.max() <= P - 1, "skus.lead_time", "every true lead time must fit the pipeline bins, so at most P - 1 days (env_spec 4)")
    need(S.max() <= A - 1, "skus.shelf_life", "every true shelf life must fit the age bins, so at most A - 1 days (env_spec 4)")
    need(W >= max(L.max(), J.max()), "W", "must cover the longest true lead time and J_init (env_spec 8)")


@dataclass(frozen=True)
class World:
    raw: dict                # the validated input: identity, shift and variants go to the record
    book: SimpleNamespace    # what the observation may show
    true: SimpleNamespace    # what the dynamics read; never passed to the observation


def load_world(world) -> World:
    w = json.loads(_as_json(world))  # a private copy
    if isinstance(w, dict) and w.get("family") in FAMILIES:
        _seal(w["family"])  # before any rule: of a closed world this says only that it is closed
    check_world(w)

    # From here on nothing is checked: the values are those that check_world let through.
    s, shift = w["skus"], w.get("shift") or {"factor": None, "value": None}
    fac, val = shift["factor"], shift["value"]

    def real(name):
        return np.asarray(s[name], dtype=np.float64)

    def whole(name):
        return real(name).astype(np.int64)

    N, T, W, H, F, A, P = (int(w[name]) for name in ("N", "T", "W", "H", "F", "age_bins", "pipeline_bins"))
    pack, source, pr = whole("case_pack"), s["source"], whole("price_range")
    terms = {name: float(w[name]) for name in ("holding_rate", "order_fee", "disposal_rate")}
    for v in w["variants"]:
        if VARIANTS[v["param"]][0]:
            terms[VARIANTS[v["param"]][0]] = float(v["value"])  # 12.1: book and true both take the value

    # Section 12: true values. Book values never move.
    L, S, J = (x.astype(np.int64) for x in _sizes(w))
    p_cents = np.rint(real("list_price") * 100).astype(np.int64)
    cost = np.rint(real("unit_cost") * 100) / 100.0
    # shortcut: L14, the unit cost is constant within an episode (no volume discounts, supplier promotions
    # or price changes); matters for any policy that would time purchases
    c = cost * (1 + val) if fac == "s_c" else cost
    lam_scale = 1.0 + (val if fac == "s_D" else 0.0)
    events = np.asarray(w["calendar"]["events"], dtype=np.float64)

    book = SimpleNamespace(N=N, T=T, W=W, H=H, F=F, A=A, P=P, E=events.shape[1], n_dept=int(w["n_dept"]), K_s=int(w["season_k"]),
                           start=dt.date.fromisoformat(w["start_date"]), q_max=int(w["q_max"]), regime=w["pricing_regime"],
                           events=events, snap=np.asarray(w["calendar"]["snap"], dtype=np.float64), dept=whole("dept"),
                           p_ref=p_cents / 100.0, cost=cost, pack=pack, lead=whole("lead_time"), shelf=whole("shelf_life"),
                           lo=pr[:, 0], hi=pr[:, 1], cents=grid_cents(p_cents), **terms)
    true = SimpleNamespace(L=L, S=S, J=J, perish=S > 0, c=c, h=terms["holding_rate"] * c / 365.0,
                           beta=real("elasticity") * (val if fac == "s_b" else 1.0), lam_scale=lam_scale,
                           log_mean=real("log_base") + np.log(lam_scale), k=real("dispersion"), pi=real("zero_share"), K=terms["order_fee"],
                           d=terms["disposal_rate"], pi_L=float(w["lost_sale_penalty"]), v_T=float(w["terminal_value"]),
                           phi=float(w["picking_share"]), lambda_max=float(w["lambda_max"]), d_cap=float(w["d_cap"]),
                           n_min=int(w["n_min"]), j_init=int(w["j_init"]), pack=pack, source=list(source), draw_r=real("draw_r"), key=w["world_key"])
    return World(raw=w, book=book, true=true)


def moved(world: dict, name: str, *, shift=None, variant=None, pricing_regime=None, case_pack=None) -> dict:
    """The world <world_id>.<name>: a base world with one shift factor (section 12), one variant (12.1) or the other pricing
    regime (P47), and nothing else moved. P42 comes with the packs that the generator works out for it. A test world becomes
    a shift or a variant world, which the seal reads. Under the regime it stays a test world, and a train or dev world
    keeps its family always (12; protocol 8.8). Who moves a train or dev world records the base file's hash, the factor and
    the level."""
    if world["base_world_id"] is not None or world["shift"] or world["variants"]:
        raise ValueError("moved: takes a base world, and this one was moved already (env_spec 12.1 and 13)")
    if sum(x is not None for x in (shift, variant, pricing_regime)) != 1 or (case_pack is None) != (variant is None or variant["param"] != "P42"):
        raise ValueError("moved: takes one change, and packs with P42 and only with it (env_spec 12 and 12.1)")
    out = {**world, "world_id": f"{world['world_id']}.{name}", "base_world_id": world["world_id"]}
    if pricing_regime is not None:
        return {**out, "pricing_regime": pricing_regime}
    if world["family"] == "test":
        out["family"] = "shift" if shift else "variant"
    if shift:
        return {**out, "shift": shift}
    return {**out, "variants": [variant], **({} if case_pack is None else {"skus": {**world["skus"], "case_pack": case_pack}})}
