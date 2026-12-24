"""Price and order bounds (section 6, item 5), whole cents (item 18), the revenue ceiling (item 6)."""
import numpy as np
import pytest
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
    p_ref x M[index] rounded to the cent by env_spec 1.3.2's integer rule, floor((P m + 50) / 100) in
    cents, so ties round up (D-0138); a clip is flagged in `info` and in the record."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    prev = np.full(tr.N, K.LIST)  # yesterday's index on day 0 is the prehistory's list price
    for t in range(tr.T):
        req = np.asarray(ep.actions[t]["price"])
        idx = K.expected_price_index(tr, t, req, prev)
        assert np.array_equal(np.asarray(ep.record["price_index"][t]), idx), (t, req, idx)
        price = ep.record["price"][t]
        cents = [K.grid_price_cents(p, j) for p, j in zip(tr.p_ref, idx, strict=True)]
        assert np.allclose(price * 100, cents, rtol=0, atol=1e-6), (t, price, cents)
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
    """Item 18: book unit costs and grid prices are whole cents. Item 6 in env_spec 1.3.2 (D-0138):
    daily revenue is at most sum_i p_{i,hi_i} cap_i, with p_{i,hi_i} the rounded price at index hi_i."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    o = ep.obs[0]
    assert K.is_cents(o["list_price"]) and K.is_cents(o["unit_cost"]) and K.is_cents(ep.record["price"])
    cap = np.asarray(o["capacity"], dtype=float)
    ceiling = sum(K.grid_price(p, int(h)) * c for p, h, c in zip(tr.p_ref, tr.hi, cap, strict=True))
    assert np.all(ep.record["revenue"].sum(axis=1) <= ceiling + 1e-9)


TIES = [(0.99, 0, 0.50), (2.49, 0, 1.25), (0.15, 2, 0.11), (1.05, 4, 0.95), (0.25, 6, 0.28)]  # D-0138


def test_prices_round_half_up_in_integer_cents():
    """Section 6 in env_spec 1.3.2 (D-0138): every case is an exact half cent (0.495, 1.245, 0.105,
    0.945, 0.275), and each rounds up; one SKU per case, each playing its own index. The wrapper's
    allowed prices print the same cents."""
    n = len(TIES)
    w = K.make_world(n=n, t=2, sku={"list_price": [p for p, _, _ in TIES], "price_range": [[0, 7]] * n,
                                    "unit_cost": [0.10] * n})
    env = K.env_for(w)
    obs, _ = env.reset(seed=0)
    text = K.sg().text.render(obs)
    action = {"price": np.array([j for _, j, _ in TIES], dtype=np.int64), "order": np.zeros(n, dtype=np.int64)}
    for _ in range(2):
        env.step(action)
    price = env.episode_record()["price"][0]
    for i, (p, j, want) in enumerate(TIES):
        assert round(price[i] * 100) == round(want * 100) == K.grid_price_cents(p, j), (p, j, price[i])
        assert f"{want:.2f}" in text, (p, want)


@pytest.mark.parametrize("grid", [
    [0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10],        # 7 levels
    [0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.30],  # one level changed
    [0.50, 0.70, 0.60, 0.80, 0.90, 1.00, 1.10, 1.20],  # another order
])
def test_any_grid_but_p06_is_refused(grid):
    """Section 6 in env_spec 1.3.2 (D-0139): from load_world, from StoreEnv and from reset's options,
    for every family, small configurations included. P06's own grid loads."""
    bad = K.make_world(price_grid=grid)
    with pytest.raises(ValueError):
        K.sg().load_world(bad)
    with pytest.raises(ValueError):
        K.env_for(bad)
    env = K.env_for(K.make_world(price_grid=list(K.GRID)))
    with pytest.raises(ValueError):
        env.reset(seed=0, options={"world": bad})
