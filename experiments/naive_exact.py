"""The expected profit of protocol 4.5's `naive` on one SKU, computed exactly (T3.3's quality report).

naive charges list price every day and orders floor(u / pack) cases (at most Q_max), where u grows by
yesterday's sales plus yesterday's write-offs and falls by what it orders; capacity clips the order.
Its state is the SKU's morning state with u. This propagates the exact probability distribution of
(state, u) forward over the episode, so E[J_naive] carries no sampling error, and the pricing share's
denominator V* - E[J_naive] is as exact as its numerator (protocol 4.5, 5.6).
"""
import numpy as np

from experiments import refdp
from experiments.refmodel import LIST, pmf_ge


def naive_value(sku):
    """E[J] of naive for this SKU from the morning of day 0 (sku.t0 == 0)."""
    assert sku.t0 == 0
    rows = refdp._x0(sku)[None, :]
    u = np.zeros(1, dtype=np.int64)
    prob = np.ones(1)
    na = refdp._layout(sku)[0]
    total = 0.0
    for t in range(sku.T):
        n = np.minimum(u // sku.pack, sku.q_max)
        placed = np.minimum(n, refdp._qmax(sku, rows, sku.cap))
        u = u - n * sku.pack
        total -= sku.K * prob[placed > 0].sum()
        stock = rows[:, :na].sum(axis=1)
        px, ps = refdp._pairs(sku, rows, int(stock.max()))
        pmf, ge = pmf_ge(sku.lam[t] * sku.lift[LIST], sku.k, sku.pi, int(stock.max()))
        P = prob[px] * np.where(ps == stock[px], ge[ps], pmf[ps])
        Z, z, end = refdp.post_sale(sku, rows[px], ps)
        b = sku.h + ((1 - sku.v_T) * sku.c if t == sku.T - 1 else 0.0)
        total += float(np.sum(P * ((sku.prices[LIST] - sku.c + sku.pi_L * sku.p_ref) * ps
                                   - (1 + sku.d) * sku.c * z - b * end)))
        total -= sku.pi_L * sku.p_ref * sku.mean(t, LIST) * prob.sum()
        nxt = refdp.next_state(sku, Z, placed[px], np.full(len(px), LIST))
        both = np.hstack([nxt, (u[px] + ps + z)[:, None]])
        both, inv = np.unique(both, axis=0, return_inverse=True)
        prob = np.bincount(inv.ravel(), P, len(both))
        rows, u = both[:, :-1], both[:, -1]
    return total
