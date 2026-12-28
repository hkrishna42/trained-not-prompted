"""The demand model of env_spec 5.1 and its fit to one department's sales, as D-0304 settles them.

For item-store j (item i, in state s) on day t:

    log lambda = level_j + trend_j years_t + x_st . effects + elasticity_i q_jt + rho r_jt
    q = ln(price / reference price),  r = ln(reference price / reference price at the reference date)

and the count is negative binomial with mean lambda and size k_j, or zero-inflated with zero share pi_j. Every
parameter belongs to one department (5.1, "Pooling"), so a department is a fit of its own. The simulator caps the
price response; the fit does not (E5). rho lets the level follow a lasting price change (E1).

The fit maximises a penalised log-likelihood by Newton's method with exact derivatives:
- item elasticities are normal around their department's, with standard deviation omega (E2);
- every other coefficient has a normal prior with mean 0 and standard deviation 10, far wider than any plausible
  value, so that an estimate that would be infinite stays finite (E2).
omega solves n omega^2 = sum over the n items of (u_i^2 + Var u_i), with u_i = elasticity_i less the department's and
its variance, the department's uncertainty included, taken from the fit at that omega (event 2833). The covariance
is the inverse of the penalised information at the maximum, omega taken as known. It is what env_spec 5.2 step 1
calls the model's own covariance.

"E n" is an item of D-0304.
"""
from __future__ import annotations

import datetime as dt
import math
from dataclasses import dataclass
from itertools import product

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import expit, log_expit

from storegym.env import season_of

WIDE = 1 / 10**2                # the precision of the wide prior (E2)
OMEGA_MIN, OMEGA_MAX = 0.01, 1000.0  # the floor is a rule (E2); the other is only where the search ends, and no solution
MAX_ITERATIONS = 200
CONVERGED = (0.01, 0.001)       # E2: half the squared Newton decrement, in nats; omega's last relative change
TIGHT = (5e-10, 1e-5)           # the same two where the steps stop, so that no digit we report hangs on the stopping rule
SETTLED = 1e-12                 # half the squared decrement at which omega is moved: its equation holds for a fit that has settled
MAX_MOVE = 10.0                 # the most one step changes a parameter; ln k could go by hundreds, where derivatives overflow


@dataclass(frozen=True)
class Spec:
    """One of env_spec 5.3 item 4's candidates."""
    zero_inflated: bool
    harmonics: int   # K_s
    events: str      # "event_type" or "event_name"
    leads: int       # E

    def __str__(self):
        return f"{'zinb' if self.zero_inflated else 'nb'} K{self.harmonics} {self.events} E{self.leads}"


def candidates() -> list[Spec]:
    return [Spec(*c) for c in product((False, True), (0, 1, 2), ("event_type", "event_name"), (0, 3))]


def shared_columns(dates, events, snap, spec: Spec) -> tuple[list[str], np.ndarray]:
    """The department-level covariates of one state, days x columns. Weekday effects sum to zero, Sunday's being
    minus the sum of the other six (E3). An event's column is 1 on its day; with leads its run-up is a second
    column, 1 on the `leads` days before it (E8)."""
    weekday = np.array([d.weekday() for d in dates])
    names = [f"weekday {k}" for k in range(6)]
    cols = [(weekday == k).astype(float) - (weekday == 6) for k in range(6)]
    season = np.array([season_of(d.timetuple().tm_yday, spec.harmonics) for d in dates])
    for k in range(spec.harmonics):
        names += [f"sin {k + 1}", f"cos {k + 1}"]
        cols += [season[:, 2 * k], season[:, 2 * k + 1]]
    key = ("event_name", "event_type").index(spec.events)
    for name in sorted({e[key] for day in events for e in day}):
        on = np.array([any(e[key] == name for e in day) for day in events])
        names.append(f"event {name}")
        cols.append(on.astype(float))
        if spec.leads:
            names.append(f"run-up {name}")
            cols.append(np.array([on[t + 1:t + spec.leads + 1].any() for t in range(len(on))], dtype=float))
    return [*names, "snap"], np.column_stack([*cols, np.asarray(snap, dtype=float)])


def weekday_effects(columns, effects) -> np.ndarray:
    """All seven, Monday first."""
    six = effects[[columns.index(f"weekday {k}") for k in range(6)]]
    return np.append(six, -six.sum())


@dataclass
class Department:
    """One department's item-stores over the same days."""
    y: np.ndarray            # item-stores x days, unit sales
    q: np.ndarray            # item-stores x days, ln(price / reference price)
    r: np.ndarray            # item-stores x days, ln(reference price / the one at the reference date)
    item: np.ndarray         # item-store -> item, 0..n-1
    state: np.ndarray        # item-store -> entry of x
    columns: list[str]
    x: list[np.ndarray]      # one days x columns array per state
    years: np.ndarray        # days, years since the reference date


def years_since(dates, reference: dt.date) -> np.ndarray:
    return np.array([(d - reference).days for d in dates]) / 365.25


def log_probability(y, eta, log_k, logit_pi=None) -> np.ndarray:
    """ln P(y) under 5.1's count family; log_k and logit_pi have one entry per row of y."""
    y, k, lk = np.asarray(y).astype(np.int64), np.exp(log_k)[:, None], np.asarray(log_k)[:, None]
    out = _below(y, lambda j: np.log1p(j / k) - np.log(j + 1)) - (y + k) * np.logaddexp(0, eta - lk) + y * eta
    if logit_pi is None:
        return out
    pi = expit(logit_pi)[:, None]
    return np.where(y == 0, np.log(pi + (1 - pi) * np.exp(out)), np.log1p(-pi) + out)


def _below(y, f) -> np.ndarray:
    """The sum of f(j) over j = 0..y-1, through a table by row, since the counts repeat. What log gamma and its derivatives
    would give as f(y + k) - f(k) is written as such a sum, because that difference is all rounding once k is large."""
    table = np.cumsum(f(np.arange(y.max())), axis=1)
    return np.take_along_axis(np.pad(table, ((0, 0), (1, 0))), y, axis=1)


class Problem:
    """The penalised log-likelihood of one department and its derivatives. `mask` says which item-store days enter.
    pooled=False gives each item its own elasticity; `elasticity` holds them at given values (E7)."""

    def __init__(self, data: Department, mask, zero_inflated: bool, pooled: bool = True, elasticity=None):
        self.d, self.mask, self.given = data, mask, elasticity
        self.pooled = pooled and elasticity is None
        self.n_items = int(data.item.max()) + 1
        n = len(data.item)
        blocks = {"level": n, "trend": n, "log_k": n, "logit_pi": n * zero_inflated, "effects": len(data.columns), "reference": 1,
                  "elasticity": self.n_items * (elasticity is None), "department": int(self.pooled)}
        self.at, self.size = {}, 0
        for name, m in blocks.items():
            if m:
                self.at[name] = np.arange(self.size, self.size + m)
                self.size += m
        self.zero_inflated = zero_inflated
        self.y = np.where(mask, data.y, 0).astype(np.int64)  # masked days carry no weight; 0 keeps the tables small
        self.states = [np.flatnonzero(data.state == s) for s in range(len(data.x))]
        used = sum(np.abs(x).T @ mask[j].any(axis=0) for x, j in zip(data.x, self.states, strict=True)) > 0
        named = [*zip(data.columns, used, strict=True), ("reference price", np.any(data.r[mask]))]
        self.unused = [name for name, on in named if not on]  # 0 on every fitted day, so the effect stays 0 (E8)
        # The coefficients estimated (E8): not the spread omega, nor an unused column
        self.n_parameters = n * (3 + zero_inflated) + len(named) - len(self.unused) + self.n_items * (elasticity is None) + self.pooled

    def start(self) -> np.ndarray:
        theta, n = np.zeros(self.size), self.mask.sum(axis=1)
        theta[self.at["level"]] = np.log((self.y.sum(axis=1) + 0.5) / (n + 1))
        if self.zero_inflated:
            theta[self.at["logit_pi"]] = -2.0
        return theta

    def precision(self, omega: float) -> np.ndarray:
        p = np.full(self.size, WIDE)
        if not self.pooled:
            return np.diag(p)
        b, d = self.at["elasticity"], self.at["department"][0]
        p[b] = omega**-2
        p[d] += self.n_items * omega**-2
        out = np.diag(p)
        out[b, d] = out[d, b] = -(omega**-2)
        return out

    def elasticities(self, theta) -> np.ndarray:
        return theta[self.at["elasticity"]] if self.given is None else np.asarray(self.given, dtype=float)

    def linear(self, theta) -> np.ndarray:
        """log lambda, item-stores x days."""
        d = self.d
        eta = (theta[self.at["level"]][:, None] + theta[self.at["trend"]][:, None] * d.years
               + self.elasticities(theta)[d.item][:, None] * d.q + theta[self.at["reference"]] * d.r)
        for x, j in zip(d.x, self.states, strict=True):
            eta[j] += x @ theta[self.at["effects"]]
        return eta

    def value(self, theta, omega: float) -> float:
        pi = theta[self.at["logit_pi"]] if self.zero_inflated else None
        ll = log_probability(self.y, self.linear(theta), theta[self.at["log_k"]], pi)
        return float(ll[self.mask].sum() - 0.5 * theta @ self.precision(omega) @ theta)

    def by_day(self, theta):
        """(log-likelihood, g, h). g and h hold each item-store day's first and second derivatives in eta (e), ln k (k)
        and logit pi (z), 0 outside the mask."""
        y, at, mask = self.y, self.at, self.mask
        eta = self.linear(theta)
        k = np.exp(theta[at["log_k"]])[:, None]
        mu = np.exp(eta)
        s, log1 = k + mu, np.log1p(mu / k)
        ll = log_probability(y, eta, theta[at["log_k"]])
        d_k = _below(y, lambda j: 1 / (k + j)) - log1 + (mu - y) / s
        d_kk = mu / (k * s) - (mu - y) / s**2 - _below(y, lambda j: 1 / (k + j) ** 2)
        g = {"e": k * (y - mu) / s, "k": k * d_k}
        h = {"ee": -(y + k) * k * mu / s**2, "ek": k * (y - mu) * mu / s**2, "kk": k**2 * d_kk + k * d_k}
        if self.zero_inflated:
            pi = expit(theta[at["logit_pi"]])[:, None]
            zero, p0 = y == 0, np.exp(ll)
            total = pi + (1 - pi) * p0
            r = np.where(zero, (1 - pi) * p0 / total, 1.0)     # the share of a zero's probability that is demand's
            c = pi * (1 - pi) * -np.expm1(ll) / total          # d ln P(0) / d logit pi
            ll = np.where(zero, np.log(total), np.log1p(-pi) + ll)
            h["ez"], h["kz"] = (np.where(zero, -r * (pi + c) * g[v], 0.0) for v in "ek")
            h["zz"] = np.where(zero, (1 - 2 * pi) * c - c**2, -pi * (1 - pi))
            for v, w in ("ee", "ek", "kk"):
                h[v + w] = r * h[v + w] + r * (1 - r) * g[v] * g[w]
            g = {"e": r * g["e"], "k": r * g["k"], "z": np.where(zero, c, -pi)}
        for terms in (g, h):
            for v in terms:
                terms[v] = terms[v] * mask
        return float(ll[mask].sum()), g, h

    def derivatives(self, theta, omega: float):
        """(value, gradient, Hessian) of the penalised log-likelihood, by the chain rule from by_day's terms."""
        ll, g, h = self.by_day(theta)
        d, at, q, r = self.d, self.at, self.d.q, self.d.r
        own = {"e": [(at["level"], 1.0), (at["trend"], d.years)], "k": [(at["log_k"], 1.0)]}
        if self.zero_inflated:
            own["z"] = [(at["logit_pi"], 1.0)]
        grad, hess = np.zeros(self.size), np.zeros((self.size, self.size))

        def put(a, b, block):
            hess[a, b] = block
            hess[b, a] = block

        for v, blocks in own.items():
            for a, u in blocks:
                grad[a] = (g[v] * u).sum(axis=1)
                for w, others in own.items():
                    if v + w in h:
                        for b, u2 in others:
                            put(a, b, (h[v + w] * (u * u2)).sum(axis=1))
                row = h["e" + v] * u  # this parameter against everything else that enters eta
                put(a, at["reference"], (row * r).sum(axis=1))
                for x, j in zip(d.x, self.states, strict=True):
                    put(a[j][:, None], at["effects"][None, :], row[j] @ x)
                if self.given is None:
                    put(a, at["elasticity"][d.item], (row * q).sum(axis=1))
        grad[at["reference"]] = (g["e"] * r).sum()
        hess[at["reference"], at["reference"]] = (h["ee"] * r**2).sum()
        put(at["reference"], at["effects"], sum((h["ee"][j] * r[j]).sum(axis=0) @ x for x, j in zip(d.x, self.states, strict=True)))
        for x, j in zip(d.x, self.states, strict=True):
            grad[at["effects"]] += g["e"][j].sum(axis=0) @ x
            hess[np.ix_(at["effects"], at["effects"])] += (x * h["ee"][j].sum(axis=0)[:, None]).T @ x
        if self.given is None:
            b, items = at["elasticity"], np.eye(self.n_items)[d.item]  # item-stores x items
            grad[b] = items.T @ (g["e"] * q).sum(axis=1)
            hess[b, b] = items.T @ (h["ee"] * q**2).sum(axis=1)
            put(b, at["reference"], items.T @ (h["ee"] * q * r).sum(axis=1))
            cross = sum(items[j].T @ ((h["ee"][j] * q[j]) @ x) for x, j in zip(d.x, self.states, strict=True))
            put(b[:, None], at["effects"][None, :], cross)
        p = self.precision(omega)
        return ll - 0.5 * theta @ p @ theta, grad - p @ theta, hess - p


@dataclass
class Fit:
    theta: np.ndarray
    cov: np.ndarray
    omega: float | None      # None without pooling
    at: dict                 # parameter block -> its places in theta and cov
    elasticity: np.ndarray   # by item, estimated or given
    n_parameters: int
    unused: list[str]        # columns that are 0 on every fitted day
    n_days: int              # item-store days fitted
    log_likelihood: float
    half_decrement: float    # these say how the fit converged (E2)
    spread_moved: float
    spread_gap: float | None  # the log of what the plain step would multiply omega by: 0 where its equation holds, and at the floor
    iterations: int

    def se(self, name: str) -> np.ndarray:
        return np.sqrt(np.diag(self.cov)[self.at[name]])


def fit(data: Department, mask, zero_inflated: bool, pooled: bool = True, elasticity=None, start=None) -> Fit:
    """Raises RuntimeError when Newton's method does not converge. That stops the run, whichever fit it is, and no
    candidate is dropped (E2). `start` is for tests and recovery.py; T2.4's fits all start at Problem.start."""
    p = Problem(data, mask, zero_inflated, pooled, elasticity)
    theta, omega, moved, last = p.start() if start is None else start, 1.0, math.inf if p.pooled else 0.0, None
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):  # a step tried too far gives inf or nan and is halved
        for iteration in range(MAX_ITERATIONS):
            value, grad, hess = p.derivatives(theta, omega)
            factor, turned = _factor(-hess)
            step = cho_solve(factor, grad)
            half = 0.5 * float(grad @ step)
            limits = CONVERGED if iteration == MAX_ITERATIONS - 1 else TIGHT
            if half <= limits[0] and moved <= limits[1] and omega < OMEGA_MAX and not turned:
                gap = math.log(_spread(p, theta, factor, omega) / omega) if p.pooled else None
                return Fit(theta, cho_solve(factor, np.eye(p.size)), omega if p.pooled else None, p.at, p.elasticities(theta).copy(),
                           p.n_parameters, p.unused, int(mask.sum()), p.by_day(theta)[0], half, moved, gap, iteration)
            size = min(1.0, MAX_MOVE / np.abs(step).max())
            while not p.value(theta + size * step, omega) >= value - 1e-9 * abs(value) and size > 1e-10:
                size /= 2
            theta = theta + size * step
            if p.pooled and half < SETTLED and not turned:
                # omega solves gap = 0, with gap the log of what the plain step multiplies it by. That step creeps near 0, so:
                # a secant step where the gap falls as omega grows, else twice the last step. But omega is at most halved at
                # once, since the gap can be negative again below a solution, and the floor is right only without one (E2)
                x, gap = math.log(omega), math.log(_spread(p, theta, factor, omega) / omega)
                go = gap
                if last and x != last[0]:
                    fall = (last[1] - gap) / (x - last[0])
                    go = gap / fall if fall > 0 else math.copysign(2 * (x - last[0]), gap)
                last = x, gap
                new = min(max(omega * math.exp(min(max(go, -math.log(2)), 10.0)), OMEGA_MIN), OMEGA_MAX)
                moved, omega = abs(math.log(new / omega)), new
    raise RuntimeError(f"no convergence in {MAX_ITERATIONS} iterations: half the squared decrement {half:.3g} nats, spread moved {moved:.3g}")


def _factor(a):
    """(Cholesky factor of a, False). Where a is not positive definite, (that of a with its falling directions turned
    upward, True): a step along it still climbs, and the directions that a does determine keep their full step."""
    try:
        return cho_factor(a), False
    except np.linalg.LinAlgError:
        scale = np.sqrt(np.abs(np.diag(a)) + 1e-8)
        w, v = np.linalg.eigh(a / np.outer(scale, scale))
        half = v * np.sqrt(np.maximum(np.abs(w), 0.01)) * scale[:, None]
        return cho_factor(half @ half.T), True


def _spread(p: Problem, theta, factor, omega: float) -> float:
    """The plain step to omega's equation: omega^2 = sum(u^2) / (n - sum(Var u) / omega^2)."""
    b, d = p.at["elasticity"], p.at["department"][0]
    pick = np.zeros((p.size, len(b)))
    pick[b, np.arange(len(b))] = 1.0
    pick[d] = -1.0
    var = np.einsum("ij,ij->j", pick, cho_solve(factor, pick))
    free = len(b) - var.sum() / omega**2
    new = math.sqrt(np.sum((theta[b] - theta[d]) ** 2) / free) if free > 0 else OMEGA_MAX  # sum(Var u) > n omega^2: too small
    return min(max(new, OMEGA_MIN), OMEGA_MAX)


def own_weight(f: Fit) -> np.ndarray:
    """lambda_i, the weight of the item's own prices in its estimate: 1 - Var(beta_i | beta_d) / omega^2."""
    b, d = f.at["elasticity"], f.at["department"][0]
    return 1 - (np.diag(f.cov)[b] - f.cov[b, d] ** 2 / f.cov[d, d]) / f.omega**2


def level_at(f: Fit, years: float, r) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The item-stores' log levels `years` after the fit's reference date, at list prices whose logs lie r above the
    reference prices of that date; the logs of expected demand there; and the covariance of the latter. A world's level
    is the one at the middle of its window and at its list price (E3). Expected demand is (1 - pi) times the mean, so
    with zero inflation its log is level + ln(1 - pi): a level draw and a demand shift scale expected demand, and the
    data fix it better than its two parts (events 2871 and 2877). By the delta method, d ln(1 - pi) / d logit pi = -pi."""
    n = np.arange(len(f.at["level"]))
    a = np.zeros((len(n), len(f.theta)))
    a[n, f.at["level"]], a[n, f.at["trend"]], a[n, f.at["reference"][0]] = 1.0, years, r
    level = demand = a @ f.theta
    if "logit_pi" in f.at:
        logit_pi = f.theta[f.at["logit_pi"]]
        demand, a[n, f.at["logit_pi"]] = level + log_expit(-logit_pi), -expit(logit_pi)
    return level, demand, a @ f.cov @ a.T


def clustered(data: Department, mask, f: Fit, week) -> np.ndarray:
    """The covariance when days of one item and price week depend on each other in any way: H^-1 (J + P) H^-1, with J
    the sum over (item, week) of the outer product of the days' summed score and P the priors' precision. It is
    reported beside the model's own and sets nothing (E2). `week` gives each day's price week, in order."""
    p = Problem(data, mask, "logit_pi" in f.at, "department" in f.at, None if "elasticity" in f.at else f.elasticity)
    _, g, _ = p.by_day(f.theta)
    first = np.unique(week, return_index=True)[1]
    by_week = lambda a: np.add.reduceat(a, first, axis=1)
    items = np.eye(p.n_items)[data.item]  # item-stores x items
    score = np.zeros((p.n_items, len(first), p.size))
    own = {"level": g["e"], "trend": g["e"] * data.years, "log_k": g["k"], "logit_pi": g.get("z")}
    for name in own.keys() & f.at.keys():
        score[data.item, :, f.at[name]] = by_week(own[name])
    for x, j in zip(data.x, p.states, strict=True):
        score[:, :, f.at["effects"]] += by_week((items[j].T @ g["e"][j])[:, :, None] * x)
    score[:, :, f.at["reference"][0]] = by_week(items.T @ (g["e"] * data.r))
    if p.given is None:
        score[np.arange(p.n_items), :, f.at["elasticity"]] = by_week(items.T @ (g["e"] * data.q))
    score = score.reshape(-1, p.size)
    return f.cov @ (score.T @ score + p.precision(f.omega or 1.0)) @ f.cov
