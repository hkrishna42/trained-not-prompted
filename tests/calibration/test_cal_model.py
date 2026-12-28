"""The demand model of env_spec 5.1 and its fit: likelihood, derivatives, optimum, pooling and covariance.

The counts here are drawn by storegym's own inverse CDF. No test compares an estimate with the value that
generated the counts: that is the recovery run's question, and its tolerances were committed first."""
import dataclasses
import datetime as dt
import math
from itertools import product

import numpy as np
import pytest
from scipy.optimize import minimize
from scipy.stats import nbinom, poisson

from analysis.calibration import model
from analysis.calibration.model import Spec
from storegym.env import quantile, season_of


# ---------------------------------------------------------------- the 24 candidates and the shared columns
def test_candidates_are_the_24_of_the_spec():
    got = model.candidates()
    assert len(got) == len(set(got)) == 24
    assert {(c.zero_inflated, c.harmonics, c.events, c.leads) for c in got} == {
        (z, k, e, n) for z in (False, True) for k in (0, 1, 2) for e in ("event_type", "event_name") for n in (0, 3)}


CAL = {"dates": [dt.date(2011, 1, 29) + dt.timedelta(days=i) for i in range(30)],
       "events": [[] for _ in range(30)], "snap": {"CA": np.array([1] * 10 + [0] * 20), "TX": np.array([0] * 20 + [1] * 10)}}
CAL["events"][5] = [("SIM_a", "t1"), ("SIM_b", "t1")]
CAL["events"][7] = [("SIM_c", "t2")]
CAL["events"][20] = CAL["events"][22] = [("SIM_d", "t3")]


def column(spec, state, name):
    names, x = model.shared_columns(CAL["dates"], CAL["events"], CAL["snap"][state], spec)
    return x[:, names.index(name)].tolist()


def test_an_event_has_a_column_for_its_day_and_with_leads_one_for_its_run_up():
    on = lambda *days: [float(i in days) for i in range(30)]
    names = lambda spec: [n for n in model.shared_columns(CAL["dates"], CAL["events"], CAL["snap"]["CA"], spec)[0] if " t" in n or "SIM" in n]
    no_leads, by_type, by_name = Spec(False, 0, "event_type", 0), Spec(False, 0, "event_type", 3), Spec(False, 0, "event_name", 3)
    assert names(no_leads) == ["event t1", "event t2", "event t3"]
    assert names(by_type) == ["event t1", "run-up t1", "event t2", "run-up t2", "event t3", "run-up t3"]  # each right after its event
    assert column(no_leads, "CA", "event t1") == column(by_type, "CA", "event t1") == on(5)  # two events of one type count once
    assert column(by_type, "CA", "run-up t1") == on(2, 3, 4)
    assert column(by_name, "CA", "event SIM_c") == on(7) and column(by_name, "CA", "run-up SIM_c") == on(4, 5, 6)
    # a day can be an event and in the run-up of the next one
    assert column(by_type, "CA", "event t3") == on(20, 22) and column(by_type, "CA", "run-up t3") == on(17, 18, 19, 20, 21)


def test_season_snap_and_weekday_columns():
    spec = Spec(False, 2, "event_type", 0)
    names, x = model.shared_columns(CAL["dates"], CAL["events"], CAL["snap"]["TX"], spec)
    rows = [season_of(d.timetuple().tm_yday, 2) for d in CAL["dates"]]
    assert np.allclose(x[:, [names.index(n) for n in ("sin 1", "cos 1", "sin 2", "cos 2")]], rows)
    assert x[:, names.index("snap")].tolist() == CAL["snap"]["TX"].tolist()
    effects = np.zeros(len(names))
    effects[[names.index(f"weekday {d}") for d in range(6)]] = [0.1, 0.2, 0.3, -0.1, -0.2, 0.05]
    by_day = {d.weekday(): v for d, v in zip(CAL["dates"], x @ effects, strict=True)}
    assert [by_day[d] for d in range(7)] == pytest.approx([0.1, 0.2, 0.3, -0.1, -0.2, 0.05, -0.35])  # they sum to 0
    assert model.weekday_effects(names, effects).tolist() == pytest.approx([0.1, 0.2, 0.3, -0.1, -0.2, 0.05, -0.35])


# ---------------------------------------------------------------- a small department of simulated counts
def department(seed, n_items=4, n_stores=3, days=260, zero_share=0.0, promo=0.15, beta_sd=0.8, level=0.7, k=1.5):
    rng = np.random.default_rng(seed)
    item, state = np.repeat(np.arange(n_items), n_stores), np.tile(np.arange(n_stores) % 2, n_items)
    dates = [dt.date(2012, 3, 1) + dt.timedelta(days=i) for i in range(days)]
    events = [[("SIM_x", "t1")] if i % 50 == 20 else [("SIM_y", "t2")] if i % 70 == 30 else [] for i in range(days)]
    snaps = [np.array([d.day <= 10 for d in dates], dtype=int), np.array([d.day > 20 for d in dates], dtype=int)]
    spec = Spec(zero_share > 0, 1, "event_type", 0)
    named = [model.shared_columns(dates, events, s, spec) for s in snaps]
    years = (np.arange(days) - days // 2) / 365.25
    week = np.arange(days) // 7
    q = np.log(np.where(rng.random((len(item), week[-1] + 1)) < promo, rng.choice([0.9, 0.8, 0.6], (len(item), week[-1] + 1)), 1.0))[:, week]
    beta = rng.normal(-2.5, beta_sd, n_items)
    eta = (rng.normal(level, 0.5, len(item))[:, None] + 0.1 * years + 0.15 * named[0][1][:, 0]
           + np.minimum(beta[item][:, None] * q, math.log(8)))
    # every second item-store's reference price changes for good on some day, and its sales with it
    other = np.random.default_rng([seed, 1])
    change = np.where(np.arange(len(item)) % 2 == 0, other.choice([-0.2, -0.1, 0.1, 0.2], len(item)), 0.0)
    r = np.where(np.arange(days) >= other.integers(days // 4, 3 * days // 4, len(item))[:, None], change[:, None], 0.0)
    eta = eta - 1.5 * r
    y = quantile(rng.random(eta.shape), np.exp(eta), k, zero_share)
    data = model.Department(y=y, q=q, r=r, item=item, state=state, columns=named[0][0], x=[n[1] for n in named], years=years)
    return data, np.ones(y.shape, dtype=bool)


# ---------------------------------------------------------------- likelihood and derivatives
@pytest.mark.parametrize("pi", [0.0, 0.3])
def test_log_probability_is_the_simulators_distribution(pi):
    """F(x) = pi + (1 - pi) F_NB(x) (5.1): each count's probability is the step of that CDF."""
    y = np.arange(12.0)
    lam, k = 2.3, 0.8
    cdf = np.where(y >= 0, pi + (1 - pi) * nbinom.cdf(y, k, k / (k + lam)), 0)
    step = np.diff(np.concatenate([[0.0], cdf]))
    got = model.log_probability(y[None], np.full((1, 12), math.log(lam)), np.array([math.log(k)]),
                                np.array([math.log(pi / (1 - pi))]) if pi else None)
    assert np.exp(got[0]) == pytest.approx(step, rel=1e-9)


@pytest.mark.parametrize("log_k", [25.0, 34.0, 60.0])
def test_a_huge_k_gives_poisson_counts_to_the_last_digits(log_k):
    """Sales that vary no more than Poisson counts send a search to huge k. A difference of two log gamma functions of k
    is all rounding there: it is off by 4 nats a day at ln k = 34, and the search then follows the noise."""
    y = np.arange(200)
    got = model.log_probability(y[None], np.full((1, 200), math.log(50.0)), np.array([log_k]))
    assert got[0] == pytest.approx(poisson.logpmf(y, 50.0), abs=1e-6)
    data, mask = department(1, n_items=2, n_stores=2, days=60)
    p = model.Problem(data, mask, False)
    theta = p.start()
    theta[p.at["log_k"]] = log_k
    _, grad, hess = p.derivatives(theta, omega=0.7)  # nothing but the prior is left in ln k's direction
    k = p.at["log_k"]
    assert grad[k] == pytest.approx(-0.01 * log_k, abs=1e-6) and np.diag(hess)[k] == pytest.approx(-0.01, abs=1e-6)


def numeric(f, theta, h=1e-5):
    out = []
    for i in range(len(theta)):
        e = np.zeros(len(theta))
        e[i] = h
        out.append((f(theta + e) - f(theta - e)) / (2 * h))
    return np.array(out)


@pytest.mark.parametrize("zero_share", [0.0, 0.3])
@pytest.mark.parametrize("mode", ["pooled", "own", "given"])
def test_gradient_and_hessian_match_finite_differences(zero_share, mode):
    data, mask = department(1, n_items=2, n_stores=2, days=40, zero_share=zero_share)
    mask[0, 5:20] = False
    given = np.array([-2.0, -4.5]) if mode == "given" else None
    p = model.Problem(data, mask, zero_share > 0, pooled=mode == "pooled", elasticity=given)
    theta = np.random.default_rng(2).normal(0, 0.3, p.size)
    if mode != "given":
        theta[p.at["elasticity"]] = [-2.0, -4.5]
    value, grad, hess = p.derivatives(theta, omega=0.7)
    assert value == pytest.approx(p.value(theta, omega=0.7), rel=1e-12)
    assert grad == pytest.approx(numeric(lambda t: p.value(t, omega=0.7), theta), rel=1e-5, abs=1e-5)
    assert hess == pytest.approx(numeric(lambda t: p.derivatives(t, omega=0.7)[1], theta), rel=1e-4, abs=1e-4)


def test_the_price_response_has_no_cap_and_the_level_follows_the_reference_price():
    """D-0304 E5 and E1: ln lambda = level + ... + beta ln(p / p_ref) + rho ln(p_ref / p_ref at the reference date)."""
    data, mask = department(1, n_items=2, n_stores=2, days=40)
    p = model.Problem(data, mask, False)
    theta = np.zeros(p.size)
    theta[p.at["elasticity"]], theta[p.at["reference"]] = [-2.0, -12.0], -1.5
    assert p.linear(theta) == pytest.approx(np.array([-2.0, -2.0, -12.0, -12.0])[:, None] * data.q - 1.5 * data.r)
    assert (-12.0 * data.q[2:]).max() > math.log(8) and np.ptp(data.r) > 0


# ---------------------------------------------------------------- the fit
@pytest.mark.parametrize("zero_share", [0.0, 0.3])
def test_fit_is_a_maximum_no_other_search_improves(zero_share):
    data, mask = department(3, zero_share=zero_share)
    f = model.fit(data, mask, zero_share > 0)
    p = model.Problem(data, mask, zero_share > 0)
    top, grad, hess = p.derivatives(f.theta, f.omega)
    assert grad @ np.linalg.solve(-hess, grad) < 1e-8 and np.linalg.eigvalsh(-hess).min() > 0
    for seed in (0, 1):  # another method, from other starting points, at the fitted omega
        start = np.random.default_rng(seed).normal(0, 0.5, p.size)
        other = minimize(lambda t: tuple(-v for v in p.derivatives(t, f.omega)[:2]), start, jac=True, method="L-BFGS-B",
                         options={"maxiter": 3000, "ftol": 1e-13, "gtol": 1e-7})
        assert -other.fun <= top + 1e-6
        assert -other.fun == pytest.approx(top, abs=1e-3)  # and it finds the same maximum


def test_a_zero_inflated_fit_of_slow_sellers_ends_at_the_same_place_from_any_start():
    """A slow seller's zeros can be told by a small k or by a large zero share, so there could be two maxima, of which the
    fixed start finds one (D-0312's sign of error; prof-stats' review of T2.4a). These items sell one unit in 7 to 20 days."""
    data, mask = department(7, days=700, zero_share=0.3, level=-2.0)
    f, p, iterations = model.fit(data, mask, True), model.Problem(data, mask, True), set()
    for log_k, logit_pi in product((-2.0, 1.0, 5.0), (-5.0, -2.0, 0.0, 1.5)):
        start = p.start()
        start[p.at["log_k"]], start[p.at["logit_pi"]] = log_k, logit_pi
        other = model.fit(data, mask, True, start=start)
        assert other.theta == pytest.approx(f.theta, abs=1e-4) and other.omega == pytest.approx(f.omega, rel=1e-4)
        iterations.add(other.iterations)
    assert len(iterations) > 1  # the starts were used


def test_days_outside_the_mask_do_not_enter():
    data, mask = department(4)
    mask[:, 100:130] = False
    a = model.fit(data, mask, False)
    data.y[:, 100:130] = 999
    b = model.fit(data, mask, False)
    assert np.array_equal(a.theta, b.theta) and np.array_equal(a.cov, b.cov)


def right_hand_side(f):
    """sum over items of (u_i^2 + Var u_i), Var u_i with the uncertainty of the department's elasticity in it."""
    b, d = f.at["elasticity"], f.at["department"][0]
    var = np.diag(f.cov)[b] + f.cov[d, d] - 2 * f.cov[b, d]
    assert np.all(var > np.diag(f.cov)[b] - f.cov[b, d] ** 2 / f.cov[d, d])  # more than with the department's known
    return float(np.sum((f.theta[b] - f.theta[d]) ** 2 + var))


@pytest.mark.parametrize("zero_share", [0.0, 0.3])
def test_between_item_spread_solves_the_ruled_equation(zero_share):
    """n omega^2 = sum(u_i^2 + Var u_i), from the fit at that omega (event 2833)."""
    data, mask = department(5, n_items=8, zero_share=zero_share)
    f = model.fit(data, mask, zero_share > 0)
    assert right_hand_side(f) == pytest.approx(8 * f.omega**2, rel=1e-4) and 0.05 < f.omega < 5


def test_a_spread_without_a_solution_above_the_floor_is_the_floor_at_once():
    """E2: "If the equation has no solution above 0.01, omega_d is 0.01." Here the right-hand side is less than n omega^2
    at every omega, but only by 1.2% near 0. A search by that ratio would need hundreds of steps to get there."""
    data, mask = department(1141, n_items=3, n_stores=1, days=339, k=0.0736, level=-0.214, zero_share=0.05)
    f = model.fit(data, mask, False)
    assert f.omega == 0.01 and right_hand_side(f) < 3 * f.omega**2 and f.iterations < 60


def test_a_spread_whose_variances_alone_exceed_the_left_side_is_moved_up():
    """With very few sales the data can widen an item's elasticity instead of narrowing it. Then sum(Var u) alone is more
    than n omega^2, so the right-hand side is the larger one and omega is too small."""
    data, mask = department(205, n_items=3, n_stores=4, days=298, k=1.423, level=-3.826, zero_share=0.95)
    p = model.Problem(data, mask, True)
    unit = np.eye(p.size)  # as a covariance: Var u_i = 2, and sum(Var u) = 6 > 3 x 0.8^2
    assert model._spread(p, np.zeros(p.size), (unit, False), 0.8) > 0.8
    f = model.fit(data, mask, True)
    assert right_hand_side(f) == pytest.approx(3 * f.omega**2, rel=1e-3)


def test_a_wide_spread_is_found_and_the_end_of_the_search_is_no_solution(monkeypatch):
    """The ruled equation has a floor and no ceiling. Price ratios a tenth as large on the log scale make every
    elasticity, and so the spread, ten times as large. A search that ends at its own upper end has not converged."""
    data, mask = department(5, n_items=8, beta_sd=2.0)
    data.q /= 10
    f = model.fit(data, mask, False)
    assert right_hand_side(f) == pytest.approx(8 * f.omega**2, rel=1e-4) and f.omega > 12
    monkeypatch.setattr(model, "OMEGA_MAX", 5.0)
    with pytest.raises(RuntimeError, match="no convergence"):
        model.fit(data, mask, False)


def test_pooled_loading_has_the_property_the_spec_states():
    """5.2 step 4: under partial pooling the loading is (1 - lambda_i) s_d / s_i, lambda_i the item's own weight."""
    data, mask = department(6, n_items=6)
    f = model.fit(data, mask, False)
    b, d = f.at["elasticity"], f.at["department"][0]
    v, vd, c = np.diag(f.cov)[b], f.cov[d, d], f.cov[b, d]
    own = model.own_weight(f)
    assert np.all((own > 0) & (own < 1))
    # "about": exact when items are linked through the department alone; here they also share the weekday,
    # event and SNAP effects
    assert c / np.sqrt(v * vd) == pytest.approx((1 - own) * np.sqrt(vd / v), rel=0.02)


def test_an_item_whose_price_never_moves_takes_the_departments_elasticity():
    data, mask = department(7, n_items=5)
    data.q[data.item == 2] = data.r[data.item == 2] = 0.0
    f = model.fit(data, mask, False)
    b, d = f.at["elasticity"], f.at["department"][0]
    assert f.theta[b][2] == pytest.approx(f.theta[d], abs=1e-6)
    assert model.own_weight(f)[2] == pytest.approx(0, abs=1e-6)
    assert f.cov[b[2], b[2]] == pytest.approx(f.cov[d, d] + f.omega**2, rel=1e-6)
    own = model.fit(data, mask, False, pooled=False)  # its own prices say nothing: the wide prior is all there is
    assert own.theta[own.at["elasticity"]][2] == pytest.approx(0, abs=1e-6)
    assert own.cov[own.at["elasticity"][2], own.at["elasticity"][2]] == pytest.approx(100, rel=1e-6)


def test_a_given_elasticity_is_held():
    data, mask = department(8)
    beta = np.array([-1.0, -2.0, -3.0, -4.0])
    f = model.fit(data, mask, False, elasticity=beta)
    assert "elasticity" not in f.at and f.elasticity.tolist() == beta.tolist()


def test_estimates_that_do_not_exist_stay_finite():
    data, mask = department(9, k=1e6)
    data.y[0] = 0                                              # an item-store that never sold
    event = data.x[0][:, data.columns.index("event t2")] > 0
    data.y[:, event] = 0                                       # nothing sold on any day of one event
    for zero_inflated in (False, True):
        f = model.fit(data, mask, zero_inflated)
        assert np.all(np.isfinite(f.theta)) and np.all(np.diag(f.cov) > 0)
        assert f.theta[f.at["level"]][0] < -3 and f.theta[f.at["effects"]][data.columns.index("event t2")] < -3


def test_an_event_on_no_fitted_day_has_no_effect_and_is_not_a_parameter():
    data, mask = department(10)
    before = model.fit(data, mask, False)
    data.columns.append("event SIM_never")
    data.x[:] = [np.column_stack([x, np.zeros(len(x))]) for x in data.x]
    after = model.fit(data, mask, False)
    assert after.theta[after.at["effects"]][-1] == 0
    assert after.n_parameters == before.n_parameters and before.unused == [] and after.unused == ["event SIM_never"]
    data.x[0][5, -1] = 1  # one day is enough
    once = model.fit(data, mask, False)
    assert once.n_parameters == before.n_parameters + 1 and once.unused == []


def test_parameters_are_the_coefficients_estimated():
    """4 items in 3 stores: 12 levels, trends and k (and zero shares); 6 weekday, 2 seasonal, 2 event effects and
    SNAP; the reference-price term; 4 elasticities and their department's. The between-item spread is no
    coefficient (text 10b), and a term that is 0 on every fitted day is not estimated."""
    data, mask = department(11)
    assert model.fit(data, mask, False).n_parameters == 36 + 11 + 1 + 5
    assert model.fit(data, mask, True).n_parameters == 48 + 11 + 1 + 5
    assert model.fit(data, mask, False, pooled=False).n_parameters == 36 + 11 + 1 + 4
    assert model.fit(data, mask, False, elasticity=np.full(4, -2.0)).n_parameters == 36 + 11 + 1
    data.r[:] = 0
    f = model.fit(data, mask, False)
    assert f.n_parameters == 36 + 11 + 5 and f.theta[f.at["reference"]] == 0 and f.se("reference") == pytest.approx(10)
    assert f.unused == ["reference price"]


# ---------------------------------------------------------------- when a fit has converged (events 2818 and 2826)
def test_a_fit_says_how_far_the_spreads_equation_is_from_holding(monkeypatch):
    """The log of right over left side of n omega^2 = sum(u^2 + Var u), halved, over the share of the spread that the data
    leave open: what the plain step would multiply omega by. 0 at a solution; None without pooling."""
    data, mask = department(3)
    assert abs(model.fit(data, mask, False).spread_gap) < 1e-6 and model.fit(data, mask, False, pooled=False).spread_gap is None
    monkeypatch.setattr(model, "TIGHT", (5e-10, 0.05))  # stops while omega still moves
    f = model.fit(data, mask, False)
    b, d = f.at["elasticity"], f.at["department"][0]
    u, var = f.theta[b] - f.theta[d], np.diag(f.cov)[b] + f.cov[d, d] - 2 * f.cov[b, d]
    want = 0.5 * math.log((u**2).sum() / (len(b) - var.sum() / f.omega**2)) - math.log(f.omega)
    assert f.spread_gap == pytest.approx(want, rel=1e-6) and abs(want) > 1e-6


def test_a_fit_says_how_far_it_converged():
    data, mask = department(3)
    f = model.fit(data, mask, False)
    _, grad, hess = model.Problem(data, mask, False).derivatives(f.theta, f.omega)
    assert f.half_decrement == pytest.approx(0.5 * grad @ np.linalg.solve(-hess, grad), abs=1e-9)
    assert f.half_decrement < 0.01 and f.spread_moved <= 0.001


@pytest.mark.parametrize("pooled", [True, False])
def test_no_fit_is_accepted_further_from_its_end_than_the_ruled_distances(monkeypatch, pooled):
    """E2: half the squared decrement below 0.01 nats, and omega within 0.1% of its solution. The code is stricter until
    its last iteration, so here its own limits are out of reach and each iteration in turn is the last. In a pooled fit
    omega settles last, so the first limit is seen where there is none."""
    monkeypatch.setattr(model, "TIGHT", (-1.0, -1.0))
    for seed in range(12):
        data, mask = department(seed)
        for n in range(1, 100):
            monkeypatch.setattr(model, "MAX_ITERATIONS", n)
            try:
                f = model.fit(data, mask, False, pooled=pooled)
                break
            except RuntimeError:
                pass
        assert 3 < n < 99 and f.half_decrement <= 0.01 and f.spread_moved <= 0.001


@pytest.mark.parametrize("kind", [{}, {"pooled": False}, {"elasticity": np.full(4, -2.0)}])
def test_a_fit_that_does_not_converge_stops_the_run_whichever_it_is(monkeypatch, kind):
    data, mask = department(3)
    monkeypatch.setattr(model, "MAX_ITERATIONS", 2)
    with pytest.raises(RuntimeError, match="no convergence"):
        model.fit(data, mask, False, **kind)


@pytest.mark.parametrize("seed", [3, 5])
def test_sales_that_vary_like_poisson_counts_are_fitted(seed):
    """Every item-store's k is large here, so the data hardly tell one large value from another."""
    data, mask = department(seed, n_items=6, n_stores=4, days=400, k=300, level=1.5, zero_share=0.2)
    f = model.fit(data, mask, True)
    assert f.iterations < 60 and f.half_decrement < 1e-6 and np.all(f.theta[f.at["log_k"]] > 1.5)


@pytest.mark.parametrize("seed, zero_inflated, case", [
    (370, False, {"n_items": 7, "n_stores": 4, "days": 843, "k": 0.304, "level": 1.042, "zero_share": 0.7}),
    (271, True, {"n_items": 12, "n_stores": 4, "days": 680, "k": 0.045, "level": 2.171, "zero_share": 0.95}),
    (296, True, {"n_items": 6, "n_stores": 3, "days": 899, "k": 0.357, "level": 0.391, "zero_share": 0.95})])
def test_no_single_step_leaves_the_range_a_computer_can_hold(seed, zero_inflated, case):
    """Far from the maximum one step can move ln k by hundreds. The likelihood there is still a number, its derivatives
    are not, and the search could not go on."""
    assert model.fit(*department(seed, **case), zero_inflated).half_decrement < 1e-6


@pytest.mark.parametrize("zero_share, seed", [(0.0, 3), (0.2, 0), (0.6, 0)])
def test_slow_sellers_with_rare_large_days_are_fitted_well_inside_the_limit(zero_share, seed):
    """Far from the maximum the likelihood curves the wrong way in ln k or logit pi of single item-stores. That may not
    slow the other parameters, and the spread may not be moved on a fit that has not settled: a run that stops here
    stops for good (E2)."""
    data, mask = department(seed, n_items=6, n_stores=4, days=400, k=0.05, level=-1.5, zero_share=zero_share)
    assert model.fit(data, mask, zero_share > 0).iterations < 60


def test_a_spread_near_its_floor_is_reached_quickly():
    """Items that share one elasticity: the plain step creeps towards 0 by a constant factor each time. A spread at
    the floor is there because the equation's solution lies below it."""
    at_floor = 0
    for seed in range(20, 32):
        data, mask = department(seed, n_items=6, beta_sd=0.0)
        f = model.fit(data, mask, False)
        assert f.iterations < 60, seed
        if f.omega == model.OMEGA_MIN:
            at_floor += 1
            assert right_hand_side(f) <= 6 * f.omega**2 * (1 + 1e-6)
        else:
            assert right_hand_side(f) == pytest.approx(6 * f.omega**2, rel=1e-3)
    assert 0 < at_floor < 12


# ---------------------------------------------------------------- what is read off a fit
def test_the_level_at_a_date_and_list_price_is_that_of_a_fit_that_refers_to_them():
    """The reference date changes no predicted demand and no draw (text 4a), its reference price included."""
    data, mask = department(13)
    r = np.linspace(-0.3, 0.3, len(data.item))  # ln(the world's list price / the reference price at the reference date)
    level, demand, cov = model.level_at(model.fit(data, mask, False), 0.3, r)
    assert np.array_equal(level, demand)  # without zero inflation expected demand is the mean itself
    g = model.fit(dataclasses.replace(data, years=data.years - 0.3, r=data.r - r[:, None]), mask, False)
    at = g.at["level"]
    # not to the last digit: the wide prior adds 1/100 to an information of 1 / SE^2, here up to 0.4% of it
    assert np.all(np.abs(level - g.theta[at]) < 0.02 * g.se("level"))
    assert np.all(np.abs(cov - g.cov[np.ix_(at, at)]) < 0.01 * np.outer(g.se("level"), g.se("level")))


def test_a_zero_inflated_levels_uncertainty_is_that_of_expected_demand():
    """Expected demand is (1 - pi) lambda, so the standard error is that of level + ln(1 - pi) by the delta method
    (events 2871 and 2877). The derivatives are taken here numerically from that expression, written out."""
    data, mask = department(13, zero_share=0.3)
    f, r = model.fit(data, mask, True), np.linspace(-0.3, 0.3, len(data.item))
    level, demand, cov = model.level_at(f, 0.3, r)
    alpha = lambda t: t[f.at["level"]] + 0.3 * t[f.at["trend"]] + r * t[f.at["reference"][0]]
    expected = lambda t: alpha(t) + np.log(1 - 1 / (1 + np.exp(-t[f.at["logit_pi"]])))
    assert level == pytest.approx(alpha(f.theta)) and demand == pytest.approx(expected(f.theta)) and np.all(demand < level)
    slope = numeric(expected, f.theta)
    assert cov == pytest.approx(slope.T @ f.cov @ slope, rel=1e-6, abs=1e-12)


def test_the_search_for_the_spread_starts_at_1(monkeypatch):
    """A fixed start makes the answer the same if the equation has several solutions (event 2877, point 4)."""
    data, mask, tried = *department(3), []
    whole = model.Problem.derivatives
    monkeypatch.setattr(model.Problem, "derivatives", lambda self, theta, omega: (tried.append(omega), whole(self, theta, omega))[1])
    f = model.fit(data, mask, False)
    assert tried[0] == 1.0 and tried[-1] == f.omega != 1.0


@pytest.mark.parametrize("mode", ["pooled", "own", "given"])
def test_clustered_covariance_is_the_sandwich_over_item_and_price_week(mode):
    """H^-1 (J + P) H^-1 (prof-stats, point 2). Each cluster's score is taken here from the gradient of a problem
    that holds the cluster's days alone, less the prior's part."""
    data, mask = department(12, n_items=3, n_stores=2, days=84, zero_share=0.2)
    mask[1, 10:20] = False
    week, given = np.arange(84) // 7, np.array([-1.0, -2.0, -3.0]) if mode == "given" else None
    f = model.fit(data, mask, True, pooled=mode == "pooled", elasticity=given)
    omega, total = f.omega or 1.0, 0
    for i in range(3):
        for w in range(12):
            part = model.Problem(data, mask & (data.item == i)[:, None] & (week == w), True, mode == "pooled", given)
            score = part.derivatives(f.theta, omega)[1] + part.precision(omega) @ f.theta
            total = total + np.outer(score, score)
    prior = model.Problem(data, mask, True, mode == "pooled", given).precision(omega)
    assert model.clustered(data, mask, f, week) == pytest.approx(f.cov @ (total + prior) @ f.cov, rel=1e-7, abs=1e-12)
