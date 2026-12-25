"""Finite-horizon dynamic programming for one SKU (T3.3): the model-oracle's planner and the exact DP.

The MDP is env_spec 3's day for one SKU at true values (experiments/refmodel.Sku):

- state, each morning after arrivals: units on hand by age 0..S-1 (one total for a non-perishable),
  the units ordered 1..L-1 days ago, and under the constrained regime for a non-perishable the index
  held since yesterday;
- action: an allowed price index and an order of 0..Q_max cases with inventory position after it at
  most the capacity;
- transition: demand at the applied price from section 5.1's count family; sales = min(demand,
  on hand), floor(phi s + 0.5) newest first and the rest oldest first; write-off at age S-1; ageing;
  the order of day t - L + 1 arrives the next morning;
- reward: env_spec 7's r_t for this SKU, and V_T = 0, since stock left at the end is already valued by
  the terminal term of r_{T-1} and orders still in the pipeline are neither paid for nor counted.

`solve` enumerates every state reachable from the morning's state (all sales outcomes, all orders
allowed), then runs backward induction from day T-1 to t0. Two settings make it the oracle's planner
rather than the exact DP, and both are restrictions or truncations, never a change of dynamics:

- `cap_plan`: the planner never orders above this inventory position. That restricts its policy class;
  V of the restricted problem is the exact expected profit of the policy it returns.
- `tail`: sales outcomes whose probability is at most `tail` on every day and price are left out of the
  enumeration and the expectation. With tail = 0 nothing is left out.

`plan` picks cap_plan: the full capacity if the work fits `budget`, else the largest that does.
A non-perishable with L = 1 has a one-dimensional state and its own exact path (`_solve_line`), checked
against the general path in the tests.

`choose` is the oracle's planner (D-0231): `plan` where it fits; for a restricted SKU, the better on
model-drawn demand (`simulate`) of the restricted plan and age-blind candidates (`age_blind`).
"""
import math
from dataclasses import dataclass, replace

import numpy as np
import scipy.sparse as sp
from scipy.stats import nbinom

from experiments.refmodel import LIST, pmf_ge, quantile, skus, state

NEG = -1e30  # value of an order that the capacity forbids; masked before any maximum
BUDGET = 2_000_000   # work per price-day of backward induction the oracle allows itself (D-0232)
TAIL = 1e-12         # sales outcomes this improbable on every day and price are left out


@dataclass
class Plan:
    """A solved SKU: the value from the starting morning and the policy for every day and state."""
    sku: object
    value0: float           # expected profit from day t0's state under this plan
    cap_plan: int
    states: int
    keys: dict              # state row bytes -> index
    price: np.ndarray       # (T - t0, n) chosen grid index
    order: np.ndarray       # (T - t0, n) chosen cases
    layout: tuple           # (age columns, pipeline columns, held column?)

    def key(self, on_hand, pipeline, held):
        na, npl, hd = self.layout
        row = list(on_hand)[:na] + list(pipeline)[:npl] + ([held] if hd else [])
        return np.asarray(row, dtype=np.int64).tobytes()

    def act(self, t, on_hand, pipeline, held):
        """(price index, cases) on day t at this state, or None if the state was not enumerated."""
        x = self.keys.get(self.key(on_hand, pipeline, held))
        if x is None:
            return None
        return int(self.price[t - self.sku.t0, x]), int(self.order[t - self.sku.t0, x])


def _layout(sku):
    return (max(sku.S, 1), sku.L - 1, int(sku.hold))


def _x0(sku):
    _na, _npl, hd = _layout(sku)
    return np.array(list(sku.on_hand) + list(sku.pipeline) + ([sku.prev] if hd else []), dtype=np.int64)


def _take(bins, x):
    """Remove x[r] units from row r, first column first (env_spec 3 step 6, as the simulator does)."""
    kept = np.maximum(np.cumsum(bins, axis=1) - x[:, None], 0)
    return np.diff(kept, axis=1, prepend=0)


def post_sale(sku, X, s):
    """Rows X of morning states and sales s -> (carried rows Z, written off, end-of-day on hand).
    Z holds the aged on-hand (S-1 columns, or one total) and the pipeline, before tomorrow's arrival."""
    na, npl, _ = _layout(sku)
    oh, pipe = X[:, :na], X[:, na:na + npl]
    if sku.S == 0:
        left = oh - s[:, None]
        return np.hstack([left, pipe]), np.zeros(len(s), dtype=np.int64), left[:, 0]
    new = np.floor(sku.phi * s + 0.5).astype(np.int64)
    oh = _take(oh, new)
    oh = _take(oh[:, ::-1], s - new)[:, ::-1]
    z = oh[:, sku.S - 1].copy()
    end = oh.sum(axis=1) - z
    return np.hstack([oh[:, :sku.S - 1], pipe]), z, end


def next_state(sku, Z, q, j):
    """Carried rows Z, order q (cases) and today's applied index j -> tomorrow's morning rows."""
    _na, npl, hd = _layout(sku)
    nz = Z.shape[1] - npl
    carried, pipe = Z[:, :nz], Z[:, nz:]
    units = (q * sku.pack)[:, None]
    arrival, pipe = (units, pipe) if npl == 0 else (pipe[:, -1:], np.hstack([units, pipe[:, :-1]]))
    oh = carried + arrival if sku.S == 0 else np.hstack([arrival, carried])
    cols = [oh, pipe] + ([j[:, None]] if hd else [])
    return np.hstack(cols).astype(np.int64)


def _ip(sku, X):
    na, npl, _ = _layout(sku)
    return X[:, :na + npl].sum(axis=1)


def _qmax(sku, X, cap_plan):
    room = np.maximum(0, min(sku.cap, cap_plan) - _ip(sku, X))
    return np.minimum(sku.q_max, room // sku.pack)


def _s_cut(sku, tail, hi):
    """Largest sales outcome kept: every outcome above it has probability at most `tail` on every day
    and price (all outcomes when tail = 0)."""
    if tail <= 0:
        return hi
    lam = np.outer(sku.lam[sku.t0:], sku.lift[list(set(sku.allowed) | {sku.prev})]).ravel()
    q = 1.0 - tail / max(1e-300, 1.0 - sku.pi)
    if q <= 0:
        return hi
    return int(min(hi, np.max(nbinom.ppf(q, sku.k, sku.k / (sku.k + lam)))))


_MIX = np.random.default_rng(20261224).integers(1, 2**63, size=64, dtype=np.uint64) | np.uint64(1)


def _hash(A):
    """One 64-bit key per row: a random odd linear combination of its entries, modulo 2^64. Every
    use below checks that rows with equal keys are equal, so a collision fails loudly instead of
    merging two states."""
    with np.errstate(over="ignore"):
        return (A.astype(np.uint64) * _MIX[:A.shape[1]]).sum(axis=1, dtype=np.uint64)


def _unique(A):
    """Distinct rows of A (first occurrences, in key order) and each row's index among them."""
    h = _hash(A)
    _, first, inv = np.unique(h, return_index=True, return_inverse=True)
    U = A[first]
    assert np.array_equal(U[inv], A), "a 64-bit key collision between two different states"
    return U, inv


def _rows_unique(A):
    return _unique(A)[0] if len(A) else A


def _lookup(X, rows):
    """Index in X (distinct rows) of each row of `rows`, or -1 where it is not in X."""
    if not len(rows):
        return np.zeros(0, dtype=np.int64)
    hx = _hash(X)
    order = np.argsort(hx, kind="stable")
    hs = hx[order]
    hr = _hash(rows)
    pos = np.minimum(np.searchsorted(hs, hr), len(hs) - 1)
    idx = np.where(hs[pos] == hr, order[pos], -1)
    hit = idx >= 0
    assert np.array_equal(X[idx[hit]], rows[hit]), "a 64-bit key collision between two different states"
    return idx


def _pairs(sku, X, s_cut):
    """(x index, sales) for every state and kept outcome 0..min(stock, s_cut)."""
    na = _layout(sku)[0]
    stock = X[:, :na].sum(axis=1)
    n = np.minimum(stock, s_cut) + 1
    px = np.repeat(np.arange(len(X)), n)
    ps = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    return px, ps


class TooBig(Exception):
    pass


def enumerate_states(sku, cap_plan, s_cut, limit=None):
    """Every morning state reachable from day t0's under every price, every allowed order and every
    kept sales outcome, held prices included. Closed under the transition, so the DP never leaves it."""
    held = sorted(set(sku.allowed) | {sku.prev})
    X = _x0(sku)[None, :]
    frontier = X
    while len(frontier):
        px, ps = _pairs(sku, frontier, s_cut)
        Z, _, _ = post_sale(sku, frontier[px], ps)
        Z, inv = _unique(Z)
        qm = np.zeros(len(Z), dtype=np.int64)
        np.maximum.at(qm, inv, _qmax(sku, frontier, cap_plan)[px])
        reps = qm + 1
        zi = np.repeat(np.arange(len(Z)), reps)
        q = np.arange(reps.sum()) - np.repeat(np.cumsum(reps) - reps, reps)
        if sku.hold:
            j = np.tile(np.array(held), len(zi))
            zi, q = np.repeat(zi, len(held)), np.repeat(q, len(held))
        else:
            j = np.zeros(len(zi), dtype=np.int64)
        cand = _rows_unique(next_state(sku, Z[zi], q, j))
        if limit is not None and len(cand) > limit:                   # every candidate is reachable
            raise TooBig(len(cand))
        new = cand[_lookup(X, cand) < 0]
        X = np.vstack([X, new])
        frontier = new
        if limit is not None and len(X) > limit:
            raise TooBig(len(X))
    return X


def _build(sku, cap_plan, s_cut, limit=None):
    X = enumerate_states(sku, cap_plan, s_cut, limit)
    X = X[np.lexsort(X.T[::-1])]
    keys = {row.tobytes(): n for n, row in enumerate(X)}
    px, ps = _pairs(sku, X, s_cut)
    Z, z, end = post_sale(sku, X[px], ps)
    Z, pz = _unique(Z)
    held = sorted(set(sku.allowed) | {sku.prev}) if sku.hold else [0]
    C = int(_qmax(sku, X, cap_plan).max())
    NX = np.full((len(Z), C + 1, len(held)), -1, dtype=np.int64)
    zz, qq, hh = (a.ravel() for a in np.meshgrid(np.arange(len(Z)), np.arange(C + 1), np.arange(len(held)),
                                                   indexing="ij"))
    NX[zz, qq, hh] = _lookup(X, next_state(sku, Z[zz], qq, np.array(held)[hh]))
    return X, keys, px, ps, z, end, Z, pz, NX, held, C


def solve(sku, *, cap_plan=None, tail=0.0, limit=None, line=True):
    """Backward induction from day T-1 to day t0 over the enumerated states. Returns a Plan. line=False
    sends a non-perishable with L = 1 down the general path too (the tests compare the two)."""
    cap_plan = sku.cap if cap_plan is None else min(cap_plan, sku.cap)
    if line and sku.S == 0 and sku.L == 1:
        return _solve_line(sku, cap_plan, tail)
    stock_hi = int(max(cap_plan, sum(sku.on_hand) + sum(sku.pipeline)))
    s_cut = _s_cut(sku, tail, stock_hi)
    X, keys, px, ps, z, end, Z, pz, NX, held, C = _build(sku, cap_plan, s_cut, limit)
    n = len(X)
    na = _layout(sku)[0]
    stock = X[:, :na].sum(axis=1)
    qmax = _qmax(sku, X, cap_plan)
    feasible = np.arange(C + 1)[None, :] <= qmax[:, None]
    pen = np.where(feasible, -np.where(np.arange(C + 1) > 0, sku.K, 0.0)[None, :], -np.inf)  # fee or forbidden
    hcol = X[:, -1] if sku.hold else None
    counts = np.bincount(px, minlength=n)
    indptr = np.concatenate([[0], np.cumsum(counts)])
    starts = indptr[:-1]                                             # every state has at least one outcome
    hi = int(stock.max())
    ext = ps + (hi + 1) * (ps == stock[px])                          # into [pmf, P(D >= .)]: sell-out uses the tail
    base = -(1 + sku.d) * sku.c * z - sku.h * end                    # write-off and holding, per pair
    mat = sp.csr_matrix((np.ones(len(pz)), pz, indptr), shape=(n, len(Z)))
    days = sku.T - sku.t0
    P_idx = np.zeros((days, n), dtype=np.int8)
    Q_idx = np.zeros((days, n), dtype=np.int16)
    V = np.zeros(n)
    rows = np.arange(n)
    for t in range(sku.T - 1, sku.t0 - 1, -1):
        G = np.where(NX >= 0, V[np.maximum(NX, 0)], NEG)            # (Z, C+1, held)
        rest = base - ((1 - sku.v_T) * sku.c * end if t == sku.T - 1 else 0.0)
        best = np.full(n, -np.inf)
        bj = np.zeros(n, dtype=np.int64)
        bq = np.zeros(n, dtype=np.int64)
        js = held if sku.hold and not sku.saturday[t] else list(sku.allowed)
        for j in js:
            pmf, ge = pmf_ge(sku.lam[t] * sku.lift[j], sku.k, sku.pi, hi)
            P = np.concatenate([pmf, ge])[ext]
            gain = sku.prices[j] - sku.c + sku.pi_L * sku.p_ref
            R = np.add.reduceat(P * (gain * ps + rest), starts) - sku.pi_L * sku.p_ref * sku.mean(t, j)
            k = held.index(j) if sku.hold else 0
            mat.data = P
            M = mat @ G[:, :, k]
            M += pen
            q = np.argmax(M, axis=1)
            val = R + M[rows, q]
            if sku.hold and not sku.saturday[t]:
                val = np.where(hcol == j, val, -np.inf)
            better = val > best
            best, bj, bq = np.where(better, val, best), np.where(better, j, bj), np.where(better, q, bq)
        V = best
        P_idx[t - sku.t0], Q_idx[t - sku.t0] = bj, bq
    x0 = keys[_x0(sku).tobytes()]
    return Plan(sku, float(V[x0]), int(cap_plan), n, keys, P_idx, Q_idx, _layout(sku))


def evaluate(sku, act):
    """The exact expected profit from day t0 of a fixed policy on the SKU's full MDP (T3.3 round 1: the
    branches against the exact DP). `act(t, X)` gives every morning state row's (index, cases). The
    states, outcomes and transition are `solve`'s at the full capacity with nothing left out; only the
    action at each state is the policy's instead of the arg max. Orders are clipped to the capacity and
    a held index is enforced, as the simulator does."""
    stock_hi = int(max(sku.cap, sum(sku.on_hand) + sum(sku.pipeline)))
    X, keys, px, ps, z, end, _Z, pz, NX, held, _C = _build(sku, sku.cap, stock_hi)
    n, na = len(X), _layout(sku)[0]
    stock = X[:, :na].sum(axis=1)
    qmax = _qmax(sku, X, sku.cap)
    starts = np.concatenate([[0], np.cumsum(np.bincount(px, minlength=n))])[:-1]
    hi = int(stock.max())
    ext = ps + (hi + 1) * (ps == stock[px])
    base = -(1 + sku.d) * sku.c * z - sku.h * end
    V = np.zeros(n)
    for t in range(sku.T - 1, sku.t0 - 1, -1):
        j, q = act(t, X)
        j = X[:, -1] if sku.hold and not sku.saturday[t] else np.asarray(j)
        q = np.minimum(np.asarray(q), qmax)
        rest = base - ((1 - sku.v_T) * sku.c * end if t == sku.T - 1 else 0.0)
        P = np.empty(len(px))
        jp = j[px]
        for jj in np.unique(j):
            pmf, ge = pmf_ge(sku.lam[t] * sku.lift[jj], sku.k, sku.pi, hi)
            sel = jp == jj
            P[sel] = np.concatenate([pmf, ge])[ext[sel]]
        gain = sku.prices[j] - sku.c + sku.pi_L * sku.p_ref
        R = np.add.reduceat(P * (gain[px] * ps + rest), starts) - sku.pi_L * sku.p_ref * (1 - sku.pi) * sku.lam[t] * sku.lift[j]
        k = np.searchsorted(np.array(held), j) if sku.hold else np.zeros(n, dtype=np.int64)
        nxt = NX[pz, q[px], k[px]]
        assert (nxt >= 0).all(), "a policy reached a state outside the enumeration"
        V = R + np.bincount(px, P * V[nxt], n) - sku.K * (q > 0)
    return float(V[keys[_x0(sku).tobytes()]])


def _solve_line(sku, cap_plan, tail):
    """A non-perishable with L = 1: state = units on hand (and the held index), exact over 0..cap_plan.
    E[V(n - min(D, n) + q pack)] for every n and q from one cumulative table per price and day."""
    held = sorted(set(sku.allowed) | {sku.prev}) if sku.hold else [None]
    top = int(max(cap_plan, sku.on_hand[0]))
    s_cut = _s_cut(sku, tail, top)
    n = np.arange(top + 1)
    m_idx = np.arange(top + 1)
    C = int(min(sku.q_max, cap_plan // sku.pack))
    qmax = np.minimum(sku.q_max, np.maximum(0, cap_plan - n) // sku.pack)
    feasible = np.arange(C + 1)[None, :] <= qmax[:, None]
    fee = np.where(np.arange(C + 1) > 0, sku.K, 0.0)[None, :]
    days = sku.T - sku.t0
    H = len(held)
    P_idx = np.zeros((days, (top + 1) * H), dtype=np.int8)
    Q_idx = np.zeros((days, (top + 1) * H), dtype=np.int16)
    V = np.zeros((top + 1, H))                      # V[n, held]
    s_rows = np.arange(min(s_cut, top) + 1)
    shifted = m_idx[None, :] - s_rows[:, None]      # (s, m) -> m - s
    valid = shifted >= 0
    q_units = np.arange(C + 1) * sku.pack
    for t in range(sku.T - 1, sku.t0 - 1, -1):
        b = sku.h + ((1 - sku.v_T) * sku.c if t == sku.T - 1 else 0.0)
        js = held if sku.hold and not sku.saturday[t] else list(sku.allowed)
        vals = {}
        for j in js:
            k = held.index(j) if sku.hold else 0
            Vn = V[:, k]
            pmf, ge = pmf_ge(sku.lam[t] * sku.lift[j], sku.k, sku.pi, top)
            pk = pmf[s_rows]
            # A[r, m] = sum_{s <= r} pmf(s) V(m - s): sales s < stock n use row n - 1 (or s_cut)
            A = np.cumsum(np.where(valid, pk[:, None] * Vn[np.maximum(shifted, 0)], 0.0), axis=0)
            r = np.minimum(n, s_cut + 1) - 1                       # last kept s below n
            m = n[:, None] + q_units[None, :]                     # (n, q) inventory after the order
            cont = np.where(r[:, None] >= 0, A[np.maximum(r, 0)[:, None], np.minimum(m, top)], 0.0)
            tailp = np.where(n <= s_cut, ge[n], 0.0)              # P(D >= n): sales = n, nothing left
            cont = cont + tailp[:, None] * Vn[np.minimum(q_units, top)][None, :]
            M = np.where(feasible & (m <= top), cont - fee, -np.inf)
            q = np.argmax(M, axis=1)
            # immediate reward: E[min(D, n)] = sum_{x=1..n} P(D >= x), and E[end] = n - E[s]
            Es = np.concatenate([[0.0], np.cumsum(ge[1:])])
            R =((sku.prices[j] - sku.c + sku.pi_L * sku.p_ref) * Es - b * (n - Es)
                 - sku.pi_L * sku.p_ref * sku.mean(t, j))
            vals[j] = (R + M[n, q], q)
        newV = np.full((top + 1, H), -np.inf)
        pj = np.zeros((top + 1, H), dtype=np.int64)
        pq = np.zeros((top + 1, H), dtype=np.int64)
        for k, hk in enumerate(held):
            cands = [hk] if sku.hold and not sku.saturday[t] else list(sku.allowed)
            for j in cands:
                v, q = vals[j]
                better = v > newV[:, k]
                newV[:, k] = np.where(better, v, newV[:, k])
                pj[:, k], pq[:, k] = np.where(better, j, pj[:, k]), np.where(better, q, pq[:, k])
        V = newV
        P_idx[t - sku.t0], Q_idx[t - sku.t0] = pj.ravel(), pq.ravel()
    keys = {}
    for nn in range(top + 1):
        for k, hk in enumerate(held):
            row = [nn] + ([hk] if sku.hold else [])
            keys[np.asarray(row, dtype=np.int64).tobytes()] = nn * H + k
    k0 = held.index(sku.prev) if sku.hold else 0
    return Plan(sku, float(V[sku.on_hand[0], k0]), int(cap_plan), (top + 1) * H, keys, P_idx, Q_idx,
                _layout(sku))


def work(sku, cap_plan, s_cut, limit):
    """Pairs times order choices of the general path: the cost of one price-day of backward induction."""
    X = enumerate_states(sku, cap_plan, s_cut, limit)
    px, _ = _pairs(sku, X, s_cut)
    return len(px) * (int(_qmax(sku, X, cap_plan).max()) + 1), len(X)


def plan(sku, *, budget=BUDGET, tail=TAIL):
    """The oracle's planner: the exact DP of the SKU's MDP when its work fits `budget`, else the exact
    DP restricted to the largest planning capacity cap_plan, in whole cases, whose work does. cap_plan
    is searched upward from one case (doubling, then bisection), and an enumeration gives up once its
    states alone imply more work than the budget, so none much larger than the budget is attempted. If
    even one case does not fit, the planner keeps one case. Returns the solved Plan."""
    if sku.S == 0 and sku.L == 1:
        return solve(sku, tail=tail)
    ip0 = sum(sku.on_hand) + sum(sku.pipeline)
    s_cut = _s_cut(sku, tail, int(max(sku.cap, ip0)))

    def fits(cases):
        cp = min(sku.cap, cases * sku.pack)
        orders = min(sku.q_max, cp // sku.pack) + 1          # work >= states x the empty state's choices
        try:
            w, _ = work(sku, cp, min(s_cut, int(max(cp, ip0))), max(1, budget // orders))
        except TooBig:
            return False
        return w <= budget

    top = -(-sku.cap // sku.pack)                           # cases that reach the full capacity
    lo, hi = 0, 1
    while hi < top and fits(hi):
        lo, hi = hi, 2 * hi
    if hi >= top and fits(top):
        return solve(sku, tail=tail)
    if lo == 0:
        return solve(sku, cap_plan=sku.pack, tail=tail)
    hi = min(hi, top)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if fits(mid) else (lo, mid)
    return solve(sku, cap_plan=lo * sku.pack, tail=tail)


CANDIDATE_DAYS = (2, 3, 4, 5, 6, 8, 10, 14, 21, 28)  # days of mean demand past L (D-0283); D-0288's 0.5, 1 and
#   1.5 were tested and removed by its rule: they changed no choice at any lead-time level (R-20261225-142207-2c6ac7)
AWARE_Z = (-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3)  # the age-aware family's safety factors (D-0288, event
#   2427); 2.5 and 3 are the declared extension's winning values, added once by its rule (event 2497); not extended again
AWARE_G = (0, 1, 2)                               # and its markdown steps (only 0 when list is the one index)
PATHS = 200                    # model-drawn demand paths for choosing a plan, and as many again for valuing it
DRAWS = 20261225               # seed of those draws, with the SKU's position and day: no episode's shocks enter


def _mean_at_list(sku):
    return float(np.mean([sku.mean(t, LIST) for t in range(sku.t0, sku.T)]))


def lead_demand(sku):
    """(T - t0,) mean demand at list over days t .. t+L-2 (to day T-1), the days the stock now on hand
    and in the pipeline must cover before an order placed on day t arrives. Zero at L = 1."""
    m = np.array([sku.mean(t, LIST) for t in range(sku.t0, sku.T)])
    return np.array([m[k:k + sku.L - 1].sum() for k in range(len(m))])


def age_blind(sku, days, tail=TAIL):
    """A candidate plan for a SKU the budget restricts (D-0231; for L > 1, D-0235): its ages ignored, so
    a non-perishable at L = 1 whose stock is the projected inventory position (on hand plus pipeline,
    less the mean demand at list before today's order lands, `lead_demand`), never ordered above `days`
    days of mean demand at list. _solve_line solves that exactly. It is a policy for the SKU, not a model
    of it: the SKU's true dynamics (write-offs, the true lead time) judge it in `simulate`."""
    limit = int(min(sku.cap, max(sku.pack, np.ceil(days * _mean_at_list(sku)))))
    ip = sum(sku.on_hand) + sum(sku.pipeline)
    start = max(0, ip - round(lead_demand(sku)[0]))
    twin = replace(sku, S=0, L=1, on_hand=(start,), pipeline=())
    return solve(twin, cap_plan=limit, tail=tail)


class AgeAware:
    """A candidate of the age-aware family for a perishable SKU the budget restricts (D-0288; ledger
    event 2427 section 1(A), with the lead's clarification of the horizon). All at true parameters:
    base index b, the allowed index with the largest (price - c) x lift, ties nearest list; m_t the
    mean demand on day t at b. Order: the fewest cases that bring on hand + pipeline - W up to the mean
    demand over days t .. min(t+L, T-1) plus z true standard deviations of it, clipped to room and
    Q_max, none if t + L > T - 1. W, projected outdating: the largest excess, and at least 0, of E(k),
    the units with at most k days left (ages S-k .. S-1), over the demand of days t .. t+k-1, for
    k = 1 .. min(L+1, S). Price: b, or b - g (not below the lowest allowed index) when E(k) exceeds
    that demand for k = 1 or 2. Only the k with t + k - 1 <= T - 1 count: a unit whose last day falls
    after the horizon is never written off. Imports nothing from the heuristic arms."""

    def __init__(self, sku, z, g):
        assert sku.S >= 1, "the age-aware family is for perishables"
        self.sku, self.z, self.g = sku, float(z), int(g)
        value = {j: (sku.prices[j] - sku.c) * sku.lift[j] for j in sku.allowed}
        top = [j for j in sku.allowed if value[j] == max(value.values())]
        near = [j for j in top if abs(j - LIST) == min(abs(i - LIST) for i in top)]
        assert len(near) == 1, "base index: a tie at equal distance from list, which event 2427 does not settle"
        self.b = near[0]
        self.low = max(min(sku.allowed), self.b - self.g)
        n, L, S = sku.T - sku.t0, sku.L, sku.S
        lam = [sku.lam[t] * sku.lift[self.b] for t in range(sku.t0, sku.T)]
        self.m = np.array([sku.mean(t, self.b) for t in range(sku.t0, sku.T)])
        self.var = np.array([(1 - sku.pi) * (x + x * x / sku.k) + sku.pi * (1 - sku.pi) * x * x for x in lam])
        last = [min(i + L, n - 1) + 1 for i in range(n)]
        self.level = np.array([sum(self.m[i:last[i]]) + self.z * math.sqrt(sum(self.var[i:last[i]]))
                               for i in range(n)])
        self.kw = min(L + 1, S)                                  # W's k; the trigger's are 1 and 2
        kmax = max(self.kw, min(2, S))
        self.A = np.array([[sum(self.m[i:i + k]) if i + k <= n else np.nan for k in range(1, kmax + 1)]
                           for i in range(n)])                   # demand of days t .. t+k-1, nan past T-1

    def _ks(self, i, ks):
        return [k for k in ks if not np.isnan(self.A[i, k - 1])]

    def W(self, t, on_hand):
        i, S = t - self.sku.t0, self.sku.S
        return max([0.0] + [sum(on_hand[S - k:]) - self.A[i, k - 1] for k in self._ks(i, range(1, self.kw + 1))])

    def act(self, t, on_hand, pipeline):
        sku, i, S = self.sku, t - self.sku.t0, self.sku.S
        trigger = any(sum(on_hand[S - k:]) > self.A[i, k - 1] for k in self._ks(i, [k for k in (1, 2) if k <= S]))
        j = self.low if trigger else self.b
        if t + sku.L > sku.T - 1:
            return j, 0
        ip = sum(on_hand) + sum(pipeline)
        room = min(sku.q_max, max(0, sku.cap - ip) // sku.pack)
        return j, min(room, max(0, math.ceil((self.level[i] - (ip - self.W(t, on_hand))) / sku.pack)))

    def rows(self, t, X):
        """act for every state row at once (a test checks them equal row by row)."""
        sku, i, S = self.sku, t - self.sku.t0, self.sku.S
        E = np.cumsum(X[:, :S][:, ::-1], axis=1)               # E[:, k-1]: ages S-k .. S-1
        trigger = np.zeros(len(X), dtype=bool)
        for k in self._ks(i, [k for k in (1, 2) if k <= S]):
            trigger |= E[:, k - 1] > self.A[i, k - 1]
        j = np.where(trigger, self.low, self.b).astype(np.int64)
        if t + sku.L > sku.T - 1:
            return j, np.zeros(len(X), dtype=np.int64)
        W = np.zeros(len(X))
        for k in self._ks(i, range(1, self.kw + 1)):
            W = np.maximum(W, E[:, k - 1] - self.A[i, k - 1])
        ip = X[:, :S + sku.L - 1].sum(axis=1)
        room = np.minimum(sku.q_max, np.maximum(0, sku.cap - ip) // sku.pack)
        q = np.maximum(0, np.ceil((self.level[i] - (ip - W)) / sku.pack)).astype(np.int64)
        return j, np.minimum(room, q)


def age_aware_candidates(sku, zs, gs):
    """The family's candidates for one SKU: none for a non-perishable; g = 0 only where list is the
    one allowed index (oracle-list), since a markdown step cannot go below it."""
    if sku.S < 1:
        return []
    gs = gs if len(sku.allowed) > 1 else tuple(g for g in gs if g == 0)
    return [Choice(sku, None, False, f"age-aware-z{z:+g}-g{g}", float("nan"), float("nan"), rule=AgeAware(sku, z, g))
            for z in zs for g in gs]


@dataclass
class Choice:
    """The plan the oracle plays for one SKU, how it reads the state, and what its value is."""
    sku: object       # the true SKU
    plan: object      # a Plan, or None for a base-stock rule
    blind: bool       # the plan is age-blind: it reads the projected inventory position
    method: str       # "exact", "restricted", "age-blind-<days>" or "base-stock-<days>"
    value: float      # expected profit from day t0: exact for exact and restricted, else estimated
    se: float         # standard error of `value` (0 when exact)
    level: float = 0.0  # a base-stock rule's order-up-to inventory position, units
    ahead: object = None  # lead_demand(sku), for an age-blind plan
    misses: int = 0     # path-days on which simulate met a state the plan did not know (choice + valuation)
    rule: object = None  # an AgeAware rule, for the age-aware family (D-0288)

    def act(self, t, on_hand, pipeline, held):
        sku = self.sku
        if self.rule is not None:
            return self.rule.act(t, on_hand, pipeline)
        if self.method == "exact" or self.method == "restricted":
            return self.plan.act(t, on_hand, pipeline, held)
        ip = sum(on_hand) + sum(pipeline)
        room = min(sku.q_max, max(0, sku.cap - ip) // sku.pack)
        if self.blind:
            # The twin's order of day tau lands on day tau + 1; the real order of day t lands on day t + L.
            # So today's order is the twin's order of day t + L - 1 at the stock projected to that morning
            # (prof-or T3.3 r1), and today's price is the twin's price of day t at the stock on hand today.
            # Both stocks are clipped to the twin's largest state; past the horizon nothing is ordered.
            if self.ahead is None:
                self.ahead = lead_demand(sku)
            top = max(self.plan.cap_plan, self.plan.sku.on_hand[0])
            j = self.plan.act(t, (min(sum(on_hand), top),), (), held)[0]
            tau = t + sku.L - 1
            if tau > sku.T - 1:
                return j, 0
            proj = min(top, max(0, ip - round(self.ahead[t - sku.t0])))
            return j, min(self.plan.act(tau, (proj,), (), held)[1], room)
        j = held if sku.hold and not sku.saturday[t] else LIST          # base-stock: list price
        return j, min(room, int(np.ceil(max(0.0, self.level - ip) / sku.pack)))


def _actor(choice):
    """Choice -> a function of (t, state rows) giving every row's (index, cases) and the rows it did not
    know, for `simulate`. The DP branches read their tables row by row; the others play their vectorised
    form, which a test checks equal to `_row_actor` to the last bit of profit (D-0288: speed only)."""
    if choice.method in ("exact", "restricted"):
        return _row_actor(choice)
    act = actions(choice)

    def vec(t, X):
        j, q = act(t, X)
        return j, q, 0
    return vec


def _row_actor(choice):
    """Choice -> a function of (t, state rows), row by row through Choice.act."""
    sku, na = choice.sku, _layout(choice.sku)[0]
    npl = sku.L - 1

    def act(t, X):
        out = [choice.act(t, row[:na], row[na:na + npl], row[-1] if sku.hold else None) for row in X.tolist()]
        miss = [a is None for a in out]
        out = [(LIST, 0) if a is None else a for a in out]
        return np.array([a[0] for a in out]), np.array([a[1] for a in out]), int(sum(miss))
    return act



def actions(choice):
    """An age-blind or base-stock Choice as a function of (t, state rows) -> (index, cases) for every row
    at once, for `evaluate` on large state spaces. Identical to Choice.act row by row (a test checks it)."""
    sku = choice.sku
    na, npl = _layout(sku)[0], sku.L - 1
    if choice.rule is not None:
        return choice.rule.rows
    if choice.method in ("exact", "restricted"):
        raise ValueError("actions() covers the age-blind, base-stock and age-aware branches only")
    if choice.blind:
        twin = choice.plan.sku
        held = sorted(set(twin.allowed) | {twin.prev}) if twin.hold else [None]
        H, top = len(held), max(choice.plan.cap_plan, twin.on_hand[0])
        ahead = lead_demand(sku)

    def act(t, X):
        oh, ip = X[:, :na].sum(axis=1), X[:, :na + npl].sum(axis=1)
        room = np.minimum(sku.q_max, np.maximum(0, sku.cap - ip) // sku.pack)
        if not choice.blind:
            j = X[:, -1] if sku.hold and not sku.saturday[t] else np.full(len(X), LIST)
            return j, np.minimum(room, np.ceil(np.maximum(0.0, choice.level - ip) / sku.pack).astype(np.int64))
        k = np.searchsorted(np.array(held), X[:, -1]) if twin.hold else np.zeros(len(X), dtype=np.int64)
        j = choice.plan.price[t - twin.t0, np.minimum(oh, top) * H + k].astype(np.int64)
        tau = t + sku.L - 1
        if tau > sku.T - 1:
            return j, np.zeros(len(X), dtype=np.int64)
        proj = np.clip(ip - round(ahead[t - sku.t0]), 0, top)
        return j, np.minimum(choice.plan.order[tau - twin.t0, proj * H + k].astype(np.int64), room)
    return act


def simulate(sku, act, u):
    """Each path's profit for SKU `sku` under policy `act`, over paths of demand drawn from the true
    model: u (paths, days) uniforms, mapped by env_spec 5.1's inverse CDF at each path's applied price.
    The day is env_spec 3's at true values (post_sale and next_state, tested against the simulator).
    Returns (profit per path, states the policy did not know)."""
    M, na = len(u), _layout(sku)[0]
    X = np.repeat(_x0(sku)[None, :], M, axis=0)
    total, missed = np.zeros(M), 0
    for t in range(sku.t0, sku.T):
        j, q, miss = act(t, X)
        missed += miss
        if sku.hold and not sku.saturday[t]:
            j = X[:, -1]
        q = np.minimum(q, _qmax(sku, X, sku.cap))
        D = quantile(u[:, t - sku.t0], sku.lam[t] * sku.lift[j], sku.k, sku.pi)
        s = np.minimum(D, X[:, :na].sum(axis=1)).astype(np.int64)
        Z, z, end = post_sale(sku, X, s)
        b = sku.h + ((1 - sku.v_T) * sku.c if t == sku.T - 1 else 0.0)
        total += ((sku.prices[j] - sku.c) * s - (1 + sku.d) * sku.c * z - b * end - sku.K * (q > 0)
                  - sku.pi_L * sku.p_ref * (D - s))
        X = next_state(sku, Z, q, j)
    return total, missed


def choose(sku, key, *, budget=BUDGET, tail=TAIL, days=None, aware=None):
    """The oracle's plan for one SKU (D-0231, D-0232). The exact DP when it fits the budget. Otherwise,
    the best of the restricted exact DP and the age-blind candidates, by mean profit over PATHS
    model-drawn paths (the same paths for every candidate). The winner's value is exact if it is the
    restricted DP; else it is estimated on PATHS fresh paths, so the choice does not bias it."""
    days = CANDIDATE_DAYS if days is None else days
    p = plan(sku, budget=budget, tail=tail) if budget else solve(sku, tail=tail)
    if p.cap_plan >= sku.cap:
        return Choice(sku, p, False, "exact", p.value0, 0.0)
    rng = np.random.default_rng([DRAWS, *key])
    pick, value = rng.random((PATHS, sku.T - sku.t0)), rng.random((PATHS, sku.T - sku.t0))
    cands = [Choice(sku, p, False, "restricted", p.value0, 0.0)]
    cands += [Choice(sku, age_blind(sku, d, tail), True, f"age-blind-{d}", float("nan"), float("nan"))
              for d in days]
    if sku.L > 1:                                                       # D-0235: base-stock rules at list
        mean = _mean_at_list(sku)
        cands += [Choice(sku, None, False, f"base-stock-{d}", float("nan"), float("nan"), (sku.L - 1 + d) * mean)
                  for d in days]
    cands += age_aware_candidates(sku, *(aware or (AWARE_Z, AWARE_G)))  # D-0288: perishables only
    runs = [simulate(sku, _actor(c), pick) for c in cands]
    k = int(np.argmax([r[0].mean() for r in runs]))
    best = cands[k]
    best.misses = runs[k][1]
    if best.method != "restricted":
        v, miss = simulate(sku, _actor(best), value)
        best.value, best.se = float(v.mean()), float(v.std(ddof=1) / np.sqrt(PATHS))
        best.misses += miss
    return best


class Oracle:
    """The model-oracle's play (protocol 4.5). On the first morning it plans every SKU from
    privileged("model") (`choose`); each morning after, it looks up the plan at the observed state. A
    state the plan does not know (only a sales outcome below TAIL leads there) is re-planned from that day.
    `cache` (optional, a dict) reuses plans across episodes of one world that start from the same morning;
    a plan depends on nothing else (D-0136: no privileged key depends on the seed)."""

    def __init__(self, action_space, *, list_only, budget=BUDGET, tail=TAIL, cache=None):
        self.q_max = int(action_space["order"].nvec[0]) - 1
        self.list_only, self.budget, self.tail, self.cache = list_only, budget, tail, cache
        self.plans, self.first, self.t, self.replans, self.replan_log = None, None, 0, 0, []

    def _choose(self, sku, i):
        key = (i, sku.t0, sku.on_hand, sku.pipeline, sku.cap, sku.prev, self.list_only, self.budget, self.tail)
        if self.cache is not None and key in self.cache:
            return self.cache[key]
        c = choose(sku, (i, sku.t0), budget=self.budget, tail=self.tail)
        if self.cache is not None:
            self.cache[key] = c
        return c

    def act(self, obs, privileged):
        if self.plans is None:
            priv = privileged()
            assert priv["t"] == 0, "the oracle plans from the morning of day 0"
            self.plans = [self._choose(s, i)
                          for i, s in enumerate(skus(obs, priv, q_max=self.q_max, list_only=self.list_only))]
            self.first = list(self.plans)
        price, order = [], []
        for i, c in enumerate(self.plans):
            a = c.act(self.t, *state(obs, i, c.sku.L, c.sku.S))
            if a is None:
                oh, pipe, held = state(obs, i, c.sku.L, c.sku.S)
                self.replan_log.append({"sku": i, "day": self.t, "method": c.method, "on_hand": list(oh),
                                        "pipeline": list(pipe), "held": held})
                priv = privileged()
                assert priv["t"] == self.t
                c = self.plans[i] = self._choose(skus(obs, priv, q_max=self.q_max, list_only=self.list_only)[i], i)
                self.replans += 1
                a = c.act(self.t, *state(obs, i, c.sku.L, c.sku.S))
            price.append(a[0])
            order.append(a[1])
        self.t += 1
        return {"price": np.array(price, dtype=np.int64), "order": np.array(order, dtype=np.int64)}

    def report(self):
        """What the planner did. expected_profit is the sum of the SKUs' values at day 0: exact for SKUs
        planned exactly or restricted (up to TAIL), estimated for age-blind and base-stock ones, whose
        standard errors give expected_profit_se. Per SKU: the method, the capacity, the planning capacity
        (the stock limit of an age-blind plan, the level of a base-stock rule), the states, the value and
        its standard error."""
        return {"expected_profit": float(sum(c.value for c in self.first)),
                "expected_profit_se": float(np.sqrt(sum(c.se ** 2 for c in self.first))),
                "expected_profit_exact": bool(all(c.se == 0.0 for c in self.first)),
                "replans": self.replans, "replan_events": self.replan_log,
                "restricted_skus": int(sum(c.method != "exact" for c in self.first)),
                "age_blind_skus": int(sum(c.blind for c in self.first)),
                "base_stock_skus": int(sum(c.method.startswith("base") for c in self.first)),
                "skus": [{"method": c.method, "cap": c.sku.cap,
                          "cap_plan": c.plan.cap_plan if c.plan else int(np.ceil(c.level)),
                          "states": c.plan.states if c.plan else 0, "value": c.value, "se": c.se,
                          "misses": c.misses}
                         for c in self.first]}
