"""The hindsight bound for one SKU (T3.3; env_spec 14.4, protocol 4.5): a mixed-integer programme over
the episode's realised demand, solved by HiGHS, whose reported value is the solver's proven dual bound.

Given the shocks, demand on day t at grid index j is a number D[t, j] (env_spec 14.4's map,
experiments/refmodel.demand_table). The programme chooses, for every day, one allowed index (binary
x[t, j]), sales at that index s[t, j] <= D[t, j] x[t, j], and an order of m[t] whole cases with a fee
indicator y[t]. Its constraints are env_spec's: case packs, Q_max, the capacity on inventory position
after the order, the regime's price rule (at most list; a non-perishable held except on a Saturday),
lead times, shelf lives and lost sales. Its objective is env_spec 7's reward summed over the episode.

It relaxes the simulator in two ways and no others, and both only enlarge the feasible set:

- issuance is free: a day's sales may come from any cohort on hand (`w[cohort, t]`), where the
  simulator takes floor(phi s + 0.5) newest first and the rest oldest first;
- sales may fall short of min(demand, stock): s[t, j] <= D[t, j] x[t, j], with lost units charged at
  the penalty for D - s.

So every arm's action sequence, with the sales, issuance and write-offs the simulator gave it, is a
feasible point with the same objective value: the programme's optimum is at least any arm's profit on
the pair, and HiGHS's dual bound is at least the optimum. Orders placed on days T-L..T-1 would arrive
after the episode; they only pay a fee, so they are fixed at zero without loss.

Three reductions change no optimum, so the bound stays a bound:

- an index whose demand that day equals a higher allowed index's demand is dominated (same
  constraints, more revenue per unit, the same penalty), so the day keeps only the highest index of each
  demand level; skipped for a held non-perishable, whose index is tied across days. A day left with one
  index has no binary;
- an order of day tau is capped at the cases that could sell in its cohort's life (the sum of that
  span's largest daily demand). Any solution ordering more can drop the excess: those units are never
  sold, so dropping them lowers inventory position (loosening every later capacity row) and removes
  their write-off or end-of-horizon cost and holding, at no loss of sales. The cap tightens the fee link
  m <= M y;
- HiGHS stops at a node limit (deterministic), with a time limit only as a safety net; its dual bound
  is valid wherever it stops.
"""
import itertools
import math

import numpy as np
import scipy.sparse as sp
from scipy.optimize import Bounds, LinearConstraint, milp

from experiments import refdp
from experiments.refmodel import LIST, demand_table, skus

MARGIN = 1e-6  # relative safety margin added to the dual bound for solver tolerances (D-0211)


class _Prog:
    """Columns and rows of a maximisation, collected then handed to milp as a minimisation."""

    def __init__(self):
        self.obj, self.lo, self.hi, self.kind = [], [], [], []
        self.r, self.c, self.v, self.rlo, self.rhi = [], [], [], [], []
        self.const = 0.0

    def var(self, n, obj=0.0, lo=0.0, hi=math.inf, kind=0):
        start = len(self.obj)
        self.obj += list(np.broadcast_to(obj, n).astype(float))
        self.lo += list(np.broadcast_to(lo, n).astype(float))
        self.hi += list(np.broadcast_to(hi, n).astype(float))
        self.kind += [kind] * n
        return np.arange(start, start + n)

    def row(self, cols, coefs, lo, hi):
        k = len(self.rlo)
        self.r += [k] * len(cols)
        self.c += list(cols)
        self.v += list(coefs)
        self.rlo.append(lo)
        self.rhi.append(hi)

    def solve(self, *, time_limit, gap, nodes, relax=False):
        n = len(self.obj)
        A = sp.csr_array((self.v, (self.r, self.c)), shape=(len(self.rlo), n))
        kind = np.zeros(n) if relax else np.array(self.kind)
        return milp(-np.array(self.obj), integrality=kind, bounds=Bounds(self.lo, self.hi),
                    constraints=LinearConstraint(A, self.rlo, self.rhi),
                    options={"time_limit": time_limit, "mip_rel_gap": gap, "node_limit": nodes, "disp": False})


def _program(sku, D):
    """Build the programme for one SKU from day 0. Returns (programme, x columns per day, the indices
    they stand for per day, m columns)."""
    T, L, S, pack = sku.T, sku.L, sku.S, sku.pack
    J = list(sku.allowed)
    if sku.hold:
        assert sku.prev in J, "the held index must be an allowed one"
    g = _Prog()
    days_J = [J if sku.hold else [j for j in J if not any(k > j and D[t, k] == D[t, j] for k in J)]
              for t in range(T)]                                       # the highest index of each demand
    x, s = [], []
    for t, Jt in enumerate(days_J):
        gain = np.array([sku.prices[j] - sku.c + sku.pi_L * sku.p_ref for j in Jt])
        one = len(Jt) == 1
        x.append(g.var(len(Jt), obj=-sku.pi_L * sku.p_ref * D[t, Jt], lo=float(one), hi=1.0, kind=int(not one)))
        s.append(g.var(len(Jt), obj=gain, hi=D[t, Jt]))
    n_orders = max(0, T - L)                                          # orders that arrive by day T-1
    # Cases worth ordering on day tau: no more than the most that could sell in the cohort's life (to
    # day T-1). Units beyond it only spoil or stay, so capping them changes no optimum (see docstring).
    top = np.max(D[:, J], axis=1)
    life = T if S == 0 else S
    m_hi = np.array([min(sku.q_max, sku.cap // pack, -(-int(top[tau + L:tau + L + life].sum()) // pack))
                     for tau in range(n_orders)], dtype=float)
    m = g.var(n_orders, obj=0.0, hi=m_hi, kind=1)
    y = g.var(n_orders, obj=-sku.K, hi=np.minimum(1.0, m_hi), kind=1)
    for t, Jt in enumerate(days_J):
        g.row(x[t], np.ones(len(Jt)), 1.0, 1.0)
        for k in range(len(Jt)):
            g.row([s[t][k], x[t][k]], [1.0, -D[t, Jt[k]]], -math.inf, 0.0)
        if sku.hold and not sku.saturday[t]:
            for k, j in enumerate(J):                                   # held at yesterday's index
                if t == 0:
                    g.row([x[0][k]], [1.0], float(j == sku.prev), float(j == sku.prev))
                else:
                    g.row([x[t][k], x[t - 1][k]], [1.0, -1.0], 0.0, 0.0)
    for tau in range(n_orders):
        g.row([m[tau], y[tau]], [1.0, -float(max(m_hi[tau], 1.0))], -math.inf, 0.0)
    # Arrivals: the initial pipeline (slot k arrives on day L - k) and the orders of days 0..T-L-1.
    fixed_arrivals = {L - k: u for k, u in enumerate(sku.pipeline, start=1) if u and L - k <= T - 1}
    if S == 0:
        _stock_line(g, sku, s, m, fixed_arrivals)
    else:
        _stock_cohorts(g, sku, s, m, fixed_arrivals)
    return g, x, days_J, m


def _pipeline_terms(sku, tau, m, fixed_arrivals):
    """Units ordered and not yet arrived on the morning of day tau: constant and (columns, coefficients)."""
    const = sum(u for day, u in fixed_arrivals.items() if day > tau)
    for k, u in enumerate(sku.pipeline, start=1):                       # arriving after the horizon too
        if u and sku.L - k > sku.T - 1 and sku.L - k > tau:
            const += u
    cols = [m[t2] for t2 in range(max(0, tau - sku.L + 1), tau) if t2 < len(m)]
    return const, cols, [float(sku.pack)] * len(cols)


def _stock_line(g, sku, s, m, fixed_arrivals):
    """A non-perishable: one stock, I[t] at the end of day t; FIFO is irrelevant without write-offs."""
    T, L, pack = sku.T, sku.L, sku.pack
    hold = np.full(T, sku.h)
    hold[-1] += (1 - sku.v_T) * sku.c
    I = g.var(T, obj=-hold)
    n0 = sku.on_hand[0]
    for t in range(T):
        cols, coefs = [I[t]] + list(s[t]), [1.0] + [1.0] * len(s[t])
        rhs = float(n0 if t == 0 else fixed_arrivals.get(t, 0))
        if t > 0:
            cols, coefs = cols + [I[t - 1]], coefs + [-1.0]
        if t - L >= 0:
            cols, coefs = cols + [m[t - L]], coefs + [-float(pack)]
        g.row(cols, coefs, rhs, rhs)                                    # I_t = I_{t-1} + arrivals - sales
    for tau in range(len(m)):                                           # stock + pipeline + order <= cap
        const, pc, pv = _pipeline_terms(sku, tau, m, fixed_arrivals)
        cols, coefs = [m[tau]] + pc, [float(pack)] + pv
        if tau == 0:
            const += n0
        else:                                                           # stock this morning
            cols, coefs = cols + [I[tau - 1]], coefs + [1.0]
            const += fixed_arrivals.get(tau, 0)
            if tau - L >= 0:
                cols, coefs = cols + [m[tau - L]], coefs + [float(pack)]
        g.row(cols, coefs, -math.inf, float(sku.cap - const))


def _stock_cohorts(g, sku, s, m, fixed_arrivals):
    """A perishable: one cohort per receipt, w[cohort, t] units of it sold on day t inside its life and
    z[cohort] units never sold. A cohort received on day a at age alpha is sellable on days a..e with
    e = a + S - 1 - alpha, and its remainder z is written off after sales on day e (env_spec 3 step 8),
    or, if e > T - 1, left at the end. Morning on-hand oh[t] follows its own balance, which equals the sum
    of the cohorts on hand, so each capacity row has a few terms."""
    T, L, S, pack = sku.T, sku.L, sku.S, sku.pack
    cohorts = []                                                        # (first day, last day, units, order)
    for age, u in enumerate(sku.on_hand):
        if u:
            cohorts.append((0, S - 1 - age, u, None))
    for day, u in fixed_arrivals.items():
        cohorts.append((day, day + S - 1, u, None))
    for tau in range(len(m)):
        cohorts.append((tau + L, tau + L + S - 1, 0, tau))
    on_day = [[] for _ in range(T)]
    ends = [[] for _ in range(T)]                                       # remainders written off on day t
    for a, e, u, tau in cohorts:
        last = min(e, T - 1)
        held_to = min(e - 1, T - 1)                                    # held overnight on days a..held_to
        end_cost = (1 + sku.d) * sku.c if e <= T - 1 else (1 - sku.v_T) * sku.c
        days = np.arange(a, last + 1)
        w = g.var(len(days), obj=end_cost + sku.h * np.maximum(0, held_to - days + 1), hi=math.inf)
        z = g.var(1)[0]                                                 # units of it never sold
        per_unit = end_cost + sku.h * max(0, held_to - a + 1)
        if tau is None:
            g.const -= per_unit * u
            g.row(list(w) + [z], np.ones(len(w) + 1), float(u), float(u))
        else:
            g.obj[m[tau]] -= per_unit * pack
            g.row(list(w) + [z, m[tau]], [1.0] * (len(w) + 1) + [-float(pack)], 0.0, 0.0)
        for d_, col in zip(days, w, strict=True):
            on_day[d_].append(col)
        if e <= T - 1:
            ends[e].append(z)
    for t in range(T):                                                  # sales come from cohorts on hand
        g.row(on_day[t] + list(s[t]), [1.0] * len(on_day[t]) + [-1.0] * len(s[t]), 0.0, 0.0)
    # On hand each morning after arrivals, by its own recursion: yesterday's, less sales and write-offs,
    # plus today's arrivals. It equals the sum over cohorts on hand, so the capacity rows stay short.
    n0 = float(sum(sku.on_hand))
    oh = g.var(T, lo=np.r_[n0, np.zeros(T - 1)], hi=np.r_[n0, np.full(T - 1, math.inf)])
    for t in range(T - 1):
        cols = [oh[t + 1], oh[t]] + list(s[t]) + ends[t]
        coefs = [1.0, -1.0] + [1.0] * len(s[t]) + [1.0] * len(ends[t])
        if 0 <= t + 1 - L < len(m):
            cols, coefs = cols + [m[t + 1 - L]], coefs + [-float(pack)]
        rhs = float(fixed_arrivals.get(t + 1, 0))
        g.row(cols, coefs, rhs, rhs)
    for tau in range(len(m)):                                           # on hand + pipeline + order <= cap
        const, cols, coefs = _pipeline_terms(sku, tau, m, fixed_arrivals)
        g.row([oh[tau], m[tau]] + cols, [1.0, float(pack)] + coefs, -math.inf, float(sku.cap - const))


GAP, NODES, SAFETY_SECONDS = 1e-4, 1, 600.0     # the root node with HiGHS's cuts (D-0211)
DP_WORK = 30_000_000                             # transitions the exact deterministic DP may enumerate
PIECE_ROWS = 200_000  # successor rows the exact route builds at once (T3.3c: memory only, every output as before)


def bound(sku, D, *, gap=GAP, nodes=NODES, time_limit=SAFETY_SECONDS, dp_work=DP_WORK, exact_routes=True):
    """The SKU's hindsight bound from day 0. D is (T, 8) demand at each index (refmodel.demand_table).
    Returns a dict: `bound` (the value reported: the exact optimum or the dual bound, plus MARGIN),
    `incumbent` (the best feasible value found), the method that produced the bound, and a plan.
    exact_routes=False sends every SKU to the programme (route 3), for the checks of T3.3 round 1."""
    assert sku.t0 == 0, "hindsight plans the whole episode from the morning of day 0"
    D = np.asarray(D, dtype=np.int64)
    if exact_routes and sku.S == 0 and sku.L == 1:
        return _line(sku, D)
    if exact_routes:
        try:
            return _exact(sku, D, dp_work)
        except refdp.TooBig:
            pass
    g, x, days_J, m = _program(sku, D.astype(float))
    res = g.solve(time_limit=time_limit, gap=gap, nodes=nodes)
    dual = getattr(res, "mip_dual_bound", None)
    method = "mip"
    if dual is None or not np.isfinite(dual):                           # no tree bound: the LP relaxation
        method = "lp"
        lp = g.solve(time_limit=time_limit, gap=gap, nodes=nodes, relax=True)
        dual = lp.fun if lp.status == 0 else None
    if dual is None:                                                    # nothing solved: the trivial bound
        method = "trivial"
        ub = sum(max(0.0, max((sku.prices[j] - sku.c) * D[t, j] for j in sku.allowed)) for t in range(sku.T))
        best = ub
    else:
        best = g.const - dual
    out = {"bound": best + MARGIN * max(1.0, abs(best)), "dual": best, "method": method,
           "status": int(res.status), "message": str(res.message),
           "incumbent": None, "prices": None, "orders": None}
    if res.x is not None:
        out["incumbent"] = g.const - float(res.fun)
        out["prices"] = [days_J[t][int(np.argmax(res.x[x[t]]))] for t in range(sku.T)]
        out["orders"] = [round(res.x[m[t]]) if t < len(m) else 0 for t in range(sku.T)]
    return out


def _successors(sku, D, t, X):
    """Every action at every morning state X on day t: (next rows, rewards, source state, index, cases).
    Sales are forced, min(D[t, j], stock), and the day is the simulator's (refdp.post_sale, next_state)."""
    na = refdp._layout(sku)[0]
    stock = X[:, :na].sum(axis=1)
    if sku.hold and not sku.saturday[t]:
        xi, jj = np.arange(len(X)), X[:, -1]
    else:
        J = np.array(sku.allowed)
        xi, jj = np.repeat(np.arange(len(X)), len(J)), np.tile(J, len(X))
    sold = np.minimum(D[t, jj], stock[xi])
    Z, z, end = refdp.post_sale(sku, X[xi], sold)
    b = sku.h + ((1 - sku.v_T) * sku.c if t == sku.T - 1 else 0.0)
    r = (sku.prices[jj] - sku.c) * sold - (1 + sku.d) * sku.c * z - b * end - sku.pi_L * sku.p_ref * (D[t, jj] - sold)
    reps = refdp._qmax(sku, X, sku.cap)[xi] + 1
    k = np.repeat(np.arange(len(xi)), reps)
    q = np.arange(reps.sum()) - np.repeat(np.cumsum(reps) - reps, reps)
    rows = refdp.next_state(sku, Z[k], q, jj[k])
    return rows, r[k] - sku.K * (q > 0), xi[k], jj[k], q


def _pieces(sku, t, X):
    """Contiguous runs of whole states of X whose successors number about PIECE_ROWS (one state at least)."""
    per = 1 if sku.hold and not sku.saturday[t] else len(sku.allowed)
    n = per * (refdp._qmax(sku, X, sku.cap) + 1)
    start = (np.cumsum(n) - n) // PIECE_ROWS                            # the piece each state starts in
    cuts = [0, *(np.flatnonzero(np.diff(start)) + 1).tolist(), len(X)]
    return list(itertools.pairwise(cuts))


def _compact(A):
    """A in the smallest signed integer type that holds it: exact, and widened back before any arithmetic."""
    for dt in (np.int8, np.int16, np.int32):
        if not len(A) or (A.min() >= np.iinfo(dt).min and A.max() <= np.iinfo(dt).max):
            return A.astype(dt)
    return A


def _merge(H, R, U, dt):
    """The distinct rows of R and U in key order, with their keys, stored as dt. H holds R's keys
    (ascending, distinct); U is one piece's distinct rows in key order (refdp._unique), keyed as int64.
    Equal keys must be equal rows."""
    h = refdp._hash(U)
    assert U.min() >= 0 and U.max() <= np.iinfo(dt).max, "a state outside the layer's integer type"
    if not len(H):
        return h, U.astype(dt)
    pos = np.searchsorted(H, h)
    at = np.minimum(pos, len(H) - 1)
    dup = H[at] == h
    assert np.array_equal(R[at[dup]], U[dup]), "a 64-bit key collision between two different states"
    new = ~dup
    return np.insert(H, pos[new], h[new]), np.insert(R, pos[new], U[new].astype(dt), axis=0)


def _find(H, X, rows):
    """refdp._lookup(X, rows) for a layer X in key order with keys H (ascending, distinct), without
    hashing X again: the index of each row of `rows` in X, or -1 where it is not in X."""
    hr = refdp._hash(rows)
    pos = np.minimum(np.searchsorted(H, hr), len(H) - 1)
    idx = np.where(H[pos] == hr, pos, -1)
    hit = idx >= 0
    assert np.array_equal(X[idx[hit]], rows[hit]), "a 64-bit key collision between two different states"
    return idx


def _exact(sku, D, dp_work):
    """The hindsight optimum itself for any SKU whose reachable states are few: exact deterministic DP
    over the true state (on hand by age, pipeline, held index), the states reachable from day 0's on
    each day enumerated forward, then backward induction. Nothing is relaxed. Raises refdp.TooBig once
    the transitions enumerated exceed dp_work; bound() then falls back to the programme.

    T3.3c, memory only: a day is built in pieces of whole states (PIECE_ROWS successor rows), and each
    piece's distinct rows are merged at once into the day's distinct rows in key order, which is the
    layer refdp._rows_unique gives. Layers are stored compactly with their keys; the backward step keeps
    the index of each state's chosen next state, and drops each layer once it is no longer read. The
    states, their order, each state's actions and their order, the work count and every operation on
    the values are T3.3's (experiments/refmip_t33.py), so every output is too."""
    x0 = refdp._x0(sku)[None, :]
    top = max(sku.cap, sum(sku.on_hand) + sum(sku.pipeline), max(sku.allowed), sku.prev)  # bounds every entry
    dt = next(d for d in (np.int8, np.int16, np.int32, np.int64) if top <= np.iinfo(d).max)
    X = x0.astype(dt)
    layers, keys, work = [X], [refdp._hash(x0)], 0
    for t in range(sku.T - 1):
        per = 1 if sku.hold and not sku.saturday[t] else len(sku.allowed)  # count before building any row
        work += per * int((refdp._qmax(sku, X, sku.cap) + 1).sum())
        if work > dp_work:
            raise refdp.TooBig(work)
        H, R = np.zeros(0, dtype=np.uint64), None
        for a, b in _pieces(sku, t, X):
            H, R = _merge(H, R, refdp._rows_unique(_successors(sku, D, t, X[a:b].astype(np.int64))[0]), dt)
        X, R = R, None
        layers.append(X)
        keys.append(H)
    V, choice = None, [None] * sku.T
    for t in range(sku.T - 1, -1, -1):
        X = layers[t]
        parts = []
        for a, b in _pieces(sku, t, X):                                 # each state's actions in one piece
            rows, r, src, jj, q = _successors(sku, D, t, X[a:b].astype(np.int64))
            idx = None if V is None else _find(keys[t + 1], layers[t + 1], rows)
            val = r if V is None else r + V[idx]
            order = np.lexsort((-val, src))                             # best action first, per state
            first = order[np.r_[True, src[order][1:] != src[order][:-1]]]
            parts.append((val[first], jj[first], q[first], None if idx is None else idx[first]))
        last = V is None
        V = np.concatenate([p[0] for p in parts])
        choice[t] = tuple(None if last and k == 3 else _compact(np.concatenate([p[k] for p in parts]))
                          for k in (1, 2, 3))
        if t + 1 < sku.T:
            layers[t + 1] = keys[t + 1] = None                         # no longer read
    best = float(V[0])
    prices, orders, x = [], [], 0
    for t in range(sku.T):                                              # the optimal sequence, forward
        prices.append(int(choice[t][0][x]))
        orders.append(int(choice[t][1][x]))
        if t < sku.T - 1:
            x = int(choice[t][2][x])
    return {"bound": best + MARGIN * max(1.0, abs(best)), "dual": best, "method": "dp", "status": 0,
            "message": "exact deterministic DP", "incumbent": best, "prices": prices, "orders": orders}


def _line(sku, D):
    """A non-perishable with L = 1: the hindsight optimum itself, by exact deterministic DP over units on
    hand (and the held index under the constrained regime), with the simulator's forced sales
    min(demand, stock). Nothing is relaxed, so the value is the exact optimum over every action
    sequence; MARGIN is still added, for uniformity."""
    T, pack, cap = sku.T, sku.pack, sku.cap
    held = sorted(set(sku.allowed) | {sku.prev}) if sku.hold else [None]
    top = int(max(cap, sku.on_hand[0]))
    n = np.arange(top + 1)
    C = int(min(sku.q_max, cap // pack))
    q = np.arange(C + 1)
    ok = q[None, :] <= np.minimum(sku.q_max, np.maximum(0, cap - n) // pack)[:, None]   # capacity clip
    fee = np.where(q > 0, sku.K, 0.0)[None, :]
    V = np.zeros((top + 1, len(held)))
    choice = np.zeros((T, top + 1, len(held), 2), dtype=np.int64)
    for t in range(T - 1, -1, -1):
        b = sku.h + ((1 - sku.v_T) * sku.c if t == T - 1 else 0.0)
        newV = np.full_like(V, -np.inf)
        for k, hk in enumerate(held):
            js = [hk] if sku.hold and not sku.saturday[t] else list(sku.allowed)
            for j in js:
                kn = held.index(j) if sku.hold else 0
                sold = np.minimum(D[t, j], n)
                left = n - sold
                r = (sku.prices[j] - sku.c) * sold - b * left - sku.pi_L * sku.p_ref * (D[t, j] - sold)
                nxt = np.minimum(left[:, None] + q[None, :] * pack, top)
                M = np.where(ok, V[nxt, kn] - fee, -np.inf)
                bq = np.argmax(M, axis=1)
                val = r + M[n, bq]
                better = val > newV[:, k]
                newV[:, k] = np.where(better, val, newV[:, k])
                choice[t, better, k] = np.stack([np.full(better.sum(), j), bq[better]], axis=1)
        V = newV
    k0 = held.index(sku.prev) if sku.hold else 0
    best = float(V[sku.on_hand[0], k0])
    prices, orders, nn, k = [], [], sku.on_hand[0], k0
    for t in range(T):                                                  # the optimal sequence, forward
        j, qq = (int(v) for v in choice[t, nn, k])
        prices.append(j)
        orders.append(qq)
        nn = min(nn - min(int(D[t, j]), nn) + qq * pack, top)
        k = held.index(j) if sku.hold else 0
    return {"bound": best + MARGIN * max(1.0, abs(best)), "dual": best, "method": "dp", "status": 0,
            "message": "exact deterministic DP", "incumbent": best, "prices": prices, "orders": orders}


class Hindsight:
    """The hindsight arm's play: bound every SKU on the first morning, then play the incumbent plans."""

    def __init__(self, action_space):
        self.q_max = int(action_space["order"].nvec[0]) - 1
        self.res, self.t = None, 0

    def act(self, obs, privileged):
        if self.res is None:
            priv = privileged()
            assert priv["t"] == 0, "hindsight plans from the morning of day 0"
            D = demand_table(obs, priv)
            self.res = [bound(s, D[:, i, :])
                        for i, s in enumerate(skus(obs, priv, q_max=self.q_max))]
        t = self.t
        self.t += 1
        return {"price": np.array([r["prices"][t] if r["prices"] else LIST for r in self.res], dtype=np.int64),
                "order": np.array([r["orders"][t] if r["orders"] else 0 for r in self.res], dtype=np.int64)}

    def report(self):
        """`bound` is the value hindsight reports for the pair (protocol 4.5): the sum of proven bounds."""
        inc = [r["incumbent"] for r in self.res]
        return {"bound": float(sum(r["bound"] for r in self.res)), "dual": float(sum(r["dual"] for r in self.res)),
                "incumbent": None if None in inc else float(sum(inc)),
                "methods": {k: int(sum(r["method"] == k for r in self.res)) for k in ("dp", "mip", "lp", "trivial")},
                "skus": [{k: r[k] for k in ("bound", "dual", "incumbent", "method", "status")} for r in self.res]}
