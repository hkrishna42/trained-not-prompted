"""The arithmetic rules of env_spec 5.2 and 5.3, P12, P37 and protocol 8.2, against values worked out by hand
or by a second route."""
import hashlib
import math
from fractions import Fraction

import numpy as np
import pytest
from scipy.stats import norm

from analysis.calibration import fit, m5, model, rules, worldcheck
from storegym.world import K_MIN

LIMIT = math.log(3) / 3  # protocol 3.5, elasticity


def test_the_numbers_that_the_texts_fix():
    """Each is a rule of env_spec 5, of protocol 3 or 8.2, or of a later ruling, and none may change by accident."""
    assert (m5.R_REF, m5.WINDOW, m5.N_ITEMS, m5.STRATA) == (26, 180, 50, 5)                        # P08; protocol 3.3, 3.4
    assert rules.LIMITS == pytest.approx({"elasticity": LIMIT, "level": math.log(2) / 3})          # protocol 3.5
    assert (rules.TENTHS, rules.ONE_IN, rules.Z95) == ((3, 6), 100, 1.96)                          # P37, P21; protocol 8.2
    assert (model.WIDE, model.OMEGA_MIN, model.CONVERGED) == (0.01, 0.01, (0.01, 0.001))           # E2
    assert (fit.MARGIN, fit.MIDDLE, K_MIN, fit.K_MAX) == (0.001, 89, 0.01, 1_000_000)              # 5.3 item 5; E3; 5.1 and event 2929
    assert (fit.LIFT_CAP, fit.DEEP, fit.DEEP_DAYS) == (8, {"0.50 to 0.70": (50, 70), "below 0.50": (0, 49)}, 28)  # P25; E11
    assert (fit.WIDE_SE, fit.FEW, worldcheck.CORNER_LIMIT) == (5, 5, 0.1)                          # E2; event 2914; 5.2's check
    assert (fit.LAGS, fit.INTERVALS) == ((1, 7, 28), {"0.5": (0.25, 0.75), "0.8": (0.1, 0.9)})     # lab-calibration


# ---------------------------------------------------------------- 5.3 item 2: suspect runs
def flagged(text, mu_bar):
    """One series as text: a digit is a listed day's sales, '-' an unlisted day. Returns the flagged days as text."""
    sales = np.array([[0 if c == "-" else int(c) for c in text]])
    got = rules.suspect_days(sales, np.array([[c != "-" for c in text]]), np.array([mu_bar]))
    return "".join("x" if f else "." for f in got[0])


def test_a_run_is_suspect_from_seven_days_when_sales_are_brisk():
    assert flagged("3000000400000005", 2.0) == "........xxxxxxx."  # ln(100)/2 rounds up to 3, so 7 days: six are not enough


def test_a_slow_seller_needs_a_longer_run():
    # ln(100) / 0.3 = 15.35, so 16 days
    assert flagged("1" + "0" * 15 + "1" + "0" * 16, 0.3) == "." * 17 + "x" * 16
    assert flagged("1" + "0" * 16, 0.288) == "." + "x" * 16  # ln(100) / 0.288 = 15.99


def test_an_unlisted_day_ends_a_run():
    assert flagged("0000-0000", 2.0) == "." * 9
    assert flagged("0000000-0", 2.0) == "xxxxxxx.."


def test_no_sale_at_all_flags_nothing():
    assert flagged("0" * 40, 0.0) == "." * 40


def test_mean_sales_count_listed_days_only():
    sales, listed = np.array([[4, 0, 9, 2]]), np.array([[True, True, False, True]])
    assert rules.mean_listed(sales, listed).tolist() == [2.0]
    assert rules.mean_listed(sales, np.zeros((1, 4), dtype=bool)).tolist() == [0.0]


# ---------------------------------------------------------------- P12: the regular price, 26 weeks back
def reference(prices):
    return rules.reference_price(np.array([prices]))[0].tolist()


def test_a_promotion_does_not_move_the_reference():
    p = [300] * 5 + [240, 240] + [300] * 5
    assert reference(p) == [300] * 12


def test_a_lasting_change_takes_over_after_thirteen_weeks():
    """In week 40 + n the 26 weeks behind hold n new and 26 - n old prices. At 13 each the later price wins."""
    got = reference([300] * 40 + [330] * 30)
    assert got[40:53] == [300] * 13
    assert got[53:] == [330] * 17


def test_only_earlier_weeks_count_and_a_first_week_is_its_own_reference():
    assert reference([250, 300, 300, 300, 200]) == [250, 250, 300, 300, 300]


def test_weeks_without_a_price_are_skipped():
    assert reference([0, 0, 250, 0, 300, 0]) == [0, 0, 250, 250, 250, 300]


def test_the_window_is_twenty_six_weeks():
    p = [100] * 14 + [200] * 12 + [300]
    assert reference(p)[26] == 100      # 14 of the 26 weeks behind
    assert reference(p + [300])[27] == 100
    assert reference(p + [300] * 3)[29] == 200  # by then 11 weeks at 100, 12 at 200 and 3 at 300 are behind


# ---------------------------------------------------------------- relative prices in hundredths (E5, E6)
def test_a_relative_price_is_in_whole_hundredths_a_half_up():
    """floor((200 p + P) / (2 P)): 2.69 against 2.99 is 0.90, a ten-point markdown (prof-or, event 2812)."""
    got = rules.hundredths(np.array([269, 299, 1, 201, 199]), np.array([299, 299, 200, 200, 200]))
    assert got.tolist() == [90, 100, 1, 101, 100]  # 0.8997, 1, 0.005, 1.005 and 0.995: halves go up
    for p in range(1, 400, 7):
        assert rules.hundredths(np.array([p]), np.array([199]))[0] == math.floor(Fraction(100 * p, 199) + Fraction(1, 2))


def test_only_prices_from_050_to_120_of_the_reference_enter_a_fit():
    """At 2.99 that is 1.49 to 3.60 (the lead's reading of event 2820, point 2)."""
    cents = np.array([[148, 149, 299, 360, 361, 0]])
    assert rules.chargeable(cents, np.full((1, 6), 299)).tolist() == [[False, True, True, True, False, False]]
    assert not rules.chargeable(np.array([0]), np.array([0]))[0]


def test_price_bounds_are_charged_ratios_with_one_day_in_a_hundred_beyond():
    """P19: the smallest value that at least 1% of the days lie at or below; P20 likewise from above (event 2812)."""
    days = [70] * 9 + [80] * 1 + [100] * 985 + [110] * 5
    assert rules.price_bounds(np.array(days)) == (80, 100)  # of 1000: 9 at 70 are not enough, 10 at or below 80 are
    assert rules.price_bounds(np.array(days + [110] * 6)) == (100, 110)  # of 1006: 10 are no longer 1%, 11 at 110 are
    assert rules.price_bounds(np.array([70] * 1 + [100] * 100)) == (100, 100)            # 1 of 101 is less than 1%
    assert rules.price_bounds(np.array([70] * 1 + [100] * 99)) == (70, 100)              # 1 of 100 is 1%


@pytest.mark.parametrize("bounds,want", [
    ((90, 100), (4, 5)),    # 0.90 and list
    ((91, 109), (5, 5)),    # a level just outside is not allowed for being close
    ((50, 120), (0, 7)), ((33, 140), (0, 7)),
    ((100, 100), (5, 5)), ((103, 110), (5, 6))])  # list is always allowed (section 6)
def test_allowed_levels_are_the_grid_inside_the_bounds_and_list(bounds, want):
    assert rules.price_range(*bounds) == want


def off(prices):
    cents = np.array([prices])
    lasting, other = rules.off_reference(cents, rules.reference_price(cents))
    return "".join("L" if a else "o" if b else "." for a, b in zip(lasting[0], other[0], strict=True))


def test_days_off_the_reference_split_into_lasting_changes_and_the_rest():
    """E1: a run of weeks at one price that ends because that price has become the reference price is a lasting change."""
    assert off([300] * 20 + [240] * 2 + [300] * 5) == "." * 20 + "oo" + "." * 5     # a promotion
    assert off([300] * 26 + [330] * 20) == "." * 26 + "L" * 13 + "." * 7            # a clean change: 13 weeks
    assert off([300] * 26 + [330] * 14) == "." * 26 + "L" * 13 + "."                # one week as the reference is enough
    assert off([300] * 26 + [330] * 8) == "." * 26 + "o" * 8                        # cut off before it became the reference
    assert off([300] * 26 + [330] * 5 + [280] * 20) == "." * 26 + "o" * 5 + "L" * 11 + "." * 9
    assert off([300] * 26 + [0] * 3 + [300]) == "." * 30                            # weeks without a price are not off it
    assert off([240] + [300] * 26 + [240]) == ".L" + "." * 25 + "o"                 # the first week says nothing on the last


# ---------------------------------------------------------------- P37: classes by rank of a hash
def test_fifty_items_split_fifteen_fifteen_twenty_by_hash_rank():
    items = [f"I{i}" for i in range(50)]
    ranked = sorted(items, key=lambda x: hashlib.sha256(f"prereg-v1|shelf|{x}".encode()).hexdigest())
    got = dict(zip(items, rules.shelf_classes(items), strict=True))
    assert [got[x] for x in ranked] == ["short"] * 15 + ["medium"] * 15 + ["non_perishable"] * 20


def test_class_does_not_depend_on_the_order_given():
    items = [f"I{i}" for i in range(13)]
    a = dict(zip(items, rules.shelf_classes(items), strict=True))
    b = dict(zip(items[::-1], rules.shelf_classes(items[::-1]), strict=True))
    assert a == b and sorted(a.values()).count("short") == 4  # 0.3 x 13 = 3.9


@pytest.mark.parametrize("n,want", [(50, (15, 15, 20)), (15, (5, 4, 6)), (5, (2, 1, 2)), (1, (0, 1, 0)), (8, (2, 3, 3))])
def test_a_half_place_rounds_up(n, want):
    """floor(0.3 N + 0.5) short, up to place floor(0.6 N + 0.5) medium (prof-or, event 2812): 4.5 places are 5,
    and 2.4 are 2."""
    got = rules.shelf_classes([f"I{i}" for i in range(n)])
    assert tuple(got.count(c) for c in ("short", "medium", "non_perishable")) == want


# ---------------------------------------------------------------- 5.2 steps 1 to 3
BAND = [0.25, 0.45]


@pytest.mark.parametrize("beta,s,source,b_hat,margin", [
    (-3.0, 0.2, "data", 3.0, Fraction(1, 3)), (-3.0, 0.6, "weak", 3.0, Fraction(1, 3)),
    (-1.0, 0.1, "edge_inelastic", 1 / 0.45, Fraction(45, 100)), (-9.0, 0.1, "edge_elastic", 4.0, Fraction(25, 100)),
    (0.4, 0.1, "wrong_sign", 1 / 0.45, Fraction(45, 100))])
def test_source_elasticity_and_cost_of_a_sku(beta, s, source, b_hat, margin):
    got = rules.source_of(beta, s, BAND)
    assert got["source"] == source
    assert got["b_hat"] == pytest.approx(b_hat, rel=1e-12)
    for cents in (100, 110, 210, 299, 333, 1999):
        exact = Fraction(cents) * (1 - margin)
        assert rules.unit_cost_cents(cents, got, BAND) == math.floor(exact + Fraction(1, 2))  # a half cent up


def test_a_tie_at_half_a_cent_goes_up():
    edge = rules.source_of(-1.0, 0.1, BAND)          # cost is 0.55 of list
    assert rules.unit_cost_cents(110, edge, BAND) == 61   # 60.5
    assert rules.unit_cost_cents(130, edge, BAND) == 72   # 71.5


def test_standard_error_and_loading_come_from_the_covariance_by_the_delta_method():
    beta, beta_d, v, v_d, cov = np.array([-2.0, 1.0]), -4.0, np.array([0.04, 0.09]), 0.16, np.array([0.02, 0.03])
    s, w, floored = rules.delta(beta, v, beta_d, v_d, cov)
    assert s.tolist() == pytest.approx([0.1, 0.3])       # sd / |beta|
    assert w[0] == pytest.approx(0.02 / (0.2 * 0.4))     # both negative: the plain correlation
    assert w[1] == 0 and floored == 1                    # ln|beta| falls as beta rises when beta < 0, so opposite signs flip it


# ---------------------------------------------------------------- 5.2 step 4: the draw
def test_truncated_mass_at_the_precision_limit_is_the_specs_46_percent():
    assert rules.truncated_mass(np.array([0.5, 0.0]), LIMIT).tolist() == pytest.approx([2 * norm.cdf(-LIMIT / 0.5), 0.0])
    assert round(float(rules.truncated_mass(np.array([0.5]), LIMIT)[0]), 2) == 0.46


def test_draw_is_the_truncated_normal_at_the_shared_score():
    s, w = np.array([0.2, 0.5, 0.0]), np.array([0.6, 0.0, 0.9])
    z, e = np.array([1.1, 1.1, -0.7]), np.array([-0.4, 0.3, 2.0])
    score = w * z + np.sqrt(1 - w**2) * e
    with np.errstate(divide="ignore", invalid="ignore"):
        lo, hi = norm.cdf(-LIMIT / s), norm.cdf(LIMIT / s)
        want = s * norm.ppf(lo + norm.cdf(score) * (hi - lo))
    got = rules.log_ratio(s, w, z, e, LIMIT)
    assert got[:2].tolist() == pytest.approx(want[:2].tolist(), rel=1e-9)
    assert got[2] == 0.0


def test_draw_stays_inside_the_limit_and_keeps_its_order_at_any_precision():
    z = np.array([-40.0, -9.0, -7.0, -1.0, 0.0, 1.0, 7.0, 9.0, 40.0])
    for s in (1e-4, 1e-2, 0.1, 0.5, 5.0):
        got = rules.log_ratio(np.full(9, s), np.zeros(9), np.zeros(9), z, LIMIT)
        assert np.all(np.abs(got) < LIMIT) and np.all(np.diff(got) >= 0) and got[4] == pytest.approx(0, abs=1e-12)
        assert np.all(np.diff(got[2:7]) > 0)
    assert rules.log_ratio(np.array([1e-4]), np.zeros(1), np.zeros(1), np.array([1.5]), LIMIT)[0] == pytest.approx(1.5e-4, rel=1e-9)


# ---------------------------------------------------------------- protocol 8.2
def test_envelope_takes_the_widest_of_three_in_each_direction_and_the_median_over_skus():
    s = np.array([0.1, 0.1, 0.4])
    alternatives = np.array([[0.05, 0.5, -0.1], [-0.3, 0.0, 0.2], [0.0, -np.inf, 0.0]])  # one row per other estimate
    got = rules.envelope(s, alternatives)
    assert got["up"]["each"] == pytest.approx([0.196, 0.5, 0.784])
    assert got["down"]["each"] == pytest.approx([0.3, math.inf, 0.784])
    assert got["up"]["median"] == pytest.approx(0.5) and got["down"]["median"] == pytest.approx(0.784)
    assert got["up"]["p80"] == pytest.approx(np.quantile([0.196, 0.5, 0.784], 0.8)) and got["up"]["max"] == pytest.approx(0.784)
    assert (got["up"]["set_by"], got["down"]["set_by"]) == ([0, 1, 0], [2, 3, 0])  # the row that is widest, 1.96 s being row 0


def test_of_equal_widths_the_first_part_is_named():
    """Two alternatives of the wrong sign both lie infinitely far below."""
    got = rules.envelope(np.array([0.1]), np.array([[-np.inf], [np.nan], [-np.inf]]))
    assert got["down"]["each"] == [math.inf] and (got["up"]["set_by"], got["down"]["set_by"]) == ([0], [1])


def test_an_alternative_that_does_not_exist_is_left_out():
    """nan marks an item with no own-item estimate, its price never having left the reference (prof-stats, event 2813)."""
    got = rules.envelope(np.array([0.1, 0.1]), np.array([[np.nan, 0.5], [-0.3, 0.0]]))
    assert got["up"]["each"] == pytest.approx([0.196, 0.5]) and got["down"]["each"] == pytest.approx([0.3, 0.196])
    assert (got["up"]["set_by"], got["down"]["set_by"]) == ([0, 1], [2, 0])


def test_an_envelope_over_nothing_has_no_end():
    got = rules.envelope(np.array([]), np.empty((2, 0)))
    assert got["up"] == got["down"] == {"median": None, "p80": None, "max": None, "each": [], "set_by": []}


def test_ratio_of_a_wrong_signed_alternative_is_infinitely_far_below():
    got = rules.log_ratio_to(np.array([-4.0, 1.0, -1.0]), np.array([-2.0, -2.0, -2.0]))
    assert got.tolist() == [math.log(2), -math.inf, -math.log(2)]
    assert np.isnan(rules.log_ratio_to(np.array([np.nan]), np.array([-2.0]))).all()  # no such estimate is not a wrong sign
