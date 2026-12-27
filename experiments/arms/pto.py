"""`pto` (T3.2; protocol 4.9, D-0252): a stochastic predict-then-optimise planner. Observation fields only
(env_spec 10), nothing kept between episodes.

Every morning, on all the days seen this episode:
1. Forecast. Per department, the posterior mode and curvature of env_spec 5.1's log-mean (SKU level, trend and
   elasticity; department weekday, SNAP, event and season effects; the lift cap) under a negative binomial
   with normal priors. A sold-out day enters as P(D >= sales). Each SKU's dispersion k has weights on a grid.
2. Scenarios. Each draws every coefficient from the posterior and k from its weights, then demand by 5.1's
   inverse CDF, with one uniform per SKU and day shared by all prices, from a scrambled Sobol net per SKU that is
   shifted anew every morning.
3. Plan, SKU by SKU (they are independent, env_spec 1), by mean profit over the scenarios, simulated by
   env_spec 3's day and 7's accounting over lead time plus shelf life (plus 14 days if non-perishable): first a
   reorder policy and base price for the later days, any allowed one, then today's price and order jointly, given
   that policy. For a perishable whose case may well outlast its shelf life the later days may also mark down what
   would expire (plan(), simulate()). Only today's prices and orders are played.

The later days follow a base-stock policy at a base price, the class li2009perishablepricing and
feng2020lostsales (abstracts only) support for perishable and lost-sales joint pricing, its levels set by
simulation as in gioia2023perishable. Its inventory position leaves out units expected to be written off
before an order could land, the idea of protocol 4.10's W_i; the formula is ours, and the paper 4.10 credits
the idea to (broekmeulen2009perishablebatch) has not been read. The nearest precedent for the arm is
barati2026gyminvmgmt's blind stochastic planner.

shortcut: no zero-inflated family (env_spec 5.1's other candidate); small k stands in for it. Revisit if env_spec
5.3 selects it.
shortcut: FIFO picking (P43's default, the only value a registered run uses).
"""
import functools
import math
from collections import namedtuple

import numpy as np
from scipy.linalg import solve_triangular
from scipy.special import betainc, gammaln
from scipy.stats import nbinom
from scipy.stats.qmc import Sobol

PARAMS = {  # every tunable value; a tuning attempt may change only this file
    # powers of 2, so that every day's uniforms fill the strata once: candidates are screened on the first `coarse`
    # scenarios, and the best `finalists` compared on all of them (search())
    "scenarios": 1024, "coarse": 128, "finalists": 16,
    # a perishable is planned with later-day markdowns (plan()) unless expected demand over its shelf life exceeds one
    # case by this many standard deviations
    "margin_sd": 1.0,
    # its value is then averaged over horizon ends, from the shortest protocol 4.9 allows to this share of the shelf
    # life later
    "spread": 0.5,
    # prior sds of the log-mean's coefficients; the elasticity's is a share of the book elasticity, its mean
    "level_sd": 2.0, "trend_sd": 0.3, "elasticity_sd": 0.2, "weekday_sd": 0.3, "snap_sd": 0.2, "event_sd": 0.3,
    "season_sd": 0.2,
    "k_grid": (0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 20.0, 100.0),
    # later days: reorder below mean + z sd of demand over lead time + 1 days (-99: never), up to that level
    # plus a multiple of the EOQ, at a base price searched over every allowed index
    "z": (-99.0, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0), "gap": (0.0, 0.5, 1.0),
    "order_width": 4,                # today's order is searched this many cases either side of the policy's
}
GRID_PCT = np.array([50, 60, 70, 80, 90, 100, 110, 120])      # env_spec 6
LIST, SATURDAY = 5, 5
LOG_CAP = math.log(8.0)                                       # Lambda_max, P25
LOG0, LOG1, STEP = math.log(0.01), math.log(2e4), 0.05        # the demand table's log-mean grid
STREAM = int.from_bytes(b"pto", "big")

Sku = namedtuple("Sku", "price today cost holding fee disposal pack cap q_max L S horizon spread hold on_hand pipeline")


# ---------------------------------------------------------------------------------------- forecast
def log_mean(X, B, theta):
    """5.1's log mean and its Jacobian. Columns B hold the log price ratio: their part is capped at LOG_CAP."""
    lift = X[:, B] @ theta[B]
    over = lift > LOG_CAP
    J = X
    if over.any():
        J = X.copy()
        J[over, B] = 0.0
    return X @ theta - np.where(over, lift - LOG_CAP, 0.0), J


def fit(X, B, y, cens, k, mean, prec, theta):
    """Posterior mode and precision of the coefficients: Newton from `theta`, normal priors, sizes k known.
    With q = lam / (k + lam), an open day scores (y - lam)(1 - q) with information lam (1 - q); a sold-out day's
    P(D >= y) = I_q(y, k) scores g = y pmf(y) / P(D >= y), with information g (g - (y - lam)(1 - q))."""
    c = np.flatnonzero(cens & (y > 0))
    used = ~cens
    norm = gammaln(y[c] + k[c]) - gammaln(k[c]) - gammaln(y[c])
    for _ in range(50):
        eta, J = log_mean(X, B, theta)
        lam = np.exp(np.minimum(eta, LOG1))
        p = k / (k + lam)
        score = np.where(used, (y - lam) * p, 0.0)
        info = np.where(used, lam * p, 0.0)
        tail = np.maximum(betainc(y[c], k[c], 1 - p[c]), 1e-300)
        g = np.exp(norm + k[c] * np.log(p[c]) + y[c] * np.log1p(-p[c])) / tail
        score[c], info[c] = g, np.maximum(g * (g - (y[c] - lam[c]) * p[c]), 0.0)
        A = (J * info[:, None]).T @ J
        A[np.diag_indices_from(A)] += prec
        step = np.linalg.solve(A, J.T @ score - prec * (theta - mean))
        theta = theta + np.clip(step, -1.0, 1.0)
        if np.abs(step).max() < 1e-4:
            break
    return theta, A


def log_likelihood(y, cens, lam, k):
    """log P(D = y) on open days and log P(D >= y) on sold-out days."""
    p = k / (k + lam)
    open_ = gammaln(y + k) - gammaln(k) - gammaln(y + 1) + k * np.log(p) + y * np.log1p(-p)
    tail = np.log(np.maximum(betainc(np.maximum(y, 1), k, 1 - p), 1e-300))
    return np.where(cens, np.where(y > 0, tail, 0.0), open_)


def calendar(obs, days, snap, events):
    """Rows of the department effects' regressors for day offsets `days` from today: weekday, SNAP, events, season."""
    season = [f(2 * math.pi * h * (obs["day_of_year"][0] + days) / 365.25)
              for h in range(1, len(obs["season"]) // 2 + 1) for f in (np.sin, np.cos)]
    return np.column_stack([np.eye(7)[(int(np.argmax(obs["weekday"])) + days) % 7], snap, events, *season])


def ahead(obs, days):
    """calendar() from today on; past the lookahead, weekday and season only (protocol 4.9)."""
    F = len(obs["cal_snap"])
    snap, events = np.zeros(max(days, F)), np.zeros((max(days, F), obs["cal_events"].shape[1]))
    snap[:F], events[:F] = obs["cal_snap"], obs["cal_events"]
    return calendar(obs, np.arange(days), snap[:days], events[:days])


def log_ratio(obs):
    """(N, 8) log of env_spec 6's charged price over list."""
    cents = np.rint(obs["list_price"] * 100).astype(np.int64)
    return np.log((cents[:, None] * GRID_PCT + 50) // 100 / cents[:, None])


@functools.cache
def quantiles(M, grid):
    """Demand by dispersion, log mean and stratum. Constants, so built once a process and not once an episode."""
    lam, size = np.exp(np.arange(LOG0, LOG1 + STEP, STEP))[:, None], np.array(grid)[:, None, None]
    table = nbinom.ppf((np.arange(M) + 0.5) / M, size, size / (size + lam)).astype(np.float32)
    table.flags.writeable = False
    return table


class Forecast:
    def __init__(self, seed):
        self.seed = [seed, STREAM]
        self.y = self.theta = None

    def record(self, obs):
        """Add yesterday; on the first morning, the whole history. The prehistory's SNAP days and events are not
        observed: they enter as the lookahead's SNAP share and as no event."""
        j = np.abs(obs["price_hist"][..., None] - GRID_PCT / 100).argmin(axis=-1)
        z = np.take_along_axis(log_ratio(obs), j, axis=1)
        y, cens = obs["sales_hist"], obs["soldout_hist"] > 0
        if self.y is None:
            H = y.shape[1]
            self.rows = calendar(obs, np.arange(-H, 0), np.full(H, obs["cal_snap"].mean()),
                                 np.zeros((H, obs["cal_events"].shape[1])))
            self.y, self.z, self.cens = y.copy(), z, cens
        else:
            self.rows = np.vstack([self.rows, self.today])
            self.y, self.z = np.hstack([self.y, y[:, -1:]]), np.hstack([self.z, z[:, -1:]])
            self.cens = np.hstack([self.cens, cens[:, -1:]])
        self.today = ahead(obs, 1)

    def update(self, obs):
        """Refit. theta[g] stacks department g's SKU levels, trends and elasticities, then calendar()'s effects."""
        P, grid = PARAMS, np.array(PARAMS["k_grid"])
        N, T = self.y.shape
        dept = obs["category"].argmax(axis=1)
        self.members = {g: np.flatnonzero(dept == g) for g in np.unique(dept)}
        book = obs["list_price"] / np.maximum(obs["list_price"] - obs["unit_cost"], 0.05 * obs["list_price"])
        E, S = obs["cal_events"].shape[1], len(obs["season"])
        shared = np.r_[np.full(7, P["weekday_sd"]), P["snap_sd"], np.full(E, P["event_sd"]), np.full(S, P["season_sd"])]
        first = self.theta is None
        if first:
            self.theta, self.precision, self.weights = {}, {}, np.full((N, len(grid)), 1 / len(grid))
        for _ in range(10 if first else 1):                         # the first morning's k starts from nothing
            k = 1 / (self.weights @ (1 / grid))
            for g, who in self.members.items():
                n = len(who)
                X, row = np.zeros((n * T, 3 * n + self.rows.shape[1])), np.arange(n * T)
                own = row // T                                      # the row's SKU
                X[row, own], X[row, n + own] = 1.0, np.tile(np.arange(-T, 0) / 365.25, n)
                X[row, 2 * n + own], X[:, 3 * n:] = self.z[who].ravel(), np.tile(self.rows, (n, 1))
                B, y, cens = slice(2 * n, 3 * n), self.y[who].ravel(), self.cens[who].ravel()
                mean = np.zeros(X.shape[1])
                mean[B] = -book[who]
                sd = np.r_[np.full(n, P["level_sd"]), np.full(n, P["trend_sd"]), P["elasticity_sd"] * book[who], shared]
                start = self.theta.get(g, np.r_[np.log(self.y[who].mean(axis=1) + 0.1), mean[n:]])
                self.theta[g], self.precision[g] = fit(X, B, y, cens, np.repeat(k[who], T), mean, sd**-2.0, start)
                lam = np.exp(np.minimum(log_mean(X, B, self.theta[g])[0], LOG1)).reshape(n, T, 1)
                ll = log_likelihood(self.y[who][..., None], self.cens[who][..., None], lam, grid).sum(axis=1)
                w = np.exp(ll - ll.max(axis=1, keepdims=True))
                self.weights[who] = w / w.sum(axis=1, keepdims=True)

    def scenarios(self, obs, days):
        """One function per morning: demand(i, indices, d) -> (d, prices, M) units for SKU i, d <= days."""
        M, N = PARAMS["scenarios"], len(obs["list_price"])
        if not hasattr(self, "table"):                              # made once an episode
            self.table = quantiles(M, PARAMS["k_grid"])
            longest = obs["pipeline"].shape[1] + int((2 + PARAMS["spread"]) * obs["on_hand"].shape[1]) + 16
            rng = np.random.default_rng(self.seed)
            self.net = np.stack([Sobol(longest, rng=rng).random(M).T * M for _ in range(N)]).astype(np.int64)
        # New draws every morning, from the seed and the day, so that no SKU keeps one sample's error all episode. A
        # digital shift of the net leaves each of its days with one uniform in each of the M strata.
        rng = np.random.default_rng([*self.seed, self.y.shape[1]])
        half = rng.standard_normal((3 * N + self.rows.shape[1], M // 2))
        normal = np.stack([half, -half], axis=2).reshape(len(half), M)
        net = self.net ^ rng.integers(M, size=(*self.net.shape[:2], 1))
        future, ratio = ahead(obs, days), log_ratio(obs)
        level, trend, beta = (np.zeros((N, M)) for _ in range(3))
        common = np.zeros((N, days, M))
        for g, who in self.members.items():
            n = len(who)
            root = np.linalg.cholesky(self.precision[g])
            th = self.theta[g][:, None] + solve_triangular(root.T, normal[:len(root)], lower=False)
            level[who], trend[who], beta[who] = th[:n], th[n:2 * n], np.minimum(th[2 * n:3 * n], 0.0)
            common[who] = future @ th[3 * n:]
        cum = np.cumsum(self.weights, axis=1)
        k = np.stack([np.searchsorted(cum[i], (net[i, 0] + 0.5) / M * cum[i, -1]) for i in range(N)])

        def demand(i, indices, d):
            at_list = level[i] + trend[i] * np.arange(d)[:, None] / 365.25 + common[i, :d]
            lift = np.minimum(beta[i] * ratio[i, indices][:, None], LOG_CAP)
            row = np.rint((at_list[:, None] + lift - LOG0) / STEP).astype(np.int64)
            return self.table[k[i], np.clip(row, 0, self.table.shape[1] - 1), net[i, 1:d + 1, None]]

        return demand


# -------------------------------------------------------------------------------------------- plan
def reorder(s, counted, position, level, target):
    """Cases ordered at inventory position `position`, of which `counted` units are expected to be of use: none at or
    above `level`, else the fewest that bring the count to `target` >= level, within capacity and Q_max. The most
    cases that fit are ceil((cap - pack + 1 - position) / pack), all three being whole numbers."""
    lack = np.minimum(target - counted, np.float32(s.cap - s.pack + 1) - position)
    return np.where(counted < level, np.minimum(np.ceil(lack / s.pack), s.q_max), np.float32(0))


def simulate(s, D, level, gap, base, clear, price, order):
    """Mean profit over D's scenarios of C plans: today price[c] (for s.hold days) and order[c], then base[c], marked
    down if `clear`, and reorder at level[t, c]. D is (days, prices, M); indices are positions in s.price.
    env_spec 3's day in cumulative units: under FIFO all that was received S - 1 days ago or earlier has left by
    tonight, sold or written off.
    Markdown: the highest price, at most the base price, at which expected demand sells all units on the shelf by their
    last day (the lowest price if none does). With elasticity below -1 this is what stock already paid for earns most at.
    The value is the mean over the horizon ends s.horizon to s.horizon + s.spread. Stock left at an end is worth its
    cost unless it is written off later or sold below cost. Under FIFO later arrivals do not change the fate of what an
    end counts, so one path serves all ends: each amount is weighted by the share of ends that count it."""
    level, target = level.astype(np.float32), (level + gap).astype(np.float32)
    margin, fee = (s.price - s.cost).astype(np.float32), np.float32(s.fee)
    holding, writeoff = np.float32(s.holding), np.float32((1 + s.disposal) * s.cost)
    on_hand, units = np.float32(s.on_hand.sum()), np.float32(s.on_hand.sum() + s.pipeline.sum())
    mean = np.vstack([np.zeros((1, D.shape[1])), np.cumsum(D.mean(axis=2), axis=0)]).astype(np.float32)
    share = (mean.sum(axis=1) / max(mean[-1].sum(), 1e-9)).astype(np.float32)         # of the window's demand, by day
    mean_base, scenario = mean[:, base, None], np.arange(D.shape[2])
    weight = np.clip((s.horizon + s.spread - np.arange(len(D) + s.L)) / (s.spread + 1), 0, 1).astype(np.float32)
    out = np.zeros((len(order), D.shape[2]), dtype=np.float32)      # left the shelf since this morning
    profit, placed, received = np.zeros_like(out), [], []
    lands = [s.on_hand[0] > 0, *(s.pipeline[s.L - t - 1] > 0 for t in range(1, s.L))]    # units for any plan on day t

    def due(t):                                                     # units whose last sellable day is t or earlier
        return received[t - s.S + 1] if t >= s.S - 1 else np.float32(s.on_hand[s.S - 1 - t:].sum())

    for t in range(len(D)):
        got = placed[t - s.L] if t >= s.L else on_hand + np.float32(s.pipeline[s.L - t - 1:].sum())
        received.append(got)
        if t < max(s.horizon + s.spread - s.L, 1):
            if t:                                                   # units due before an order could land and not
                gone = out                                          # expected to sell by then do not count
                for n in range(min(s.L, s.S)):
                    gone = np.maximum(gone, due(t + n) - (mean_base[t + n + 1] - mean_base[t]))
                cases = reorder(s, units - gone, units - out, level[t][:, None], target[t][:, None])
            else:
                cases = order[:, None].astype(np.float32)
            lands.append(cases.any())
            units = units + cases * s.pack
            profit -= weight[t + s.L] * fee * (cases > 0)
        placed.append(units)
        left = got - out
        if clear and t >= s.hold:
            need = np.zeros_like(out)                               # demand over the window that would sell all in time
            for u in range(t, min(t + s.S, len(D))):
                if lands[u - s.S + 1] if u >= s.S - 1 else s.on_hand[s.S - 1 - u] > 0:
                    np.maximum(need, (due(u) - out) / max(share[u + 1] - share[t], np.float32(1e-9)), out=need)
            j = np.searchsorted(-mean[-1], -need, side="right") - 1
            np.maximum(np.minimum(j, base[:, None], out=j), 0, out=j)
            sold, gain = np.minimum(D[t].ravel()[j * D.shape[2] + scenario], left), margin[j]
        else:
            j = price if t < s.hold else base
            sold, gain = np.minimum(D[t, j], left), margin[j, None]
        left = left - sold
        profit += weight[t] * gain * sold
        landed = weight[max(t - s.S + 1, 0)]                        # the ends that count the oldest units on the shelf
        if weight[t] < landed:
            profit += (landed - weight[t]) * np.minimum(gain, 0) * sold
        if s.S:
            kept = np.minimum(left, got - due(t))                   # younger than their last day
            profit -= landed * writeoff * (left - kept)
            left = kept
        profit -= weight[t] * holding * left
        out = got - left
    return profit.mean(axis=1)


def search(s, D, level, gap, base, clear, price, order):
    """(position, value) of the best candidate. A choice among hundreds on few scenarios is partly luck, most of all
    under erratic demand; all of them on many costs too much. So few scenarios screen, and many decide."""
    v = simulate(s, D[..., :PARAMS["coarse"]], level, gap, base, clear, price, order)
    top = np.argsort(-v, kind="stable")[:PARAMS["finalists"]]
    v = simulate(s, D, level[:, top], gap[top], base[top], clear, price[top], order[top])
    b = int(np.argmax(v))
    return int(top[b]), v[b]


def plan(s, D):
    """(position in s.price, cases) for today."""
    P, rate = PARAMS, D.mean(axis=(0, 2))
    static = int(np.argmax((s.price - s.cost) * rate))
    # A slow or erratic perishable: at the best constant price a case may well outlast its shelf life, so an order may
    # pay only if the later days mark down what is left. A slow one's orders are also so rare that with one horizon end
    # the plan would wait a day, every day, to keep a late order out of the horizon. For the rest, a plain base price
    # re-planned daily does better.
    slow = s.S > 0 and s.S * rate[static] - s.pack < P["margin_sd"] * np.sqrt(s.S * D.var(axis=2).mean(axis=0)[static])
    if not slow:
        s, D = s._replace(spread=0), D[:len(D) - s.spread]
    days = max(s.horizon + s.spread - s.L, 1)
    mean, var = (np.vstack([np.zeros(D.shape[1]), np.cumsum(m, axis=0)]) for m in (D.mean(axis=2), D.var(axis=2)))
    end = np.minimum(np.arange(days) + s.L + 1, len(D))
    mu, sd = mean[end] - mean[:days], np.sqrt(var[end] - var[:days])
    lot = np.minimum(np.sqrt(2 * s.fee * rate / max(s.holding, 1e-12)), rate * s.S if s.S else s.cap)
    base = np.argsort(np.abs(np.arange(len(s.price)) - static), kind="stable")       # the static optimum wins ties
    z, gap, base = (a.ravel() for a in np.meshgrid(P["z"], P["gap"], base, indexing="ij"))
    level, gap = mu[:, base] + z * sd[:, base], gap * lot[base]
    position = s.on_hand.sum() + s.pipeline.sum()
    order = reorder(s, position, position, level[0], level[0] + gap)
    first = np.where(np.isin(base, s.today), base, s.today[0])
    (c, value), clear = search(s, D, level, gap, base, False, first, order), False
    if slow:                                                        # the rule goes below the static optimum by itself
        m = np.flatnonzero(base == static)
        b, marked = search(s, D, level[:, m], gap[m], base[m], True, first[m], order[m])
        if marked > value:
            c, clear = int(m[b]), True
    room, best = int(np.clip((s.cap - position) // s.pack, 0, s.q_max)), int(order[c])
    today = s.today[np.argsort(np.abs(s.today - base[c]), kind="stable")]
    value, action = -np.inf, None
    while True:                                                     # recentre while the best is at the edge and better
        lo, hi = max(best - P["order_width"], 0), min(best + P["order_width"], room)
        j, q = (a.ravel() for a in np.meshgrid(today, np.union1d(0, np.arange(lo, hi + 1)), indexing="ij"))
        same = np.full(len(q), c)
        b, v = search(s, D, level[:, same], gap[same], base[same], clear, j, q)
        if v <= value:
            return action
        value, action = v, (int(j[b]), int(q[b]))
        if q[b] in (0, room, best) or lo < q[b] < hi:
            return action
        best = int(q[b])


# --------------------------------------------------------------------------------------------- arm
class Records:
    """Lead time and shelf life: the book values until the store's own records show others (env_spec 11)."""
    L = None

    def update(self, obs):
        def last(units):                                            # last column that holds units, else -1
            return np.where(units.any(axis=1), units.shape[1] - 1 - (units[:, ::-1] > 0).argmax(axis=1), -1)

        book, oldest = obs["shelf_life"].astype(np.int64), last(obs["on_hand"])
        if self.L is None:
            self.L, self.S = obs["lead_time"].astype(np.int64), book
        else:                                                       # yesterday's oldest units reached their last day
            self.S = np.where(obs["spoiled_hist"][:, -1] > 0, self.oldest + 1, self.S)
        self.S = np.where(book > 0, np.maximum(self.S, oldest + 1), 0)
        self.L = np.maximum(self.L, last(obs["pipeline"]) + 2)      # column j: ordered j + 1 days ago, still due
        self.oldest = oldest


def make(observation_space, action_space, seed):
    q_max = int(action_space["order"].nvec[0]) - 1
    records, forecast = Records(), Forecast(seed)

    def act(obs):
        records.update(obs)
        forecast.record(obs)
        forecast.update(obs)
        L, S, book = records.L, records.S, obs["shelf_life"].astype(np.int64)
        horizon, spread = L + np.where(book > 0, np.maximum(S, book), 14), np.rint(PARAMS["spread"] * S).astype(np.int64)
        days = horizon + spread + np.maximum(S - 1, 0)
        demand = forecast.scenarios(obs, int(days.max()))
        cents = (np.rint(obs["list_price"] * 100).astype(np.int64)[:, None] * GRID_PCT + 50) // 100
        constrained = obs["pricing_regime"][0] == 1
        to_saturday = (SATURDAY - int(np.argmax(obs["weekday"]))) % 7
        price, order = np.zeros(len(L), dtype=np.int64), np.zeros(len(L), dtype=np.int64)
        for i in range(len(L)):
            lo, hi = obs["price_range"][i].astype(np.int64)
            indices = np.arange(lo, (min(hi, LIST) if constrained else hi) + 1)
            today, hold = np.arange(len(indices)), 1
            if constrained and book[i] == 0:                        # env_spec 6, P47: moves on a Saturday only
                hold = to_saturday or 7
                if to_saturday:
                    today = np.flatnonzero(np.isclose(GRID_PCT[indices] / 100, obs["price_hist"][i, -1]))
            s = Sku(price=cents[i, indices] / 100, today=today, cost=obs["unit_cost"][i],
                    holding=obs["holding_rate"][0] * obs["unit_cost"][i] / 365, fee=obs["order_fee"][0],
                    disposal=obs["disposal_rate"][0], pack=int(obs["case_pack"][i]), cap=int(obs["capacity"][i]),
                    q_max=q_max, L=int(L[i]), S=int(S[i]), horizon=int(horizon[i]), spread=int(spread[i]), hold=hold,
                    on_hand=obs["on_hand"][i], pipeline=obs["pipeline"][i])
            j, order[i] = plan(s, demand(i, indices, int(days[i])))
            price[i] = indices[j]
        return {"price": price, "order": order}

    return act
