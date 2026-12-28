"""For the tests of analysis/realism: made-up records and sides, and a slow second implementation of the comparisons, written
from docs/review_responses/T2.10a-definitions.md. It works every item-store day out by itself, with scipy's negative binomial,
adds the days of a list of price weeks one by one, and shares no code with analysis/realism/compare.py. Every value here is
made up; nothing is data.
"""
import math

import numpy as np
from scipy.optimize import brentq
from scipy.stats import nbinom, norm, t

from analysis.calibration import rules
from analysis.realism import compare

WINDOW = 180


def made(seed=1, items=10, stores=2, days=420, zero_share=0.0, level=(-0.8, 1.2), k=(0.6, 4.0), moves=0.25, beta=(2.5, 4.0), quiet=0.0):
    """(record, side). The sales are drawn from the side, so the side is right. `moves` is the share of price weeks off the
    reference price, `quiet` the share of the series with a stockout of 40 days in the window."""
    rng = np.random.default_rng(seed)
    n, week = items * stores, np.arange(days) // 7
    price = np.where(rng.random((n, week[-1] + 1)) < moves, rng.choice([0.8, 0.9, 1.1], (n, week[-1] + 1)), 1.0)
    side = compare.Side(
        log_mean=np.linspace(*level, n)[:, None] + 0.3 * np.sin(np.arange(days) * 2 * math.pi / 7) + rng.normal(0, 0.05, (n, 1)),
        q=np.log(price)[:, week], b=np.repeat(rng.uniform(*beta, items), stores)[:, None], cap=8.0, k=rng.uniform(*k, (n, 1)),
        pi=np.full((n, 1), zero_share), inside=np.ones((n, days), bool))
    lam = np.exp(side.log_mean + np.minimum(math.log(8), -side.b * side.q))
    y = np.where(rng.random((n, days)) < zero_share, 0, nbinom.rvs(side.k, side.k / (side.k + lam), size=(n, days), random_state=rng))
    for j in np.flatnonzero(rng.random(n) < quiet):
        y[j, -90:-50] = 0
    return record(y, np.ones((n, days), bool), np.repeat(np.arange(items), stores)), side


def record(y, listed, item, first_weekday=5, event=None):
    """The record of these sales. Price weeks start on the first day of the data, whose weekday is `first_weekday`."""
    days = y.shape[1]
    fitted = np.arange(days) < days - WINDOW
    mu, week = rules.mean_listed(y, listed & fitted), np.arange(days)[-WINDOW:] // 7
    return compare.Record(y=y, listed=listed, suspect=rules.suspect_days(y, listed, mu), run=compare.run_length(mu), item=np.asarray(item), week=week - week[0],
                          weekday=(np.arange(days)[-WINDOW:] + first_weekday) % 7, event=np.zeros(WINDOW, bool) if event is None else event)


# ---------------------------------------------------------------- the second implementation
def in_long_runs(zero, run):
    """P(day t stands in a run of at least `run` days without a sale): over the length a of the run that ends on t, times
    the probability that at least run - a more days without a sale follow."""
    n = len(zero)
    if not run:
        return np.zeros(n)
    ending = np.zeros((n, n + 1))  # P(exactly a such days end on t)
    for s in range(n):
        ending[s, 1:] = zero[s] * ending[s - 1, :-1] if s else [zero[0]] + [0] * (n - 1)
        ending[s, 0] = 1 - zero[s]
    follow = lambda s, b: math.prod(zero[s + 1:s + 1 + b]) if s + b < n else 0.0
    return np.array([sum(ending[s, a] * follow(s, max(0, run - a)) for a in range(1, s + 2) if ending[s, a] > 0) for s in range(n)])


class Slow:
    """The differences over a list of price weeks, in which a week counts as often as it stands there."""

    def __init__(self, r, s, top):
        self.r, days = r, s.log_mean.shape[1]
        lift = np.minimum(math.log(s.cap), -s.b * s.q)
        lam = np.exp(s.log_mean + lift)
        k, pi = np.broadcast_to(s.k, lam.shape), np.broadcast_to(s.pi, lam.shape)
        p = k / (k + lam)
        zero = pi + (1 - pi) * nbinom.pmf(0, k, p)
        long = np.array([in_long_runs(z, run) for z, run in zip(zero * r.listed[:, -days:], r.run, strict=True)])
        cut = lambda a: a[:, -WINDOW:]
        self.zero, self.long, self.lift, self.at_reference, self.units = map(cut, (zero, long, lift, (1 - pi) * np.exp(s.log_mean), (1 - pi) * lam))
        self.y, self.out, self.on = cut(r.y), cut(r.suspect), cut(r.listed) & cut(s.inside)
        k, p, pi = map(cut, (k, p, pi))
        self.up = np.stack([(1 - pi) * (nbinom.cdf(x, k, p) - nbinom.cdf(0, k, p)) for x in range(1, top + 1)], axis=2)
        self.c, self.above = np.zeros(p.shape), np.zeros(p.shape)
        for at in np.ndindex(p.shape):
            while pi[at] + (1 - pi[at]) * nbinom.cdf(self.c[at], k[at], p[at]) < 0.95:
                self.c[at] += 1
            self.above[at] = (1 - pi[at]) * nbinom.sf(self.c[at], k[at], p[at])

    def cells(self, mine, weeks, without_events=False):
        """The item-stores and the days of the scored days, those of a repeated week repeated."""
        found = [(j, d) for w in weeks for d in np.flatnonzero(self.r.week == w) for j in mine if self.on[j, d] and not (without_events and self.r.event[d])]
        return tuple(np.array(found).T)

    def daily_sales(self, mine, weeks):
        at = self.cells(mine, weeks)
        y = self.y[at]
        recorded = np.array([((0 < y) & (y <= x)).sum() for x in range(1, self.up.shape[2] + 1)])
        return self.up[at].sum(axis=0) / (1 - self.zero[at]).sum() - recorded / (y > 0).sum()

    def zero_after_the_rule(self, mine, weeks):
        at = self.cells(mine, weeks)
        kept = ~self.out[at]
        return np.array([(self.zero[at] - self.long[at]).sum() / (1 - self.long[at]).sum() - (kept & (self.y[at] == 0)).sum() / kept.sum()])

    def zero_over_all_days(self, mine, weeks):
        at = self.cells(mine, weeks)
        return np.array([self.zero[at].mean() - (self.y[at] == 0).mean()])

    def weekdays(self, mine, weeks):
        recorded, simulated = np.zeros(7), np.zeros(7)
        j, d = self.cells(mine, weeks, without_events=True)
        for day in range(7):
            at = j[self.r.weekday[d] == day], d[self.r.weekday[d] == day]
            recorded[day] = self.y[at].sum() / (~self.out[at]).sum()
            simulated[day] = self.units[at].sum() / (1 - self.long[at]).sum()
        return simulated / simulated.mean() - recorded / recorded.mean()

    def high_shares(self, mine, weeks):
        at = self.cells(mine, weeks)
        return self.above[at].sum() / (1 - self.long[at]).sum(), (self.y[at] > self.c[at]).sum() / (~self.out[at]).sum()

    def high_days(self, mine, weeks):
        simulated, recorded = self.high_shares(mine, weeks)
        return np.array([simulated - recorded])

    def price_factor(self, mine, weeks, times=None):
        """f of the Poisson fit with a free level for each item-store. `times` is how often each item-store counts."""
        rows = []
        for j in mine:
            by_week = []
            for w in weeks:
                d = np.flatnonzero((self.r.week == w) & self.on[j] & ~self.out[j])
                if len(d):
                    by_week.append((self.y[j, d].sum(), self.at_reference[j, d].sum(), self.lift[j, d[0]]))
            if by_week:
                rows.append((*np.array(by_week, dtype=float).T, 1 if times is None else times[j]))

        def score(f):
            e = [m * np.exp(f * v) for _, m, v, _ in rows]
            return sum(n * ((y * v).sum() - y.sum() * (x * v).sum() / x.sum()) for x, (y, _, v, n) in zip(e, rows, strict=True))
        return brentq(score, -60, 60, xtol=1e-12) if score(-60) > 0 > score(60) else math.inf


def small_sample_factor(n):
    """Section 1.5: what the 95% point of the distances is multiplied by, for n units."""
    return math.sqrt(n / (n - 1)) * t.ppf(0.975, n - 1) / norm.ppf(0.975)


def point_95(distances):
    """The smallest of the distances that at least 95% of them stay within."""
    return next(x for x in sorted(distances) if sum(d <= x for d in distances) >= 0.95 * len(distances))
