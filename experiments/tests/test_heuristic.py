"""`heuristic`, class H* (T3.1; protocol 4.10 as D-0268 amends it): every formula by hand, textbook cases with
published answers, the days the estimate uses and what a sold-out one says, the ranges of theta, a second implementation
(plain_hstar.py) on random worlds, and the no-peek test (protocol 10.10).

ORDER_MU is the set-up most tests read numbers through: book shelf life 1, margin 1/2 and a vanishing holding
rate give CR = 1/2, so z = 0 exactly, and with m_Q = 0 the arm orders up to S = s = mu_L. At lead time 1,
pack 1 and an empty shelf, the order is then mu times the sum of the weekday factors of today and tomorrow.
Its price range starts at list, so the case rule cannot move the base price, and a case of 1 pays from mu = 1."""
import math
from types import SimpleNamespace

import gymnasium as gym
import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st
from plain_hstar import Plain, at_least, expected_sales
from test_arms import obs, with_stock
from test_no_peek import _same_up_to, future_perturbed

import experiments.evaluate as ev
import storegym
from storegym import assign

H = ev.load_arm("heuristic")
ATTEMPT_0 = {"dz": (0.0, 0.0, 0.0), "m_cap": 1.0, "m_Q": (0.0, 1.0), "D": (2, 1, 0), "m_psi": 1.0, "overstock": None,
             "b": 0, "weekday": True, "w": None}
ORDER_MU = {"list_price": [2.0], "unit_cost": [1.0], "shelf_life": [1], "holding_rate": [1e-300],
            "price_range": [[5, 7]]}
FLAT = {"m_Q": (0.0, 0.0), "weekday": False}
GAP = {"m_Q": (1.0, 1.0)}


def arm(n=1, h=28, q_max=10**6, depts=1, **theta):
    spaces = (gym.spaces.Dict({"sales_hist": gym.spaces.Box(0, np.inf, (n, h)),
                               "category": gym.spaces.Box(0, 1, (n, depts))}),
              gym.spaces.Dict({"order": gym.spaces.MultiDiscrete([q_max + 1] * n)}))
    return H.make(*spaces, 0, {**ATTEMPT_0, **theta})


def morning(today=0, n=1, **f):
    return obs(n=n, **{"weekday": np.eye(7)[today], "order_fee": [0.25], "price_hist": np.ones((n, 28)),
                       "category": np.ones((n, 1)), **f})


def order(act, **f):
    return act(morning(**f))["order"].tolist()


def follow(act, o, days):
    """What `act` orders on the mornings after each of `days` = (sales, sold out), which follow o's history."""
    out = []
    for sold, empty in days:
        for key, v in (("sales_hist", sold), ("soldout_hist", empty), ("price_hist", 1.0)):
            o[key] = np.hstack([o[key][:, 1:], np.full((len(o[key]), 1), float(v))])
        o["weekday"] = np.roll(o["weekday"], 1)
        out += act(o)["order"].tolist()
    return out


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
    ("m_Q", [(0, 2), (2, 0)], [(-0.01, 1), (1, 2.01), (1,), (1, 1, 1)]),
    ("D", [(0, 0, 0), (5, 5, 5), (3, 2, 1)], [(1, 2, 0), (6, 1, 0), (2, 1, -1), (2, 1), (3, 2, 1, 0), (1.5, 1, 0)]),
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
    s, S = levels([5, 10], [3, math.sqrt(10)], [4, 2], GAP, **f)
    assert s == pytest.approx([37.2, 21.4], abs=0.05) and S == pytest.approx([97.6, 60], abs=0.05)
    assert S[0] - s[0] == pytest.approx(60.4, abs=0.05)             # q = EOQ; the other's q = 50 is capped:
    _, wide = levels([5, 10], [3, math.sqrt(10)], [4, 2], {**GAP, "m_cap": 2.0}, **f)
    assert wide[1] - s[1] == pytest.approx(50)                      # q = mu SL, once the cap is out of the way


def test_the_worked_examples_through_the_arm():
    """The same two SKUs from sales histories: each orders up to S at an inventory position just below s
    (37 and 21) and nothing just above it (38 and 22). Fresh units, so no outdating and no markdown."""
    f = {"n": 2, "list_price": [8 / 3] * 2, "unit_cost": [2, 2], "order_fee": [0.5], "lead_time": [3, 1],
         "shelf_life": [0, 5], "sales_hist": np.vstack([alternating(5, 3), alternating(10, 4)])}
    f["sales_hist"][1] = 10                                         # sd 0, floored at sqrt(10)
    for ip, want in (((37, 21), [61, 39]), ((38, 22), [0, 0])):
        a = arm(n=2, **GAP)(with_stock(morning(**f), ip, age=0))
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
    s, S = levels(mean, sd, 1, FLAT, list_price=[price], unit_cost=[cost], shelf_life=[1], lead_time=[0],
                  holding_rate=[1e-12])
    assert s == pytest.approx([want], abs=0.01) and S == pytest.approx(s)


def test_textbook_eoq():
    """The worked example of en.wikipedia.org/wiki/Economic_order_quantity (read 2026-12-24): 10,000 units a
    year, 40 per order, holding 5 a unit-year (here 10% of a unit cost of 50): 400 units an order."""
    f = {"list_price": [80], "unit_cost": [50], "order_fee": [40], "holding_rate": [0.10]}
    s, S = levels(10_000 / 365, 5, 2, **f)
    assert S - s == pytest.approx([400])
    s, S = levels(10_000 / 365, 5, 2, {"m_Q": (2.0, 0.5)}, **f)
    assert S - s == pytest.approx([200])                            # the second m_Q is the non-perishable one


def test_attempt_0_gives_a_perishable_no_reorder_gap_and_a_non_perishable_its_eoq():
    """M2 (D-0268): the first m_Q is the perishable one."""
    f = {"shelf_life": [5, 0]}
    s, S = levels([10, 10], [4, 4], [2, 2], **f)
    assert S - s == pytest.approx([0, math.sqrt(2 * 0.25 * 10 / (0.25 * 3 / 365))])
    s, S = levels([10, 10], [4, 4], [2, 2], {"m_Q": (0.5, 0.0), "m_cap": 2.0}, order_fee=[0.5], **f)
    assert S - s == pytest.approx([0.5 * 50, 0])                    # min(EOQ, mu SL) = min(69.8, 50)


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
        assert arm(m_cap=2.0, **GAP)(o)["order"].tolist() == want


def test_the_order_is_the_fewest_cases_and_at_most_q_max():
    assert order(arm(**FLAT), **ORDER_MU, case_pack=[6]) == [4]     # 20 units
    assert order(arm(**FLAT), **ORDER_MU, case_pack=[5]) == [4]
    assert order(arm(q_max=3, **FLAT), **ORDER_MU, case_pack=[5]) == [3]


def test_a_rounding_error_never_adds_a_case():
    """S is the cap, (9 / 7) x 21 = 27 exactly, but 27.000000000000004 in floats: 9 cases of 3, not 10."""
    assert 9 / 7 * 21 > 27
    sales, sold_out = np.zeros((1, 28)), np.ones((1, 28))
    sales[0, -7:], sold_out[0, -7:] = [3, 0, 2, 1, 0, 3, 0], 0
    assert order(arm(m_Q=(2.0, 1.0)), sales_hist=sales, soldout_hist=sold_out, shelf_life=[20], case_pack=[3]) == [9]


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


def test_the_estimate_is_floored_at_half_a_sale_per_history():
    """B3 (D-0268): no sale in 28 days gives mu = 1/56. A non-perishable then has s = 2/56 + z sqrt(2/56) = 0.578
    and S = 2.66 (prof-or r1), so an empty shelf gets one case and a shelf with one unit gets nothing. A
    perishable at the floor fails the case rule."""
    s, S = levels(1 / 56, math.sqrt(1 / 56), 2)
    assert s == pytest.approx([0.578], abs=0.001) and S == pytest.approx([2.663], abs=0.001)
    never = {"sales_hist": np.zeros((1, 28)), "case_pack": [12]}
    assert order(arm(), **never) == [1] and arm()(with_stock(morning(**never), 1))["order"].tolist() == [0]
    assert order(arm(), **{**never, "case_pack": [1]}) == [3]
    assert order(arm(), **{**never, "case_pack": [4]}, shelf_life=[21]) == [0]
    assert order(arm(h=14), sales_hist=np.zeros((1, 14)), soldout_hist=np.zeros((1, 14)),
                 price_hist=np.ones((1, 14))) == [4]                # 1/28 with H = 14: S = 3.9


# ------------------------------------------------------------- the case rule and the base price (B2, D-0268)
def slow(units, life=6, pack=4, **f):
    """A SKU that sold `units` in 28 days at list: price 4, cost 2.6 (g = 0.35), fee 0.25."""
    sales = np.zeros((1, 28))
    sales[0, :units] = 1
    return {"list_price": [4.0], "unit_cost": [2.6], "shelf_life": [life], "case_pack": [pack], "sales_hist": sales, **f}


def test_expected_sales_of_a_case_by_hand():
    """E[min(n, X)] for X Poisson with mean m: 1 - e^-m at n = 1 and 2 - (2 + m) e^-m at n = 2."""
    for m in (0.1, 1.0, 3.0):
        want = [1 - math.exp(-m), 2 - (2 + m) * math.exp(-m)]
        assert H.expected_sales(np.array([1, 2]), np.array([m, m])) == pytest.approx(want)
        assert [expected_sales(n, m) for n in (1, 2)] == pytest.approx(want)
    assert H.expected_sales(np.array([4]), np.array([200.0])) == pytest.approx([4])


def test_a_perishable_is_ordered_only_if_a_case_is_expected_to_pay():
    """A case of 1 at price 2, cost 1, fee 0.25 and one day of life earns 2 (1 - e^-mu) - 1.25: above 0 from
    mu = -ln(0.375) = 0.981, so 27 sales in 28 days are too few and 28 are enough. At a disposal rate of 0.1 it
    also pays 0.1 e^-mu, and the bound is -ln(0.75 / 2.1) = 1.030: 28 are too few and 29 enough (CR falls to
    0.476 too, so S is 1.99 and not 2.07)."""
    def sold(units, **f):
        sales = np.ones((1, 28))
        sales[0, 0] += units - 28
        return order(arm(**FLAT), **{"sales_hist": sales, **ORDER_MU, **f})

    assert [sold(27), sold(28)] == [[0], [2]]
    assert [sold(28, disposal_rate=[0.1]), sold(29, disposal_rate=[0.1])] == [[0], [2]]
    assert sold(28, order_fee=[0.3]) == [0]
    assert sold(27, shelf_life=[0], holding_rate=[0.25]) != [0]     # a non-perishable has no case rule


def test_the_base_price_is_the_index_at_which_a_case_earns_most():
    """n = 4 and 6 days of life. The rates are 9, 13, 16 and 24 sales in 28 days (x = mu SL / n = 0.48, 0.70,
    0.86, 1.29); the best allowed index falls from list to two and three steps below it as the case outlasts
    demand, and at 0.48 no price pays."""
    def earns(units, j):
        m = H.MULT[j]
        return 4 * m * expected_sales(4, units / 28 * 6 * min(m ** (-1 / 0.35), 8)) - 4 * 2.6 - 0.25

    f = {"price_range": [[2, 7]]}
    for units, best, pays in ((9, 2, False), (13, 3, True), (16, 4, True), (24, 5, True)):
        assert best == max(range(2, 6), key=lambda j: earns(units, j)) and pays == (earns(units, best) > 0)
        a = arm()(morning(**slow(units, **f)))
        assert a["price"].tolist() == [best] and (a["order"][0] > 0) == pays
    assert arm()(morning(**slow(13, price_range=[[4, 7]])))["price"].tolist() == [4]  # the store's lower limit
    assert arm()(morning(**slow(13, price_range=[[5, 7]])))["order"].tolist() == [0]  # and list alone does not pay
    assert arm(b=-1)(morning(**slow(24, **f)))["price"].tolist() == [4]               # never above 5 + b
    assert arm(b=1)(morning(**slow(280, **f)))["price"].tolist() == [6]
    assert arm()(morning(**{**slow(13, **f), "shelf_life": [0]}))["price"].tolist() == [5]


def test_markdown_bands_step_down_from_the_skus_own_base_price():
    o = morning(**slow(13, price_range=[[0, 7]]))
    o["on_hand"][0, 5] = 50                                         # one day of sale left: band 1, D_1 = 2
    assert arm()(o)["price"].tolist() == [1]                        # base 3


# --------------------------------------------------------------------------- the second look (B2, D-0268)
def test_a_dropped_sku_is_looked_at_again_once_its_history_is_empty():
    """9 sales in 28 days do not pay (x = 0.48) but twice that rate would. The SKU gets no order while a day of its
    history was stocked, and one from the first morning that sees 28 empty days. The case's days then join the
    remembered ones: each new day replaces one of the first 9, which sold 1, so after selling 2 on two days the sum is
    11 (x = 0.59), a case pays, and orders go on. Selling nothing ends the look."""
    act, o = arm(weekday=False), morning(**slow(9))
    assert act(o)["order"].tolist() == [0]
    assert follow(act, o, [(0, 1)] * 28) == [0] * 27 + [1]
    assert follow(act, o, [(2, 0), (2, 0)]) == [0, 1]
    act, o = arm(weekday=False), morning(**slow(9))
    act(o)
    assert follow(act, o, [(0, 1)] * 28)[-1] == 1 and follow(act, o, [(0, 0)] * 3) == [0] * 3


def test_there_is_no_second_look_where_twice_the_estimate_would_not_pay():
    act, o = arm(weekday=False), morning(**slow(4))                 # x = 0.21
    act(o)
    assert follow(act, o, [(0, 1)] * 40) == [0] * 40


# ------------------------------------------------------------------------------ price-corrected sales (B1)
def test_sales_on_a_marked_down_day_count_at_their_rate_at_list():
    """ORDER_MU has b = 2: a day at 0.5 sells 4 times the rate at list, one at 1.2 sells 1 / 1.44 of it. 10 a
    day at list is then 40 and 6.94, and the order is 2 mu = 20 whatever was charged."""
    for mult, sold in ((0.5, 40.0), (1.2, 10 / 1.44), (1.0, 10.0)):
        charged = np.ones((1, 28))
        charged[0, :14] = mult
        sales = np.where(charged == mult, sold, 10.0) if mult != 1 else np.full((1, 28), 10.0)
        assert order(arm(**FLAT), sales_hist=sales, price_hist=charged, **ORDER_MU) == [20]


def test_the_correction_stops_at_the_lift_cap():
    """price 4, cost 3: b = 4, and 0.5^-4 = 16 is capped at 8 (P25). 80 a day at half price is 10 at list."""
    assert H.lift(np.array([0.5, 0.8, 1.0, 1.2]), 4.0) == pytest.approx([8, 0.8 ** -4, 1, 1.2 ** -4])
    f = {"shelf_life": [5], "price_range": [[5, 5]]}
    half = {"sales_hist": np.full((1, 28), 80.0), "price_hist": np.full((1, 28), 0.5)}
    assert order(arm(**FLAT), **f, **half) == order(arm(**FLAT), **f) != [0]


def test_the_estimate_used_for_orders_is_the_one_at_the_base_price():
    """b = 1 puts the base at 1.1, where demand is 10 / 1.21 = 8.26 a day: 2 mu = 16.5, 17 units."""
    a = arm(b=1, **FLAT)(morning(**ORDER_MU))
    assert a["price"].tolist() == [6] and a["order"].tolist() == [17]


# ------------------------------------------------------------------------------ the estimate
def test_weekday_factors_cover_today_and_the_next_L_days():
    """Sales are 17 on weekday 3 and 10 on the others: mu = 11, and mu omega is 17 or 10. History column j is
    28 - j days ago, so on a morning of weekday v it holds weekday v - 28 + j = v + j (mod 7)."""
    def on(today, lead=1, **theta):
        sales = np.where((today + np.arange(28)) % 7 == 3, 17.0, 10.0)[None, :]
        return order(arm(**theta), today=today, sales_hist=sales, lead_time=[lead], **ORDER_MU)

    assert [on(v) for v in range(7)] == [[20], [20], [27], [27], [20], [20], [20]]
    assert on(0, lead=2) == [30] and on(0, lead=3) == [47] and on(4, lead=6) == [77]
    assert on(3, weekday=False) == [22]


def test_a_weekday_factor_keeps_its_last_defined_value():
    """4.10: undefined when no estimation day falls on weekday v or mean sales are 0; 1 if it never was defined."""
    v = np.arange(28) % 7
    hidden = {"sales_hist": np.where(v == 0, 0.0, 10.0)[None, :], "soldout_hist": (v == 0)[None, :]}
    assert order(arm(), **hidden, **ORDER_MU) == [20]               # never defined: 1
    act, o = arm(w=14), morning(sales_hist=np.where(v == 0, 24.0, 10.0)[None, :], **ORDER_MU)
    assert act(o)["order"].tolist() == [34]                         # mu 12, omega_0 = 2: 24 + 10
    weeks = [(0, 1), *[(10, 0)] * 6] * 3                            # weekday 0 opens empty: 14 days without it
    got = follow(act, o, weeks)                                     # last defined by one day at 24 and 13 at 10,
    assert got[-1] == math.ceil(10 * (24 / 11 + 1)) == 32           # so omega_0 = 24 / 11; mu 10, omega_1 = 1


def test_weekday_factors_are_pooled_over_the_department():
    """M1 (D-0268): one SKU sells 17 on weekday 3 and 10 otherwise (mu 11), the other 11 a day. Together weekday 3
    is 28 / 22 and the rest 21 / 22, so on weekday 3 at L = 1 both want 11 (49 / 22) = 24.5. In departments of
    their own they want 27 and 22."""
    f = {k: v * 2 for k, v in ORDER_MU.items()}
    sales = np.vstack([np.where((3 + np.arange(28)) % 7 == 3, 17.0, 10.0), np.full(28, 11.0)])
    for category, want in (([[1, 0], [1, 0]], [25, 25]), ([[1, 0], [0, 1]], [27, 22])):
        assert order(arm(n=2, depts=2), n=2, today=3, sales_hist=sales, **{**f, "category": category}) == want


def test_the_spread_is_taken_around_the_weekday_means():
    """m2 (D-0268), dz = 1. 17,000 on weekday 3 and 10,000 otherwise has no spread left once the weekday is
    known, so sigma is its floor; without weekday factors it is the plain sample sd."""
    sales = np.where(np.arange(28) % 7 == 3, 17e3, 1e4)[None, :]
    f = {"sales_hist": sales, **ORDER_MU}
    z1 = {"dz": (1.0, 0.0, 0.0)}
    assert order(arm(**z1), **f) == [math.ceil(20_000 + math.sqrt(11_000) * math.sqrt(2))]
    assert order(arm(**z1, weekday=False), **f) == [math.ceil(22_000 + sales.std(ddof=1) * math.sqrt(2))]


def test_the_spread_is_the_sample_sd_floored_at_the_root_of_the_mean():
    """dz = 1 and z = 0: S = 2 mu + sigma sqrt(2). In thousands, so the order reads sigma to 3 digits."""
    theta = {**FLAT, "dz": (1.0, 0.0, 0.0)}
    assert order(arm(**theta), sales_hist=alternating(10_000, 4_000), **ORDER_MU) == [math.ceil(20_000 + 4_000 * math.sqrt(2))]
    assert order(arm(**theta), sales_hist=np.full((1, 28), 1e4), **ORDER_MU) == [math.ceil(20_000 + 100 * math.sqrt(2))]


def test_the_estimate_uses_the_last_w_days_with_stock_to_sell():
    """14 days at 20, then 14 at 10. A day that opened empty (sold out, no sales) is passed over, not counted."""
    f = {"sales_hist": np.repeat([20.0, 10.0], 14)[None, :], **ORDER_MU}
    assert order(arm(w=14, **FLAT), **f) == [20] and order(arm(**FLAT), **f) == [30]
    gap = {**f, "soldout_hist": np.zeros((1, 28)), "sales_hist": f["sales_hist"].copy()}
    gap["soldout_hist"][0, 14:18], gap["sales_hist"][0, 14:18] = 1, 0
    assert order(arm(w=14, **FLAT), **gap) == [26]                  # 10 days at 10 and 4 at 20: 12.86


def test_the_arm_remembers_its_stocked_days_through_a_stockout():
    """However long the shelf is empty the estimate stands, and the days after it replace the oldest one by one."""
    act, o = arm(w=14, **FLAT), morning(**ORDER_MU)
    assert act(o)["order"].tolist() == [20]
    assert follow(act, o, [(0, 1)] * 40) == [20] * 40
    assert follow(act, o, [(24, 0)] * 14) == [20 + 2 * k for k in range(1, 15)]


def test_a_sold_out_day_counts_as_demand_of_at_least_its_sales():
    """E[X | X >= x] for X Poisson with mean 1: 1 / (1 - e^-1) at x = 1 and (1 - e^-1) / (1 - 2 e^-1) at x = 2."""
    e = math.exp(-1)
    want = [1 / (1 - e), (1 - e) / (1 - 2 * e)]
    assert H.at_least(np.array([1.0, 2.0]), np.ones(2)) == pytest.approx(want)
    assert [at_least(x, 1.0) for x in (1, 2)] == pytest.approx(want)
    assert H.at_least(np.array([500.0, 3.0]), np.array([0.01, 0.0])) == pytest.approx([500, 3])  # far above the mean
    assert H.at_least(np.array([2.0]), np.array([400.0])) == pytest.approx([400])                # and far below it


def test_the_estimate_settles_at_the_likeliest_rate():
    """14 days in stock at 1 and 14 sold out at 2, read every morning: the likeliest Poisson rate m has
    14 (1 - m) + 14 (E[X | X >= 2] - m) = 0. Dropping the sold-out days would say 1, and taking them as they are 1.5."""
    f = {"sales_hist": np.tile([1.0, 2.0], 14)[None, :], "soldout_hist": np.tile([0, 1], 14)[None, :]}
    seen, real = [], H.levels
    act = arm(**FLAT)
    H.levels = lambda mu, *a: (seen.append(mu.item()), real(mu, *a))[1]
    try:
        act(morning(**f))
        o = morning(**f)
        for k in range(100):
            follow(act, o, [(1, 0) if k % 2 == 0 else (2, 1)])
    finally:
        H.levels = real
    m = seen[-1]
    assert seen[0] == pytest.approx((1 + at_least(2, 1.5)) / 2)     # one step, from the sales as they stand
    assert m == pytest.approx((1 + at_least(2, m)) / 2) and 1.7 < m < 2


def test_a_sold_out_marked_down_day_is_read_at_its_own_price():
    """ORDER_MU, b = 2: at half price demand is 4 mu. The day's bound is on that demand, and the rate at list is a
    quarter of it: 14 days in stock at 10, and 14 at half price sold out at 40."""
    out = np.repeat([0.0, 1.0], 14)[None, :]
    f = {**ORDER_MU, "soldout_hist": out, "price_hist": 1 - out / 2, "sales_hist": 10 + 30 * out}
    want = 2 * (10 + at_least(40, 40.0) / 4) / 2
    assert order(arm(**FLAT), **f) == [math.ceil(want)] == [22]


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
    assert price({4: 5}, {"m_psi": 0.25}) == 3 and price({4: 40}, {"m_psi": 4.0, "D": (2, 0, 0)}) == 5
    assert price({4: 500}, shelf_life=[0]) == 5                     # a non-perishable has no band


def test_the_base_price_and_the_allowed_range():
    assert price({}, {"b": 1}) == 6 and price({4: 11}, {"b": 1}) == 4 and price({}, {"b": -2}) == 3
    assert price({4: 11}, price_range=[[4, 7]]) == 4 and price({}, {"b": 2}, price_range=[[0, 6]]) == 6


def test_the_overstock_trigger_reads_the_whole_inventory_position():
    """S = 20 and mu = 10, so m_O = 2 triggers above 40 units on hand and on order."""
    theta = {"overstock": (2.0, 3), "D": (0, 0, 0)}
    f = {"list_price": [6.0], "unit_cost": [5.0], "holding_rate": [1e-300]}
    pipe = np.zeros((1, 4))
    pipe[0, 1] = 30
    assert price({0: 10}, theta, pipeline=pipe, **f) == 5 and price({0: 11}, theta, pipeline=pipe, **f) == 2
    assert price({4: 41}, theta, **f) == 2                          # IP, not IP' = 41 - 31
    assert price({0: 11}, {**theta, "overstock": None}, pipeline=pipe, **f) == 5
    assert price({0: 11}, {**theta, "D": (5, 5, 0)}, pipeline=pipe, **f) == 2
    assert price({4: 41}, {**theta, "D": (5, 5, 0)}, **f) == 0         # with a deeper band: the lowest index
    assert price({0: 10_000}, theta, shelf_life=[0]) == 2           # the only markdown of a non-perishable


# --------------------------------------------------------- the class once more, one SKU at a time
FULL = {**ATTEMPT_0, "D": (3, 2, 1), "overstock": (1.0, 2), "b": 1, "m_Q": (0.5, 1.5), "dz": (1.0, 0.5, -1.0)}


def longer(world):
    """The same world with 7 more prehistory days: H* needs H >= 7 (protocol 4.10)."""
    skus = {**world["skus"], "log_base": world["skus"]["log_base"][:1] * 7 + world["skus"]["log_base"]}
    return {**world, "W": world["W"] + 7, "H": world["H"] + 7, "skus": skus}


def beside(plain, act, q_max):
    """`act` as a rollout policy that checks every decision against the plain version's."""
    def policy(o, t):
        a, (price, cases) = act(o), plain(o)
        assert a["price"].tolist() == price and a["order"].tolist() == [min(q, q_max) for q in cases], f"day {t}"
        return a
    return policy


@pytest.mark.parametrize("theta", [ATTEMPT_0, FULL, {**ATTEMPT_0, "w": 14, "weekday": False, "b": -1}])
def test_the_arm_equals_the_plain_version_and_every_branch_is_met(theta):
    """Slow and fast SKUs of every class for 120 days. `seen` counts the SKU-days each branch decided."""
    n, life = 12, [3, 5, 21, 0] * 3
    w = K.make_world(n=n, t=120, w=21, h=21, disposal_rate=0.08, sku={
        "shelf_life": life, "case_pack": [4, 4, 4, 12] * 3, "list_price": [4.0] * n, "unit_cost": [2.6] * n,
        "price_range": [[2, 6]] * n, "lead_time": [1, 2, 1, 3] * 3, "elasticity": [-1 / 0.35] * n,
        "dispersion": [1.0] * n, "log_base": np.tile(np.log([0.3, 0.5, 0.1, 0.02] + [1.0, 0.7, 0.2, 0.3] + [9.0] * 4),
                                                     (21 + 120, 1)).tolist()})
    env, plain = K.env_for(w), Plain(theta)
    act = H.make(env.observation_space, env.action_space, 0, theta)
    for seed in (0, 1):
        plain, act = Plain(theta) if seed else plain, H.make(env.observation_space, env.action_space, 0, theta)
        K.rollout(env, beside(plain, act, int(env.action_space["order"].nvec[0]) - 1), seed, 120)
        met = {k for k, v in plain.seen.items() if v}
        assert met >= {"dropped", "looked", "ordered", "below_list", "marked_down", "filled"}, plain.seen


@given(K.worlds(costs=True).map(longer), st.sampled_from([ATTEMPT_0, FULL]), st.integers(0, 2**31))
def test_the_arm_equals_the_plain_version_on_random_worlds(world, theta, seed):
    env = K.env_for(world)
    act = H.make(env.observation_space, env.action_space, 0, theta)
    K.rollout(env, beside(Plain(theta), act, int(env.action_space["order"].nvec[0]) - 1), seed, world["T"])


# ------------------------------------------------------- no peeking (protocol 10.10, D-0146), and the runner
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


def test_the_runner_counts_the_unstocked_sku_days_by_hand():
    """D-0300. SKU 0 (lead time 2, cases of 2) opens with 1 unit and 2 more due on day 1. It has nothing on days 2, 3
    and 6, and orders on day 3. SKU 1 (lead time 1, cases of 3) opens with nothing, orders on days 1 and 3, and has
    nothing again from day 5."""
    rec = {"on_hand_initial": [1, 0],
           "arrivals": np.transpose([[0, 2, 0, 0, 0, 2, 0], [0, 0, 6, 0, 3, 0, 0]]),
           "order_placed": np.transpose([[0, 0, 0, 1, 0, 0, 0], [0, 2, 0, 1, 0, 0, 0]]),
           "sales": np.transpose([[1, 2, 0, 0, 0, 1, 0], [0, 0, 4, 2, 3, 0, 0]]),
           "spoiled": np.transpose([[0, 0, 0, 0, 0, 1, 0], [0] * 7])}
    rec["order_requested"] = rec["order_placed"]
    got = ev.unstocked(rec, SimpleNamespace(L=np.array([2, 1]), pack=np.array([2, 3])))
    assert [np.flatnonzero(x).tolist() for x in got.T] == [[2, 6], [0, 5, 6]]


def unstocked_as_seen(o, a):
    """The SKUs with nothing on hand and nothing on order for which the action orders nothing, as the arm sees it."""
    return (o["on_hand"].sum(axis=1) + o["pipeline"].sum(axis=1) == 0) & (a["order"] == 0)


@given(K.worlds(), st.integers(0, 2**31))
def test_the_runner_counts_what_the_arm_saw(world, seed):
    """The same SKU-days from the observations, for a policy that seldom orders, over every lead time, life, case and
    shift. An episode shorter than a lead time is refused: its record does not show all that was in transit."""
    rng, true = np.random.default_rng(seed), storegym.load_world(world).true
    ep = K.rollout(K.env_for(world), lambda o, t: {"price": np.full(world["N"], 5), "order": rng.choice([0, 0, 0, 0, 1, 3], world["N"])},
                   seed, world["T"])
    if world["T"] < true.L.max():
        with pytest.raises(AssertionError, match="last day"):
            ev.unstocked(ep.record, true)
    else:
        seen = [unstocked_as_seen(o, a) for o, a in zip(ep.obs[:-1], ep.actions, strict=True)]
        assert np.array_equal(ev.unstocked(ep.record, true), seen)


def hard_store(n=50, t=180):
    """SKUs from 0.05 to 15 sales a day. Every margin is the low end of P30's default band, perishables live 3, 7, 8 or
    21 days (the ends of P35's and P36's defaults), and the first department's demand is very erratic (size 0.25)."""
    cls = [("short", "medium", "non_perishable")[i % 3] for i in range(n)]
    life = [{"short": (3, 7), "medium": (8, 21), "non_perishable": (0, 0)}[c][i // 3 % 2] for i, c in enumerate(cls)]
    mean, g = np.geomspace(0.05, 15, n), np.where(np.array(life) > 0, 0.25, 0.15)
    return K.make_world(n=n, t=t, w=28, h=28, f=14, sku={
        "shelf_life": life, "case_pack": assign.case_packs(mean, cls).tolist(), "lead_time": [1] * n, "list_price": [4.0] * n,
        "unit_cost": np.round(4 * (1 - g), 2).tolist(), "elasticity": (-1 / g).tolist(), "price_range": [[2, 6]] * n,
        "dispersion": [0.25, 2.0] * (n // 2), "log_base": np.tile(np.log(mean), (28 + t, 1)).tolist()})


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_each_unstocked_sku_day_is_one_the_case_rule_refused(seed):
    """Protocol 13.5's clause (amendment item B1.12; D-0300) gives the case rule as the usual reason an empty SKU gets no
    order. On this store it is the only one at attempt 0, with 3-day SKUs just under a critical ratio of 1/2, slow and
    fast. What the rule said comes from the plain version: no case pays and no second look is due. This guards the code
    and is no evidence about the pilot, whose exceptions T3.3a counts (ledger event 2769)."""
    w = hard_store()
    env, plain = K.env_for(w), Plain(ATTEMPT_0)
    act = beside(plain, H.make(env.observation_space, env.action_space, 0, ATTEMPT_0), K.Q_KIT)
    bare, refused = [], []

    def policy(o, t):
        a = act(o, t)
        bare.append(unstocked_as_seen(o, a))
        refused.append([plain.sku[i]["refused"] for i in range(50)])
        return a
    rec, bare, refused = K.rollout(env, policy, seed, 180).record, np.array(bare), np.array(refused)
    assert not (bare & ~refused).any()
    got = ev.summarize(rec, w, arm="heuristic", kind="dev", run_id="R", campaign=None)["unstocked_sku_days_by_class"]
    cls = ev.shelf_class(w["skus"]["shelf_life"])
    assert got == {c: bare[:, cls == c].sum() for c in ev.CLASSES}
    assert got["short"] > 0 and got["medium"] > 0 and got["non_perishable"] == 0


def test_the_one_way_a_sku_can_go_without_an_order_although_a_case_pays():
    """The exception in 13.5's clause (D-0300; ledger event 2769). At margin 0.25 and a 3-day life z is just under 0, and an
    empty shelf waits when s is 0 or less. That takes a department that sold nothing on the weekdays of today and
    tomorrow, or almost nothing if the SKU's sd is large: 1 unit there and 1,000 on one other day, but not 1 and 800."""
    week, day = np.arange(28) % 7, np.eye(28)
    for sales, want in ((10.0 * (week > 1), 0), (10.0 * ~np.isin(week, (3, 4)), 20),         # 2 days of 10 units
                        (day[0] + 1000 * day[3], 0), (day[0] + 800 * day[3], 1)):
        o, plain = morning(sales_hist=sales[None], list_price=[4.0], unit_cost=[3.0], shelf_life=[3]), Plain(ATTEMPT_0)
        assert plain(o)[1] == arm()(o)["order"].tolist() == [want] and not plain.sku[0]["refused"]


def test_a_full_size_episode_through_the_runner():
    """180 days, 50 SKUs, in the runner's own process."""
    s = ev.play("heuristic", K.official_size_world(), 0, kind="dev", run_id="R", campaign=None)["summary"]
    assert s["days_run"] == 180 and set(s["unstocked_sku_days_by_class"]) == set(ev.CLASSES)
