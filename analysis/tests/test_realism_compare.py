"""T2.10a: the five comparisons (analysis/realism/compare.py) on simulated sales. "1.4" is a section of
docs/review_responses/T2.10a-definitions.md."""
import math
from dataclasses import replace
from itertools import pairwise, product

import numpy as np
import pytest
from realism_kit import (
    WINDOW,
    Slow,
    factor_of,
    in_long_runs,
    link_of,
    made,
    point_95,
    printed_of,
    record,
    verdict_of,
)
from scipy.optimize import brentq
from scipy.stats import nbinom

from analysis import confirm
from analysis.calibration import rules
from analysis.realism import compare
from storegym.env import quantile

ALL = {name: np.arange(20) for name in compare.COMPARISONS}


def groups(**rows):
    return {name: {"one": rows.get(name, mine)} for name, mine in ALL.items()}


def one(rows, comparison):
    return next(r for r in rows if r["comparison"] == comparison)


# ---------------------------------------------------------------- 1.4: suspect runs
def test_the_chance_of_a_long_run_by_enumeration():
    """Every pattern of ten days, weighted by its probability; on day 4 no run can pass (an unlisted day)."""
    zero = np.array([0.5, 0.9, 0.3, 0.8, 0.0, 0.7, 0.95, 0.6, 0.85, 0.4])
    for run in (1, 2, 3, 5, 6, 10, 11):
        expected = np.zeros(10)
        for pattern in product((False, True), repeat=10):
            start = 0
            for t in range(11):
                if t == 10 or not pattern[t]:
                    if t - start >= run:
                        expected[start:t] += math.prod(z if p else 1 - z for z, p in zip(zero, pattern, strict=True))
                    start = t + 1
        assert compare.in_long_runs(zero[None], np.array([run])) == pytest.approx(expected[None], abs=1e-12)
    assert not compare.in_long_runs(zero[None], np.array([0])).any()  # an item-store that never sold has no suspect day


def test_the_chance_of_a_long_run_by_the_second_implementation():
    rng = np.random.default_rng(3)
    zero, run = rng.uniform(0.3, 1, (6, 300)) * (rng.random((6, 300)) > 0.02), np.array([7, 8, 12, 30, 0, 301])
    slow = np.array([in_long_runs(z, n) for z, n in zip(zero, run, strict=True)])
    assert compare.in_long_runs(zero, run) == pytest.approx(slow, abs=1e-10)


def test_sure_days_give_the_suspect_days_of_the_fit():
    """With probabilities of 0 and 1 it is env_spec 5.3's rule itself, by T2.4's own function, and with its run length."""
    rng = np.random.default_rng(4)
    listed, mean = rng.random((40, 500)) > 0.01, rng.uniform(0.02, 3, (40, 1))
    sales = rng.poisson(mean, (40, 500)) * listed
    sales[0] = 0
    mu = rules.mean_listed(sales, listed)
    long = compare.in_long_runs(listed * (sales == 0.0), compare.run_length(mu))
    assert long == pytest.approx(1.0 * rules.suspect_days(sales, listed, mu), abs=1e-12) and long.max() == 1 and not long[0].any()


# ---------------------------------------------------------------- 1.1: expected counts are what draws approach
DRAWS = 400
# Written down before the test first ran (event 3156, point 7). Each number of days is added up over 400 independent draws of
# the simulator's own function. Where at least 25 are expected in all, the sum may miss its expectation by 5 of its standard
# errors, taken from the spread of the 400 draws. The test compares some 500 numbers, and by chance one of them would miss
# with a probability of about 0.0003. Rarer cells are not compared one by one; they are in the sums over their row.
STANDARD_ERRORS, FEWEST_EXPECTED = 5, 25


@pytest.mark.parametrize("zero_share", [0.0, 0.3, "varying"])
def test_expected_counts_against_the_simulators_own_draws(zero_share):
    r, side = made(seed=5, items=6, days=360, zero_share=0.2, level=(-1.6, 0.8), k=(0.3, 3.0))
    if zero_share == "varying":  # a planted fault can move the zero share day by day, below 0 too
        side = replace(side, pi=np.where(np.arange(360) % 2, 0.25, np.maximum(-0.05, -0.9 * side.p0 / (1 - side.p0))))
    else:
        side = replace(side, pi=np.full((12, 1), zero_share))
    rng = np.random.default_rng(6)
    simulated, mine, on = compare.Simulated(r, side), np.arange(12), np.ones((12, WINDOW), bool)
    starts = np.flatnonzero(np.diff(r.week, prepend=-1))
    c = simulated.high()
    curve = simulated.upto(mine, on, starts)[:, :12]
    expected = [simulated.suspect.sum(1), simulated.zero.sum(1), (simulated.zero - simulated.suspect).sum(1), simulated.units.sum(1),
                simulated.above(c).sum(1), curve.ravel(), simulated.suspect.sum(0)]
    drawn = []
    for _ in range(DRAWS):
        y = quantile(rng.random(side.lam.shape), side.lam, side.k, side.pi).astype(int)
        seen = compare.Recorded(replace(r, y=y, suspect=rules.suspect_days(y, r.listed, _mean_behind(r.run))))
        up = seen.upto(mine, on, starts)
        up = np.pad(up, ((0, 0), (0, max(0, 12 - up.shape[1]))), mode="edge")[:, :12]
        drawn.append(np.concatenate([seen.suspect.sum(1), seen.zero.sum(1), (seen.zero * (1 - seen.suspect)).sum(1), seen.units.sum(1), seen.above(c).sum(1), up.ravel(), seen.suspect.sum(0)]))
    drawn, expected = np.array(drawn), np.concatenate(expected)
    enough = expected * DRAWS >= FEWEST_EXPECTED
    assert enough[:12].sum() >= 8 and enough.sum() > 300  # the test must have long runs in it
    drawn, expected = drawn[:, enough], expected[enough]
    assert (np.abs(drawn.mean(0) - expected) / (drawn.std(0, ddof=1) / math.sqrt(DRAWS))).max() < STANDARD_ERRORS


def _mean_behind(run):
    """A mean that gives each run length, so that every draw is held to the rule of the same length."""
    return math.log(100) / (np.asarray(run) - 0.5)


def test_the_count_curve_is_the_negative_binomials():
    r, side = made(items=1, stores=1)
    side = replace(side, k=np.array([[1.7]]), pi=np.array([[0.2]]))
    simulated, on, starts = compare.Simulated(r, side), np.ones((1, WINDOW), bool), np.flatnonzero(np.diff(r.week, prepend=-1))
    curve, lam = simulated.upto(np.array([0]), on, starts), side.lam[0, -WINDOW:]
    p = 1.7 / (1.7 + lam)
    for x in (1, 2, 5, curve.shape[1]):
        each = 0.8 * (nbinom.cdf(x, 1.7, p) - nbinom.cdf(0, 1.7, p))
        assert curve[:, x - 1] == pytest.approx(np.add.reduceat(each, starts), rel=1e-9)
    assert curve[:, -1].sum() == pytest.approx((1 - simulated.zero).sum(), rel=2 * compare.TAIL)


def test_a_curve_survives_means_and_dispersions_at_the_ends():
    """k at its ceiling is a Poisson count, whose P(0) is below the smallest number at a mean of 800."""
    r, side = made(items=1, stores=1)
    on, starts = np.ones((1, WINDOW), bool), np.flatnonzero(np.diff(r.week, prepend=-1))
    for mean, k in ((800.0, 1e6), (3.0, 0.01), (0.01, 1e6)):
        s = compare.Simulated(r, replace(side, log_mean=np.full((1, 420), math.log(mean)), q=np.zeros((1, 420)), k=np.array([[k]])))
        curve = s.upto(np.array([0]), on, starts)
        x = min(curve.shape[1], int(mean) + 1)
        assert curve[:, x - 1].sum() == pytest.approx(WINDOW * (nbinom.cdf(x, k, k / (k + mean)) - nbinom.cdf(0, k, k / (k + mean))), rel=1e-6)


# ---------------------------------------------------------------- the rows, by the second implementation
@pytest.mark.parametrize("zero_share,quiet", [(0.0, 0.0), (0.25, 0.3)])
def test_every_row_by_the_second_implementation(zero_share, quiet):
    """Sales of one side against another one, so that there are differences; days left out for their price, unlisted days and
    event days; and 40 resamples given beforehand, so that both implementations have the same."""
    r, _ = made(seed=7, zero_share=zero_share, quiet=quiet)
    _, side = made(seed=8, zero_share=zero_share)
    rng = np.random.default_rng(9)
    listed, event = np.ones(r.y.shape, bool), np.isin(np.arange(WINDOW), [3, 50, 100])
    listed[2, :100], listed[5, 200:290] = False, False
    r = record(r.y * listed, listed, r.item, event=event)
    side = replace(side, q=rng.permutation(side.q, axis=0), inside=np.repeat(rng.random((20, 60)) > 0.05, 7, axis=1), cap=1.3 if quiet else 8.0)
    draws = compare.Draws(weeks=rng.multinomial(26, [1 / 26] * 26, 40).astype(float), items=lambda n: np.random.default_rng(10).multinomial(n, [1 / n] * n, 40).astype(float))
    mine, whole = np.arange(4, 16), list(range(26))
    rows = compare.compare(r, side, groups(**dict.fromkeys(compare.COMPARISONS, mine)), draws)
    slow = Slow(r, side, top=int((r.y * side.inside)[mine, -WINDOW:].max()))  # 2.1: x up to the largest recorded count
    listing = [[w for w in whole for _ in range(int(times[w]))] for times in draws.weeks]
    for name, field in (("daily_sales", ""), ("zero_after_the_rule", "after_the_rule"), ("zero_over_all_days", "over_all_days"), ("weekdays", ""), ("high_days", "")):
        d = getattr(slow, name)(mine, whole)
        distances = np.array([np.abs(getattr(slow, name)(mine, weeks) - d) for weeks in listing])
        margin = factor_of(26) * point_95(distances.max(axis=1))
        row = one(rows, "zero_days")[field] if field else one(rows, name)
        assert row["estimate"] == pytest.approx(d[np.abs(d).argmax()], abs=1e-4 if name == "daily_sales" else 1e-9)  # with its sign
        assert row["margin"] == pytest.approx(margin, abs=2e-4 if name == "daily_sales" else 1e-9)
        if name in ("daily_sales", "weekdays"):  # 1.6: a margin for each difference
            own = factor_of(26) * np.array([point_95(x) for x in distances.T])
            at = np.argmax(np.abs(d) + own)
            assert row["farthest"] == pytest.approx(d[at] + math.copysign(own[at], d[at]), abs=3e-4 if name == "daily_sales" else 1e-9)
            assert row["farthest_at"] == at + (name == "daily_sales") and row["verdict"] == verdict_of(d, margin, own, row["limit"])
        else:
            assert "farthest" not in row  # one difference has one margin
        at = np.abs(d).argmax()
        without = [getattr(slow, name)(mine, [w for w in whole if w != gone])[at] for gone in whole]
        assert row["without_each_week"] == pytest.approx(without, abs=1e-9) and row["link_between_weeks"] == pytest.approx(link_of(without), abs=1e-6)
    y, units = r.y[:, -WINDOW:] * slow.on, {}
    for j in mine:
        units.setdefault(r.item[j], []).extend(y[j][y[j] > 0])
    assert one(rows, "daily_sales")["curve"]["printed_at"] == printed_of(units) and len(printed_of(units)) >= 3
    row, f = one(rows, "prices"), slow.price_factor(mine, whole)
    by_week = factor_of(26) * point_95([abs(slow.price_factor(mine, weeks) - f) for weeks in listing])
    items = np.unique(r.item[mine])
    times = draws.items(len(items))
    by_item = factor_of(len(items)) * point_95([abs(slow.price_factor(mine, whole, dict(zip(items.repeat(2) * 2 + np.tile([0, 1], len(items)), np.repeat(n, 2), strict=True))) - f) for n in times])
    assert row["estimate"] == pytest.approx(f, abs=1e-6)
    assert (row["margin_by_week"], row["margin_by_item"]) == (pytest.approx(by_week, abs=1e-6), pytest.approx(by_item, abs=1e-6))
    assert row["margin"] == max(row["margin_by_week"], row["margin_by_item"])


def test_a_right_simulator_whose_interval_passes_the_limit_by_the_second_implementation():
    """2.3 in the case that event 3366 is about: the margin that covers all seven weekdays passes the limit, and no weekday does so
    with its own. T2.10a-expected.md, section 3. The seed is the first from 100 on that gives such a case."""
    r, side = made(seed=125, items=8, stores=6)
    draws = compare.Draws(weeks=np.random.default_rng(24).multinomial(26, [1 / 26] * 26, 40).astype(float), items=None)
    mine, slow = np.arange(48), Slow(r, side, top=1)
    row = one(compare.compare(r, side, {"weekdays": {"one": mine}}, draws), "weekdays")
    d = slow.weekdays(mine, range(26))
    distances = np.array([np.abs(slow.weekdays(mine, [w for w in range(26) for _ in range(int(times[w]))]) - d) for times in draws.weeks])
    margin, own = factor_of(26) * point_95(distances.max(axis=1)), factor_of(26) * np.array([point_95(x) for x in distances.T])
    assert np.abs(d).max() + margin > 0.10 > (np.abs(d) + own).max() and np.abs(d).max() + own[np.abs(d).argmax()] < (np.abs(d) + own).max()
    assert row["verdict"] == verdict_of(d, margin, own, 0.10) == "within the limit"
    assert max(-row["low"], row["high"]) == pytest.approx(np.abs(d).max() + margin) and abs(row["farthest"]) == pytest.approx((np.abs(d) + own).max())
    assert row["farthest_at"] == (np.abs(d) + own).argmax() != row["at"] == np.abs(d).argmax()  # and it is not the largest one that reaches farthest


def test_high_days_of_a_world_by_the_second_implementation():
    """2.5: against the held-out side's threshold and limit. The recorded share is then one number on both sides, and too heavy a
    tail gets no wider limit for being heavy. T2.10a-expected.md, section 8."""
    r, held = made(seed=31, items=8, stores=6, level=(0.5, 1.5), k=(1.0, 3.0))
    world, mine, whole = replace(held, k=held.k / 2), np.arange(48), range(26)
    draws = compare.Draws(weeks=np.random.default_rng(32).multinomial(26, [1 / 26] * 26, 40).astype(float), items=None)
    a, b = (one(compare.compare(r, side, {"high_days": {"one": mine}}, draws, standard=standard), "high_days") for side, standard in ((held, None), (world, held)))
    slow_held = Slow(r, held, top=1)
    slow = Slow(r, world, top=1, held=slow_held)
    d = slow.high_days(mine, whole)[0]
    margin = factor_of(26) * point_95([abs(slow.high_days(mine, [w for w in whole for _ in range(int(times[w]))])[0] - d) for times in draws.weeks])
    assert (b["estimate"], b["margin"], b["limit"]) == pytest.approx((d, margin, slow.high_limit(mine, whole)), abs=1e-9)
    assert b["recorded"] == a["recorded"] and b["limit"] == a["limit"] == pytest.approx(a["simulated"] / 2)
    own = b["simulated"] / 2
    assert b["verdict"] == "unlike" and compare.judge(b["estimate"], b["margin"], (-own, own))[0] == "within the limit"


@pytest.mark.parametrize("difference,by_the_held_out_sides,by_its_own", [(0.04, "unlike", "within the limit"), (-0.02, "within the limit", "unlike"), (0.0, "within the limit", "within the limit")])
def test_what_it_changes_whose_limit_counts(difference, by_the_held_out_sides, by_its_own):
    """T2.10a-expected.md, section 8, by hand: recorded and held-out side 5 percent, margins of 0.4 points. That the code takes the
    held-out side's is the test above."""
    for limit, verdict in ((0.05 / 2, by_the_held_out_sides), ((0.05 + difference) / 2, by_its_own)):
        assert compare.judge(difference, 0.004, (-limit, limit))[0] == verdict


# ---------------------------------------------------------------- 1.5: the link between weeks
@pytest.mark.parametrize("weeks,link", [([1, 2, 3, 4], 0.25), ([1, -1, 1, -1], -0.75), ([5, 4, 3, 2, 1], 0.4), ([1] * 13 + [-1] * 13, 23 / 26), ([2, 2, 2, 2], None)])
def test_the_link_between_weeks_by_hand(weeks, link):
    """T2.10a-expected.md, section 9. Exactly 0.4 is not above it."""
    row = compare.link(np.array(weeks, dtype=float)[:, None], lambda t: t)
    assert row["link_between_weeks"] == (None if link is None else pytest.approx(link)) and row["without_each_week"] == pytest.approx([sum(weeks) - w for w in weeks])
    assert compare.linked({"link_between_weeks": row["link_between_weeks"]}) == (weeks[-1] == -1 and len(weeks) == 26)


def test_the_link_of_a_share():
    """The differences are the row's own: with 1, 2, 3 and 4 of 10 days a week it is as with the days themselves. Where one week
    holds all the days there is nothing without it, and no link."""
    share = lambda t: t[..., :1] / t[..., 1:]
    assert compare.link(np.array([[1.0, 10], [2, 10], [3, 10], [4, 10]]), share)["link_between_weeks"] == pytest.approx(0.25)
    alone = compare.link(np.array([[1.0, 10], [0, 0], [0, 0]]), share)
    assert alone["link_between_weeks"] is None and alone["without_each_week"] == [None, pytest.approx(0.1), pytest.approx(0.1)]
    assert compare.link(np.array([[1.0, 1, 5], [2, 0, 5], [3, 1, 5], [4, 0, 5]]), lambda t: t[..., :2] / t[..., 2:], at=1)["link_between_weeks"] == pytest.approx(-0.75)


def test_zero_days_go_by_the_larger_link(monkeypatch):
    """2.2 has two looks. If one has no link, the other counts."""
    r, side = made(seed=33)
    for after, over_all, expected in ((0.1, 0.5, 0.5), (0.45, -0.2, 0.45), (None, 0.3, 0.3), (0.2, None, 0.2), (None, None, None)):
        found = iter([after, over_all])
        monkeypatch.setattr(compare, "link", lambda *a, found=found: {"link_between_weeks": next(found), "without_each_week": []})
        row = one(compare.compare(r, side, {"zero_days": {"one": np.arange(20)}}), "zero_days")
        assert (row["after_the_rule"]["link_between_weeks"], row["over_all_days"]["link_between_weeks"], row["link_between_weeks"]) == (after, over_all, expected)
        assert compare.linked(row) == (expected is not None and expected > 0.4)


def test_the_price_response_has_no_link():
    """Its margin over items carries what one item's weeks have in common (1.5)."""
    r, side = made(seed=34)
    row = one(compare.compare(r, side, groups()), "prices")
    assert not {"link_between_weeks", "without_each_week"} & row.keys() and compare.linked(row) is False


# ---------------------------------------------------------------- 1.5: the interval
def test_the_margin():
    """95% of the distances, 1.07 for 26 weeks; beyond every limit if more than 5% of the resamples are infinitely far."""
    assert compare.margin(np.arange(1, 101.0), 26) == pytest.approx(95 * factor_of(26))
    assert round(factor_of(26), 2) == 1.07
    assert compare.margin(np.array([1.0] * 95 + [math.inf] * 5), 26) == pytest.approx(factor_of(26))
    assert compare.margin(np.array([1.0] * 94 + [math.inf] * 6), 26) == math.inf


def test_each_difference_has_the_margin_of_its_own_distances():
    """T2.10a-expected.md, section 2: in resample i of 20 the first difference is i away and the second 21 - i. All but two weeks
    hold nothing."""
    i, sums, weeks = np.arange(1, 21), np.zeros((26, 2)), np.zeros((20, 26))
    sums[0, 0] = sums[1, 1] = 1
    weeks[:, 0], weeks[:, 1] = 1 + i, 22 - i
    for blocks in ([sums], [sums[:, :1], sums[:, 1:]], [sums[:, 1:], sums[:, :1]]):  # together, and one difference at a time
        gap, wide, own = compare.margins(blocks, lambda t: t, weeks)
        assert gap.tolist() == [1, 1] and own == pytest.approx([19 * factor_of(26)] * 2) and wide == pytest.approx(20 * factor_of(26))


def test_daily_sales_do_not_depend_on_how_many_counts_are_worked_out_at_a_time(monkeypatch):
    """Nor do they go beyond the largest recorded count (2.1). The simulated curve itself is always made in the same steps here."""
    r, side = made(seed=25, level=(0.5, 1.5))
    curve = compare.Simulated.upto

    def upto(self, *a):
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(compare, "BLOCK", 32)
            return curve(self, *a)
    monkeypatch.setattr(compare.Simulated, "upto", upto)
    rows = []
    for counts in (32, 7, 1):
        monkeypatch.setattr(compare, "BLOCK", counts)
        rows.append(one(compare.compare(r, replace(side, k=side.k / 3), {"daily_sales": {"one": np.arange(20)}}), "daily_sales"))
    assert len(rows[0]["curve"]["recorded"]) == len(rows[0]["curve"]["simulated"]) == r.y[:, -WINDOW:].max() > 32
    for row in rows[1:]:
        assert (row["verdict"], row["at"], row["farthest_at"], row["curve"]) == tuple(rows[0][k] for k in ("verdict", "at", "farthest_at", "curve"))
        assert [row[k] for k in ("estimate", "margin", "farthest")] == pytest.approx([rows[0][k] for k in ("estimate", "margin", "farthest")], rel=1e-12)


def test_the_resamples_are_protocol_7_3s():
    assert (compare.RESAMPLES, compare.SEED) == (confirm.B, confirm.SEED)
    weeks = compare.draws(26).weeks
    assert weeks.shape == (20_000, 26) and (weeks.sum(1) == 26).all()
    assert (weeks == np.random.default_rng(20261223).multinomial(26, [1 / 26] * 26, size=20_000)).all()


def test_the_margin_is_the_distance_between_two_curves():
    """Not the difference of their largest gaps (event 3132, point 5): here every resample has a largest gap of 1 in another place."""
    sums = np.eye(4)
    difference = lambda t: t / t.sum(-1, keepdims=True)
    estimate, distances = compare.resample(sums, difference, np.array([[4.0, 0, 0, 0], [0, 4.0, 0, 0]]))
    assert estimate == pytest.approx([0.25] * 4) and distances == pytest.approx(np.array([[0.75, 0.25, 0.25, 0.25], [0.25, 0.75, 0.25, 0.25]]))
    assert compare.margins([sums], difference, np.array([[4.0, 0, 0, 0], [0, 4.0, 0, 0]]))[1] == pytest.approx(0.75 * factor_of(4))
    turned = lambda t: np.where(np.arange(2) == (t[..., :1] > 1), 0.2, -0.2)
    assert compare.margins([np.ones((2, 1))], turned, np.array([[1.0, 0.0]]))[1] == pytest.approx(0.4 * factor_of(2))  # both largest gaps are 0.2


def test_a_resample_that_gives_nothing_is_infinitely_far():
    """A week without a selling day, drawn again and again, has no share of anything."""
    share = lambda t: t[..., :1] / t[..., 1:]
    estimate, far = compare.resample(np.array([[0.0, 0.0], [1.0, 2.0]]), share, np.array([[2.0, 0.0], [0.0, 2.0]]))
    assert estimate == pytest.approx([0.5]) and far.tolist() == [[math.inf], [0.0]]


def test_which_way_links_between_weeks_move_each_rate():
    """T2.10a-expected.md, section 15: the first column of the leans (definitions 4), with the code's own margins and verdicts. 1,000
    rows of 26 weeks each, without a link and with one, at the same spread of a single week. The limit is three standard errors."""
    rng, rows, limit = np.random.default_rng(37), 1_000, 3 / math.sqrt(26)
    alone = rng.standard_normal((26, rows))
    linked = [alone[0]]
    for new in alone[1:]:
        linked.append(0.6 * linked[-1] + 0.8 * new)
    weeks, whole = compare.draws(26).weeks[:4_000], np.ones((26, rows))

    def rates_at(noise, off):
        """How often a simulator that is off by this much is unlike, within the limit, and shows a difference."""
        d, _, own = compare.margins([np.hstack([noise + off, whole])], lambda t: t[..., :rows] / t[..., rows:], weeks)
        found = [compare.judge(x, m, (-limit, limit)) for x, m in zip(d, own, strict=True)]
        return [sum(v == word for v, _ in found) / rows for word in ("unlike", "within the limit")] + [sum(there for _, there in found) / rows]
    without, those_with = ({off: rates_at(np.array(noise), off * limit) for off in (0, 1, 2)} for noise in (alone, linked))
    clear = 0.03
    assert those_with[0][0] > without[0][0] + clear and those_with[0][2] > without[0][2] + clear  # a right one: unlike, and a difference, more often
    assert those_with[0][1] < without[0][1] - clear                                               # and within the limit less often
    assert those_with[2][0] < without[2][0] - clear and those_with[1][1] > without[1][1] + clear    # a fault is found less often, and passes more often
    assert 0.03 < without[0][2] < 0.07


# ---------------------------------------------------------------- 5: the counts at which a curve is printed
def test_the_printed_counts_by_hand():
    """T2.10a-expected.md, section 10: ten items at one store each, on six days."""
    y = np.zeros((10, 6), int)
    y[:, 0], y[[0, 1, 2, 3], 1], y[[0, 1, 2, 4], 2], y[[0, 1, 2, 3, 4], 3], y[[0, 1], 4], y[0, 5] = 1, 2, 3, 4, 5, 6
    assert compare.counts_to_print(y, np.arange(10)) == [1, 3] == printed_of({n: row[row > 0] for n, row in enumerate(y)})
    assert compare.counts_to_print(np.minimum(y, 1), np.arange(10)) == []  # nobody lies beyond 1
    assert compare.counts_to_print(np.zeros((10, 6), int), np.arange(10)) == []
    assert compare.counts_to_print(np.vstack([y, y]), np.tile(np.arange(10), 2)) == [1, 3]  # an item counts once, at however many stores


def test_at_least_five_items_stand_between_printed_counts():
    """For any sales: between two neighbours, up to the first and beyond the last; and no count is left out that could be
    printed from the lowest up."""
    rng, seen = np.random.default_rng(35), 0
    for _ in range(300):
        n = rng.integers(4, 14)
        item = np.repeat(np.arange(n), 2)
        y = rng.poisson(np.repeat(rng.lognormal(0.3, 1.2, n), 2)[:, None], (2 * n, 20))
        printed = compare.counts_to_print(y, item)
        between = lambda a, b, y=y, item=item: len(set(item[((a < y) & (y <= b)).any(axis=1)]))
        ends = [0, *printed, y.max()]
        assert not printed or min(between(a, b) for a, b in pairwise(ends)) >= 5
        assert printed == printed_of({i: y[item == i][y[item == i] > 0] for i in range(n)})
        seen += len(printed) > 2
    assert seen > 50


# ---------------------------------------------------------------- 1.6: the verdicts
def test_the_limits_are_the_definitions():
    """Section 2, and the five items of section 5."""
    assert (compare.DAILY_LIMIT, compare.WEEKDAY_LIMIT, compare.HIGH, compare.FEW, compare.LINKED) == (0.05, 0.10, 0.95, 5, 0.4)
    assert compare.PRICE_LIMITS == pytest.approx((1 / 3 ** (1 / 3), 3 ** (1 / 3)))


def test_which_side_sets_a_limit():
    """2.2: the recorded share after the rule. 2.5: half of the simulated one (event 3156, point 4)."""
    r, side = made(seed=22, level=(1.0, 2.0), k=(2.0, 4.0))
    rows = compare.compare(r, replace(side, pi=np.full((20, 1), 0.3), k=side.k / 4), groups())
    zero, high = one(rows, "zero_days"), one(rows, "high_days")
    assert zero["limit"] == pytest.approx(zero["after_the_rule"]["recorded"] / 4) and 0.01 < zero["limit"] < 0.05 < zero["after_the_rule"]["simulated"] / 4
    assert high["limit"] == pytest.approx(high["simulated"] / 2) and abs(high["simulated"] - high["recorded"]) > 0.01


@pytest.mark.parametrize("estimate,margin,verdict,there", [
    (0.08, 0.05, "unlike", True), (0.08, 0.09, "not settled", False), (0.03, 0.01, "within the limit", True), (0.01, 0.02, "within the limit", False),
    (0.04, 0.02, "not settled", True), (-0.08, 0.05, "unlike", True), (-0.03, 0.01, "within the limit", True), (0.0, math.inf, "not settled", False)])
def test_the_three_verdicts(estimate, margin, verdict, there):
    assert compare.judge(estimate, margin, (-0.05, 0.05)) == (verdict, there)


@pytest.mark.parametrize("gap,own,wide,limit,ends,reach,whose,verdict,there", [  # T2.10a-expected.md, section 1
    ((0.03, -0.02, 0.01), (0.05, 0.04, 0.05), 0.08, 0.10, (-0.05, 0.11), 0.08, 0, "within the limit", False),    # a: the interval passes the limit
    ((0.05, -0.02, 0.0), (0.03, 0.09, 0.02), 0.09, 0.10, (-0.04, 0.14), -0.11, 1, "not settled", False),         # b: a smaller difference decides
    ((0.05, -0.02, 0.0), (0.02, 0.06, 0.02), 0.06, 0.10, (-0.01, 0.11), -0.08, 1, "within the limit", False),    # c
    ((0.07, 0.01), (0.02, 0.02), 0.05, 0.10, (0.02, 0.12), 0.09, 0, "within the limit", True),                   # d
    ((0.05, 0.02, 0.0), (0.01, 0.02, 0.01), 0.03, 0.10, (0.02, 0.08), 0.06, 0, "within the limit", True),        # e
    ((0.12, 0.01), (0.03, 0.03), 0.05, 0.10, (0.07, 0.17), 0.15, 0, "unlike", True),                             # f
    ((-0.12, 0.01), (0.03, 0.03), 0.13, 0.10, (-0.25, 0.01), -0.15, 0, "not settled", False),                    # g
    ((0.02, 0.01), (0.03, math.inf), math.inf, 0.10, (-math.inf, math.inf), math.inf, 1, "not settled", False),  # h
    ((0.0625, 0.0), (0.0625, 0.03125), 0.0625, 0.125, (0.0, 0.125), 0.125, 0, "not settled", False)])            # i: exactly at the limit
def test_the_largest_of_several_differences_and_the_one_that_reaches_farthest(gap, own, wide, limit, ends, reach, whose, verdict, there):
    row = compare.largest(np.array(gap), wide, np.array(own), limit)
    assert (row["verdict"], row["a_difference_is_there"], row["farthest_at"], row["at"]) == (verdict, there, whose, 0)
    assert row["farthest"] == pytest.approx(reach) and (row["low"], row["high"]) == pytest.approx(ends)
    assert (row["estimate"], row["margin"], row["limit"]) == (gap[0], wide, limit)


def test_a_margin_for_each_moves_a_row_in_one_direction_only():
    """Event 3366: unlike and "a difference is there" are the interval's alone, and nothing leaves "within the limit"."""
    rng, moved, counts = np.random.default_rng(23), 0, {}
    for _ in range(10_000):
        gap, own = rng.normal(0, rng.choice([0.02, 0.06]), n := rng.integers(1, 8)), rng.uniform(0, 0.08, n)
        wide = own.max() * (1 if n == 1 else rng.uniform(1, 1.6))
        row, (before, there) = compare.largest(gap, wide, own, 0.1), compare.judge(gap[np.abs(gap).argmax()], wide, (-0.1, 0.1))
        assert row["a_difference_is_there"] == there and (row["verdict"] == "unlike") == (before == "unlike")
        assert (row["verdict"] == "within the limit") == bool((gap - own > -0.1).all() and (gap + own < 0.1).all())
        assert row["verdict"] == before or (n > 1 and (before, row["verdict"]) == ("not settled", "within the limit"))
        moved, counts[before] = moved + (row["verdict"] != before), counts.get(before, 0) + 1
    assert moved > 500 and min(counts.values()) > 500 and len(counts) == 3  # the cases reach every verdict


def test_the_verdict_on_a_price_factor():
    """No difference is a factor of 1, and the limits are 3^(-1/3) and 3^(1/3)."""
    low, high = compare.PRICE_LIMITS
    assert (round(low, 2), round(high, 2)) == (0.69, 1.44) and low * high == pytest.approx(1)
    judge = lambda f, m: compare.judge(f, m, compare.PRICE_LIMITS, none=1)
    assert judge(1.1, 0.2) == ("within the limit", False) and judge(1.2, 0.1) == ("within the limit", True)
    assert judge(0.5, 0.3) == ("unlike", True) and judge(0.5, 0.6) == ("not settled", False) and judge(1.6, 0.5) == ("unlike", True)


@pytest.mark.parametrize("share,limit", [(0.5, 0.05), (0.08, 0.02), (0.9, 0.025), (0.02, 0.01), (0.97, 0.01), (0.2, 0.05), (0.0, 0.01), (1.0, 0.01)])
def test_the_limit_for_zero_days(share, limit):
    """A quarter of the rarer kind of day, at most 5 points and at least 1 (event 3132, point 8)."""
    assert compare.zero_limit(share) == pytest.approx(limit)


@pytest.mark.parametrize("after,over_all,verdict,shown_by", [
    ((0.08, 0.03), (0.01, 0.02), "unlike", ["after the rule"]),                       # by the days after the rule
    ((0.01, 0.02), (0.08, 0.03), "unlike", ["over all days"]),                        # the second look: too many over all days
    ((0.01, 0.02), (-0.08, 0.03), "within the limit", []),                            # too few over all days may be stockouts
    ((-0.08, 0.03), (-0.08, 0.03), "unlike", ["after the rule"]),
    ((0.01, 0.02), (0.04, 0.02), "not settled", ["over all days"]),                   # the upper end over all days is too high
    ((0.03, 0.01), (0.02, 0.01), "within the limit", ["after the rule", "over all days"]),
    ((0.01, 0.05), (0.01, 0.01), "not settled", [])])
def test_the_verdict_on_zero_days_has_two_looks(after, over_all, verdict, shown_by):
    assert compare.judge_zero_days(after, over_all, 0.05) == (verdict, shown_by)


def test_a_surplus_of_zero_days_among_slow_sellers_needs_the_second_look():
    """Event 3132, point 4 (ii): the surplus falls into long runs, and the rule takes them out. So the look after the rule alone
    does not say unlike."""
    r, side = made(seed=11, days=1000, level=(-2.0, -1.6), k=(3, 4), moves=0.0)
    row = one(compare.compare(r, replace(side, pi=1 - 0.6 * (1 - side.pi)), groups()), "zero_days")
    after, limit = row["after_the_rule"], row["limit"]
    assert compare.judge(after["estimate"], after["margin"], (-limit, limit))[0] != "unlike" and row["over_all_days"]["estimate"] > 1.5 * after["estimate"] > 0
    assert row["verdict"] == "unlike" and "over all days" in row["shown_by"]


def test_stockouts_alone_do_not_make_the_simulator_unlike():
    """Long ones are left out by the rule, and too few zero days over all days are no fault (event 3132, point 4)."""
    r, side = made(seed=12, days=1000, level=(0.8, 1.6), quiet=0.9)
    row = one(compare.compare(r, side, groups()), "zero_days")
    assert row["over_all_days"]["estimate"] < -row["limit"] and row["over_all_days"]["high"] < 0
    assert row["verdict"] == "within the limit"
    assert row["share_in_long_runs"]["recorded"] > 0.1 > row["share_in_long_runs"]["simulated"]


# ---------------------------------------------------------------- which days count
def test_a_right_simulator_and_five_wrong_ones():
    r, side = made(seed=13, items=10, stores=6, days=1000, level=(-0.5, 1.8), k=(1.5, 3.0))
    ours = {name: {"one": np.arange(60)} for name in compare.COMPARISONS}
    found = lambda s: {x["comparison"]: x["verdict"] for x in compare.compare(r, s, ours)}
    assert "unlike" not in found(side).values()
    assert not one(compare.compare(r, side, ours), "prices")["a_difference_is_there"]  # no difference is a factor of 1
    late = side.log_mean[:, (np.arange(1000) - 1).clip(0)]
    for name, fault in (("daily_sales", replace(side, k=side.k / 12)), ("zero_days", replace(side, pi=np.full((60, 1), 0.15))), ("weekdays", replace(side, log_mean=late)),
                        ("prices", replace(side, b=side.b * 2.1)), ("prices", replace(side, b=side.b / 2.1)), ("high_days", replace(side, k=side.k * 50))):
        assert found(fault)[name] == "unlike"


def test_days_at_a_price_that_the_simulator_cannot_charge_count_on_neither_side():
    r, side = made(seed=14)
    inside = np.ones(side.inside.shape, bool)
    inside[:, -21:-14] = False
    changed = r.y.copy()
    changed[:, -21:-14] += 5
    side = replace(side, inside=inside)
    a, b = (compare.compare(record(y, r.listed, r.item), side, groups()) for y in (np.maximum(r.y, 1), np.maximum(changed, 1)))
    assert a == b


def test_event_days_are_left_out_of_the_weekdays_alone():
    r, side = made(seed=15)
    event = np.isin(np.arange(WINDOW), [10, 60])
    y = r.y.copy()
    y[:, -WINDOW:][:, event] += 40
    a, b = (compare.compare(record(z, r.listed, r.item, event=event), side, groups()) for z in (r.y + 1, y + 1))
    assert one(a, "weekdays") == one(b, "weekdays")
    assert one(a, "daily_sales")["estimate"] != one(b, "daily_sales")["estimate"] and one(a, "high_days") != one(b, "high_days")


def test_against_itself_a_simulator_shows_no_difference_and_no_margin():
    """The expected sums in place of the recorded ones, which is how a fault's true size is worked out."""
    r, side = made(seed=16, level=(1.0, 2.0), k=(2.0, 4.0))  # so high that hardly any run is long, see the next test
    rows = compare.compare(r, side, groups(), seen=compare.Simulated(r, side))
    for name in ("daily_sales", "weekdays", "high_days"):
        assert (one(rows, name)["estimate"], one(rows, name)["margin"]) == (pytest.approx(0, abs=1e-9), pytest.approx(0, abs=1e-9))
    assert one(rows, "prices")["estimate"] == pytest.approx(1, abs=1e-3)


def test_long_runs_pull_a_right_price_factor_below_one():
    """The rule takes days without a sale out of M and leaves Y as it was, and there are more of them at the reference price than
    in a cheap week. So among slow sellers f is a little below 1 for a right simulator, which is against us."""
    r, side = made(seed=16, level=(-0.8, -0.2), k=(0.6, 1.0))
    row = one(compare.compare(r, side, groups(), seen=compare.Simulated(r, side)), "prices")
    assert 0.85 < row["estimate"] < 0.999


# ---------------------------------------------------------------- 2.4: the price factor
def test_a_factor_is_the_share_of_the_simulators_response():
    """With twice the elasticity the same sales give half the factor, and half the margin."""
    r, side = made(seed=17)
    a, b = (one(compare.compare(r, s, groups()), "prices") for s in (side, replace(side, b=2 * side.b)))
    assert (b["estimate"], b["margin"]) == (pytest.approx(a["estimate"] / 2, rel=1e-6), pytest.approx(a["margin"] / 2, rel=1e-6))


def test_a_wrong_level_is_no_price_response():
    r, side = made(seed=17)
    a, b = (one(compare.compare(r, s, groups()), "prices") for s in (side, replace(side, log_mean=side.log_mean + np.linspace(-1, 1, 20)[:, None])))
    assert b["estimate"] == pytest.approx(a["estimate"], rel=1e-9)


def test_a_fit_without_a_finite_answer_is_infinitely_far():
    """All sales at the lowest price, or none there; and resamples that drew no other week, once they are more than 5%."""
    v, m = np.array([[0.0, 0.5, 0.0]]), np.ones((1, 3))
    assert compare.PriceFit(np.array([[0.0, 9, 0]]), m, v).factor() == math.inf
    assert compare.PriceFit(np.array([[9.0, 0, 9]]), m, v).factor() == -math.inf
    fitted = compare.PriceFit(np.array([[2.0, 4, 2]]), m, v)
    f = fitted.factor()
    assert f == pytest.approx(2 * math.log(2))
    for useless in ([0.0, 3, 0], [3.0, 0, 0]):
        drawn = lambda n, useless=useless: np.array([useless] * n + [[1.0, 2, 0]] * (40 - n))
        assert fitted.reach(fitted.by_week, f, drawn(2)) == pytest.approx(0, abs=1e-8) and fitted.reach(fitted.by_week, f, drawn(3)) == math.inf


def test_one_lasting_move_of_one_item_counts_once():
    """Event 3132, point 5: weeks count it many times, so the margin over items is the larger one here."""
    r, side = made(seed=18, items=10, moves=0.0)
    q = np.zeros(side.q.shape)
    q[0:2, -91:] = math.log(0.8)
    q[2::2, -21:-14] = math.log(0.9)
    side = replace(side, q=q)
    y = nbinom.rvs(side.k, side.k / (side.k + np.exp(side.log_mean + np.where(np.arange(20)[:, None] < 2, 3.0, 0.3) * side.lift)), random_state=np.random.default_rng(19))
    row = one(compare.compare(record(y, r.listed, r.item), side, groups()), "prices")
    assert row["margin"] == row["margin_by_item"] > 1.5 * row["margin_by_week"]
    assert (row["items_with_a_move"], row["item_store_weeks_off_the_reference"]) == (10, 2 * 13 + 9)


@pytest.mark.parametrize("n", [400, 419])
def test_the_margin_needs_no_fit_of_each_resample(n):
    """The program looks only at the sign of each resample's score. Here every resample is fitted, by weeks and by items, and
    the 95% point of the distances is taken from the list."""
    r, side = made(seed=17)
    pair = compare.Pair(r, side)
    y, m, v = pair.price_weeks(np.arange(20))
    fitted, weeks, items = compare.PriceFit(y, m, v), pair.drawn.weeks[:n], pair.drawn.items(10)[:n, r.item]

    def root(times):
        def score(f):
            e = times * m * np.exp(f * v)
            return ((times * y * v).sum(1) - (times * y).sum(1) * (e * v).sum(1) / np.where(e.sum(1) > 0, e.sum(1), 1)).sum()
        return brentq(score, -50, 50, xtol=1e-12)
    f = fitted.factor()
    assert f == pytest.approx(root(np.ones(y.shape)), abs=1e-10)
    assert fitted.reach(fitted.by_week, f, weeks) == pytest.approx(point_95([abs(root(w) - f) for w in weeks]), abs=1e-8)
    assert fitted.reach(fitted.by_series, f, items) == pytest.approx(point_95([abs(root(w[:, None]) - f) for w in items]), abs=1e-8)


# ---------------------------------------------------------------- rows without a result
def test_a_row_needs_five_items_and_for_prices_five_with_a_move():
    r, side = made(seed=20)
    rows = compare.compare(r, side, groups(**dict.fromkeys(compare.COMPARISONS, np.arange(8))))
    assert all(x["verdict"] is None and x["items"] == 4 and x["why_none"] == "fewer than five items" for x in rows)
    q = side.q.copy()
    q[8:] = math.log(0.9)  # off the reference price, but it never moves
    row = one(compare.compare(r, replace(side, q=q), groups()), "prices")
    assert (row["items"], row["items_with_a_move"], row["verdict"], row["why_none"]) == (10, 4, None, "fewer than five items with a price move")


def test_an_item_without_a_day_that_counts_stands_behind_no_row():
    """1.4 and 5: five items at two stores. One of them has no price that the simulator can charge, at either store; another has
    none at one of its stores, and still counts."""
    r, side = made(seed=36, items=5)
    inside = np.ones(side.inside.shape, bool)
    inside[6] = False
    rows = compare.compare(r, replace(side, inside=inside), {name: {"one": np.arange(10)} for name in compare.COMPARISONS[:3]})
    assert [x["items"] for x in rows] == [5, 5, 5] and all(x["verdict"] for x in rows)
    inside[2:4, -WINDOW:] = False
    rows = compare.compare(r, replace(side, inside=inside), {name: {"one": np.arange(10)} for name in compare.COMPARISONS})
    assert [(x["items"], x["verdict"], x["why_none"]) for x in rows] == [(4, None, "fewer than five items")] * 5


def test_a_price_factor_without_a_finite_answer_has_no_result(monkeypatch):
    r, side = made(seed=21)
    monkeypatch.setattr(compare.PriceFit, "factor", lambda self: math.inf)
    row = one(compare.compare(r, side, groups()), "prices")
    assert row["verdict"] is None and row["why_none"] == "the fit has no finite answer"


def test_a_price_week_with_two_prices_is_an_error():
    r, side = made(seed=21)
    q = side.q.copy()
    q[-1, -10] += 0.1
    with pytest.raises(ValueError, match="two prices"):
        compare.compare(r, replace(side, q=q), groups())
