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


def unique_rows(A):
    """np.unique(A, axis=0, return_inverse=True) for non-negative integer rows, faster (round 1: the
    row sort dominated naive_value at long lead times). Each row becomes one mixed-radix key with the
    first column most significant, so the keys sort exactly as the rows do and the unique rows, their
    order and the inverse are the same. Where that key could overflow int64 (many age columns), the
    rows are merged by refdp's 64-bit hash, checked for collisions, and the distinct rows then sorted
    lexicographically, which again gives np.unique's rows, order and inverse."""
    if len(A) == 0 or A.min() < 0:
        u, inv = np.unique(A, axis=0, return_inverse=True)
        return u, inv.ravel()
    span = A.max(axis=0).astype(object) + 1
    if np.prod(span) < 2**62:
        w = np.cumprod([1, *[int(s) for s in span[:0:-1]]])[::-1].astype(np.int64)  # weights, last column 1
        _keys, first, inv = np.unique(A @ w, return_index=True, return_inverse=True)
        return A[first], inv.ravel()
    U, inv = refdp._unique(A)                                    # asserts no collision
    order = np.lexsort(U.T[::-1])                                # column 0 most significant
    rank = np.empty(len(U), dtype=np.int64)
    rank[order] = np.arange(len(U))
    return U[order], rank[inv.ravel()]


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
        both, inv = unique_rows(both)
        prob = np.bincount(inv.ravel(), P, len(both))
        rows, u = both[:, :-1], both[:, -1]
    return total
