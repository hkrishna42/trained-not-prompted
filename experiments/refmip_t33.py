"""refmip._exact as T3.3 passed it (refmip.py at abf64e4), kept unchanged only so that T3.3c can compare
the memory-lean route with it, output for output (tests and the registered comparison). Not played by
any arm."""
import numpy as np

from experiments import refdp
from experiments.refmip import MARGIN, _successors


def _exact(sku, D, dp_work):
    """The hindsight optimum itself for any SKU whose reachable states are few: exact deterministic DP
    over the true state (on hand by age, pipeline, held index), the states reachable from day 0's on
    each day enumerated forward, then backward induction. Nothing is relaxed. Raises refdp.TooBig once
    the transitions enumerated exceed dp_work; bound() then falls back to the programme."""
    layers, work = [refdp._x0(sku)[None, :]], 0
    for t in range(sku.T - 1):
        X = layers[t]                                                   # count before building any row
        per = 1 if sku.hold and not sku.saturday[t] else len(sku.allowed)
        work += per * int((refdp._qmax(sku, X, sku.cap) + 1).sum())
        if work > dp_work:
            raise refdp.TooBig(work)
        layers.append(refdp._rows_unique(_successors(sku, D, t, X)[0]))
    V, choice = None, [None] * sku.T
    for t in range(sku.T - 1, -1, -1):
        rows, r, src, jj, q = _successors(sku, D, t, layers[t])
        val = r if V is None else r + V[refdp._lookup(layers[t + 1], rows)]
        order = np.lexsort((-val, src))                                 # best action first, per state
        first = order[np.r_[True, src[order][1:] != src[order][:-1]]]
        V, choice[t] = val[first], (jj[first], q[first], rows[first])
    best = float(V[0])
    prices, orders, x = [], [], 0
    for t in range(sku.T):                                              # the optimal sequence, forward
        prices.append(int(choice[t][0][x]))
        orders.append(int(choice[t][1][x]))
        if t < sku.T - 1:
            x = int(refdp._lookup(layers[t + 1], choice[t][2][x:x + 1])[0])
    return {"bound": best + MARGIN * max(1.0, abs(best)), "dual": best, "method": "dp", "status": 0,
            "message": "exact deterministic DP", "incumbent": best, "prices": prices, "orders": orders}

