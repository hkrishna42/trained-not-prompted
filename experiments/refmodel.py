"""The per-SKU model that the three reference arms plan with (T3.3; env_spec 14.4, protocol 4.5).

Everything here is read from the morning observation (env_spec 10) and the privileged dict of env_spec
14.4, never from the simulator object. SKUs are independent (env_spec 1, D-0035): no constraint and no
cost couples two of them, so a store's plan is the plans of its SKUs side by side.

The demand map is env_spec 14.4's, written out again (D-0137): D = CDF^-1(U; exp(log_mean_at_list) x
min((p / p_ref)^elasticity, lambda_max), dispersion, zero_share) at the applied price p, the rounded
grid price of section 6 (D-0138). It is computed with the same array shapes the simulator uses, so the
floating point is the same, and experiments/tests/test_refmodel.py checks it against the record.
"""
from dataclasses import dataclass

import numpy as np
from scipy.stats import nbinom

GRID_PCT = np.array([50, 60, 70, 80, 90, 100, 110, 120], dtype=np.int64)  # 100 x P06's grid (env_spec 6)
LIST = 5                                                                 # list price, always allowed
SATURDAY = 5                                                             # Python weekday of M5 wday 1


def cents(list_price):
    """env_spec 6 (D-0138): grid prices in whole cents, floor((P m + 50) / 100), P = 100 p_ref."""
    p = np.rint(np.asarray(list_price, dtype=np.float64) * 100).astype(np.int64)
    return (p[..., None] * GRID_PCT + 50) // 100


def lifts(obs, priv):
    """(N, 8): min((p_j / p_ref)^beta, lambda_max) at true beta. One (N,) vector per grid index, the
    shape the simulator computes it in."""
    p_ref, c = np.asarray(obs["list_price"], dtype=np.float64), cents(obs["list_price"])
    beta = priv["elasticity"]
    return np.stack([np.minimum((c[:, j] / 100.0 / p_ref) ** beta, priv["lambda_max"]) for j in range(8)], axis=1)


def demand_table(obs, priv):
    """(T, N, 8): demand on day t of SKU i at grid index j, from privileged("hindsight")'s shocks by
    env_spec 14.4's map. Row W + t of the channel's arrays is day t."""
    W, T = priv["W"], priv["T"]
    lam = np.exp(priv["log_mean_at_list"])[W:W + T]                  # same shape as the simulator's
    u, k, pi = priv["shocks"][W:W + T], priv["dispersion"], priv["zero_share"]
    lift = lifts(obs, priv)
    return np.stack([quantile(u, lam * lift[:, j], k, pi) for j in range(8)], axis=2).astype(np.int64)


def quantile(u, lam, k, pi):
    """env_spec 5.1's generalised inverse CDF (D-0137) at uniform u: 0 if u <= pi, else the negative
    binomial's quantile at min((u - pi) / (1 - pi), 1 - 2^-53), mean lam and size k."""
    q = np.clip((u - pi) / (1.0 - pi), 0.0, 1.0 - 2.0**-53)
    return np.where(u <= pi, 0.0, nbinom.ppf(q, k, k / (k + lam)))


def pmf_ge(lam, k, pi, n):
    """P(D = x) for x = 0..n and P(D >= x) for x = 0..n, for section 5.1's count family at mean lam."""
    x = np.arange(n + 1)
    p = k / (k + lam)
    pmf = (1.0 - pi) * nbinom.pmf(x, k, p)
    pmf[0] += pi
    ge = np.ones(n + 1)
    ge[1:] = (1.0 - pi) * nbinom.sf(x[:-1], k, p)
    return pmf, ge


@dataclass(frozen=True, eq=False)
class Sku:
    """One SKU's problem from day t0 on, at true values (env_spec 12). Units are units; orders are cases."""
    T: int
    t0: int
    prices: np.ndarray       # (8,) charged price at each grid index
    allowed: tuple           # grid indices the regime allows (range, and <= list if constrained)
    hold: bool               # constrained and non-perishable: the index may change only on a Saturday
    saturday: np.ndarray     # (T,) day t is a Saturday
    prev: int                # yesterday's applied index (the held price on day t0)
    lam: np.ndarray          # (T,) mean demand at list on day t, zero inflation not applied
    lift: np.ndarray         # (8,) price lift at each index
    k: float
    pi: float
    c: float                 # true unit cost
    h: float                 # holding cost per unit-day
    K: float                 # order fee per line
    d: float                 # disposal rate
    pi_L: float              # lost-sale penalty, share of list
    v_T: float               # terminal value, share of cost
    p_ref: float
    phi: float               # picking share, newest first
    pack: int
    cap: int                 # capacity on inventory position, units
    q_max: int               # largest order, cases
    L: int                   # true lead time
    S: int                   # true shelf life; 0 non-perishable
    on_hand: tuple           # ages 0..S-1 this morning, or (total,) for a non-perishable
    pipeline: tuple          # units ordered 1..L-1 days ago

    def mean(self, t, j):
        """E[D] on day t at index j: (1 - pi) lambda_t x lift_j (env_spec 5.1)."""
        return (1.0 - self.pi) * self.lam[t] * self.lift[j]

    def allowed_on(self, t, held):
        """Indices the simulator would apply on day t (env_spec 6, P47): the held index on a
        non-Saturday under hold, else every allowed index."""
        return (held,) if self.hold and not self.saturday[t] else self.allowed


def skus(obs, priv, *, q_max, list_only=False):
    """One Sku per position, from the observation of the morning of day priv["t"] and the privileged
    dict (either kind). list_only holds every price at list (oracle-list, D-0073)."""
    t0, T, W = int(priv["t"]), int(priv["T"]), int(priv["W"])
    lam = np.exp(priv["log_mean_at_list"])[W:W + T]
    lift = lifts(obs, priv)
    c = cents(obs["list_price"]) / 100.0
    wd0 = int(np.argmax(obs["weekday"]))
    saturday = np.array([(wd0 + t - t0) % 7 == SATURDAY for t in range(T)])
    constrained = bool(obs["pricing_regime"][0] == 1)
    out = []
    for i in range(len(obs["list_price"])):
        L, S = int(priv["lead_time"][i]), int(priv["shelf_life"][i])
        lo, hi = (int(x) for x in obs["price_range"][i])
        hi = min(hi, LIST) if constrained else hi
        on_hand, pipeline, prev = state(obs, i, L, S)
        out.append(Sku(
            T=T, t0=t0, prices=c[i], allowed=(LIST,) if list_only else tuple(range(lo, hi + 1)),
            hold=constrained and obs["shelf_life"][i] == 0, saturday=saturday, prev=prev,
            lam=lam[:, i].copy(), lift=lift[i], k=float(priv["dispersion"][i]), pi=float(priv["zero_share"][i]),
            c=float(priv["unit_cost"][i]), h=float(priv["holding_cost"][i]), K=float(priv["order_fee"]),
            d=float(priv["disposal_rate"]), pi_L=float(priv["lost_sale_penalty"]), v_T=float(priv["terminal_value"]),
            p_ref=float(obs["list_price"][i]), phi=float(priv["picking_share"]), pack=int(obs["case_pack"][i]),
            cap=int(obs["capacity"][i]), q_max=int(q_max), L=L, S=S,
            on_hand=on_hand, pipeline=pipeline))
    return out


def state(obs, i, L, S):
    """SKU i's morning state from the observation: on hand by age 0..S-1 (one total for a
    non-perishable), units ordered 1..L-1 days ago, and yesterday's applied index."""
    oh, pipe = np.asarray(obs["on_hand"][i]), np.asarray(obs["pipeline"][i])
    if S:
        assert not oh[S:].any(), "a perishable unit older than its true shelf life (env_spec 3 step 8)"
    assert not pipe[max(L - 1, 0):].any(), "an order older than the true lead time (env_spec 10)"
    prev = int(np.flatnonzero(np.isclose(GRID_PCT / 100.0, obs["price_hist"][i, -1]))[0])
    on_hand = tuple(int(x) for x in oh[:S]) if S else (int(oh.sum()),)
    return on_hand, tuple(int(x) for x in pipe[:L - 1]), prev
