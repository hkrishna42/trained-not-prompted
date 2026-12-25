"""`heuristic`, class H* (T3.1; protocol 4.10): every formula by hand, textbook cases with published answers,
the estimation window and its two fallbacks, the ranges of theta, and the no-peek test (protocol 10.10).

ORDER_MU is the set-up most tests read numbers through: book shelf life 1, margin 1/2 and a vanishing holding
rate give CR = 1/2, so z = 0 exactly, and with m_Q = 0 the arm orders up to S = s = mu_L. At lead time 1,
pack 1 and an empty shelf, the order is then mu times the sum of the weekday factors of today and tomorrow."""
import math

import gymnasium as gym
import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st
from test_arms import obs, with_stock
from test_no_peek import _same_up_to, future_perturbed

import experiments.evaluate as ev

H = ev.load_arm("heuristic")
ATTEMPT_0 = {"dz": (0.0, 0.0, 0.0), "m_cap": 1.0, "m_Q": 1.0, "D": (2, 1), "m_psi": 1.0, "overstock": None,
             "b": 0, "weekday": True, "w": None}
ORDER_MU = {"list_price": [2.0], "unit_cost": [1.0], "shelf_life": [1], "holding_rate": [1e-300]}
FLAT = {"m_Q": 0.0, "weekday": False}


def arm(n=1, h=28, q_max=10**6, **theta):
    spaces = (gym.spaces.Dict({"sales_hist": gym.spaces.Box(0, np.inf, (n, h))}),
              gym.spaces.Dict({"order": gym.spaces.MultiDiscrete([q_max + 1] * n)}))
    return H.make(*spaces, 0, {**ATTEMPT_0, **theta})


def morning(today=0, **f):
    return obs(**{"weekday": np.eye(7)[today], "order_fee": [0.25], **f})


def order(act, **f):
    return act(morning(**f))["order"].tolist()


def alternating(mean, sd, h=28):
    """A history with this mean and sample sd, and equal weekday means (each weekday has 2 highs, 2 lows)."""
    a = sd * math.sqrt((h - 1) / h)
    return np.tile([mean - a, mean + a], h // 2)[None, :]


# ------------------------------------------------------------------------------ theta (4.10's table)
def test_the_file_holds_attempt_0_as_the_protocol_fixes_it():
    """4.10's last column. The first tuning attempt that is kept (T3.3a, T3.6) changes the file, and this
    test goes with it: every other test passes its own theta."""
    assert H.THETA == ATTEMPT_0


@pytest.mark.parametrize("key,good,bad", [
    ("dz", [(-2, 0, 2)], [(-2.1, 0, 0), (0, 0, 2.1), (0, 0), (math.nan, 0, 0)]),
    ("m_cap", [0.5, 2], [0.49, 2.01, math.nan]),
    ("m_Q", [0, 2], [-0.01, 2.01]),
    ("D", [(0, 0), (5, 5, 5), (3, 2, 1)], [(1, 2), (6, 1), (2, -1), (2,), (3, 2, 1, 0), (1.5, 1)]),
    ("m_psi", [0.25, 4], [0.24, 4.01]),
    ("overstock", [None, (1, 1), (30, 3)], [(0.9, 1), (31, 1), (5, 0), (5, 4), (5, 1.5)]),
    ("b", [-2, 2], [-3, 3, 0.5]),
    ("weekday", [True, False], [None, 2]),
    ("w", [None, 14, 28], [13, 29, 14.5]),
])
def test_theta_is_refused_outside_its_range(key, good, bad):
    for v in good:
        arm(**{key: v})
    for v in bad:
        with pytest.raises(ValueError, match=key):
            arm(**{key: v})


def test_an_unknown_parameter_and_a_history_under_7_days_are_refused():
    with pytest.raises(ValueError, match="m_q"):
        arm(m_q=1.0)
    with pytest.raises(ValueError, match="H >= 7"):
        arm(h=6)
    arm(h=7)


# ----------------------------------------------------- order levels: 4.10's examples and textbook cases
def levels(mu, sd, ahead, theta=None, **f):
    o = morning(n=np.size(mu), **f)
    return H.levels(np.atleast_1d(mu), np.atleast_1d(sd), np.atleast_1d(ahead), o, {**ATTEMPT_0, **(theta or {})})


def test_protocol_4_10s_two_worked_reorder_examples():
    """4.10, "Reordering before a stockout": s, q and S of a non-perishable at L = 3 and a 5-day item at L = 1."""
    f = {"list_price": [8 / 3] * 2, "unit_cost": [2, 2], "order_fee": [0.5], "lead_time": [3, 1], "shelf_life": [0, 5]}
    s, S = levels([5, 10], [3, math.sqrt(10)], [4, 2], **f)
    assert s == pytest.approx([37.2, 21.4], abs=0.05) and S == pytest.approx([97.6, 60], abs=0.05)
    assert S[0] - s[0] == pytest.approx(60.4, abs=0.05)             # q = EOQ; the other's q = 50 is capped:
    _, wide = levels([5, 10], [3, math.sqrt(10)], [4, 2], {"m_cap": 2.0}, **f)
    assert wide[1] - s[1] == pytest.approx(50)                      # q = mu SL, once the cap is out of the way


def test_the_worked_examples_through_the_arm():
    """The same two SKUs from sales histories: each orders up to S at an inventory position just below s
    (37 and 21) and nothing just above it (38 and 22). Fresh units, so no outdating and no markdown."""
    f = {"n": 2, "list_price": [8 / 3] * 2, "unit_cost": [2, 2], "order_fee": [0.5], "lead_time": [3, 1],
         "shelf_life": [0, 5], "sales_hist": np.vstack([alternating(5, 3), alternating(10, 4)])}
    f["sales_hist"][1] = 10                                         # sd 0, floored at sqrt(10)
    for ip, want in (((37, 21), [61, 39]), ((38, 22), [0, 0])):
        a = arm(n=2)(with_stock(morning(**f), ip, age=0))
        assert a["order"].tolist() == want and a["price"].tolist() == [5, 5]


@pytest.mark.parametrize("g,row", [(0.25, [-0.67, 0.00, 0.32, 0.52, 1.14]), (0.45, [-0.13, 0.55, 0.85, 1.04, 1.59])])
def test_the_safety_factor_matches_protocol_4_10s_table(g, row):
    """z(CR) at r = 0.25, d = 0 and shelf lives 1, 3, 5, 7, 21, read back from s = mu_L + z sigma_L."""
    s, _ = levels([10] * 5, [4] * 5, [2] * 5, list_price=[1] * 5, unit_cost=[1 - g] * 5, shelf_life=[1, 3, 5, 7, 21])
    assert (s - 20) / (4 * math.sqrt(2)) == pytest.approx(row, abs=0.005)


@pytest.mark.parametrize("price,cost,mean,sd,want", [(7, 5, 50, 20, 38.68), (2, 1, 50, 20, 50)])
def test_textbook_newsvendor(price, cost, mean, sd, want):
    """One selling day, no lead time, worthless leftovers: s is the newsvendor quantity. The worked example of
    en.wikipedia.org/wiki/Newsvendor_model (read 2026-12-24): p = 7, c = 5, normal demand (50, 20), critical
    fractile 2/7, order 38.68. At a fractile of 1/2 the order is the mean."""
    s, S = levels(mean, sd, 1, {"m_Q": 0.0}, list_price=[price], unit_cost=[cost], shelf_life=[1], lead_time=[0],
                  holding_rate=[1e-12])
    assert s == pytest.approx([want], abs=0.01) and S == pytest.approx(s)


def test_textbook_eoq():
    """The worked example of en.wikipedia.org/wiki/Economic_order_quantity (read 2026-12-24): 10,000 units a
    year, 40 per order, holding 5 a unit-year (here 10% of a unit cost of 50): 400 units an order."""
    f = {"list_price": [80], "unit_cost": [50], "order_fee": [40], "holding_rate": [0.10]}
    s, S = levels(10_000 / 365, 5, 2, **f)
    assert S - s == pytest.approx([400])
    s, S = levels(10_000 / 365, 5, 2, {"m_Q": 0.5}, **f)
    assert S - s == pytest.approx([200])


def test_dz_goes_to_its_class_and_the_classes_split_at_7_days():
    f = {"shelf_life": [7, 8, 0]}
    base, _ = levels([10] * 3, [4] * 3, [2] * 3, **f)
    moved, _ = levels([10] * 3, [4] * 3, [2] * 3, {"dz": (0.5, 1.0, -1.0)}, **f)
    assert (moved - base) / (4 * math.sqrt(2)) == pytest.approx([0.5, 1.0, -1.0])


def test_the_perishable_cap_never_pushes_S_below_s_and_spares_non_perishables():
    """mu (L + SL) = 20 at SL = 1. s = 20 + 2 (4) sqrt(2) = 31.3 is above the cap, so S = s."""
    s, S = levels(10, 4, 2, {"dz": (2.0, 0.0, 0.0)}, **ORDER_MU)
    assert s == pytest.approx([20 + 8 * math.sqrt(2)]) and S == pytest.approx(s)
    s, S = levels(10, 4, 2, {"m_cap": 0.5})
    assert S - s == pytest.approx([math.sqrt(2 * 0.25 * 10 / (0.25 * 3 / 365))])


# ---------------------------------------------------------------------------------- the order
def test_it_orders_at_s_and_not_above_it():
    """s = 20, q = mu SL = 10, S = min(30, 2 x 20) = 30: 10 units at an inventory position of 20, 0 at 21."""
    for ip, want in ((20, [10]), (21, [0])):
        o = morning(**ORDER_MU)
        o["pipeline"][:, 3] = ip
        assert arm(m_cap=2.0)(o)["order"].tolist() == want


def test_the_order_is_the_fewest_cases_and_at_most_q_max():
    assert order(arm(**FLAT), **ORDER_MU, case_pack=[6]) == [4]     # 20 units
    assert order(arm(**FLAT), **ORDER_MU, case_pack=[5]) == [4]
    assert order(arm(q_max=3, **FLAT), **ORDER_MU, case_pack=[5]) == [3]


def test_a_rounding_error_never_adds_a_case():
    """S is the cap, (9 / 7) x 21 = 27 exactly, but 27.000000000000004 in floats: 9 cases of 3, not 10."""
    assert 9 / 7 * 21 > 27
    sales, sold_out = np.zeros((1, 28)), np.ones((1, 28))
    sales[0, -7:], sold_out[0, -7:] = [3, 0, 2, 1, 0, 3, 0], 0
    assert order(arm(m_Q=2.0), sales_hist=sales, soldout_hist=sold_out, shelf_life=[20], case_pack=[3]) == [9]


def test_projected_outdating_is_taken_off_the_inventory_position():
    """SL = 5, g = 1/6 (CR = 1/2), mu = 10, L = 1: S = 20. Ages 4 and 3 have 1 and 2 days of sale left."""
    f = {"list_price": [6.0], "unit_cost": [5.0], "shelf_life": [5], "holding_rate": [1e-300]}

    def ordered(ages, **theta):
        o = morning(**f)
        for age, units in ages.items():
            o["on_hand"][0, age] = units
        return arm(**{**FLAT, **theta})(o)["order"].tolist()

    assert ordered({4: 16, 3: 2}) == [8]                            # W = 16 - 10 = 6, IP' = 12
    assert ordered({4: 2, 3: 20, 0: 1}) == [0]                      # W = 22 - 20 = 2, IP' = 21
    assert ordered({4: 2, 3: 17}) == [1]                            # nothing outdates: IP' = 19
    assert ordered({6: 16, 3: 2}) == [8]                            # older than the book life: no day left
    f.update(shelf_life=[0], holding_rate=[0.25])
    assert ordered({4: 1000}) == [0]                                # a non-perishable never outdates


def test_outdating_looks_over_each_skus_own_lead_time_plus_one_day():
    """As above with sd 10 and dz = 2, so s = S = mu (L + 1) + 20 sqrt(L + 1), at L = 1 (48.3) and L = 2 (64.6)."""
    f = {"n": 2, "list_price": [6.0] * 2, "unit_cost": [5.0] * 2, "shelf_life": [5, 5], "holding_rate": [1e-300],
         "lead_time": [1, 2], "sales_hist": np.vstack([alternating(10, 10)] * 2)}
    act = arm(n=2, dz=(2.0, 0.0, 0.0), **FLAT)
    assert act(with_stock(morning(**f), 65, age=3))["order"].tolist() == [29, 45]  # 2 days left: W = 45, IP' = 20
    assert act(with_stock(morning(**f), 65, age=2))["order"].tolist() == [0, 35]   # 3 days left: L = 2 only, W = 35


def test_a_sku_that_never_sold_is_never_ordered():
    """mu = 0 gives s = S = 0, so an empty shelf stays empty: 4.10's formulas as written (D-0253, 9)."""
    a = arm()(morning(sales_hist=np.zeros((1, 28))))
    assert a["order"].tolist() == [0] and a["price"].tolist() == [5]


# ------------------------------------------------------------------------------ the estimate
def test_weekday_factors_cover_today_and_the_next_L_days():
    """Sales are 17 on weekday 3 and 10 on the others: mu = 11, and mu omega is 17 or 10. History column j is
    28 - j days ago, so on a morning of weekday v it holds weekday v - 28 + j = v + j (mod 7)."""
    def on(today, lead=1, **theta):
        sales = np.where((today + np.arange(28)) % 7 == 3, 17.0, 10.0)[None, :]
        return order(arm(m_Q=0.0, **theta), today=today, sales_hist=sales, lead_time=[lead], **ORDER_MU)

    assert [on(v) for v in range(7)] == [[20], [20], [27], [27], [20], [20], [20]]
    assert on(0, lead=2) == [30] and on(0, lead=3) == [47] and on(4, lead=6) == [77]
    assert on(3, weekday=False) == [22]


def test_a_weekday_factor_keeps_its_last_defined_value():
    """4.10: undefined when no estimation day falls on weekday v or mean sales are 0; 1 if it never was defined."""
    v = np.arange(28) % 7
    seen = {"sales_hist": np.where(v == 0, 24.0, 10.0)[None, :], **ORDER_MU}       # mu 12, omega_0 = 2
    hidden = {"sales_hist": np.where(v == 0, 0.0, 10.0)[None, :], "soldout_hist": (v == 0)[None, :], **ORDER_MU}
    act = arm(m_Q=0.0)
    assert order(act, **seen) == [34]                               # 24 + 10
    assert order(act, **hidden) == [30]                             # mu 10: omega_0 still 2, omega_1 now 1
    assert order(arm(m_Q=0.0), **hidden) == [20]                    # never defined: 1
    assert order(act, sales_hist=np.zeros((1, 28)), **ORDER_MU) == [0]
    assert order(act, **hidden) == [30]                             # a zero-sales window defined nothing new


def test_the_spread_is_the_sample_sd_floored_at_the_root_of_the_mean():
    """dz = 1 and z = 0: S = 2 mu + sigma sqrt(2). In thousands, so the order reads sigma to 3 digits."""
    theta = {**FLAT, "dz": (1.0, 0.0, 0.0)}
    assert order(arm(**theta), sales_hist=alternating(10_000, 4_000), **ORDER_MU) == [math.ceil(20_000 + 4_000 * math.sqrt(2))]
    assert order(arm(**theta), sales_hist=np.full((1, 28), 1e4), **ORDER_MU) == [math.ceil(20_000 + 100 * math.sqrt(2))]


def window(in_stock_recent, in_stock_old, recent=10.0, old=20.0):
    """28 days, `old` then `recent` in halves of 14; the days beyond the in-stock counts are sold out at 0."""
    flags = np.ones((1, 28))
    flags[0, :in_stock_old] = 0
    flags[0, 28 - in_stock_recent:] = 0
    sales = np.where(np.arange(28) < 14, old, recent) * (1 - flags)
    return {"sales_hist": sales, "soldout_hist": flags, **ORDER_MU}


def test_the_window_widens_below_7_in_stock_days_and_never_uses_a_sold_out_day():
    act = arm(w=14, **FLAT)
    assert order(act, **window(14, 14)) == [20]                     # mu 10: the last 14 days only
    assert order(act, **window(7, 14)) == [20]                      # 7 are enough
    assert order(act, **window(6, 14)) == [34]                      # 6 are not: (6 x 10 + 14 x 20) / 20 = 17
    assert order(arm(**FLAT), **window(14, 14)) == [30]             # w = H: mu 15


@pytest.mark.parametrize("w", [None, 14])
def test_the_last_estimate_is_carried_below_7_in_stock_days_in_all_of_H(w):
    """dz = 1 and z = 0: S = 2 mu + sigma sqrt(2), with sigma = sqrt(mu) and flat weekdays at first."""
    act = arm(w=w, m_Q=0.0, dz=(1.0, 0.0, 0.0))
    assert order(act, **window(14, 14, 10, 10)) == [25]             # 20 + sqrt(20)
    assert order(act, **window(3, 3, 3, 1)) == [25]                 # 6 left: mu, sigma and omega carried
    assert order(act, **window(0, 0)) == [25]                       # a long stockout never lowers it
    assert order(act, **window(4, 3, 1, 1)) == [4]                  # 7 left: a fresh estimate, 2 + sqrt(2)


# ---------------------------------------------------------------------------------- the price
def price(stock, theta=None, **f):
    """The price index with `stock` {age: units}, book shelf life 5, mu = 10: psi_1, psi_2, psi_3 = 10, 20, 30."""
    o = morning(**{"shelf_life": [5], **f})
    for age, units in stock.items():
        o["on_hand"][0, age] = units
    return arm(**{"weekday": False, **(theta or {})})(o)["price"].tolist()[0]


def test_expiry_bands_mark_down_only_above_their_threshold():
    assert price({4: 10}) == 5 and price({4: 11}) == 3              # band 1: E(1) > 10, D_1 = 2
    assert price({3: 20}) == 5 and price({3: 21}) == 4              # band 2: E(2) > 20, D_2 = 1
    assert price({4: 11, 3: 40}) == 3                               # both: the lowest index
    assert price({2: 500}) == 5                                     # 3 days left: no band at K = 2
    three = {"D": (3, 2, 1)}
    assert [price({4: 31}, three), price({3: 31}, three), price({2: 31}, three), price({2: 30}, three)] == [2, 3, 4, 5]
    assert price({4: 5}, {"m_psi": 0.25}) == 3 and price({4: 40}, {"m_psi": 4.0, "D": (2, 0)}) == 5
    assert price({4: 500}, shelf_life=[0]) == 5                     # a non-perishable has no band


def test_the_base_price_and_the_allowed_range():
    assert price({}, {"b": 1}) == 6 and price({4: 11}, {"b": 1}) == 4 and price({}, {"b": -2}) == 3
    assert price({4: 11}, price_range=[[4, 7]]) == 4 and price({}, {"b": 2}, price_range=[[0, 6]]) == 6


def test_the_overstock_trigger_reads_the_whole_inventory_position():
    """S = 20 and mu = 10, so m_O = 2 triggers above 40 units on hand and on order."""
    theta = {"overstock": (2.0, 3), "m_Q": 0.0, "D": (0, 0)}
    f = {"list_price": [6.0], "unit_cost": [5.0], "holding_rate": [1e-300]}
    pipe = np.zeros((1, 4))
    pipe[0, 1] = 30
    assert price({0: 10}, theta, pipeline=pipe, **f) == 5 and price({0: 11}, theta, pipeline=pipe, **f) == 2
    assert price({4: 41}, theta, **f) == 2                          # IP, not IP' = 41 - 31
    assert price({0: 11}, {**theta, "overstock": None}, pipeline=pipe, **f) == 5
    assert price({0: 11}, {**theta, "D": (5, 5)}, pipeline=pipe, **f) == 2
    assert price({4: 41}, {**theta, "D": (5, 5)}, **f) == 0         # with a deeper band: the lowest index
    assert price({0: 10_000}, theta, shelf_life=[0]) == 2           # the only markdown of a non-perishable


# ------------------------------------------------------- no peeking (protocol 10.10, D-0146), and the runner
FULL = {**ATTEMPT_0, "D": (3, 2, 1), "overstock": (1.0, 2), "b": 1, "m_Q": 0.5, "dz": (1.0, 0.5, -1.0)}


def longer(world):
    """The same world with 7 more prehistory days: H* needs H >= 7 (protocol 4.10)."""
    skus = {**world["skus"], "log_base": world["skus"]["log_base"][:1] * 7 + world["skus"]["log_base"]}
    return {**world, "W": world["W"] + 7, "H": world["H"] + 7, "skus": skus}


@given(K.worlds().map(longer), st.sampled_from([ATTEMPT_0, FULL]), st.integers(0, 2**31), st.data())
def test_future_demand_parameters_do_not_reach_the_past(world, theta, seed, data):
    """T2.2's test (tests/sim/test_no_peek.py) with H* in place of the kit's policies."""
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    other = future_perturbed(world, t, data.draw(st.sampled_from([math.log(50.0), -math.log(50.0)])))

    def play(w):
        env = K.env_for(w)
        act = H.make(env.observation_space, env.action_space, seed, theta)
        return K.rollout(env, lambda o, _: act(o), seed, w["T"])

    a, b = play(world), play(other)
    _same_up_to(a, b, t)
    assert not np.allclose(a.record["static_profit"], b.record["static_profit"], equal_nan=True), \
        "the perturbation must reach the simulator"


def test_the_runner_counts_the_fallbacks_by_hand():
    """Sold out every day from day 0, H = 28. On morning t the last 14 days hold 14 - t in-stock days, under 7
    from t = 8; all 28 hold 28 - t, under 7 from t = 22. Over 30 days: widened on 8..21, carried on 22..29."""
    rec = {"soldout": np.ones((30, 2), dtype=bool)}
    rec["soldout"][:, 1] = False
    cls = np.array(["short", "non_perishable"])
    none = {"widened": 0, "carried": 0}
    assert ev.estimation_fallbacks(rec, 14, 28, cls) == {"short": {"widened": 14, "carried": 8}, "medium": none,
                                                         "non_perishable": none}
    assert ev.estimation_fallbacks(rec, None, 28, cls)["short"] == {"widened": 0, "carried": 8}   # w = H


def test_the_runner_counts_what_the_arm_saw():
    """The same counts from the observations the arm acted on, over an episode with many stockouts."""
    w = K.make_world(n=3, t=60, w=28, h=28, sku={"shelf_life": [0, 3, 10]})
    env = K.env_for(w)
    ep = K.rollout(env, lambda o, t: {"price": np.full(3, 5), "order": np.full(3, int(t % 20 == 0))}, 0, 60)
    seen = np.stack([o["soldout_hist"] == 0 for o in ep.obs[:60]])                 # (T, N, H)
    carried = seen.sum(2) < 7
    widened = (seen[:, :, -14:].sum(2) < 7) & ~carried
    assert carried.any() and widened.any()
    got = ev.estimation_fallbacks(env.episode_record(), 14, 28, ev.shelf_class([0, 3, 10]))
    for j, c in enumerate(("non_perishable", "short", "medium")):
        assert got[c] == {"widened": widened[:, j].sum(), "carried": carried[:, j].sum()}


def test_a_full_size_episode_through_the_runner():
    """180 days, 50 SKUs, in the runner's own process: the summary carries the fallback counts by class."""
    s = ev.play("heuristic", K.official_size_world(), 0, kind="dev", run_id="R", campaign=None)["summary"]
    assert s["days_run"] == 180 and set(s["estimation_fallbacks_by_class"]) == set(ev.CLASSES)
    assert all(v["widened"] == 0 <= v["carried"] for v in s["estimation_fallbacks_by_class"].values())
