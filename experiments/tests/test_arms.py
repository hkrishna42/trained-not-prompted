"""The three reference arms of T2.8: random, naive (protocol 4.5) and a simple base-stock policy at the
newsvendor critical ratio (env_spec 7.1; protocol 4.10's critical-ratio form). Known answers are worked
by hand or copied from the spec's own tables; the no-peek test is T2.2's (D-0146)."""
import math

import gymnasium as gym
import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st
from test_no_peek import _same_up_to, future_perturbed

from experiments.evaluate import load_arm

ARMS = ["random", "naive", "basestock"]


def spaces(n, q_max=64):
    act = gym.spaces.Dict({"price": gym.spaces.MultiDiscrete([8] * n),
                           "order": gym.spaces.MultiDiscrete([q_max + 1] * n)})
    return None, act


def obs(n=1, h=28, a=10, p=4, **f):
    """An observation with only the fields the reference arms read, at readable defaults."""
    o = {"list_price": np.full(n, 4.0), "unit_cost": np.full(n, 3.0), "holding_rate": np.array([0.25]),
         "disposal_rate": np.array([0.0]), "case_pack": np.full(n, 1.0), "lead_time": np.full(n, 1.0),
         "shelf_life": np.zeros(n), "price_range": np.tile([0.0, 7.0], (n, 1)), "on_hand": np.zeros((n, a)),
         "pipeline": np.zeros((n, p)), "sales_hist": np.full((n, h), 10.0), "soldout_hist": np.zeros((n, h)),
         "spoiled_hist": np.zeros((n, h))}
    o.update({k: np.asarray(v, dtype=float) for k, v in f.items()})
    return o


def with_stock(o, units, age=1):
    o["on_hand"][:, age] = units
    return o


# ----------------------------------------------------------------------------- the static check
@pytest.mark.parametrize("arm", ARMS)
def test_each_arm_passes_the_static_check_and_builds(arm):
    """env_spec 14.5: load_arm refuses a source that names episode_record, an internal or the
    reference arms' channel; these three name none of them."""
    act = load_arm(arm).make(*spaces(2), seed=0)
    a = act(obs(n=2))
    assert set(a) == {"price", "order"} and a["price"].dtype == np.int64 and a["order"].dtype == np.int64


def test_load_arm_refuses_a_source_that_breaks_the_static_check(tmp_path, monkeypatch):
    import experiments.evaluate as ev
    (tmp_path / "peeker.py").write_text("def make(o, a, seed):\n    return a.privileged\n")
    monkeypatch.setattr(ev, "ARMS_DIR", tmp_path)
    with pytest.raises(PermissionError, match="privileged"):
        ev.load_arm("peeker")


# ----------------------------------------------------------------------------- naive, protocol 4.5
def test_naive_replaces_sales_and_write_offs_in_whole_cases():
    """Protocol 4.5 by hand, pack 4: day 0 orders nothing; then u grows by yesterday's sales plus
    write-offs, n = floor(u / 4) cases are ordered and u falls by 4 n. Yesterday is the last column."""
    act = load_arm("naive").make(*spaces(1), seed=0)
    days = [(0, 0), (3, 0), (2, 0), (4, 2), (0, 0)]        # (sales, spoiled) in each morning's last column
    # u: day 0 no growth, 0 cases; day 1 u = 3, 0 cases; day 2 u = 5, 1 case, u = 1;
    # day 3 u = 1 + 4 + 2 = 7, 1 case, u = 3; day 4 u = 3, 0 cases
    want = [0, 0, 1, 1, 0]
    got = []
    for s, z in days:
        o = obs(case_pack=[4])
        o["sales_hist"][:, -1], o["spoiled_hist"][:, -1] = s, z
        a = act(o)
        assert a["price"].tolist() == [5], "naive charges list, grid index 5, every day"
        got.append(int(a["order"][0]))
    assert got == want


def test_naive_at_q_max_orders_q_max_and_carries_the_rest():
    """Protocol 4.5 is silent when floor(u / pack) exceeds Q_max: naive orders Q_max and keeps the
    rest in u (a reading recorded as a T2.8 decision, as simkit's naive_policy reads it), so the
    action stays inside the space (env_spec 6)."""
    act = load_arm("naive").make(*spaces(1, q_max=3), seed=0)
    act(obs())
    got = []
    for _ in range(3):
        o = obs()
        o["sales_hist"][:, -1] = 5 if not got else 0
        got.append(int(act(o)["order"][0]))
    assert got == [3, 2, 0]


# ------------------------------------------------------------------------ base-stock, env_spec 7.1
def cr_of(arm_mod, g, r, d, sl):
    p, c = 1.0, 1.0 - g
    return arm_mod.critical_ratio(np.array([p]), np.array([c]), r, d, np.array([float(sl)]))[0]


@pytest.mark.parametrize("g,row", [(0.25, [-0.67, 0.00, 0.32, 0.52, 1.14]), (0.45, [-0.13, 0.55, 0.85, 1.04, 1.59])])
def test_basestock_safety_factor_matches_protocol_4_10s_table(g, row):
    """Protocol 4.10's z(CR) table at r = 0.25 and d = 0, shelf lives 1, 3, 5, 7 and 21."""
    from statistics import NormalDist
    bs = load_arm("basestock")
    got = [NormalDist().inv_cdf(cr_of(bs, g, 0.25, 0.0, sl)) for sl in (1, 3, 5, 7, 21)]
    assert got == pytest.approx(row, abs=0.005)


@pytest.mark.parametrize("g,row", [(0.15, [0.9985, 0.9961, 0.9938]), (0.25, [0.9992, 0.9980, 0.9967]),
                                   (0.35, [0.9995, 0.9987, 0.9980])])
def test_basestock_non_perishable_ratio_matches_env_spec_7_1s_table(g, row):
    """env_spec 7.1's table, CR = g / (g + r (1 - g) / 365), r = 0.10, 0.25, 0.40. The table rounds
    two cells half up (0.99845 and 0.99795), so the tolerance is one unit in the fourth place."""
    bs = load_arm("basestock")
    assert [cr_of(bs, g, r, 0.0, 0) for r in (0.10, 0.25, 0.40)] == pytest.approx(row, abs=1e-4)


def test_basestock_one_day_life_is_the_newsvendor_ratio():
    """env_spec 7.1: at shelf life 1 the critical ratio is g / (g + (1-g)(1+d)), up to the holding term."""
    bs = load_arm("basestock")
    assert cr_of(bs, 0.45, 0.25, 0.10, 1) == pytest.approx(0.45 / 1.055, abs=1e-3)


def test_basestock_orders_up_to_the_protection_interval_quantile():
    """By hand. Sales alternate 5 and 15 over 28 in-stock days: mean 10, sample sd 5.0918 (above the
    floor sqrt(10)). L = 1, so the protection interval is 2 days: S = 20 + z(CR) 5.0918 sqrt(2).
    Non-perishable, g = 0.25, r = 0.25: CR = 0.997949, z = 2.8716, S = 40.668. IP = 12 on hand,
    pack 6: ceil(28.668 / 6) = 5 cases. Shelf life 5: CR = 0.6242, z = 0.3164, S = 22.279; pack 4:
    ceil(10.279 / 4) = 3 cases. Price stays at list."""
    sales = np.tile([5.0, 15.0], 14)[None, :]
    for sl, pack, want in ((0, 6, 5), (5, 4, 3)):
        act = load_arm("basestock").make(*spaces(1), seed=0)
        a = act(with_stock(obs(sales_hist=sales, shelf_life=[sl], case_pack=[pack]), 12))
        assert a["order"].tolist() == [want] and a["price"].tolist() == [5], sl


def test_basestock_counts_the_pipeline_in_the_inventory_position():
    sales = np.tile([5.0, 15.0], 14)[None, :]
    act = load_arm("basestock").make(*spaces(1), seed=0)
    o = with_stock(obs(sales_hist=sales, case_pack=[6]), 6)
    o["pipeline"][:, 0] = 6                                  # IP = 12, as above
    assert act(o)["order"].tolist() == [5]


def test_basestock_never_uses_a_sold_out_day_and_floors_the_spread():
    """Sold-out days are not demand observations: with the 15s flagged, the estimate is mean 5, sd 0
    floored at sqrt(5): S = 10 + 2.8716 sqrt(5) sqrt(2) = 19.077, so 20 units from empty at pack 1."""
    sales = np.tile([5.0, 15.0], 14)[None, :]
    flags = np.tile([0.0, 1.0], 14)[None, :]
    act = load_arm("basestock").make(*spaces(1), seed=0)
    assert act(obs(sales_hist=sales, soldout_hist=flags))["order"].tolist() == [20]


def test_basestock_keeps_its_last_estimate_through_a_long_stockout():
    """Fewer than 7 in-stock days in the window: the last estimate from at least 7 is kept, so a run of
    sold-out zero-sales days never lowers the order-up-to level."""
    act = load_arm("basestock").make(*spaces(1), seed=0)
    first = act(obs())["order"][0]                          # mean 10, sd floored at sqrt(10), empty shelf
    flags = np.ones((1, 28))
    flags[0, :6] = 0
    later = act(obs(sales_hist=np.zeros((1, 28)), soldout_hist=flags))["order"][0]
    assert first > 20 and later == first


def test_basestock_caps_the_order_at_q_max():
    act = load_arm("basestock").make(*spaces(1, q_max=3), seed=0)
    assert act(obs())["order"].tolist() == [3]


# ------------------------------------------------------------------------------------- random
def test_random_is_uniform_over_the_whole_action_space_and_seeded():
    n, q = 4, 5
    a0 = load_arm("random").make(*spaces(n, q_max=q), seed=7)
    a1 = load_arm("random").make(*spaces(n, q_max=q), seed=7)
    a2 = load_arm("random").make(*spaces(n, q_max=q), seed=8)
    draws = [a0(obs(n=n)) for _ in range(400)]
    again = [a1(obs(n=n)) for _ in range(400)]
    other = [a2(obs(n=n)) for _ in range(400)]
    prices = np.concatenate([d["price"] for d in draws])
    orders = np.concatenate([d["order"] for d in draws])
    assert set(prices.tolist()) == set(range(8)) and set(orders.tolist()) == set(range(q + 1))
    counts = np.bincount(prices, minlength=8)
    assert counts.min() > 0.7 * counts.mean(), counts      # 1,600 draws: a gross bias would show
    assert all(np.array_equal(x["price"], y["price"]) and np.array_equal(x["order"], y["order"])
               for x, y in zip(draws, again, strict=True))
    assert not all(np.array_equal(x["order"], y["order"]) for x, y in zip(draws, other, strict=True))


# ----------------------------------------------------------------------- no peeking (D-0146)
def as_policy(arm, env, seed):
    act = load_arm(arm).make(env.observation_space, env.action_space, seed=seed)
    return lambda o, t: act(o)


@given(K.worlds(), st.sampled_from(ARMS), st.integers(0, 2**31), st.data())
def test_future_demand_parameters_do_not_reach_the_past(world, arm, seed, data):
    """T2.2's test (tests/sim/test_no_peek.py) with these arms in place of the kit's policies."""
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    factor = data.draw(st.sampled_from([math.log(50.0), -math.log(50.0)]))
    other = future_perturbed(world, t, factor)
    env_a, env_b = K.env_for(world), K.env_for(other)
    a = K.rollout(env_a, as_policy(arm, env_a, seed), seed, world["T"])
    b = K.rollout(env_b, as_policy(arm, env_b, seed), seed, world["T"])
    _same_up_to(a, b, t)
    assert not np.allclose(a.record["static_profit"], b.record["static_profit"], equal_nan=True), \
        "the perturbation must reach the simulator"
