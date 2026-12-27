"""The demand model of env_spec 5.1 and its fit: likelihood, derivatives, optimum, pooling and covariance.

The counts here are drawn by storegym's own inverse CDF. No test compares an estimate with the value that
generated the counts: that is the recovery run's question, and its tolerances were committed first."""
import dataclasses
import datetime as dt
import math

import numpy as np
import pytest
from scipy.optimize import minimize
from scipy.stats import nbinom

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


def column(spec, state, name):
    names, x = model.shared_columns(CAL["dates"], CAL["events"], CAL["snap"][state], spec)
    return x[:, names.index(name)].tolist()


def test_event_columns_cover_the_day_and_its_leads():
    on = lambda *days: [float(i in days) for i in range(30)]
    assert column(Spec(False, 0, "event_name", 0), "CA", "event SIM_a") == on(5)
    assert column(Spec(False, 0, "event_name", 3), "CA", "event SIM_c") == on(4, 5, 6, 7)
    assert column(Spec(False, 0, "event_type", 0), "CA", "event t1") == on(5)  # two events of one type count once
    assert column(Spec(False, 0, "event_type", 3), "CA", "event t1") == on(2, 3, 4, 5)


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
    y = quantile(rng.random(eta.shape), np.exp(eta), k, zero_share)
    data = model.Department(y=y, q=q, item=item, state=state, columns=named[0][0], x=[n[1] for n in named], years=years)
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
    given = np.array([-2.0, -4.5]) if mode == "given" else None  # -4.5 x ln(0.6) = 2.3: the lift cap of 8 binds
    p = model.Problem(data, mask, zero_share > 0, pooled=mode == "pooled", elasticity=given)
    theta = np.random.default_rng(2).normal(0, 0.3, p.size)
    if mode != "given":
        theta[p.at["elasticity"]] = [-2.0, -4.5]
    value, grad, hess, _ = p.derivatives(theta, omega=0.7)
    assert value == pytest.approx(p.value(theta, omega=0.7), rel=1e-12)
    assert grad == pytest.approx(numeric(lambda t: p.value(t, omega=0.7), theta), rel=1e-5, abs=1e-5)
    assert hess == pytest.approx(numeric(lambda t: p.derivatives(t, omega=0.7)[1], theta), rel=1e-4, abs=1e-4)


def test_lift_cap_is_the_minimum_rounded_off_at_its_corner():
    x = np.array([-1.0, 0.0, 1.0, 1.9, math.log(8), 2.3, 5.0, 700.0])
    value, slope = model.log_lift(x)
    exact = np.minimum(x, math.log(8))
    assert np.all(value <= exact) and np.max(exact - value) == pytest.approx(model.CORNER * math.log(2))
    assert np.abs(value - exact)[[0, 1, 2, 3, 5, 6, 7]].max() < 1e-5
    assert slope[[0, 1, 2, 3]] == pytest.approx(1, abs=1e-3) and slope[4] == 0.5 and slope[[5, 6, 7]] == pytest.approx(0, abs=1e-3)


# ---------------------------------------------------------------- the fit
def test_an_estimate_at_the_lift_cap_is_found_and_has_a_finite_standard_error():
    """Seed 3's second item meets the cap: at omega 0.8 to 0.9 the likelihood with a sharp min() has its maximum
    exactly on the corner, ln(8) / ln(0.6) = -4.07, and Newton's method stalls there (gap 20)."""
    data, mask = department(3)
    f = model.fit(data, mask, False)
    j = f.at["elasticity"][1]
    assert abs(f.theta[j] - math.log(8) / math.log(0.6)) < 0.1
    # the corner's own sharp curvature is not counted as information
    p = model.Problem(data, mask, False)
    _, _, hess, bend = p.derivatives(f.theta, f.omega)
    assert bend[j] < 0
    assert np.linalg.inv(-(hess - np.diag(bend)))[j, j] == pytest.approx(f.cov[j, j], rel=1e-9)


@pytest.mark.parametrize("zero_share", [0.0, 0.3])
def test_fit_is_a_maximum_no_other_search_improves(zero_share):
    data, mask = department(3, zero_share=zero_share)
    f = model.fit(data, mask, zero_share > 0)
    p = model.Problem(data, mask, zero_share > 0)
    top, grad, hess, _ = p.derivatives(f.theta, f.omega)
    assert grad @ np.linalg.solve(-hess, grad) < 1e-8 and np.linalg.eigvalsh(-hess).min() > 0
    for seed in (0, 1):  # another method, from other starting points, at the fitted omega
        start = np.random.default_rng(seed).normal(0, 0.5, p.size)
        other = minimize(lambda t: tuple(-v for v in p.derivatives(t, f.omega)[:2]), start, jac=True, method="L-BFGS-B",
                         options={"maxiter": 3000, "ftol": 1e-13, "gtol": 1e-7})
        assert -other.fun <= top + 1e-6
        assert -other.fun == pytest.approx(top, abs=1e-3)  # and it finds the same maximum


def test_days_outside_the_mask_do_not_enter():
    data, mask = department(4)
    mask[:, 100:130] = False
    a = model.fit(data, mask, False)
    data.y[:, 100:130] = 999
    b = model.fit(data, mask, False)
    assert np.array_equal(a.theta, b.theta) and np.array_equal(a.cov, b.cov)


def test_between_item_spread_is_the_restricted_likelihoods_fixed_point():
    """At omega's estimate the expected sum of squared item effects, estimate plus variance, is n omega^2."""
    data, mask = department(5, n_items=8)
    f = model.fit(data, mask, False)
    b, d = f.at["elasticity"], f.at["department"]
    u = f.theta[b] - f.theta[d]
    var = np.diag(f.cov)[b] + f.cov[d, d] - 2 * f.cov[b, d]
    assert float(np.sum(u**2 + var)) == pytest.approx(8 * f.omega**2, rel=1e-3)
    assert 0.05 < f.omega < 5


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
    data.q[data.item == 2] = 0.0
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
    assert after.n_parameters == before.n_parameters


def test_parameters_are_the_coefficients_estimated():
    """4 items in 3 stores: 12 levels, trends and k (and zero shares); 6 weekday, 2 seasonal, 2 event effects and
    SNAP; 4 elasticities and their department's. The between-item spread is no coefficient (prof-stats, text 10b)."""
    data, mask = department(11)
    assert model.fit(data, mask, False).n_parameters == 36 + 11 + 5
    assert model.fit(data, mask, True).n_parameters == 48 + 11 + 5
    assert model.fit(data, mask, False, pooled=False).n_parameters == 36 + 11 + 4
    assert model.fit(data, mask, False, elasticity=np.full(4, -2.0)).n_parameters == 36 + 11


# ---------------------------------------------------------------- when a fit has converged (prof-stats, text N2)
def test_a_fit_says_how_far_it_converged_and_from_which_start():
    data, mask = department(3)
    f = model.fit(data, mask, False)
    p = model.Problem(data, mask, False)
    _, grad, hess, _ = p.derivatives(f.theta, f.omega)
    assert f.half_decrement == pytest.approx(0.5 * grad @ np.linalg.solve(-hess, grad), abs=1e-9)
    assert f.half_decrement < 0.01 and f.spread_moved <= 0.001 and f.start == 0


def test_a_start_that_fails_is_followed_by_another(monkeypatch):
    data, mask = department(3)
    good = model.fit(data, mask, False)
    monkeypatch.setattr(model, "STARTS", ((900.0, 0.0, 1.0), *model.STARTS[1:]))  # exp(900 x) overflows at once
    f = model.fit(data, mask, False)
    assert f.start == 1 and f.theta == pytest.approx(good.theta, abs=1e-4)


def test_no_convergence_from_any_start_stops_the_run(monkeypatch):
    data, mask = department(3)
    monkeypatch.setattr(model, "MAX_ITERATIONS", 2)
    assert len(model.STARTS) == 4
    with pytest.raises(RuntimeError, match="4 starting points"):
        model.fit(data, mask, False)


@pytest.mark.parametrize("seed", range(20, 26))
def test_a_spread_near_its_floor_is_reached_quickly(seed):
    """Items that share one elasticity: the plain fixed point creeps towards 0 by a constant factor per step."""
    data, mask = department(seed, n_items=6, beta_sd=0.0)
    f = model.fit(data, mask, False)
    assert f.iterations < 60
    b, d = f.at["elasticity"], f.at["department"]
    var = np.diag(f.cov)[b] + f.cov[d, d] - 2 * f.cov[b, d]
    expected = math.sqrt(np.mean((f.theta[b] - f.theta[d]) ** 2 + var))
    assert f.omega == model.OMEGA_MIN and expected <= f.omega * 1.001 or expected == pytest.approx(f.omega, rel=2e-3)


# ---------------------------------------------------------------- what is read off a fit
def test_the_level_at_a_date_is_that_of_a_fit_with_that_reference_date():
    """The reference date changes no predicted demand and no draw (prof-stats, text 4a)."""
    data, mask = department(13)
    level, cov = model.level_at(model.fit(data, mask, False), 0.3)
    g = model.fit(dataclasses.replace(data, years=data.years - 0.3), mask, False)
    at = g.at["level"]
    assert level == pytest.approx(g.theta[at], abs=1e-3)
    assert cov == pytest.approx(g.cov[np.ix_(at, at)], rel=1e-2, abs=1e-5)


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
