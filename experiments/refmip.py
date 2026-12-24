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
"""
import math

import numpy as np
import scipy.sparse as sp
from scipy.optimize import Bounds, LinearConstraint, milp

from experiments.refmodel import LIST, demand_table, skus

MARGIN = 1e-6  # relative safety margin added to the dual bound for solver tolerances (D-record, T3.3)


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

    def solve(self, *, time_limit, gap, relax=False):
        n = len(self.obj)
        A = sp.csr_array((self.v, (self.r, self.c)), shape=(len(self.rlo), n))
        kind = np.zeros(n) if relax else np.array(self.kind)
        return milp(-np.array(self.obj), integrality=kind, bounds=Bounds(self.lo, self.hi),
                    constraints=LinearConstraint(A, self.rlo, self.rhi),
                    options={"time_limit": time_limit, "mip_rel_gap": gap, "disp": False})


def _program(sku, D):
    """Build the programme for one SKU from day 0. Returns (programme, x columns (T, J), m columns)."""
    T, L, S, pack = sku.T, sku.L, sku.S, sku.pack
    J = list(sku.allowed)
    if sku.hold:
        assert sku.prev in J, "the held index must be an allowed one"
    g = _Prog()
    gain = np.array([sku.prices[j] - sku.c + sku.pi_L * sku.p_ref for j in J])
    x = np.stack([g.var(len(J), obj=-sku.pi_L * sku.p_ref * D[t, J], hi=1.0, kind=1) for t in range(T)])
    s = np.stack([g.var(len(J), obj=gain, hi=D[t, J]) for t in range(T)])
    n_orders = max(0, T - L)                                          # orders that arrive by day T-1
    m_hi = min(sku.q_max, sku.cap // pack)
    m = g.var(n_orders, obj=0.0, hi=m_hi, kind=1)
    y = g.var(n_orders, obj=-sku.K, hi=1.0, kind=1)
    for t in range(T):
        g.row(x[t], np.ones(len(J)), 1.0, 1.0)
        for k in range(len(J)):
            g.row([s[t, k], x[t, k]], [1.0, -D[t, J[k]]], -math.inf, 0.0)
        if sku.hold and not sku.saturday[t]:
            for k, j in enumerate(J):                                   # held at yesterday's index
                if t == 0:
                    g.row([x[0, k]], [1.0], float(j == sku.prev), float(j == sku.prev))
                else:
                    g.row([x[t, k], x[t - 1, k]], [1.0, -1.0], 0.0, 0.0)
    for tau in range(n_orders):
        g.row([m[tau], y[tau]], [1.0, -float(m_hi)], -math.inf, 0.0)
    # Arrivals: the initial pipeline (slot k arrives on day L - k) and the orders of days 0..T-L-1.
    fixed_arrivals = {L - k: u for k, u in enumerate(sku.pipeline, start=1) if u and L - k <= T - 1}
    if S == 0:
        _stock_line(g, sku, s, m, fixed_arrivals)
    else:
        _stock_cohorts(g, sku, s, m, fixed_arrivals)
    return g, x, m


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
        cols, coefs = [I[t]] + list(s[t]), [1.0] + [1.0] * s.shape[1]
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
    """A perishable: one cohort per receipt, w[cohort, t] units of it sold on day t inside its life.
    A cohort received on day a at age alpha is sellable on days a..e with e = a + S - 1 - alpha, and
    written off after sales on day e (env_spec 3 step 8)."""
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
    w_of = []
    for a, e, u, tau in cohorts:
        last = min(e, T - 1)
        held_to = min(e - 1, T - 1)                                    # held overnight on days a..held_to
        end_cost = (1 + sku.d) * sku.c if e <= T - 1 else (1 - sku.v_T) * sku.c
        days = np.arange(a, last + 1)
        w = g.var(len(days), obj=end_cost + sku.h * np.maximum(0, held_to - days + 1), hi=math.inf)
        per_unit = end_cost + sku.h * max(0, held_to - a + 1)
        if tau is None:
            g.const -= per_unit * u
            g.row(w, np.ones(len(w)), -math.inf, float(u))
        else:
            g.obj[m[tau]] -= per_unit * pack
            g.row(list(w) + [m[tau]], [1.0] * len(w) + [-float(pack)], -math.inf, 0.0)
        for d_, col in zip(days, w, strict=True):
            on_day[d_].append(col)
        w_of.append((a, e, u, tau, days, w))
    for t in range(T):                                                  # sales come from cohorts on hand
        g.row(on_day[t] + list(s[t]), [1.0] * len(on_day[t]) + [-1.0] * s.shape[1], 0.0, 0.0)
    for tau in range(len(m)):                                           # on hand + pipeline + order <= cap
        const, cols, coefs = _pipeline_terms(sku, tau, m, fixed_arrivals)
        cols, coefs = [m[tau]] + cols, [float(pack)] + coefs
        for a, e, u, t2, days, w in w_of:
            if a <= tau <= e:                                           # on hand this morning
                const += u
                if t2 is not None:
                    cols, coefs = cols + [m[t2]], coefs + [float(pack)]
                sold = [col for d_, col in zip(days, w, strict=True) if d_ < tau]
                cols, coefs = cols + sold, coefs + [-1.0] * len(sold)
        g.row(cols, coefs, -math.inf, float(sku.cap - const))


def bound(sku, D, *, time_limit=120.0, gap=1e-6):
    """The SKU's hindsight bound from day 0. D is (T, 8) demand at each index (refmodel.demand_table).
    Returns a dict: `bound` (the dual bound plus MARGIN, the value reported), `incumbent` (the best
    feasible value found), the method that produced the bound, and the incumbent's plan."""
    assert sku.t0 == 0, "hindsight plans the whole episode from the morning of day 0"
    g, x, m = _program(sku, np.asarray(D, dtype=float))
    res = g.solve(time_limit=time_limit, gap=gap)
    dual = getattr(res, "mip_dual_bound", None)
    method = "mip"
    if dual is None or not np.isfinite(dual):                           # no tree bound: the LP relaxation
        method = "lp"
        lp = g.solve(time_limit=time_limit, gap=gap, relax=True)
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
        J = list(sku.allowed)
        out["incumbent"] = g.const - float(res.fun)
        out["prices"] = [J[int(np.argmax(res.x[x[t]]))] for t in range(sku.T)]
        out["orders"] = [round(res.x[m[t]]) if t < len(m) else 0 for t in range(sku.T)]
    return out


class Hindsight:
    """The hindsight arm's play: bound every SKU on the first morning, then play the incumbent plans."""

    def __init__(self, action_space, *, time_limit=120.0, gap=1e-6):
        self.q_max = int(action_space["order"].nvec[0]) - 1
        self.time_limit, self.gap = time_limit, gap
        self.res, self.t = None, 0

    def act(self, obs, privileged):
        if self.res is None:
            priv = privileged()
            assert priv["t"] == 0, "hindsight plans from the morning of day 0"
            D = demand_table(obs, priv)
            self.res = [bound(s, D[:, i, :], time_limit=self.time_limit, gap=self.gap)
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
                "methods": {k: int(sum(r["method"] == k for r in self.res)) for k in ("mip", "lp", "trivial")},
                "skus": [{k: r[k] for k in ("bound", "dual", "incumbent", "method", "status")} for r in self.res]}
