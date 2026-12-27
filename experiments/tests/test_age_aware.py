"""T3.3, D-0288 (ledger event 2427 section 1): the age-aware candidate family and the lower grid edge.

The family, at true parameters, for a SKU with shelf life S >= 1: base index b (the allowed index with
the largest (price - c) x lift, ties nearest list, then the lower: D-0298); m_t the mean demand on day t at b; order up to
the mean demand over days t .. min(t+L, T-1) plus z true standard deviations of that demand; position
= on hand + pipeline - W, W the largest excess of the units with at most k days left over the demand of
the next k days, k = 1 .. min(L+1, S); price b - g (not below the lowest allowed index) on a day when,
for k = 1 or 2, those units exceed that demand. A unit of age a has S - a days left, so "at most k days
left" is ages S-k .. S-1. Days after T-1 do not exist: only the k with t + k - 1 <= T - 1 count (the
lead's clarification of 2427, before any result of the family existed). No order when t + L > T - 1.

The expected values here are written out in the test from the SKU's true parameters, apart from refdp.
"""
import dataclasses
import math

import numpy as np
import pytest
from scipy.stats import nbinom
from test_choose import WEEK, fast_seller

from experiments import refdp
from experiments.bruteforce import sku_of
from experiments.refmodel import LIST


def sku_at(lead=1, shelf=3, list_only=False, **kw):
    world = fast_seller(t=20, mean=kw.pop("mean", 6.0), shelf=shelf, pack=kw.pop("pack", 4), lead=lead,
                        week=WEEK, **kw)
    return sku_of(world, 0, list_only=list_only)


def base_index(sku):
    value = {j: (sku.prices[j] - sku.c) * sku.lift[j] for j in sku.allowed}
    return min(sku.allowed, key=lambda j: (-value[j], abs(j - LIST)))


def by_hand(sku, z, g, t, on_hand, pipeline):
    """The rule of event 2427 section 1(A), written out day by day and age by age."""
    b, T, L, S = base_index(sku), sku.T, sku.L, sku.S
    m = {d: sku.mean(d, b) for d in range(T)}

    def var(d):
        lam = sku.lam[d] * sku.lift[b]
        return (1 - sku.pi) * (lam + lam * lam / sku.k) + sku.pi * (1 - sku.pi) * lam * lam

    def expiring(k):                      # units with at most k days left: ages S-k .. S-1
        return sum(on_hand[a] for a in range(S - k, S))

    def demand(k):                        # the next k days, t .. t+k-1, all within the episode
        return sum(m[d] for d in range(t, t + k))

    ks = [k for k in range(1, min(L + 1, S) + 1) if t + k - 1 <= T - 1]
    W = max([0.0] + [expiring(k) - demand(k) for k in ks])
    days = range(t, min(t + L, T - 1) + 1)
    level = sum(m[d] for d in days) + z * math.sqrt(sum(var(d) for d in days))
    ip = sum(on_hand) + sum(pipeline)
    room = min(sku.q_max, max(0, sku.cap - ip) // sku.pack)
    q = 0 if t + L > T - 1 else min(room, max(0, math.ceil((level - (ip - W)) / sku.pack)))
    trigger = any(expiring(k) > demand(k) for k in (1, 2) if k <= S and t + k - 1 <= T - 1)
    j = max(min(sku.allowed), b - g) if trigger else b
    return j, q


def states(sku, rng, n):
    for _ in range(n):
        oh = tuple(int(x) for x in rng.integers(0, 12, sku.S))
        pipe = tuple(int(x) * sku.pack for x in rng.integers(0, 3, sku.L - 1))
        yield oh, pipe


@pytest.mark.parametrize("lead,shelf", [(1, 3), (1, 1), (3, 3), (4, 6)])
@pytest.mark.parametrize("z,g", [(0.0, 0), (1.5, 1), (-2.0, 2)])
def test_the_age_aware_rule_is_the_rule_written_out_by_hand(lead, shelf, z, g):
    sku = sku_at(lead=lead, shelf=shelf)
    rule = refdp.AgeAware(sku, z, g)
    rng = np.random.default_rng(lead * 100 + shelf)
    for t in range(sku.T):
        for oh, pipe in states(sku, rng, 15):
            assert rule.act(t, oh, pipe) == by_hand(sku, z, g, t, oh, pipe), (t, oh, pipe)


def test_a_worked_case_with_its_numbers():
    """S = 3, L = 1, z = 0: ages (0, 0, 9) at day 5 with m = mean demand at b. W is 9 - m_5 (one day left),
    the position 9 - W = m_5, so the order brings it to m_5 + m_6 in whole cases, and the price falls."""
    sku = sku_at(lead=1, shelf=3, mean=6.0, pack=4)
    b = base_index(sku)
    m5, m6 = sku.mean(5, b), sku.mean(6, b)
    assert 9 > m5 and 9 < m5 + m6                  # the k = 1 excess is the larger, and it triggers
    j, q = refdp.AgeAware(sku, 0.0, 1).act(5, (0, 0, 9), ())
    assert q == math.ceil((m5 + m6 - m5) / 4)
    assert j == max(min(sku.allowed), b - 1)


def test_projected_outdating_takes_the_largest_excess_over_k():
    """W = max(0, max_k E(k) - demand(k)); here k = 2 gives the excess, k = 1 none."""
    sku = sku_at(lead=3, shelf=4, mean=6.0, pack=4)
    b = base_index(sku)
    t = 3
    m = [sku.mean(d, b) for d in range(t, t + 4)]
    oh = (0, 0, 30, 1)                             # age 3: 1 unit (1 day left); age 2: 30 (2 days left)
    assert 1 < m[0] and 31 - m[0] - m[1] > 0
    W = 31 - m[0] - m[1]
    for k in (3, 4):
        assert 31 - sum(m[:k]) < W
    rule = refdp.AgeAware(sku, 0.0, 0)
    days = range(t, t + 4)
    level = sum(sku.mean(d, b) for d in days)
    assert rule.act(t, oh, (0, 0)) == (b, math.ceil((level - (31 - W)) / 4))
    assert rule.W(t, oh) == pytest.approx(W)


def test_at_the_horizon_no_order_lands_after_t_minus_1_and_the_trigger_looks_no_further():
    """Day T-1: no order at any L, and the trigger's k = 2 would need day T, so only k = 1 counts. The
    same stock on day T-2 marks down through k = 2. Day T-1-L is the last day an order is placed."""
    sku = sku_at(lead=1, shelf=3, mean=6.0, pack=4)
    b, T = base_index(sku), sku.T
    rule = refdp.AgeAware(sku, 2.0, 2)
    m = {d: sku.mean(d, b) for d in range(T)}
    oh = (0, math.floor(m[T - 1] + m[T - 2]), 0)    # age 1: 2 days left; nothing with 1 day left
    assert oh[1] > m[T - 2] and oh[1] <= m[T - 2] + m[T - 1] + 1
    j, q = rule.act(T - 1, oh, ())
    assert q == 0 and j == b                        # k = 1 holds no units; k = 2 is past the horizon
    j2, _ = rule.act(T - 2, (0, int(m[T - 2] + m[T - 1]) + 3, 0), ())
    assert j2 == max(min(sku.allowed), b - 2)
    for lead in (1, 3, 5):
        s = sku_at(lead=lead, shelf=3)
        r = refdp.AgeAware(s, 2.0, 0)
        assert all(r.act(t, (0, 0, 0), (0,) * (lead - 1))[1] == 0 for t in range(T - lead, T))
        assert r.act(T - 1 - lead, (0, 0, 0), (0,) * (lead - 1))[1] > 0


@pytest.mark.parametrize("lead,shelf", [(1, 3), (3, 3), (5, 8)])
def test_the_vectorised_rule_is_the_rule_row_by_row(lead, shelf):
    sku = sku_at(lead=lead, shelf=shelf)
    rng = np.random.default_rng(7)
    for z, g in ((0.5, 0), (-1.0, 1), (2.0, 2)):
        rule = refdp.AgeAware(sku, z, g)
        for t in range(sku.T):
            rows = list(states(sku, rng, 40))
            X = np.array([list(oh) + list(pipe) for oh, pipe in rows], dtype=np.int64)
            j, q = rule.rows(t, X)
            for r, (oh, pipe) in enumerate(rows):
                assert (int(j[r]), int(q[r])) == rule.act(t, oh, pipe), (t, oh, pipe)


def test_the_variance_is_the_zero_inflated_negative_binomials():
    sku = sku_at(lead=1, shelf=3)
    b = base_index(sku)
    rule = refdp.AgeAware(sku, 1.0, 0)
    lam = sku.lam[4] * sku.lift[b]
    x = np.arange(0, 400)
    pmf = (1 - sku.pi) * nbinom.pmf(x, sku.k, sku.k / (sku.k + lam))
    pmf[0] += sku.pi
    mean = (pmf * x).sum()
    assert rule.var[4] == pytest.approx((pmf * x * x).sum() - mean * mean, rel=1e-9)
    assert rule.m[4] == pytest.approx(mean, rel=1e-12)


def test_oracle_list_never_leaves_list_and_has_only_g_zero():
    sku = sku_at(lead=3, shelf=3, list_only=True)
    cands = refdp.age_aware_candidates(sku, refdp.AWARE_Z, refdp.AWARE_G)
    assert len(cands) == 11 and all(c.rule.g == 0 for c in cands)          # the same z values, g = 0 only
    rng = np.random.default_rng(3)
    for c in cands:
        for t in range(sku.T):
            X = np.array([list(oh) + list(p) for oh, p in states(sku, rng, 20)], dtype=np.int64)
            assert (c.rule.rows(t, X)[0] == LIST).all()
    free = sku_at(lead=3, shelf=3)
    assert len(refdp.age_aware_candidates(free, refdp.AWARE_Z, refdp.AWARE_G)) == 33


def test_the_family_grid_is_the_one_d0288s_rule_left():
    """z from -2 to 2 by 0.5 as event 2427 fixed it, plus 2.5 and 3, the declared extension's winning
    values (event 2497); g in 0, 1, 2. The grid section still compares the planner as it was tested."""
    assert refdp.AWARE_Z == (-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3) and refdp.AWARE_G == (0, 1, 2)
    from experiments import bounds_check as B
    v = B.grid_variants()
    assert v["full"] == {"days": B.TESTED_DAYS, "aware": (B.TESTED_Z, B.TESTED_G)}
    assert B.TESTED_Z == (-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2) and set(B.TESTED_DAYS) - set(refdp.CANDIDATE_DAYS) == {0.5, 1, 1.5}


def test_the_family_is_only_for_perishables_and_choose_plays_it():
    nonp = sku_at(lead=1, shelf=0)
    assert refdp.age_aware_candidates(nonp, refdp.AWARE_Z, refdp.AWARE_G) == []
    sku = sku_at(lead=3, shelf=3, mean=8.0, pack=4)
    with_a = refdp.choose(sku, (0, 0), budget=2_000)
    without = refdp.choose(sku, (0, 0), budget=2_000, aware=((), ()))
    assert without.method != "exact" and not without.method.startswith("age-aware")
    assert with_a.method == without.method or with_a.method.startswith("age-aware")


def test_the_grid_is_the_one_d0288s_rule_left():
    """(B), 0.5, 1 and 1.5 days, was tested and removed by D-0288's rule (no choice changed at any level);
    the age-blind and base-stock grid is D-0283's. A plan below 2 days is still well defined."""
    assert refdp.CANDIDATE_DAYS == (2, 3, 4, 5, 6, 8, 10, 14, 21, 28)
    sku = sku_at(lead=1, shelf=8, mean=6.0, pack=4)
    assert refdp.age_blind(sku, 0.5).cap_plan == max(sku.pack, math.ceil(0.5 * refdp._mean_at_list(sku)))


@pytest.mark.parametrize("lead,shelf", [(1, 5), (3, 3), (4, 0)])
def test_simulate_with_the_vectorised_actor_is_simulate_with_the_row_actor(lead, shelf):
    """_actor plays age-blind, base-stock and age-aware candidates through their vectorised form; the
    profits must equal those of the row-by-row Choice.act to the last bit."""
    sku = sku_at(lead=lead, shelf=shelf, mean=6.0, pack=4)
    u = np.random.default_rng(11).random((60, sku.T))
    cands = [refdp.Choice(sku, refdp.age_blind(sku, d), True, f"age-blind-{d}", 0.0, 0.0) for d in (0.5, 3)]
    if lead > 1:
        cands.append(refdp.Choice(sku, None, False, "base-stock-2", 0.0, 0.0, (lead - 1 + 2) * 6.0))
    cands += refdp.age_aware_candidates(sku, (0.0, 1.0), (0, 2))
    for c in cands:
        fast, _ = refdp.simulate(sku, refdp._actor(c), u)
        slow, _ = refdp.simulate(sku, refdp._row_actor(c), u)
        assert np.array_equal(fast, slow), c.method


def test_the_markdown_never_goes_below_the_lowest_allowed_index():
    world = fast_seller(t=20, mean=6.0, shelf=3, pack=4, lead=1, week=WEEK)
    world["skus"]["price_range"] = [[4, 6]]
    sku = sku_of(world, 0)
    b = base_index(sku)
    assert min(sku.allowed) == 4 and b - 2 < 4
    for g in (1, 2):
        j, _ = refdp.AgeAware(sku, 0.0, g).act(3, (0, 0, 40), ())
        assert j == max(4, b - g) == by_hand(sku, 0.0, g, 3, (0, 0, 40), ())[0]


def tied(sku, allowed=None):
    """sku with (price - c) x lift exactly 4.0 at LIST - 1 and LIST + 1 and below 4 elsewhere: a tie at equal
    distance from list (dyadic numbers, so the products are exact in floating point)."""
    prices, lift = sku.prices.astype(float).copy(), sku.lift.astype(float).copy()
    prices[LIST - 1], prices[LIST + 1], lift[LIST - 1], lift[LIST + 1] = 3.0, 5.0, 2.0, 1.0
    for j in range(len(lift)):
        if j not in (LIST - 1, LIST + 1):
            lift[j] = 1.0 / max(prices[j] - 1.0, 1.0)     # (price - 1) x lift at most 1
    return dataclasses.replace(sku, prices=prices, lift=lift, c=1.0,
                               allowed=sku.allowed if allowed is None else allowed)


def test_a_tie_at_equal_distance_from_list_goes_to_the_lower_index():
    """D-0298: T3.3's code stopped with an assertion here. The lower index is the one the constrained
    regime gives, where the higher is not allowed; the rule then plays as written out by hand."""
    sku = tied(sku_at(lead=2, shelf=3))
    assert {LIST - 1, LIST + 1} <= set(sku.allowed)
    value = {j: (sku.prices[j] - sku.c) * sku.lift[j] for j in sku.allowed}
    assert value[LIST - 1] == value[LIST + 1] == max(value.values()) and value[LIST] < 4.0
    rule = refdp.AgeAware(sku, 1.0, 1)
    assert rule.b == LIST - 1 == base_index(sku)
    held = tied(sku_at(lead=2, shelf=3), allowed=tuple(j for j in sku.allowed if j <= LIST))
    assert refdp.AgeAware(held, 1.0, 1).b == rule.b
    rng = np.random.default_rng(7)
    for t in range(sku.T):
        for oh, pipe in states(sku, rng, 5):
            assert rule.act(t, oh, pipe) == by_hand(sku, 1.0, 1, t, oh, pipe), (t, oh, pipe)
