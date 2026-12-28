"""The five comparisons of the realism report (T2.10): where simulated demand is unlike the recorded sales. "1.4" and the like
are sections of docs/review_responses/T2.10a-definitions.md, on which prof-stats ruled (events 3132, 3156, 3366 and 3591).

Both sides come down to sums over days, by price week: observed on the recorded side, expected on the simulated one, from
the simulator's own distribution (1.1). A difference is a function of such sums, so a resample of the price weeks is a matrix
product. Nothing here reads a file or knows the fit: analysis/realism/sides.py makes the record and the sides.
"""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache, cached_property
from typing import NamedTuple

import numpy as np
from scipy.optimize import brentq
from scipy.special import betainc, gammaln
from scipy.stats import norm
from scipy.stats import t as student

from storegym.env import quantile

COMPARISONS = ("daily_sales", "zero_days", "weekdays", "prices", "high_days")  # 2.1 to 2.5
RESAMPLES, SEED = 20_000, 20261223                     # 1.5: protocol 7.3's
FEW = 5                                                # the items that a result needs behind it (section 5)
LINKED = 0.4                                           # 1.5: above this link between its weeks, a row's interval is probably too short
DAILY_LIMIT, WEEKDAY_LIMIT = 0.05, 0.10                # 2.1, 2.3
PRICE_LIMITS = (3 ** (-1 / 3), 3 ** (1 / 3))           # 2.4
HIGH = 0.95                                            # 2.5: a day is high above the count that has this probability
AFTER, OVER_ALL = "after the rule", "over all days"    # 2.2's two looks
TAIL = 1e-4                                            # a simulated count curve stops where this share of its selling days lies above
BLOCK, CHUNK = 32, 2_000                               # counts, and resamples, worked out at a time
FARTHEST = 100.0                                       # a price factor beyond this counts as infinite


@dataclass(frozen=True)
class Record:
    """The recorded sales of some item-stores on days 1 to the last dev day, and what they fix for both sides. The window
    compared is the last len(week) days."""
    y: np.ndarray        # units sold, item-stores x days
    listed: np.ndarray   # item-stores x days
    suspect: np.ndarray  # item-stores x days, by env_spec 5.3's rule
    run: np.ndarray      # by item-store, the length from which that rule suspects a run; 0 if it never does
    item: np.ndarray     # the item of each item-store
    week: np.ndarray     # by day of the window: the price week, counted from 0
    weekday: np.ndarray  # by day of the window: 0 for Monday
    event: np.ndarray    # by day of the window: whether the calendar has an event


@dataclass(frozen=True)
class Side:
    """The simulator's demand for the same item-stores, up to the same last day; it may begin later. Item-stores x days, or
    x 1 where one value holds for every day."""
    log_mean: np.ndarray  # ln of mean demand at the reference price, before the zero share
    q: np.ndarray         # ln(price charged / reference price)
    b: np.ndarray         # the elasticity, as a positive number
    cap: float            # the largest price lift
    k: np.ndarray
    pi: np.ndarray        # the zero share
    inside: np.ndarray    # whether the simulator can charge the day's price

    @cached_property
    def lift(self) -> np.ndarray:
        return np.minimum(math.log(self.cap), -self.b * self.q)

    @cached_property
    def lam(self) -> np.ndarray:
        return np.exp(self.log_mean + self.lift)

    @cached_property
    def log_p0(self) -> np.ndarray:
        return -self.k * np.log1p(self.lam / self.k)

    @cached_property
    def p0(self) -> np.ndarray:
        """P(0) of the negative binomial, before the zero share."""
        return np.exp(self.log_p0)


# ---------------------------------------------------------------- 1.4: long runs without a sale
def run_length(mu_bar) -> np.ndarray:
    """The length from which rules.suspect_days suspects a run, by the mean behind it; 0 for an item-store that never sold."""
    with np.errstate(divide="ignore"):
        return np.where(mu_bar > 0, np.maximum(7, np.ceil(math.log(100) / np.asarray(mu_bar, dtype=float))), 0).astype(np.int64)


def in_long_runs(zero, run) -> np.ndarray:
    """P(a day stands in a run of at least `run` days without a sale), for independent days. zero: P(no sale), item-stores x
    days, 0 on a day that no run passes. Over the first day i of such a run that reaches day t, the runs that hold t are
    apart: days i to i + run - 1 have no sale and day i - 1 has one, unless i is the earliest that still reaches t."""
    out, days = np.zeros(zero.shape), zero.shape[1]
    logs = np.log(np.maximum(zero, 1e-300))
    before = np.hstack([np.zeros((len(zero), 1)), zero[:, :-1]])
    for j, n in enumerate(run):
        if not 0 < n <= days:
            continue
        total = np.concatenate([[0.0], np.cumsum(logs[j])])
        whole = np.exp(total[n:] - total[:-n])                                  # days i to i + n - 1, by i
        first = np.concatenate([[0.0], np.cumsum(whole * (1 - before[j, :days - n + 1]))])
        t = np.arange(days)
        out[j] = first[np.minimum(t, days - n) + 1] - first[np.clip(t - n + 2, 0, days - n + 1)]
        out[j, n - 1:] += whole
    return np.clip(out, 0.0, zero)


# ---------------------------------------------------------------- the two sides on the window's days
class Recorded:
    """What was recorded: 0 or 1 where the simulated side has a probability."""

    def __init__(self, r: Record):
        self.y = r.y[:, -len(r.week):]
        self.zero, self.suspect, self.units = (a.astype(float) for a in (self.y == 0, r.suspect[:, -len(r.week):], self.y))

    def upto(self, mine, on, starts) -> np.ndarray:
        """Days with 1 to x units, price weeks x counts, for x = 1, 2, ... up to the largest count."""
        y = self.y[mine] * on
        top = max(int(y.max()), 1)
        week = np.repeat(np.arange(len(starts)), np.diff(starts, append=y.shape[1]))
        counts = np.bincount((week * (top + 1) + y).ravel(), minlength=len(starts) * (top + 1))
        return counts.reshape(len(starts), -1)[:, 1:].cumsum(axis=1).astype(float)

    def above(self, c) -> np.ndarray:
        return (self.y > c).astype(float)


class Simulated:
    """The simulator's own distribution."""

    def __init__(self, r: Record, s: Side):
        window, zero = slice(-len(r.week), None), s.pi + (1 - s.pi) * s.p0
        self.suspect = in_long_runs(zero * r.listed[:, -zero.shape[1]:], r.run)[:, window]
        self.zero, self.lam, self.log_p0 = zero[:, window], s.lam[:, window], s.log_p0[:, window]
        self.k, self.pi = s.k, np.broadcast_to(s.pi, zero.shape)[:, window]
        self.units = (1 - self.pi) * self.lam

    def upto(self, mine, on, starts) -> np.ndarray:
        """The expected number of days with 1 to x units, for x = 1, 2, ... until TAIL of the selling days are left. In logs,
        since the probabilities of a fast seller begin below the smallest number."""
        lam, k, keep = self.lam[mine], self.k[mine], (1 - self.pi[mine]) * on
        log_p0, log_odds = self.log_p0[mine][:, :, None], np.log(lam / (k + lam))[:, :, None]
        left, parts, x = ((1 - self.zero[mine]) * on).sum(), [], np.arange(1.0, BLOCK + 1)
        enough = TAIL * left
        while left > enough:
            ways = (gammaln(k + x) - gammaln(k) - gammaln(x + 1))[:, None, :]
            days = np.einsum("jd,jdx->dx", keep, np.exp(ways + log_p0 + log_odds * x))
            parts.append(np.add.reduceat(days, starts, axis=0))
            left, x = left - parts[-1].sum(), x + BLOCK
        return np.concatenate(parts, axis=1).cumsum(axis=1)

    def high(self) -> np.ndarray:
        """2.5's c: the smallest count that demand does not exceed with probability at least HIGH."""
        return quantile(HIGH, self.lam, self.k, self.pi)

    def above(self, c) -> np.ndarray:
        return (1 - self.pi) * betainc(c + 1, self.k, self.lam / (self.k + self.lam))


# ---------------------------------------------------------------- 1.5: the interval
class Draws(NamedTuple):
    """How often each unit is drawn in each resample."""
    weeks: np.ndarray                   # resamples x price weeks
    items: Callable[[int], np.ndarray]  # for n items: resamples x items


@cache
def draws(weeks: int) -> Draws:
    of = lambda n: np.random.default_rng(SEED).multinomial(n, [1 / n] * n, size=RESAMPLES).astype(float)
    return Draws(of(weeks), of)


def resample(sums, difference, weeks) -> tuple[np.ndarray, np.ndarray]:
    """(the differences between the sides, how far each resample's are from them: resamples x differences). sums: price weeks
    x quantities. `difference` takes them added up over the weeks. Where a resample gives nothing it is infinitely far."""
    estimate = difference(sums.sum(axis=0))
    with np.errstate(divide="ignore", invalid="ignore"):
        far = np.concatenate([np.abs(difference(w @ sums) - estimate) for w in np.array_split(weeks, -(-len(weeks) // CHUNK))])
    return estimate, np.where(np.isnan(far), math.inf, far)


def scaled(point, n: int):
    """The margin, from what 95% of the distances stay within: times the factor for n units."""
    return point * math.sqrt(n / (n - 1)) * student.ppf(0.975, n - 1) / norm.ppf(0.975)


def margin(distances, n: int):
    """From one distance for each resample, or from a column of them for each of several differences."""
    at = -(-19 * len(distances) // 20) - 1
    return scaled(np.partition(distances, at, axis=0)[at], n)


def margins(blocks, difference, weeks) -> tuple[np.ndarray, float, np.ndarray]:
    """(the differences between the sides; the margin that covers all of them at once, from the largest distance in each
    resample; the margin of each one alone, 1.6). blocks: the sums behind some of the differences at a time, because the
    distances of all of them may not fit into memory."""
    n, gaps, own, largest_distance = weeks.shape[1], [], [], 0.0
    for sums in blocks:
        gap, far = resample(sums, difference, weeks)
        gaps.append(gap)
        own.append(margin(far, n))
        largest_distance = np.maximum(largest_distance, far.max(axis=1))
    return np.concatenate(gaps), margin(largest_distance, n), np.concatenate(own)


def link(sums, difference, at: int = 0) -> dict:
    """1.5: one of the row's differences without each price week in turn, and its link between weeks, which is the
    autocorrelation of these values from one week to the next. None where there is no such number."""
    with np.errstate(divide="ignore", invalid="ignore"):
        without = difference(sums.sum(axis=0) - sums)[:, at]
        gap = without - without.mean()
        spread, together = float(gap @ gap), float(gap[1:] @ gap[:-1])
    return {"link_between_weeks": together / spread if spread > 1e-20 else None, "without_each_week": [float(x) if math.isfinite(x) else None for x in without]}


def linked(row: dict) -> bool:
    """Whether the weeks behind a row hang together so strongly that its interval is probably too short (1.5)."""
    return (row.get("link_between_weeks") or 0.0) > LINKED


# ---------------------------------------------------------------- 1.6: the verdicts
def judge(estimate: float, wide: float, limits, none: float = 0.0) -> tuple[str, bool]:
    """(the verdict, whether the interval leaves out `none`, which is no difference)."""
    low, high = estimate - wide, estimate + wide
    there = bool(none < low or high < none)
    if there and not limits[0] <= estimate <= limits[1]:
        return "unlike", there
    return "within the limit" if limits[0] < low and high < limits[1] else "not settled", there


def largest(gaps, wide: float, own, limit: float) -> dict:
    """A row of several differences (2.1, 2.3): the largest one, with the interval that covers all of them at once, and the
    farthest that any of them reaches with its own margin. The interval decides "unlike" and whether a difference is there, the
    farthest reach whether all of them lie inside the limit (1.6)."""
    at, far = int(np.abs(gaps).argmax()), int((np.abs(gaps) + own).argmax())
    reach = float(gaps[far] + np.copysign(own[far], gaps[far]))
    verdict, there = judge(gaps[at], wide, (-limit, limit))
    if verdict != "unlike":
        verdict = "within the limit" if abs(reach) < limit else "not settled"
    return {**interval(gaps[at], wide), "farthest": reach, "limit": limit, "verdict": verdict, "a_difference_is_there": there, "at": at, "farthest_at": far}


def zero_limit(recorded_share: float) -> float:
    """2.2: a quarter of the rarer kind of day, at most 5 points and at least 1."""
    return min(0.05, max(0.01, min(recorded_share, 1 - recorded_share) / 4))


def judge_zero_days(after, over_all, limit: float) -> tuple[str, list[str]]:
    """2.2's one verdict from two looks, each an (estimate, margin); and which of them show a difference. Over all days only
    too many zero days speak against the simulator, because stockouts can only add zero days to the data."""
    (verdict, there), (more, wide) = judge(*after, (-limit, limit)), over_all
    too_many = more - wide > 0
    if too_many and more > limit:
        verdict = "unlike"
    elif verdict == "within the limit" and more + wide >= limit:
        verdict = "not settled"
    return verdict, [look for look, shows in ((AFTER, there), (OVER_ALL, too_many)) if shows]


def interval(estimate: float, wide: float) -> dict:
    return {"estimate": float(estimate), "margin": float(wide), "low": float(estimate - wide), "high": float(estimate + wide)}


# ---------------------------------------------------------------- 2: the comparisons
def share_gap(t) -> np.ndarray:
    """Simulated less recorded share, from (recorded part, recorded whole, simulated part, simulated whole)."""
    return t[..., 2:3] / t[..., 3:4] - t[..., 0:1] / t[..., 1:2]


def weekday_index(t) -> np.ndarray:
    """Units by weekday, then days by weekday, to each weekday's mean over the average of the seven."""
    mean = t[..., :7] / t[..., 7:14]
    return mean / mean.mean(axis=-1, keepdims=True)


def counts_to_print(y, item) -> list[int]:
    """The counts at which a curve of 2.1 may be printed (section 5): from the lowest up, each as soon as FEW items have a selling
    day between it and the one before, and FEW beyond the last. y: units on the days that count, item-stores x days."""
    items, at = np.unique(item, return_inverse=True)
    sold = np.zeros((len(items), int(y.max(initial=0)) + 1), dtype=bool)
    sold[at[:, None], y] = True
    enough = lambda a, b=None: sold[:, a:b].any(axis=1).sum() >= FEW
    out, last = [], 0
    for x in range(1, sold.shape[1]):
        if enough(last + 1, x + 1):
            out.append(last := x)
    while out and not enough(out[-1] + 1):
        out.pop()
    return out


class Pair:
    """The recorded and the simulated side, ready to be compared for any group of item-stores (`mine`). `standard`: the pair whose
    threshold and limit the high days are held against, if not this one (2.5)."""

    def __init__(self, r: Record, s: Side, drawn: Draws | None = None, seen=None, standard: Pair | None = None):
        window = slice(-len(r.week), None)
        self.r, self.seen, self.sim, self.standard = r, seen or Recorded(r), Simulated(r, s), standard
        self.on = r.listed[:, window] & s.inside[:, window]  # the scored days: 1.4
        self.starts = np.flatnonzero(np.diff(r.week, prepend=-1))
        self.drawn = drawn or draws(len(self.starts))
        self.lift, self.at_reference = s.lift[:, window], ((1 - s.pi) * np.exp(s.log_mean))[:, window]

    @cached_property
    def high(self) -> np.ndarray:
        return self.standard.high if self.standard else self.sim.high()

    def above(self, side, mine) -> np.ndarray:
        """2.5's two sums of one side by price week: the days above c, and the days after the rule."""
        return self.by_week(mine, side.above(self.high), 1 - side.suspect)

    def by_week(self, mine, *quantities) -> np.ndarray:
        """Price weeks x quantities, added up over the scored days of these item-stores."""
        return np.stack([np.add.reduceat((a[mine] * self.on[mine]).sum(axis=0), self.starts) for a in quantities], axis=1)

    def daily_sales(self, mine) -> dict:
        recorded, simulated = (side.upto(mine, self.on[mine], self.starts) for side in (self.seen, self.sim))
        top = recorded.shape[1]  # 2.1: x up to the largest recorded count. Beyond it the gap can only shrink
        simulated = np.pad(simulated[:, :top], ((0, 0), (0, max(0, top - simulated.shape[1]))), mode="edge")
        whole = self.by_week(mine, 1 - self.seen.zero, 1 - self.sim.zero)

        def gap(t):
            """t: the recorded parts, as many simulated ones, the recorded whole, the simulated whole."""
            n = t.shape[-1] // 2 - 1
            return t[..., n:2 * n] / t[..., -1:] - t[..., :n] / t[..., -2:-1]
        at = lambda x: np.hstack([recorded[:, x], simulated[:, x], whole])
        row = largest(*margins([at(x) for x in np.array_split(np.arange(top), -(-top // BLOCK))], gap, self.drawn.weeks), DAILY_LIMIT)
        row |= link(at([row["at"]]), gap)
        recorded, simulated = (part.sum(axis=0) / days for part, days in zip((recorded, simulated), whole.sum(axis=0), strict=True))
        units = {name: self.by_week(mine, side.units, np.ones(side.units.shape), 1 - side.suspect).sum(axis=0) for name, side in (("recorded", self.seen), ("simulated", self.sim))}
        x = row["at"]
        return {**row, "at": x + 1, "farthest_at": row["farthest_at"] + 1, "recorded": float(recorded[x]), "simulated": float(simulated[x]),
                "mean_units_a_day": {name: {OVER_ALL: float(u / n), AFTER: float(u / kept)} for name, (u, n, kept) in units.items()},
                "curve": {"recorded": recorded.tolist(), "simulated": simulated.tolist(), "printed_at": counts_to_print(self.r.y[mine, -len(self.r.week):] * self.on[mine], self.r.item[mine])}}

    def zero_days(self, mine) -> dict:
        after, over_all = (self.by_week(mine, *(q for side in (self.seen, self.sim) for q in part(side))) for part in
                           (lambda side: (side.zero - side.suspect, 1 - side.suspect), lambda side: (side.zero, np.ones(side.zero.shape))))
        (a, wide, _), (b, wide_all, _) = (margins([sums], share_gap, self.drawn.weeks) for sums in (after, over_all))
        t, u = after.sum(axis=0), over_all.sum(axis=0)
        limit = zero_limit(t[0] / t[1])
        verdict, shown_by = judge_zero_days((a[0], wide), (b[0], wide_all), limit)
        links = [link(sums, share_gap) for sums in (after, over_all)]
        return {"after_the_rule": {**interval(a[0], wide), "recorded": float(t[0] / t[1]), "simulated": float(t[2] / t[3]), **links[0]},
                "over_all_days": {**interval(b[0], wide_all), "recorded": float(u[0] / u[1]), "simulated": float(u[2] / u[3]), **links[1]},
                "link_between_weeks": max((x["link_between_weeks"] for x in links if x["link_between_weeks"] is not None), default=None),
                "share_in_long_runs": {"recorded": float(1 - t[1] / u[1]), "simulated": float(1 - t[3] / u[3])},
                "limit": limit, "verdict": verdict, "a_difference_is_there": bool(shown_by), "shown_by": shown_by}

    def weekdays(self, mine) -> dict:
        sums = np.zeros((4, len(self.starts), 7))
        for n, a in enumerate((self.seen.units, 1 - self.seen.suspect, self.sim.units, 1 - self.sim.suspect)):
            np.add.at(sums[n], (self.r.week, self.r.weekday), (a[mine] * self.on[mine]).sum(axis=0) * ~self.r.event)
        sums, gap = np.hstack(sums), lambda t: weekday_index(t[..., 14:]) - weekday_index(t[..., :14])
        row = largest(*margins([sums], gap, self.drawn.weeks), WEEKDAY_LIMIT)
        row |= link(sums, gap, row["at"])
        d, t = row["at"], sums.sum(axis=0)
        recorded, simulated = weekday_index(t[:14]), weekday_index(t[14:])
        return {**row, "recorded": float(recorded[d]), "simulated": float(simulated[d]), "curve": {"recorded": recorded.tolist(), "simulated": simulated.tolist()}}

    def high_days(self, mine) -> dict:
        simulated = self.above(self.sim, mine)
        sums = np.hstack([self.above(self.seen, mine), simulated])
        gap, wide, _ = margins([sums], share_gap, self.drawn.weeks)
        t, limits = sums.sum(axis=0), (self.standard.above(self.standard.sim, mine) if self.standard else simulated).sum(axis=0)
        limit = float(limits[0] / limits[1] / 2)
        verdict, there = judge(gap[0], wide, (-limit, limit))
        return {**interval(gap[0], wide), "limit": limit, "verdict": verdict, "a_difference_is_there": there, "recorded": float(t[0] / t[1]), "simulated": float(t[2] / t[3]), **link(sums, share_gap)}

    def prices(self, mine) -> dict:
        y, m, v = self.price_weeks(mine)
        level = lambda pick, none: pick(np.where(m > 0, v, none), axis=1)
        moves = level(np.max, -math.inf) > level(np.min, math.inf)  # the others say nothing: their level is free
        y, m, v = y[moves], m[moves], v[moves]
        items, at = np.unique(self.r.item[mine][moves], return_inverse=True)
        behind = {"items_with_a_move": len(items), "item_store_weeks_off_the_reference": int(((m > 0) & (v != 0)).sum())}
        if len(items) < FEW:
            return {**behind, "verdict": None, "why_none": "fewer than five items with a price move"}
        fitted = PriceFit(y, m, v)
        f = fitted.factor()
        if math.isinf(f):
            return {**behind, "verdict": None, "why_none": "the fit has no finite answer"}
        by_week = scaled(fitted.reach(fitted.by_week, f, self.drawn.weeks), len(self.starts))
        by_item = scaled(fitted.reach(fitted.by_series, f, self.drawn.items(len(items))[:, at]), len(items))
        verdict, there = judge(f, max(by_week, by_item), PRICE_LIMITS, none=1.0)
        return {**interval(f, max(by_week, by_item)), "margin_by_week": by_week, "margin_by_item": by_item, "limit": list(PRICE_LIMITS), "verdict": verdict,
                "a_difference_is_there": there, **behind}

    def price_weeks(self, mine) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """2.4's three numbers of each item-store and price week: recorded sales; expected sales at the reference price, on the
        scored days that are not the data's suspect ones; and the log price lift."""
        kept, week = self.on[mine] * (1 - self.seen.suspect[mine]), lambda how, a: how.reduceat(a, self.starts, axis=1)
        y, m = week(np.add, self.seen.units[mine] * self.on[mine]), week(np.add, self.at_reference[mine] * kept)
        high, low = (week(how, np.where(kept > 0, self.lift[mine], none)) for how, none in ((np.maximum, -math.inf), (np.minimum, math.inf)))
        if (high > low).any():
            raise ValueError("a price week holds two prices of one item at one store")
        return y, m, np.where(m > 0, high, 0.0)


def compare(r: Record, s: Side, groups: dict, drawn: Draws | None = None, seen=None, standard: Side | None = None) -> list[dict]:
    """One row for each group of each comparison. groups: {comparison: {row: its item-stores}}. `seen` stands in for the
    recorded sales where a true difference is worked out. `standard` is the held-out side where `s` is the worlds' (2.5)."""
    pair, out = Pair(r, s, drawn, seen, standard and Pair(r, standard, drawn, seen)), []
    for name in COMPARISONS:
        for row, mine in groups.get(name, {}).items():
            n = len(np.unique(r.item[mine][pair.on[mine].any(axis=1)]))  # an item without a day that counts stands behind nothing (1.4)
            result = getattr(pair, name)(mine) if n >= FEW else {"verdict": None, "why_none": "fewer than five items"}
            out.append({"comparison": name, "row": row, "items": n, **result})
    return out


# ---------------------------------------------------------------- 2.4: the price factor
class PriceFit:
    """2.4's f: the Poisson fit of a_j m exp(f v) to y, with a free level a_j for each item-store. y, m, v: item-stores x price
    weeks. The score falls in f. So a resample's factor lies above a value exactly where the resample's score there is above 0,
    and the interval asks for no more: no resample is fitted by itself."""

    def __init__(self, y, m, v):
        self.some = ((m > 0) & (v != 0)).any(axis=1)  # an item-store that never leaves its reference price has no say
        self.y, self.m, self.v = y[self.some], m[self.some], v[self.some]
        self.least = 1e-12 * self.y.sum()              # a score this near 0 is rounding

    def by_series(self, f: float, times) -> np.ndarray:
        """The score at f of each resample of item-stores. times: how often each one is drawn, resamples x item-stores."""
        e = self.m * np.exp(f * self.v)
        return times[:, self.some] @ ((self.y * self.v).sum(axis=1) - self.y.sum(axis=1) * (e * self.v).sum(axis=1) / e.sum(axis=1))

    def by_week(self, f: float, times) -> np.ndarray:
        """The same for price weeks, resamples x price weeks."""
        e = self.m * np.exp(f * self.v)

        def score(w):
            sold, lifted, whole = w @ self.y.T, w @ (e * self.v).T, w @ e.T
            return w @ (self.y * self.v).sum(axis=0) - (sold * np.divide(lifted, whole, out=np.zeros(whole.shape), where=whole > 0)).sum(axis=1)
        return np.concatenate([score(w) for w in np.array_split(times, -(-len(times) // CHUNK))])

    def factor(self) -> float:
        """f, from all the sales. Infinite if the fit has no finite answer."""
        score = lambda f: float(self.by_series(f, np.ones((1, len(self.some))))[0])
        if score(FARTHEST) > -self.least:
            return math.inf
        return -math.inf if score(-FARTHEST) < self.least else brentq(score, -FARTHEST, FARTHEST, xtol=1e-12)

    def reach(self, score, f: float, drawn) -> float:
        """The distance from f that 95% of the resamples' factors stay within, to 1e-9. A resample without a finite factor is
        beyond every distance. Once a distance is known to be too short or long enough, the resamples that it decides are dropped."""
        may, short, enough, d = len(drawn) // 20, 0.0, math.inf, 0.1  # `may`: how many of those left may lie farther out
        while enough - short > 1e-9:
            beyond = ~((score(f + d, drawn) < -self.least) & (score(f - d, drawn) > self.least))
            if beyond.sum() <= may:
                enough, may, drawn = d, may - beyond.sum(), drawn[~beyond]
            elif d >= FARTHEST:
                return math.inf
            else:
                short, drawn = d, drawn[beyond]
            d = min(2 * d, FARTHEST) if math.isinf(enough) else (short + enough) / 2
        return enough
