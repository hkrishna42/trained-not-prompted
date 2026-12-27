"""The demand model of env_spec 5.1 and its fit to one department's sales.

For item-store j (item i, in state s) on day t, with q = ln(price / reference price):

    log lambda = level_j + trend_j years_t + x_st . effects + min(elasticity_i q, ln 8)   (corner rounded off, gap 20)

and the count is negative binomial with mean lambda and size k_j, or zero-inflated with zero share pi_j. Every
parameter belongs to one department (5.1, "Pooling"), so a department is a fit of its own.

The fit maximises a penalised log-likelihood by Newton's method with exact derivatives:
- item elasticities are normal around their department's, with standard deviation omega (gap 2);
- every other coefficient has a normal prior with mean 0 and standard deviation 10, far wider than any plausible
  value, so that an estimate that would be infinite stays finite (gap 12).
omega is the fixed point of the restricted likelihood under Laplace's approximation: n omega^2 equals the sum of
squared item effects, each with its variance added. The covariance is the inverse of the penalised information
at the maximum, omega taken as known. It is what env_spec 5.2 step 1 calls the model's own covariance.

"gap n" is a section of docs/review_responses/T2.4a-gaps.md; its rulings are ledger events 2812 to 2815 (D-0302).
"""
from __future__ import annotations

import datetime as dt
import math
from dataclasses import dataclass
from itertools import product

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import expit, gammaln, polygamma, psi

from storegym.env import season_of

LOG_LIFT_CAP = math.log(8)      # P25
CORNER = 0.02                   # half-width, on the log scale, over which the cap's corner is rounded off (gap 20)
WIDE = 1 / 10**2                # the precision of the wide prior (gap 12)
OMEGA_MIN, OMEGA_MAX = 0.01, 10.0
MAX_ITERATIONS = 200            # from each starting point
STARTS = ((0.0, 0.0, 1.0), (-2.0, 0.0, 0.3), (-4.0, 1.0, 3.0), (-1.0, -1.0, 0.1))  # elasticity, ln k, omega
CONVERGED = (0.01, 0.001)       # text N2: half the squared Newton decrement, in nats; omega's last relative change
TIGHT = (5e-10, 1e-5)           # the same two where the steps stop, so that no digit we report hangs on the stopping rule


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
    minus the sum of the other six (gap 4). An event's column is 1 on its day and the `leads` days before (gap 10)."""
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
        cols.append(np.array([on[t:t + spec.leads + 1].any() for t in range(len(on))], dtype=float))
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
    item: np.ndarray         # item-store -> item, 0..n-1
    state: np.ndarray        # item-store -> entry of x
    columns: list[str]
    x: list[np.ndarray]      # one days x columns array per state
    years: np.ndarray        # days, years since the reference date


def log_lift(response):
    """min(response, ln 8) with its corner rounded off, and its slope in the response. A sharp corner can hold the
    maximum, where Newton's method stalls and no standard error is defined (gap 20)."""
    return (-CORNER * np.logaddexp(-response / CORNER, -LOG_LIFT_CAP / CORNER), expit((LOG_LIFT_CAP - response) / CORNER))


def years_since(dates, reference: dt.date) -> np.ndarray:
    return np.array([(d - reference).days for d in dates]) / 365.25


def log_probability(y, eta, log_k, logit_pi=None) -> np.ndarray:
    """ln P(y) under 5.1's count family; log_k and logit_pi have one entry per row of y."""
    k, lk = np.exp(log_k)[:, None], np.asarray(log_k)[:, None]
    out = gammaln(y + k) - gammaln(k) - gammaln(y + 1) - (y + k) * np.logaddexp(0, eta - lk) + y * (eta - lk)
    if logit_pi is None:
        return out
    pi = expit(logit_pi)[:, None]
    return np.where(y == 0, np.log(pi + (1 - pi) * np.exp(out)), np.log1p(-pi) + out)


def _by_count(f, k, y):
    """f(y + k) - f(k) through a table over 0..max(y), since the counts repeat."""
    table = f(np.arange(y.max() + 1)[None, :] + k)
    return np.take_along_axis(table - table[:, :1], y, axis=1)


class Problem:
    """The penalised log-likelihood of one department and its derivatives. `mask` says which item-store days enter.
    pooled=False gives each item its own elasticity; `elasticity` holds them at given values (gap 8)."""

    def __init__(self, data: Department, mask, zero_inflated: bool, pooled: bool = True, elasticity=None):
        self.d, self.mask, self.given = data, mask, elasticity
        self.pooled = pooled and elasticity is None
        self.n_items = int(data.item.max()) + 1
        n = len(data.item)
        blocks = {"level": n, "trend": n, "log_k": n, "logit_pi": n * zero_inflated, "effects": len(data.columns),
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
        self.n_parameters = (n * (3 + zero_inflated) + int(used.sum()) + self.n_items * (elasticity is None)
                             + self.pooled)  # coefficients only: the spread omega is none (text 10b)

    def start(self, elasticity: float, log_k: float) -> np.ndarray:
        theta, n = np.zeros(self.size), self.mask.sum(axis=1)
        theta[self.at["level"]] = np.log((self.y.sum(axis=1) + 0.5) / (n + 1))
        theta[self.at["log_k"]] = log_k
        for name in ("elasticity", "department"):
            theta[self.at.get(name, [])] = elasticity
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

    def linear(self, theta):
        """(log lambda, slope of the capped price response), item-stores x days."""
        d = self.d
        lift, slope = log_lift(self.elasticities(theta)[d.item][:, None] * d.q)
        eta = theta[self.at["level"]][:, None] + theta[self.at["trend"]][:, None] * d.years + lift
        for x, j in zip(d.x, self.states, strict=True):
            eta[j] += x @ theta[self.at["effects"]]
        return eta, slope

    def value(self, theta, omega: float) -> float:
        pi = theta[self.at["logit_pi"]] if self.zero_inflated else None
        ll = log_probability(self.y, self.linear(theta)[0], theta[self.at["log_k"]], pi)
        return float(ll[self.mask].sum() - 0.5 * theta @ self.precision(omega) @ theta)

    def by_day(self, theta):
        """(log-likelihood, g, h, slope of the capped price response). g and h hold each item-store day's first and
        second derivatives in eta (e), ln k (k) and logit pi (z), 0 outside the mask."""
        y, at, mask = self.y, self.at, self.mask
        eta, slope = self.linear(theta)
        k = np.exp(theta[at["log_k"]])[:, None]
        mu = np.exp(eta)
        s, log1 = k + mu, np.log1p(mu / k)
        ll = _by_count(gammaln, k, y) - gammaln(y + 1) - (y + k) * log1 + y * (eta - np.log(k))
        d_k = _by_count(psi, k, y) - log1 + (mu - y) / s
        d_kk = _by_count(lambda v: polygamma(1, v), k, y) + mu / (k * s) - (mu - y) / s**2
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
        return float(ll[mask].sum()), g, h, slope

    def derivatives(self, theta, omega: float):
        """(value, gradient, Hessian, bend) of the penalised log-likelihood, by the chain rule from by_day's terms.
        bend is the part of the Hessian's diagonal that comes from the cap's rounded corner; it is a feature of the
        rounding, not information in the data."""
        ll, g, h, slope = self.by_day(theta)
        d, at, q, bend = self.d, self.at, self.d.q * slope, np.zeros(self.size)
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
                for x, j in zip(d.x, self.states, strict=True):
                    put(a[j][:, None], at["effects"][None, :], row[j] @ x)
                if self.given is None:
                    put(a, at["elasticity"][d.item], (row * q).sum(axis=1))
        for x, j in zip(d.x, self.states, strict=True):
            grad[at["effects"]] += g["e"][j].sum(axis=0) @ x
            hess[np.ix_(at["effects"], at["effects"])] += (x * h["ee"][j].sum(axis=0)[:, None]).T @ x
        if self.given is None:
            b, items = at["elasticity"], np.eye(self.n_items)[d.item]  # item-stores x items
            grad[b] = items.T @ (g["e"] * q).sum(axis=1)
            bend[b] = items.T @ (g["e"] * d.q**2 * slope * (slope - 1) / CORNER).sum(axis=1)
            hess[b, b] = items.T @ (h["ee"] * q**2).sum(axis=1) + bend[b]
            cross = sum(items[j].T @ ((h["ee"][j] * q[j]) @ x) for x, j in zip(d.x, self.states, strict=True))
            put(b[:, None], at["effects"][None, :], cross)
        p = self.precision(omega)
        return ll - 0.5 * theta @ p @ theta, grad - p @ theta, hess - p, bend


@dataclass
class Fit:
    theta: np.ndarray
    cov: np.ndarray
    omega: float | None      # None without pooling
    at: dict                 # parameter block -> its places in theta and cov
    elasticity: np.ndarray   # by item, estimated or given
    n_parameters: int
    n_days: int              # item-store days fitted
    log_likelihood: float
    half_decrement: float    # these four say how the fit converged (text N2)
    spread_moved: float
    iterations: int
    start: int               # which of STARTS it came from

    def se(self, name: str) -> np.ndarray:
        return np.sqrt(np.diag(self.cov)[self.at[name]])


def fit(data: Department, mask, zero_inflated: bool, pooled: bool = True, elasticity=None) -> Fit:
    """Newton's method from the first of STARTS, and from the next while it does not converge (text N2). Raises
    RuntimeError when none does: the run then stops, and no candidate is dropped (gap 17)."""
    p = Problem(data, mask, zero_inflated, pooled, elasticity)
    for number in range(len(STARTS)):
        if f := _newton(p, number):
            return f
    raise RuntimeError(f"no convergence from any of {len(STARTS)} starting points, {MAX_ITERATIONS} iterations each")


def _newton(p: Problem, number: int) -> Fit | None:
    elasticity, log_k, omega = STARTS[number]
    theta, moved, last = p.start(elasticity, log_k), math.inf if p.pooled else 0.0, None
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):  # a step tried too far is halved below
        for iteration in range(MAX_ITERATIONS):
            value, grad, hess, bend = p.derivatives(theta, omega)
            if not (math.isfinite(value) and np.isfinite(hess).all()):
                return None
            factor, ridged = _factor(-hess)
            step = cho_solve(factor, grad)
            half = 0.5 * float(grad @ step)
            if bend.any():  # from here on the factor is the information's, for the covariance and the spread
                factor, again = _factor(np.diag(bend) - hess)
                ridged = ridged or again
            limits = CONVERGED if iteration == MAX_ITERATIONS - 1 else TIGHT
            if half <= limits[0] and moved <= limits[1] and not ridged:
                return Fit(theta, cho_solve(factor, np.eye(p.size)), omega if p.pooled else None, p.at, p.elasticities(theta).copy(),
                           p.n_parameters, int(p.mask.sum()), p.by_day(theta)[0], half, moved, iteration, number)
            size = 1.0
            while not p.value(theta + size * step, omega) >= value - 1e-9 * abs(value) and size > 1e-10:
                size /= 2
            theta = theta + size * step
            if p.pooled and half < CONVERGED[0] and not ridged:
                x, change = math.log(omega), math.log(_spread(p, theta, factor, omega) / omega)
                # The plain step creeps when the spread is near 0. Two steps give its slope, and so a secant step
                pull = (x - last[0]) / (last[1] - change) if last and (x - last[0]) * (last[1] - change) > 0 else 1.0
                last = x, change
                new = min(max(omega * math.exp(min(max(pull, 1.0), 50.0) * change), OMEGA_MIN), OMEGA_MAX)
                moved, omega = abs(math.log(new / omega)), new
    return None


def _factor(a):
    """Cholesky factor of a, with a growing ridge on its diagonal while a is not positive definite."""
    ridge = 0.0
    while True:
        try:
            return cho_factor(a + ridge * np.diag(np.abs(np.diag(a)) + 1e-8)), ridge > 0
        except np.linalg.LinAlgError:
            ridge = max(10 * ridge, 1e-4)


def _spread(p: Problem, theta, factor, omega: float) -> float:
    """The plain step to omega's fixed point: omega^2 = sum(u^2) / (n - sum(var u) / omega^2), u the item effects."""
    b, d = p.at["elasticity"], p.at["department"][0]
    pick = np.zeros((p.size, len(b)))
    pick[b, np.arange(len(b))] = 1.0
    pick[d] = -1.0
    var = np.einsum("ij,ij->j", pick, cho_solve(factor, pick))
    free = len(b) - var.sum() / omega**2
    new = math.sqrt(np.sum((theta[b] - theta[d]) ** 2) / free) if free > 0 else OMEGA_MIN
    return min(max(new, OMEGA_MIN), OMEGA_MAX)


def own_weight(f: Fit) -> np.ndarray:
    """lambda_i, the weight of the item's own prices in its estimate: 1 - Var(beta_i | beta_d) / omega^2."""
    b, d = f.at["elasticity"], f.at["department"][0]
    return 1 - (np.diag(f.cov)[b] - f.cov[b, d] ** 2 / f.cov[d, d]) / f.omega**2


def level_at(f: Fit, years: float) -> tuple[np.ndarray, np.ndarray]:
    """The item-stores' log levels `years` after the fit's reference date, and their covariance: a world's level is
    the one at the middle of its window (gap 4)."""
    a, b, c = f.at["level"], f.at["trend"], f.cov
    cross = c[np.ix_(a, b)]
    return f.theta[a] + years * f.theta[b], c[np.ix_(a, a)] + years * (cross + cross.T) + years**2 * c[np.ix_(b, b)]


def clustered(data: Department, mask, f: Fit, week) -> np.ndarray:
    """The covariance when days of one item and price week depend on each other in any way: H^-1 (J + P) H^-1, with J
    the sum over (item, week) of the outer product of the days' summed score and P the priors' precision. It is
    reported beside the model's own and sets nothing (gap 2). `week` gives each day's price week, in order."""
    p = Problem(data, mask, "logit_pi" in f.at, "department" in f.at, None if "elasticity" in f.at else f.elasticity)
    _, g, _, slope = p.by_day(f.theta)
    first = np.unique(week, return_index=True)[1]
    items = np.eye(p.n_items)[data.item]  # item-stores x items
    score = np.zeros((p.n_items, len(first), p.size))
    own = {"level": g["e"], "trend": g["e"] * data.years, "log_k": g["k"], "logit_pi": g.get("z")}
    for name in own.keys() & f.at.keys():
        score[data.item, :, f.at[name]] = np.add.reduceat(own[name], first, axis=1)
    for x, j in zip(data.x, p.states, strict=True):
        score[:, :, f.at["effects"]] += np.add.reduceat((items[j].T @ g["e"][j])[:, :, None] * x, first, axis=1)
    if p.given is None:
        score[np.arange(p.n_items), :, f.at["elasticity"]] = np.add.reduceat(items.T @ (g["e"] * data.q * slope), first, axis=1)
    score = score.reshape(-1, p.size)
    return f.cov @ (score.T @ score + p.precision(f.omega or 1.0)) @ f.cov
