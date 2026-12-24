"""Price and order bounds (section 6, item 5), whole cents (item 18), the revenue ceiling (item 6)."""
import numpy as np
import simkit as K
from hypothesis import example, given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)
OFFICIAL = K.official_size_world()


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_prices_are_clipped_grid_prices_inside_the_regime(world, pol, seed):
    """Section 6 and P47: the index is clipped into [lo, hi]; `constrained` also caps it at list and
    holds a non-perishable SKU at yesterday's index except on M5 wday 1; the charged price is
    p_ref x M[index] rounded to the cent; a clip is flagged in `info` and in the record."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    prev = np.full(tr.N, K.LIST)  # yesterday's index on day 0 is the prehistory's list price
    for t in range(tr.T):
        req = np.asarray(ep.actions[t]["price"])
        idx = K.expected_price_index(tr, t, req, prev)
        assert np.array_equal(np.asarray(ep.record["price_index"][t]), idx), (t, req, idx)
        price = ep.record["price"][t]
        exact = tr.p_ref * np.asarray(K.GRID)[idx]
        assert K.is_cents(price), t
        assert np.all(np.abs(price - exact) <= 0.005 + 1e-9), (t, price, exact)
        flag = np.asarray(ep.infos[t + 1]["price_clipped"])
        assert np.array_equal(flag, idx != req), t
        assert np.array_equal(np.asarray(ep.record["price_clipped"][t]).astype(bool), flag), t
        assert np.allclose(np.asarray(ep.obs[t + 1]["price_hist"])[:, -1], np.asarray(K.GRID)[idx]), t
        prev = idx


def test_list_price_is_always_allowed():
    """Section 6: index 5 is always allowed, even for a SKU whose range is [5, 5]."""
    w = K.make_world(n=3, sku={"price_range": [[5, 5], [0, 5], [5, 7]]})
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST), 0, w["T"])
    assert np.all(ep.record["price_index"] == K.LIST)
    assert not np.any(ep.record["price_clipped"])


def test_constrained_regime_holds_non_perishables_until_saturday():
    """P47 by example: a non-perishable SKU asked for index 3 every day moves only on the first
    Saturday (M5 wday 1); a perishable one moves on day 0; neither goes above list."""
    w = K.make_world(n=2, t=9, start_date="2013-03-04", pricing_regime="constrained",  # a Monday
                     sku={"shelf_life": [0, 3], "price_range": [[0, 7], [0, 7]]})
    ep = K.rollout(K.env_for(w), K.const_policy(3), 0, 9)
    idx = np.asarray(ep.record["price_index"])
    assert list(idx[:, 0]) == [5, 5, 5, 5, 5, 3, 3, 3, 3]  # 2013-03-09 is day 5, a Saturday
    assert list(idx[:, 1]) == [3] * 9
    ep = K.rollout(K.env_for(w), K.const_policy(7), 0, 9)
    assert np.all(np.asarray(ep.record["price_index"]) <= K.LIST)


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_orders_are_whole_cases_at_most_q_max(world, pol, seed):
    """Item 5: orders are whole cases, at most Q_max; arrivals are whole cases of the SKU's pack."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    assert K.is_int(ep.record["order_placed"]) and np.all(ep.record["order_placed"] <= tr.q_max)
    assert np.all(ep.record["order_placed"] <= ep.record["order_requested"])
    assert np.all(ep.record["arrivals"] % tr.pack == 0)


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_book_values_are_whole_cents_and_revenue_has_a_ceiling(world, pol, seed):
    """Item 18: book unit costs and grid prices are whole cents. Item 6: daily revenue is at most
    sum_i p_ref M[hi] cap. Reading: the charged price is rounded to the cent, so the ceiling uses the
    highest price that rounding can give, p_ref M[hi] + 0.005 (the spec's formula omits the half cent)."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    o = ep.obs[0]
    assert K.is_cents(o["list_price"]) and K.is_cents(o["unit_cost"])
    cap = np.asarray(o["capacity"], dtype=float)
    ceiling = np.sum((tr.p_ref * np.asarray(K.GRID)[tr.hi] + 0.005) * cap)
    assert np.all(ep.record["revenue"].sum(axis=1) <= ceiling + 1e-9)
