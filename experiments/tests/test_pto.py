"""`pto` (T3.2; protocol 4.9, D-0252), written before the arm.

The forecast is checked on constructed data whose answer is known in closed form, against scipy's
likelihood, and on a long simulated history with known parameters. The plan is checked against the
simulator's own day, the newsvendor quantile, markdowns solved by enumeration, and the exact DP on
development cases. How good the plan and the forecast are is experiments/pto_check.py's to say, in
registered runs. The no-peek test is T2.2's. Tests may read true parameters; the arm may not."""
import json
import math

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st
from scipy.stats import nbinom
from test_evaluate import call, lines
from test_no_peek import _same_up_to, future_perturbed

from experiments import pto_check, refmodel
from experiments.evaluate import load_arm
from experiments.pto_check import EVENT, SNAP, WEEK, known_world
from storegym import assign

pto = load_arm("pto")                       # refuses a source that breaks env_spec 14.5's static check
LIST = 5


# ------------------------------------------------------------------- the censored estimate, known answers
def fit_level(y, cens, k=1.0):
    """The arm's fit with one level, no price move and an almost flat prior: exp(level) is the mean."""
    y = np.asarray(y, dtype=float)
    X = np.zeros((len(y), 2))
    X[:, 0] = 1.0                                                   # column 1 is the (unused) price column
    theta, prec = pto.fit(X, slice(1, 2), y, np.asarray(cens, bool), np.full(len(y), k), np.zeros(2),
                          np.array([1e-9, 1.0]), np.zeros(2))
    return math.exp(theta[0]), prec


SALES = [0, 3, 5, 2, 9, 4, 1, 6]
SOLD_OUT = [0, 0, 1, 0, 1, 1, 0, 0]


def test_a_sold_out_day_counts_as_demand_of_at_least_its_sales():
    """At k = 1 demand is geometric, P(D >= s) = q^s with q = lam / (1 + lam), so the likelihood is
    q^(all sales) (1 - q)^(open days), and its maximum is lam = total sales / days that did not sell out:
    30 / 5 = 6. Ignoring the flag gives the mean of sales, 30 / 8; dropping the days gives 12 / 5."""
    assert fit_level(SALES, SOLD_OUT)[0] == pytest.approx(6.0, abs=1e-3)
    assert fit_level(SALES, np.zeros(8))[0] == pytest.approx(30 / 8, abs=1e-3)


def test_a_day_that_opened_empty_says_nothing():
    """env_spec 10: sales 0 and flagged sold out. P(D >= 0) = 1."""
    assert fit_level(SALES + [0] * 20, SOLD_OUT + [1] * 20)[0] == pytest.approx(6.0, abs=1e-3)


def test_the_posterior_precision_is_the_information_in_the_days():
    """n open days at mean lam and size k carry n lam k / (k + lam) on the log mean."""
    lam, prec = fit_level([4.0] * 10, np.zeros(10), k=3.0)
    assert lam == pytest.approx(4.0, abs=1e-3) and prec[0, 0] == pytest.approx(10 * 4 * 3 / 7, rel=1e-3)


def test_the_fit_maximises_scipys_penalised_likelihood_with_the_lift_cap():
    """Two SKUs, a shared weekday-like column, prices down to half of list, where 5.1's cap of 8 binds
    for one of them: no small move of any coefficient raises log prior + log likelihood."""
    rng = np.random.default_rng(3)
    n, sku = 240, np.arange(240) % 2
    z = np.log(rng.choice([0.5, 0.7, 0.9, 1.0, 1.1], n))
    X = np.zeros((n, 5))
    X[np.arange(n), sku], X[np.arange(n), 2 + sku], X[:, 4] = 1.0, z, rng.integers(0, 2, n)
    truth, k = np.array([0.5, 1.5, -2.0, -5.0, 0.4]), np.array([1.5, 4.0])[sku]

    def log_mean(th):
        return th[sku] + np.minimum(th[2 + sku] * z, math.log(8)) + th[4] * X[:, 4]

    d = nbinom.rvs(k, k / (k + np.exp(log_mean(truth))), random_state=rng)
    stock = rng.integers(0, 25, n)
    y, cens = np.minimum(d, stock).astype(float), d >= stock
    mean, prec = np.array([0, 0, -2.5, -4.0, 0]), np.array([0.25, 0.25, 4.0, 2.0, 10.0])

    def objective(th):
        p = k / (k + np.exp(log_mean(th)))
        ll = np.where(cens, nbinom.logsf(y - 1, k, p), nbinom.logpmf(y, k, p))
        return ll.sum() - 0.5 * (prec * (th - mean) ** 2).sum()

    theta, _ = pto.fit(X, slice(2, 4), y, cens, k, mean, prec, mean.copy())
    best = objective(theta)
    for i in range(5):
        for step in (-0.01, 0.01):
            assert objective(theta + step * np.eye(5)[i]) < best, (i, step)
    assert (theta[3] * math.log(0.5)) > math.log(8), "the cap must bind for this to test it"


# ------------------------------------------------------------------- recovery from a long history
def long_history(t, seed=0):
    """The arm's forecast after `t` days of random prices and lean random orders in the simulator."""
    world, level, r = known_world(t)
    env, rng = K.env_for(world), np.random.default_rng(seed)
    obs, _ = env.reset(seed=seed)
    f = pto.Forecast(seed=0)
    mean = np.exp(level)
    for _ in range(t):
        f.record(obs)
        ip = obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)
        target = rng.uniform(0.5, 3.5, 8) * mean
        obs, *_ = env.step({"price": rng.integers(2, 8, 8),
                            "order": np.clip(np.ceil(target - ip), 0, 64).astype(int)})
    f.record(obs)
    f.update(obs)
    return f, level, r, obs


def test_the_estimator_converges_and_its_errors_match_its_stated_uncertainty_on_3000_days():
    """One history of 3,000 days, more than a third of them sold out: far more than the 28 to 208 days the arm decides
    on, so this says nothing of its accuracy in an episode (pto_check's forecast section grades that). Tolerances:
    the log mean on every weekday, the elasticities and the SNAP and event effects within 0.15 (relative, for
    elasticities) and within 4 of their own posterior sds, so the stated uncertainty is honest too; and most of the
    weight on k within a factor of 2."""
    f, level, r, _ = long_history(3000)
    assert f.cens.mean() > 1 / 3
    n, th, cov = 8, f.theta[0], np.linalg.inv(f.precision[0])
    own, week = np.eye(len(th))[:n], np.eye(len(th))[3 * n:3 * n + 7]
    beta = -(4 / 1.2) * r
    rows = np.vstack([(own[:, None] + week[None]).reshape(7 * n, -1), np.eye(len(th))[2 * n:3 * n] / beta[:, None],
                      np.eye(len(th))[3 * n + 7:3 * n + 9]])
    truth = np.r_[(level[:, None] + WEEK).ravel(), np.ones(n), SNAP, EVENT]
    error, sd = rows @ th - truth, np.sqrt(np.einsum("ij,jk,ik->i", rows, cov, rows))
    assert np.abs(error).max() < 0.15 and np.abs(error / sd).max() < 4, (error, error / sd)
    k, grid = np.array([1.0, 1.0, 4.0, 4.0] * 2), np.array(pto.PARAMS["k_grid"])
    near = (grid >= k[:, None] / 2) & (grid <= 2 * k[:, None])
    assert (f.weights * near).sum(axis=1).min() > 0.5


def test_ignoring_the_flag_underestimates_demand_on_the_same_history():
    f, level, _, obs = long_history(400)
    censored = f.theta[0][:8] + f.theta[0][24:31].mean()
    f.cens[:] = False
    f.update(obs)
    naive = f.theta[0][:8] + f.theta[0][24:31].mean()
    truth = level + WEEK.mean()
    assert (naive < censored - 0.1).all()
    assert np.abs(censored - truth).max() < np.abs(naive - truth).min()


# --------------------------------------------------------------------------- the plan's day
def strata(m):
    return (np.arange(m) + 0.5) / m


def demand(lams, k, days, m=2000, seed=0):
    """(days, prices, m) demand at known means: stratified uniforms, shuffled per day, shared by prices."""
    rng = np.random.default_rng(seed)
    u = np.stack([rng.permutation(strata(m)) for _ in range(days)])
    lams = np.asarray(lams, dtype=float)
    return nbinom.ppf(u[:, None, :], k, k / (k + lams[None, :, None])).astype(np.float32)


def one_sku(**kw):
    s = {"price": np.array([4.0]), "today": np.array([0]), "cost": 2.8, "holding": 0.0, "fee": 0.0,
         "disposal": 0.0, "pack": 1, "cap": 500, "q_max": 64, "L": 1, "S": 0, "horizon": 15, "spread": 0, "hold": 1,
         "on_hand": np.zeros(61), "pipeline": np.zeros(12)}
    return pto.Sku(**{**s, **kw})


@pytest.mark.parametrize("markdown", [False, True])
@pytest.mark.parametrize("disposal_rate", [0.0, 0.1])
def test_the_plans_day_is_the_simulators_day(disposal_rate, markdown):
    """One scenario that is the episode's own demand at every price: the plan's simulated profit of a reorder
    policy on the outdating-adjusted position, with and without the markdown rule, equals the simulator's profit of
    the same policy played from the observed ages, SKU by SKU, to the cent. Lead times 1 to 4, shelf lives 0 to 8."""
    T = 14
    world = K.make_world(n=6, t=T, w=8, h=8, f=4, disposal_rate=disposal_rate,
                         sku={"price_range": [[0, 7]] * 6})
    env = K.env_for(world)
    obs, _ = env.reset(seed=5)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv).astype(np.float32)
    rng = np.random.default_rng(1)
    first, base = rng.integers(0, 8, 6), rng.integers(0, 8, 6)
    q0 = rng.integers(0, 3, 6)
    level, gap = rng.uniform(2, 30, (T, 6)), rng.uniform(0, 10, 6)
    want = []
    for i in range(6):
        s = one_sku(price=refmodel.cents(obs["list_price"])[i] / 100.0, today=np.arange(8), cost=obs["unit_cost"][i],
                    holding=0.25 * obs["unit_cost"][i] / 365, fee=0.25, disposal=disposal_rate,
                    pack=int(obs["case_pack"][i]), cap=int(obs["capacity"][i]), q_max=world["q_max"],
                    L=int(obs["lead_time"][i]), S=int(obs["shelf_life"][i]), horizon=T,
                    on_hand=obs["on_hand"][i], pipeline=obs["pipeline"][i])
        room = (s.cap - obs["on_hand"][i].sum() - obs["pipeline"][i].sum()) // s.pack
        q0[i] = min(q0[i], room)
        want.append(pto.simulate(s, D[:, i, :, None], level[:, i:i + 1], gap[i:i + 1], base[i:i + 1],
                                 markdown, first[i:i + 1], q0[i:i + 1])[0])
    lead, pack, S = (obs[key].astype(int) for key in ("lead_time", "case_pack", "shelf_life"))
    mean = D[:, np.arange(6), base]                                 # the one scenario's demand at the base price
    total, share = D.sum(axis=0), D.sum(axis=2) / D.sum(axis=(0, 2))
    marked = 0
    for t in range(T):
        ip = obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)
        for i in range(6):                                          # less the units due before an order placed today
            lost = [obs["on_hand"][i, S[i] - 1 - n:].sum() - mean[t:t + n + 1, i].sum()       # lands, beyond the
                    for n in range(min(lead[i], S[i]))]                                       # expected demand
            ip[i] -= max([0, *lost])
        q = np.where(ip < level[t], np.ceil((level[t] + gap - ip) / pack), 0)
        q = np.minimum(q, (obs["capacity"] - obs["on_hand"].sum(axis=1) - obs["pipeline"].sum(axis=1)) // pack)
        q = np.where(t <= T - 1 - lead, np.clip(q, 0, world["q_max"]), 0) if t else q0
        price = base.copy()
        for i in range(6 if markdown else 0):                       # the highest price that sells each age in time
            due = [obs["on_hand"][i, S[i] - 1 - n:].sum() for n in range(min(S[i], T - t))]
            clears = [all(total[i, j] * share[t:t + n + 1, i].sum() >= u - 1e-3 for n, u in enumerate(due))
                      for j in range(base[i] + 1)]
            price[i] = max(np.flatnonzero(clears), default=0)
        marked += (price < base).sum()
        obs, *_ = env.step({"price": price if t else first, "order": q.astype(int)})
    rec = env.episode_record()
    assert (marked > 0) == markdown, "the rule must act"
    got = rec["revenue"] - sum(rec[c] for c in ("cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost"))
    assert rec["spoiled"].sum() > 0 and rec["lost"].sum() > 0, "the episode must exercise both"
    assert got.sum(axis=0) == pytest.approx(want, abs=0.01)


def test_stock_left_at_the_horizon_is_worth_its_cost_unless_it_spoils():
    """By hand. Demand 1 a day, price 4, cost 2.8, shelf life 3, lead time 1, horizon 4, so two run-out days.
    The one order that may still land inside the horizon, placed on day 2, brings 5 units on day 3: one earns
    its margin on day 3, two sell in the run-out and are worth their cost, two are written off on day 5:
    1.2 - 2 x 2.8. An order wanted on day 3 would land after the horizon and is not placed."""
    level = np.array([[-99.0], [-99.0], [1.0], [50.0]])
    value = pto.simulate(one_sku(S=3, horizon=4), np.ones((6, 1, 1), np.float32), level, np.array([4.0]),
                         np.array([0]), False, np.array([0]), np.array([0]))
    assert value[0] == pytest.approx(1.2 - 2 * 2.8, abs=1e-5)


def test_the_plans_value_is_the_mean_over_its_horizon_ends():
    """One path weighted by the share of ends that count each amount gives the mean of the values computed one end at
    a time, for six policies with fees, holding, disposal and write-offs."""
    S, L, D = 4, 2, demand([1.5, 1.0], 1.0, 12, m=64)
    rng = np.random.default_rng(4)
    level, gap = rng.uniform(1, 8, (12, 6)), rng.uniform(0, 6, 6)
    args = np.array([0, 1] * 3), False, np.array([1, 0] * 3), np.array([0, 0, 1, 1, 2, 2])

    def value(horizon, spread):
        s = one_sku(price=np.array([4.0, 4.8]), today=np.arange(2), fee=0.25, holding=0.02, disposal=0.1, pack=3, L=L,
                    S=S, horizon=horizon, spread=spread, on_hand=np.r_[2.0, 0, 1, 1, np.zeros(57)],
                    pipeline=np.r_[3.0, np.zeros(11)])
        return pto.simulate(s, D, level, gap, *args)

    assert value(6, 3) == pytest.approx(np.mean([value(h, 0) for h in (6, 7, 8, 9)], axis=0), abs=1e-3)
    assert np.ptp([value(h, 0)[0] for h in (6, 7, 8, 9)]) > 0.1, "the ends must differ for this to test it"


# --------------------------------------------------------------------------- the plan, known optima
@pytest.mark.parametrize("cost,disposal", [(3.0, 0.0), (2.2, 0.0), (2.2, 0.1), (1.0, 0.0)])
@pytest.mark.parametrize("lam,k", [(3.0, 1.0), (12.0, 4.0), (30.0, 8.0)])
def test_the_newsvendor_order_is_the_critical_quantile(cost, disposal, lam, k):
    """Shelf life 1, lead time 1, list price only, an empty shelf: today's order is tomorrow's whole stock,
    and what does not sell is written off. The optimum is the smallest q with F(q) >= CR, CR =
    (p - c) / (p - c + (1 + d) c) (env_spec 7.1)."""
    cr = (4.0 - cost) / (4.0 - cost + (1 + disposal) * cost)
    s = one_sku(cost=cost, disposal=disposal, S=1, horizon=2)
    _, q = pto.plan(s, demand([lam], k, 2))
    assert q == nbinom.ppf(cr, k, k / (k + lam))


def test_the_newsvendor_order_comes_in_whole_cases_and_pays_the_fee_only_if_worth_it():
    """Pack 5 by enumeration of the expected profit of 0, 1, 2, ... cases; a fee above the best profit
    leaves the shelf empty."""
    lam, k, c = 12.0, 4.0, 2.2
    x = np.arange(400)
    pmf = nbinom.pmf(x, k, k / (k + lam))
    value = [4.0 * (pmf * np.minimum(x, 5 * n)).sum() - c * 5 * n for n in range(20)]
    assert pto.plan(one_sku(cost=c, S=1, horizon=2, pack=5, fee=0.25), demand([lam], k, 2))[1] == np.argmax(value)
    assert pto.plan(one_sku(cost=c, S=1, horizon=2, pack=5, fee=max(value) + 0.5), demand([lam], k, 2))[1] == 0


def test_the_last_day_markdown_is_the_enumerated_optimum():
    """n units on their last sellable day and constant elasticity -4 at cost 3 (list is the static optimum,
    env_spec 5.2). Leftovers are written off tonight, so the best price maximises p E[min(D(p), n)],
    which the sum over the pmf gives exactly. It falls from above list to a deep markdown as n grows."""
    mult = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2])
    price, lam, k = 4.0 * mult, 5.0 * np.minimum(mult ** -4.0, 8.0), 3.0
    x = np.arange(2000)
    pmf = nbinom.pmf(x[None, :], k, k / (k + lam[:, None]))
    D = demand(lam, k, 6)
    got, want = [], []
    for n in (1, 3, 6, 12, 25, 60):
        oh = np.zeros(61)
        oh[2] = n
        s = one_sku(price=price, today=np.arange(8), cost=3.0, S=3, horizon=4, on_hand=oh)
        got.append(pto.plan(s, D)[0])
        want.append(int(np.argmax(price * (pmf * np.minimum(x, n)).sum(axis=1))))
    assert got == want
    assert want[0] >= LIST and want[-1] <= 2, "the case must span the grid"


@pytest.mark.parametrize("x,pays_at", [(0.48, [0.7, 0.8]), (0.25, [])])
def test_a_case_that_only_a_deep_markdown_pays_for_is_ordered(x, pays_at):
    """prof-or T3.2 r1 B1. A case of 12 that lives 14 days, of which demand at list would take the share x. By
    enumeration, sold at one price for its whole life it returns more than its cost and the fee only at the prices
    `pays_at`, none within a grid step of list, the static optimum. An order never meets today's price, so the
    plan must see the later markdown to buy; where no price pays it must not buy."""
    pack, life, k, cost, fee, mult = 12, 14, 20.0, 2.6, 0.25, np.arange(5, 13) / 10
    means = x * pack / life * np.minimum(mult ** (-1 / 0.35), 8.0)
    sold = nbinom.sf(np.arange(pack)[:, None], life * k, k / (k + means)).sum(axis=0)
    assert list(mult[4 * mult * sold > cost * pack + fee]) == pays_at
    s = one_sku(price=4 * mult, today=np.arange(8), cost=cost, fee=fee, holding=0.25 * cost / 365, pack=pack, cap=24,
                S=life, horizon=1 + life, spread=life // 2)
    assert int(np.argmax((4 * mult - cost) * means)) == 5, "the static optimum is list"
    assert pto.plan(s, demand(means, k, 2 * life + life // 2, m=512))[1] == (1 if pays_at else 0)


def test_the_order_search_ends_when_neighbouring_windows_disagree(monkeypatch):
    """The screening pass sees one window of orders at a time, so two windows can each prefer the other's edge. That hung
    an episode in development, about one plan in 59,000. Here every odd window likes its top edge and every even one, a
    little more, its bottom edge: the plan is the better of the two."""
    seen = []

    def disagree(s, D, level, gap, base, clear, price, order):
        seen.append(order)
        assert len(seen) < 50, "the search does not end"
        if len(seen) == 1:
            return int(np.argmin(np.abs(order - 20))), 1.0          # a later-day policy that orders about 20
        up = len(seen) % 2 == 0
        return int(np.argmax(order) if up else np.argmin(np.where(order > 0, order, np.inf))), 2.0 if up else 3.0
    monkeypatch.setattr(pto, "search", disagree)
    s = one_sku(cost=3.0)
    _, q = pto.plan(s, demand([10.0], 2.0, 15, m=64))
    assert len(seen) == 4 and q == seen[2][seen[2] > 0].min()


@pytest.mark.parametrize("lead", [1, 2])
def test_the_yardstick_earns_the_exact_solvers_own_value(lead):
    """pto_check's exact optimum, played on 2,000 paths, against the value the DP states for it, lead time 2 included."""
    sku, act, value = pto_check.optimum((2, 2, 1.0, 2, 0.4, lead, 6, True))
    total, _ = pto_check.refdp.simulate(sku, act, np.random.default_rng(0).random((2000, sku.T)))
    assert value > 10 and abs(total.mean() - value) < 4 * total.std() / 2000**0.5


@pytest.mark.parametrize("name,case", [("d1", pto_check.DEV["d1"]), ("d4", pto_check.DEV["d4"]), ("7", pto_check.CASES[7])])
def test_told_the_true_demand_the_shipped_arm_stays_near_the_optimum_on_cases_it_was_developed_on(name, case):
    """A regression check, not evidence of quality: three development cases, steady demand, lead time 1. Case 7 is the
    erratic one (k 0.5) that D-0278's round was for; D-0275's arm earns 0.74 of the optimum on it
    (R-20261225-035026-0539cb). The whole arm, PARAMS as shipped, with the truth for a forecast, earns at least 95% of
    the exact optimum a day over days 20 to 79, on 200 demand paths."""
    row = pto_check.compare(case, {"pto": pto}, paths=200, nets=4)
    assert row["arms"]["pto"]["ratio"] > 0.95, (name, row)


# ---------------------------------- prof-or's new cases: his rules (ledger events 2385 and 2388), on development cases
def test_a_case_under_ten_cents_a_day_is_judged_by_its_gap_and_stays_out_of_the_mean():
    rows = {1: {"optimum": 1.0, "arm": 0.96}, 2: {"optimum": 0.10, "arm": 0.102}, 3: {"optimum": 0.099, "arm": 0.0895},
            4: {"optimum": 0.05, "arm": 0.0395}, 5: {"optimum": 0.0, "arm": 0.0}}
    v = pto_check.judge(rows, {"A": (1, 2, 3), "B": (4, 5)})
    assert v["cases_in_mean"] == 2 and v["mean_ratio"] == pytest.approx((0.96 + 1.02) / 2)
    assert v["passed_by_ratio"] == [1, 2] and v["passed_by_gap"] == [3, 5]
    assert v["misses"] == {4: {"gap": pytest.approx(-0.0105)}} and not v["bar_met"]
    assert v["above_1.01"] == {2: pytest.approx(1.02)}
    assert v["groups"] == {"A": {"mean_ratio": pytest.approx(0.99), "cases": 2}, "B": {"mean_ratio": None, "cases": 0}}
    assert v["total_over_total"] == pytest.approx((0.96 + 0.102 + 0.0895 + 0.0395) / 1.249)
    del rows[4]
    assert pto_check.judge(rows, {})["bar_met"]
    rows[1]["arm"] = 0.949                                          # one case under 0.95, though the mean is over 0.97
    v = pto_check.judge(rows, {})
    assert v["mean_ratio"] > 0.97 and v["misses"] == {1: {"ratio": 0.949, "gap": pytest.approx(-0.051)}} and not v["bar_met"]
    rows[1]["arm"] = None                                           # an error inside the arm: a miss, and no mean at all
    v = pto_check.judge(rows, {"A": (1, 2), "B": (3,)})
    assert v["misses"] == {1: {"error": True}} and v["mean_ratio"] is None and v["groups"]["A"]["mean_ratio"] is None
    assert v["total_over_total"] is None and not v["bar_met"]
    assert v["groups"]["B"] == {"mean_ratio": None, "cases": 0}
    assert pto_check.judge(rows, {"A": (1,), "B": (2,)})["groups"]["B"]["mean_ratio"] == pytest.approx(1.02)


def test_the_result_names_the_cases_that_were_not_solved():
    rows = {1: {"optimum": 1.0, "arm": 0.98}, 3: {"optimum": 1.0, "arm": 0.97}}
    assert pto_check.judge(rows, {})["result"] == "met on 2 of 2 cases"
    assert pto_check.judge(rows, {}, [2, 4])["result"] == "met on 2 of 4 cases; not solved: 2, 4"
    rows[1]["arm"] = 0.9
    assert pto_check.judge(rows, {}, [2])["result"] == "not met on 2 of 3 cases; not solved: 2"


def test_a_case_too_large_to_solve_loses_a_pack_at_a_time_down_to_two():
    case, asked = (3, 4, 2.0, 1, 0.35, 1, 20, True), []

    def attempt(c, fits=0):
        asked.append(c[6])
        assert c[:6] + c[7:] == case[:6] + case[7:]                 # nothing else changes
        return {"solved": c[6]} if c[6] <= fits else "out of memory"
    assert pto_check.fitted(case, attempt) == (None, None, dict.fromkeys((20, 16, 12, 8), "out of memory"))
    assert asked == [20, 16, 12, 8]
    now, got, tried = pto_check.fitted(case, lambda c: attempt(c, 12))
    assert now[6] == 12 and got == {"solved": 12} and list(tried) == [20, 16]
    assert pto_check.fitted(case, lambda c: attempt(c, 20)) == (case, {"solved": 20}, {})


def test_a_solve_over_its_time_is_stopped():
    assert pto_check.attempt(pto_check.DEV["d10"], np.zeros((1, pto_check.PLAN_TO)), limit=0) == "over 0 minutes"


def test_the_new_cases_refuse_any_other_arm_and_any_other_section(tmp_path, monkeypatch):
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    monkeypatch.setattr(pto_check, "FINAL", "0" * 64)
    monkeypatch.setattr(pto_check, "sec_new", lambda *a: pytest.fail("went on with another arm"))
    with pytest.raises(SystemExit, match="sha256"):
        pto_check.main(["--sections", "new"])
    with pytest.raises(SystemExit):
        pto_check.main(["--sections", "new", "full"])


def test_the_new_section_solves_everything_first_and_outlives_an_error_in_the_arm(monkeypatch):
    """One development case twice, few paths. The arm that breaks on the first one is a miss there and is still played on
    the second, where it is the shipped arm. Eight seeds each, 0 to 7."""
    out, made, shipped = [], [], pto.make

    def make(*args):
        assert [r["case"] for r in out if "value" in r] == ["one", "two"]                   # both solved before any play
        made.append(args[-1])
        if len(made) == 1:
            raise ValueError("broken")
        return shipped(*args)
    monkeypatch.setattr(pto, "make", make)
    m = pto_check.sec_new(out.append, pto, dict.fromkeys(("one", "two"), pto_check.DEV["d10"]), 0, paths=40)
    assert m["misses"]["one"] == {"error": True} and m["mean_ratio"] is None and made == [*range(8), *range(8)]
    assert "ValueError: broken" in next(r["error"] for r in out if r.get("error"))
    row = out[-1]
    assert row["case"] == "two" and 0.8 < row["ratio"] < 1.2 and row["arm"]["ever_ordered"] and "neighbours" not in row


def test_the_paths_go_to_the_seeds_in_turn_whatever_the_number_of_processes(monkeypatch):
    """A development case moved off the grid, so that both versions are played; three seeds for time. Two processes give
    what one gives, and that is what one player of the three seeds gives, path by path. The figures by seed and both
    errors follow from it."""
    monkeypatch.setattr(pto_check, "NETS", 3)
    case, runs = (*pto_check.DEV["d1"][:3], 3, *pto_check.DEV["d1"][4:]), []
    for processes in (1, 2):
        out = []
        pto_check.sec_new(out.append, pto, {"d1 at k 3": case}, 0, paths=12, processes=processes)
        for row in (out[-1], out[-1]["neighbours"]):
            assert row.pop("cpu_s") > 0
        runs.append(out[-1])
    assert runs[0] == runs[1]
    u, (sku, act, _) = np.random.default_rng(0).random((12, pto_check.PLAN_TO)), pto_check.optimum(case)
    best = pto_check.window(sku, act, u)[0]
    for row, mixed in ((runs[0], False), (runs[0]["neighbours"], True)):
        got = pto_check.window(sku, pto_check.Player(pto, case, range(3), mixed), u)[0]
        gaps = [(got - best)[n::3].mean() for n in range(3)]
        assert row["ratio"] == pytest.approx(got.mean() / best.mean()) and row["gap_by_seed"] == pytest.approx(gaps)
        assert row["ratio_by_seed"] == pytest.approx([got[n::3].mean() / best[n::3].mean() for n in range(3)])
        assert row["se_paths"] == pytest.approx((got - best).std(ddof=1) / 12**0.5)
        assert row["se_seeds"] == pytest.approx(np.std(gaps, ddof=1) / 3**0.5) and row["se_seeds"] > 0


def test_what_is_printed_beside_a_profit_is_what_happened():
    """Orders, write-offs, lost units, price and days below list of a fixed policy, against a day-by-day loop over whole
    units, oldest sold first, on four paths; lost units and prices over the days with stock. The loop's own profit is the
    section's."""
    case = (3, 4, 2.0, 1, 0.35, 2, 12, True)
    sku, u = pto_check.exact_sku(case), np.random.default_rng(5).random((4, pto_check.PLAN_TO))

    def act(t, X):
        room = X.sum(axis=1) <= 8
        return np.where(X[:, 2] > 0, 2, 5), room.astype(int), 0     # 70% of list when something is on its last day
    paths = pto_check.watched(sku, act, u)
    want, stocked = np.zeros((4, 3)), []
    for m in range(4):
        shelf, coming = [], 0                                       # days left of each unit, oldest first
        for t in range(80):
            j, q = (2 if 1 in shelf else 5), int(len(shelf) + coming <= 8)
            d = nbinom.ppf(u[m, t], 1, 1 / (1 + sku.lam[t] * sku.lift[j]))
            sold = int(min(d, len(shelf)))
            left = [x - 1 for x in shelf[sold:]]
            waste = left.count(0)
            gain = (sku.prices[j] - sku.c) * sold - sku.c * waste - sku.h * (len(left) - waste) - 0.25 * q
            if t >= 20:
                want[m] += [gain / 60, q, waste]
                stocked += [(d - sold, sku.prices[j], j < 5)] if shelf else []
            shelf, coming = [x for x in left if x] + [3] * coming, 4 * q
    np.testing.assert_allclose(paths["profit"], want[:, 0], atol=1e-9)
    lost, price, below = np.array(stocked, dtype=float).T
    seen = pto_check.means(paths)
    assert [seen[k] for k in ("profit", "orders", "units_written_off")] == pytest.approx(want.mean(axis=0).tolist())
    assert [seen[f"with_stock_{k}"] for k in ("units_lost", "mean_price", "share_below_list")
            ] == pytest.approx([lost.sum() / 4, price.mean(), below.mean()])
    assert want[:, 2].sum() > 0 and lost.sum() > 0 and seen["ever_ordered"]
    assert seen["share_of_days_with_stock"] == pytest.approx(len(price) / 240) and len(price) < 240


def draws(k, mixed=False):
    """(days, scenarios) of the arm's own sampler at list on day 0, one unit a day, told dispersion k."""
    player = pto_check.Player(pto, (3, 2, 1.0, k, 0.40, 1, 8, False), [0], mixed)
    f = player.forecast(0)
    f.record({**player.obs, "day": 0})
    f.update(player.obs)
    return f.scenarios(player.obs, 3)(0, np.array([LIST]), 3)[:, 0]


@pytest.mark.parametrize("k", [0.3, 1.0])
def test_told_the_truth_means_the_true_dispersion_even_off_the_arms_grid(k):
    """0.3 is not on the arm's grid. Its scenarios are then the true distribution's strata all the same, and PARAMS is
    untouched. 1 is on it."""
    shipped, M = dict(pto.PARAMS), pto.PARAMS["scenarios"]
    lam = math.exp(pto.LOG0 + round(-pto.LOG0 / pto.STEP) * pto.STEP)                 # the table's log mean nearest to 0
    want = nbinom.ppf((np.arange(M) + 0.5) / M, k, k / (k + lam))
    assert all(np.array_equal(np.sort(day), want) for day in draws(k))
    assert pto.PARAMS == shipped


@pytest.mark.parametrize("name,case", [("d4", pto_check.DEV["d4"]), ("7", pto_check.CASES[7])])
def test_given_the_true_dispersion_nothing_in_the_arm_reads_its_grid(name, case, monkeypatch):
    """Two development cases, the second an erratic one planned with later-day markdowns. With a grid that has nothing to
    do with them, every path's profit is the one the shipped grid gives, which holds both true values: so the plan's
    reorder levels, its test for the markdown rule and its values know the dispersion from the scenarios alone."""
    sku, u = pto_check.exact_sku(case), np.random.default_rng(3).random((10, pto_check.TO))
    shipped = pto_check.window(sku, pto_check.Player(pto, case, [0]), u)[0]
    monkeypatch.setitem(pto.PARAMS, "k_grid", (7.0,))
    assert np.array_equal(pto_check.window(sku, pto_check.Player(pto, case, [0]), u)[0], shipped)


def test_the_two_neighbours_keep_the_mean_of_one_over_k():
    grid = pto.PARAMS["k_grid"]
    w = pto_check.neighbours(3, grid)
    assert dict(zip(grid, w, strict=True)) == {**dict.fromkeys(grid, 0.0), 2.0: pytest.approx(1 / 3), 4.0: pytest.approx(2 / 3)}
    for k in (0.12, 0.3, 0.8, 1.5, 60):
        w = pto_check.neighbours(k, grid)
        assert w.sum() == pytest.approx(1) and w @ (1 / np.array(grid)) == pytest.approx(1 / k)
        lo, hi = np.flatnonzero(w)
        assert hi == lo + 1 and grid[lo] < k < grid[hi]
    assert pto_check.neighbours(2.0, grid).tolist() == [float(g == 2) for g in grid]
    with pytest.raises(AssertionError):
        pto_check.neighbours(0.05, grid)


def test_a_scenario_keeps_one_of_the_two_neighbours_throughout():
    """On the same uniforms, each scenario of the mixture at k = 3 is on all its days the one for k = 2 or the one for
    k = 4, a third and two thirds of them."""
    mixed, two, four = draws(3, mixed=True), draws(2), draws(4)
    is_two, is_four = (mixed == two).all(axis=0), (mixed == four).all(axis=0)
    assert (is_two | is_four).all() and not np.array_equal(two, four)
    assert (~is_four).mean() <= 1 / 3 + 0.01 and (~is_two).mean() <= 2 / 3 + 0.01
    assert not np.array_equal(mixed, draws(3))


# --------------------------------------------------------------------------- the whole arm
def as_policy(env, seed):
    act = pto.make(env.observation_space, env.action_space, seed)
    return lambda o, t: act(o)


def play(world, seed):
    env = K.env_for(world)
    return K.rollout(env, as_policy(env, seed), seed, world["T"])


@given(K.worlds(), st.integers(0, 2**31), st.sampled_from(["free", "constrained"]))
def test_actions_are_inside_the_space_and_never_clipped(world, seed, regime):
    """Every price is one the SKU may charge that day (env_spec 6, both regimes) and every order fits under
    capacity and Q_max, so the simulator changes nothing the plan asked for."""
    world = dict(world, pricing_regime=regime)
    env = K.env_for(world)
    ep = K.rollout(env, as_policy(env, seed), seed, world["T"])
    for a in ep.actions:
        assert env.action_space.contains({key: v.astype(np.int64) for key, v in a.items()})
    assert not ep.record["price_clipped"].any() and not ep.record["order_clipped"].any()


def test_the_horizon_and_the_calendar_are_protocol_4_9s(monkeypatch):
    """The plan looks at least book lead time plus book shelf life ahead (lead time plus 14 days for a
    non-perishable), also when the true life is shorter, and the forecast knows no event or SNAP day past the
    F days the observation shows."""
    seen, plan = [], pto.plan
    monkeypatch.setattr(pto, "plan", lambda s, D: seen.append((s.horizon, len(D))) or plan(s, D))
    world = K.with_shift(K.make_world(n=6, t=8, w=14, h=14, f=4), "f_S", 5 / 3)
    play(world, 0)
    book = np.array(world["skus"]["lead_time"]) + np.where(np.array(world["skus"]["shelf_life"]) > 0,
                                                             world["skus"]["shelf_life"], 14)
    seen = np.array(seen).reshape(8, 6, 2)
    assert (seen[..., 0] >= book).all() and (seen[..., 1] >= seen[..., 0]).all()
    obs, _ = K.env_for(K.make_world(n=1, t=3, f=4, calendar={"events": [[1, 1]] * 7, "snap": [1] * 7})).reset(seed=0)
    rows = pto.ahead(obs, 9)
    assert (rows[:4, 7:10] == 1).all() and (rows[4:, 7:10] == 0).all() and (rows[:, :7].sum(axis=1) == 1).all()


def test_estimation_error_widens_the_scenarios():
    """The same forecast on the same morning, so with the same draws, once with its coefficients held at the mode: a
    SKU's total demand over two weeks varies less, for every SKU, because an error in the level is shared by all days."""
    f, *_, obs = long_history(10)
    days, spread = 14, []
    for scale in (1.0, 1e12):
        f.precision = {g: p * scale for g, p in f.precision.items()}
        demand_of = f.scenarios(obs, days)
        spread.append([demand_of(i, np.array([LIST]), days)[:, 0].sum(axis=0).var() for i in range(8)])
    assert (np.array(spread[0]) > 1.1 * np.array(spread[1])).all(), spread


def test_the_draws_change_by_the_day_and_fill_every_stratum():
    """prof-or T3.2 r1 m5. The same morning gives the same scenarios twice; the next one gives others. At a known mean
    each day's M demands are the M mid-stratum quantiles, whatever the day's shift."""
    f, *_, obs = long_history(10)
    f.precision, M = {g: p * 1e12 for g, p in f.precision.items()}, pto.PARAMS["scenarios"]
    f.weights = np.eye(len(pto.PARAMS["k_grid"]))[[3] * 8]
    first, again = (f.scenarios(obs, 5)(7, np.array([LIST]), 5)[:, 0] for _ in range(2))
    f.y, f.rows = np.hstack([f.y, f.y[:, -1:]]), np.vstack([f.rows, f.rows[-1:]])
    other = f.scenarios(obs, 5)(7, np.array([LIST]), 5)[:, 0]
    assert (first == again).all() and (first != other).any(axis=1).all()
    assert (np.sort(first) == np.sort(other)).all() and first.shape == (5, M)
    few = pto.PARAMS["coarse"]                                      # the coarse pass sees a stratified sample too
    blocks, part = np.sort(first).reshape(5, few, -1), np.sort(first[:, :few])
    assert M > few and ((blocks[..., 0] <= part) & (part <= blocks[..., -1])).all()


def test_an_episode_repeats_exactly():
    world = K.make_world(n=5, t=20, w=14, h=14, f=7)
    assert K.episode_digest(play(world, 3)) == K.episode_digest(play(world, 3))


def test_episodes_do_not_depend_on_their_order(tmp_path):
    """Protocol 4.7, as tests/runner does for the arms it lists: the runner's real path, a new process per
    episode. Every field of the episode record is equal whatever was played before."""
    world, runs = K.make_world(n=3, t=10, w=14, h=14, f=7), []
    for tag, seeds in (("a", (0, 1, 2)), ("b", (2, 0, 1))):
        (tmp_path / tag).mkdir()
        out, rd = call(tmp_path / tag, "dev", [world], seeds, "pto")
        assert out.returncode == 0, out.stderr
        runs.append({e["eval_seed"]: e for e in lines(rd)})
    assert runs[0] == runs[1] and len({e["profit"] for e in runs[0].values()}) == 3


def test_lead_time_and_shelf_life_follow_the_stores_records():
    """env_spec 11's table: a longer lead time shows in the pipeline once an order is outstanding past the book's;
    a shorter life at the first write-off, exactly; a longer one once a cohort outlives the book's. Book values
    do not move, and a SKU whose record shows nothing keeps them."""
    base, *_ = known_world(20, sku={"shelf_life": [5] * 8})
    for factor, value, L, S in (("d_L", 3, 4, 5), ("f_S", 5 / 3, 1, 3), ("f_S", 0.5, 1, 10)):
        env = K.env_for(K.with_shift(base, factor, value))
        rec = pto.Records()
        obs, _ = env.reset(seed=1)
        rec.update(obs)
        if factor == "d_L":
            assert rec.L.max() == L, "at day 0, wherever the prehistory ordered three days ago"
        wrote = np.zeros(8, bool)
        for _ in range(20):
            obs, *_ = env.step({"price": np.full(8, LIST), "order": np.full(8, 60)})
            rec.update(obs)
            wrote |= obs["spoiled_hist"][:, -1] > 0
        assert wrote.any() and (rec.L == L).all() and (rec.S[wrote] == S).all(), (factor, wrote, rec.L, rec.S)
        assert (obs["lead_time"] == 1).all() and (obs["shelf_life"] == 5).all()


@given(K.worlds(), st.integers(0, 2**31), st.data())
def test_future_demand_parameters_do_not_reach_the_past(world, seed, data):
    """T2.2's no-peek test (tests/sim/test_no_peek.py) with pto in place of the kit's policies."""
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    factor = data.draw(st.sampled_from([math.log(50.0), -math.log(50.0)]))
    other = future_perturbed(world, t, factor)
    a, b = play(world, seed), play(other, seed)
    _same_up_to(a, b, t)
    assert not np.allclose(a.record["static_profit"], b.record["static_profit"], equal_nan=True), \
        "the perturbation must reach the simulator"


def test_true_values_the_observation_hides_do_not_move_the_actions():
    """env_spec 11: a unit-cost shift never shows in the observation, and an elasticity shift only once a
    price moves. Under the first every action is the same; under the second, the first day's are."""
    world = K.make_world(n=5, t=15, w=14, h=14, f=7)
    a = play(world, 2)
    cost, beta = play(K.with_shift(world, "s_c", 0.3), 2), play(K.with_shift(world, "s_b", 3.0), 2)
    assert K.digest(a.actions) == K.digest(cost.actions)
    assert K.digest(a.actions[0]) == K.digest(beta.actions[0])


def test_it_runs_at_the_official_shapes():
    """N = 50 at the sealed shapes, a few days: the runner's own path (protocol 5.1's summary) with the
    static check on the arm's modules."""
    from experiments.evaluate import play as run
    n, classes = 50, (["short"] * 3 + ["medium"] * 3 + ["non_perishable"] * 4) * 5
    mu = np.geomspace(0.2, 40, n)
    world = K.make_world(n=n, t=5, w=28, h=28, f=14, sku={
        "case_pack": assign.case_packs(mu, classes).tolist(), "shelf_life": assign.shelf_lives(mu, classes).tolist(),
        "lead_time": [1] * n, "price_range": [[3, 6]] * n})
    e = run("pto", json.loads(json.dumps(world)), 0, kind="smoke", run_id=None, campaign=None)["summary"]
    assert e["days_run"] == 5 and e["price_clips"] == 0 and e["order_clips"] == 0 and not e["privileged"]
