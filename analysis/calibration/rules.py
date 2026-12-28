"""The fixed rules T2.4 applies to numbers it already has: suspect runs (env_spec 5.3 item 2), the reference price
and what a price is relative to it (5.1, 6), shelf-life classes (P37), elasticity sources, costs, loadings and
draws (5.2), and the envelope (protocol 8.2). No rule here reads a file. Where the frozen text left something
open, D-0304 settles it: "E n" below is its item n.
"""
from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
from scipy.stats import norm, truncnorm

from analysis.calibration.m5 import R_REF, hash_order
from storegym.params import elasticity_source
from storegym.world import GRID_PCT, LIST

LIMITS = {"elasticity": math.log(3) / 3, "level": math.log(2) / 3}  # protocol 3.5, the draws' limits on the log scale
TENTHS = (3, 6)           # P37's default shares, cumulated: short up to 0.3, medium up to 0.6, the rest non-perishable
ONE_IN = 100              # P21's defaults: a bound has at least one day in 100 at or beyond it
Z95 = 1.96


# ---------------------------------------------------------------- 5.3 item 2
def mean_listed(sales, listed):
    """mu_bar: mean daily sales over the listed days, 0 for a series with none."""
    return (sales * listed).sum(axis=-1) / np.maximum(listed.sum(axis=-1), 1)


def suspect_days(sales, listed, mu_bar):
    """Days in a run of consecutive listed zero-sales days of at least max(7, ceil(ln(100) / mu_bar)) days.
    Series x days. An unlisted day ends a run, and a series that never sold has no suspect day (E11)."""
    out = np.zeros(sales.shape, dtype=bool)
    for j, mu in enumerate(mu_bar):
        if mu <= 0:
            continue
        zero = np.concatenate([[False], listed[j] & (sales[j] == 0), [False]])
        edge = np.flatnonzero(np.diff(zero))  # starts and one-past-ends, alternating
        for a, b in zip(edge[::2], edge[1::2], strict=True):
            out[j, a:b] = b - a >= max(7, math.ceil(math.log(100) / mu))
    return out


# ---------------------------------------------------------------- P12 (E1)
def reference_price(cents):
    """For each week, the most frequent price of the R_ref weeks before it; among equally frequent prices the
    latest charged. With no earlier price the week's own. 0 means no record. Any shape, weeks last."""
    out = cents.copy()
    for w in range(1, cents.shape[-1]):
        back = cents[..., max(0, w - R_REF):w]
        count = ((back[..., :, None] == back[..., None, :]) & (back[..., :, None] > 0)).sum(axis=-1)
        latest = np.argmax(count * R_REF + np.arange(back.shape[-1]) * (count > 0), axis=-1)
        mode = np.take_along_axis(back, latest[..., None], axis=-1)[..., 0]
        out[..., w] = np.where(mode > 0, mode, cents[..., w])
    return out


def off_reference(cents, reference):
    """Weeks charged off the reference price, in two parts. Lasting: in a run of weeks at one price that ends because
    that price has become the reference price. Other: the rest, runs the data cut off included. Weeks last."""
    off = (cents > 0) & (cents != reference)
    lasting = np.zeros(off.shape, dtype=bool)
    for w in range(cents.shape[-1] - 2, -1, -1):
        same = cents[..., w + 1] == cents[..., w]
        lasting[..., w] = off[..., w] & same & (~off[..., w + 1] | lasting[..., w + 1])
    return lasting, off & ~lasting


# ---------------------------------------------------------------- relative prices, section 6 (E5, E6)
def hundredths(cents, reference):
    """price / reference price in whole hundredths, a half up, in integers; 0 without a price."""
    return (200 * cents + reference) // (2 * np.maximum(reference, 1)) * (cents > 0)


def chargeable(cents, reference):
    """Whether a price is 0.50 to 1.20 of its reference price, the span of the simulator's grid. Days at other
    prices enter no fit and no holdout score."""
    h = hundredths(cents, reference)
    return (h >= GRID_PCT[0]) & (h <= GRID_PCT[-1])


def price_bounds(h) -> tuple[int, int]:
    """P19 and P20 from a department's days: the smallest ratio with at least one day in 100 at or below it, and the
    largest with at least one in 100 at or above it."""
    h, k = np.sort(h), -(-len(h) // ONE_IN)
    return int(h[k - 1]), int(h[-k])


def price_range(m_lo: int, m_hi: int) -> tuple[int, int]:
    """The lowest and highest allowed grid index: the levels inside the bounds, and list always."""
    allowed = [j for j, m in enumerate(GRID_PCT) if m_lo <= m <= m_hi or j == LIST]
    return allowed[0], allowed[-1]


# ---------------------------------------------------------------- P37 (E9)
def shelf_classes(items) -> list[str]:
    """By rank of h(shelf, item_id), with half a place rounded up."""
    ranked = hash_order("shelf", items)
    a, b = ((t * len(ranked) + 5) // 10 for t in TENTHS)
    where = {x: "short" if k < a else "medium" if k < b else "non_perishable" for k, x in enumerate(ranked)}
    return [where[x] for x in items]


def band_of(shelf_class: str, bands: dict) -> list[float]:
    return bands["non_perishable" if shelf_class == "non_perishable" else "perishable"]


# ---------------------------------------------------------------- 5.2 steps 1 to 3
def delta(beta, var, beta_d, var_d, cov):
    """Step 1: s_i, the standard error of ln|beta_i|, the loading w_i = max(0, Corr(ln|beta_i|, ln|beta_d|)), and
    how many loadings the floor at 0 set, all from the fit's covariance."""
    s = np.sqrt(var) / np.abs(beta)
    corr = cov / np.sqrt(var * var_d) * np.sign(beta * beta_d)
    return s, np.maximum(corr, 0.0), int((corr < 0).sum())


def source_of(beta: float, s: float, band) -> dict:
    """Step 2: the SKU's source and b_hat, and its margin 1 / b_hat."""
    source = elasticity_source(beta, s, band)
    margin = {"edge_inelastic": band[1], "wrong_sign": band[1], "edge_elastic": band[0]}.get(source)
    b_hat = abs(beta) if margin is None else 1 / margin
    return {"source": source, "b_hat": b_hat, "margin": margin or 1 / b_hat}


def unit_cost_cents(list_cents: int, sku: dict, band) -> int:
    """Step 3: c = p_ref (1 - 1/b_hat) to the cent, a half cent up, in decimal arithmetic. At a band edge
    1 - 1/b_hat is 1 - g with g as the parameter file writes it, so a half cent is exact."""
    g = {"edge_inelastic": band[1], "wrong_sign": band[1], "edge_elastic": band[0]}.get(sku["source"])
    margin = 1 / Decimal(sku["b_hat"]) if g is None else Decimal(str(g))
    return int((list_cents * (1 - margin)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


# ---------------------------------------------------------------- 5.2 steps 4 and 5
def truncated_mass(s, limit: float):
    """The share of N(0, s^2) outside (-limit, limit)."""
    with np.errstate(divide="ignore"):
        return 2 * norm.sf(limit / np.asarray(s, dtype=np.float64))


def log_ratio(s, w, z_group, e, limit: float):
    """The world's draw of ln r: N(0, s^2) cut to (-limit, limit), at Phi(z) with z = w z_group + sqrt(1 - w^2) e."""
    s, w = np.asarray(s, dtype=np.float64), np.asarray(w, dtype=np.float64)
    q = np.clip(norm.cdf(w * z_group + np.sqrt(1 - w**2) * e), 1e-12, 1 - 1e-12)
    edge = limit / np.where(s > 0, s, 1.0)
    return np.where(s > 0, s * truncnorm.ppf(q, -edge, edge), 0.0)


# ---------------------------------------------------------------- protocol 8.2 (E4)
def log_ratio_to(other, estimate):
    """ln(other / estimate): minus infinity where the other estimate has the other sign or is 0, nan where there is none."""
    r = np.asarray(other, dtype=np.float64) / estimate
    return np.log(r, out=np.where(np.isnan(r), np.nan, -np.inf), where=r > 0)


def envelope(s, alternatives) -> dict:
    """In each direction, each SKU's widest of 1.96 s and its distances to the alternatives (one row each, on the
    log scale; nan where there is no such estimate), with the median over the SKUs, which is the envelope's end, the
    80th percentile and the maximum. With no SKU there is no end. "set_by" is the row each width comes from: 0 for 1.96 s,
    k for the k-th alternative, and the first of equal ones."""
    out = {}
    for name, sign in (("up", 1), ("down", -1)):
        rows = [Z95 * np.asarray(s), *(sign * np.asarray(alternatives))]
        each = np.fmax.reduce(rows)
        out[name] = {"median": _quantile(each, 0.5), "p80": _quantile(each, 0.8), "max": _quantile(each, 1.0), "each": each.tolist(), "set_by": np.nanargmax(rows, axis=0).tolist()}
    return out


def _quantile(x, q: float) -> float | None:
    """NumPy's default quantile, which gives nan rather than infinity between two infinite values."""
    if not len(x):
        return None
    x, k = np.sort(x), q * (len(x) - 1)
    a, b = x[math.floor(k)], x[math.ceil(k)]
    return float(a if a == b else a + (b - a) * (k - math.floor(k)))
