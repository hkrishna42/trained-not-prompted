"""Demand and randomness: determinism (13, item 8), paired shocks and monotonicity in price (5.1,
item 9), the lift cap (5.1, item 6), the count family (5.1), static_profit and Lerner consistency
(14.3, 5.2, item 7)."""
import itertools
import math

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)


@given(K.worlds(), SEEDS, SEEDS)
def test_same_world_seed_and_actions_give_a_bit_identical_episode(world, seed, pseed):
    """13, item 8: compared by a hash of the episode record (and of the observations and rewards),
    across fresh instances and after another episode on the same instance."""
    a = K.rollout(K.env_for(world), K.random_policy(pseed), seed, world["T"])
    env = K.env_for(world)
    K.rollout(env, K.random_policy(pseed + 1), seed + 1, world["T"])
    b = K.rollout(env, K.random_policy(pseed), seed, world["T"])
    assert K.episode_digest(a) == K.episode_digest(b)


@given(K.worlds(), K.policies(), SEEDS)
def test_demand_is_the_inverse_cdf_at_the_hindsight_shocks(world, pol, seed):
    """5.1, 8, 13, 14.4 (prof-or T2.2 r1 major 1): the hindsight bound reads the shocks, so they must
    be the shocks the arms faced. Row W+d of privileged("hindsight")["shocks"] is day d (-W..T-1).
    Day t's recorded demand is CDF^-1(U[W+t]; lambda_t(p), k, pi) at the price charged that day,
    after clipping; each prehistory day's sales in o_0 are the same at list price (8, steps 2-3)."""
    env = K.env_for(world)
    obs0, _ = env.reset(seed=seed)
    U = np.asarray(env.privileged("hindsight")["shocks"], dtype=float)
    policy, obs = K.make_policy(pol), obs0
    for t in range(world["T"]):
        obs, *_ = env.step(policy(obs, t))
    rec = env.episode_record()
    tr = K.full_truth(world)
    price = np.asarray(rec["price"], dtype=float)
    for t in range(tr.T):
        lam_t = K.lam(tr, t, price[t])
        for i in range(tr.N):
            K.assert_inverse_cdf(int(rec["demand"][t, i]), U[tr.W + t, i], lam_t[i], tr.k[i], tr.pi[i], (t, i))
    sales = np.asarray(obs0["sales_hist"], dtype=float)
    for d in range(-tr.H, 0):
        lam_d = K.lam(tr, d, tr.p_ref)
        for i in range(tr.N):
            K.assert_inverse_cdf(int(sales[i, tr.H + d]), U[tr.W + d, i], lam_d[i], tr.k[i], tr.pi[i], (d, i))


def test_demand_map_by_example_with_a_clipped_price():
    """14.4 in env_spec 1.3.2 (D-0137), a case either wrong reading fails: the requested index 0 is
    clipped to the SKU's only allowed index 5, so demand follows the list price, not the eight-fold
    capped lift at 0.50; and W = 8, so row W+t is not row t. Demand of about 20 a day separates both."""
    T = 10
    w = K.make_world(n=1, t=T, sku={"price_range": [[5, 5]], "log_base": [[3.0]] * (8 + T), "dispersion": [50.0],
                                    "elasticity": [-4.0], "list_price": [2.00], "unit_cost": [1.50]})
    env = K.env_for(w)
    env.reset(seed=3)
    U = np.asarray(env.privileged("hindsight")["shocks"], dtype=float)
    for _ in range(T):
        env.step({"price": np.array([0]), "order": np.array([0])})
    rec = env.episode_record()
    assert np.all(rec["price_index"] == 5) and np.all(rec["price_clipped"])
    tr = K.full_truth(w)
    at = {name: [K.nb_quantile(U[row(t), 0], lam_, 50.0)[0] for t in range(T)]
          for name, row, lam_ in (("right", lambda t: 8 + t, K.lam(tr, 0, tr.p_ref)[0]),
                                  ("requested price", lambda t: 8 + t, K.lam(tr, 0, np.array([1.00]))[0]),
                                  ("row t", lambda t: t, K.lam(tr, 0, tr.p_ref)[0]))}
    for t in range(T):
        K.assert_inverse_cdf(int(rec["demand"][t, 0]), U[8 + t, 0], K.lam(tr, 0, tr.p_ref)[0], 50.0, 0.0, t)
    assert at["requested price"] != at["right"] and at["row t"] != at["right"], "the case must separate them"


def test_different_seeds_give_different_shocks():
    w = K.make_world(n=4, t=20)
    a = K.rollout(K.env_for(w), K.const_policy(K.LIST), 1, 20).record["demand"]
    b = K.rollout(K.env_for(w), K.const_policy(K.LIST), 2, 20).record["demand"]
    assert not np.array_equal(a, b)


def test_world_key_selects_the_shocks():
    """13: shocks come from (world key, seed, "demand")."""
    w1 = K.make_world(n=4, t=20)
    w2 = dict(w1, world_key=w1["world_key"] + 1)
    env1, env2 = K.env_for(w1), K.env_for(w2)
    env1.reset(seed=3)
    env2.reset(seed=3)
    u1, u2 = (np.asarray(e.privileged("hindsight")["shocks"]) for e in (env1, env2))
    assert not np.array_equal(u1, u2)


@given(K.worlds(shift=False), SEEDS, SEEDS, SEEDS)
def test_shocks_do_not_depend_on_actions(world, seed, p1, p2):
    """13, item 9: the shock array is fixed at reset and depends on nothing the agent does; two
    policies on the same world and seed that charge the same price on a day face the same demand."""
    runs = []
    for pol in (K.random_policy(p1), K.random_policy(p2)):
        env = K.env_for(world)
        obs, _ = env.reset(seed=seed)
        u0 = np.asarray(env.privileged("hindsight")["shocks"]).copy()
        for t in range(world["T"]):
            if t == world["T"] - 1:  # still inside the episode, after every earlier action
                assert np.array_equal(np.asarray(env.privileged("hindsight")["shocks"]), u0)
            obs, *_ = env.step(pol(obs, t))
        rec = env.episode_record()
        runs.append((u0, np.asarray(rec["price_index"]), np.asarray(rec["demand"])))
    (ua, pa, da), (ub, pb, db) = runs
    assert np.array_equal(ua, ub)
    same = pa == pb
    assert np.array_equal(da[same], db[same])


def test_demand_is_non_increasing_in_price_for_fixed_shocks():
    """5.1, item 9: for a fixed U, demand never increases when the price rises."""
    w = K.make_world(n=5, t=15, sku={"price_range": [[0, 7]] * 5})
    for seed in (0, 1, 2):
        d = [K.rollout(K.env_for(w), K.const_policy(j), seed, 15).record["demand"] for j in range(8)]
        for j in range(7):
            assert np.all(d[j] >= d[j + 1]), (seed, j)


def test_demand_on_each_day_uses_that_days_parameters():
    """5.1: day t's demand is drawn from lambda_{i,t}. Days with log lambda = -30 have no demand; days
    with log lambda = 3 (about 20 a day) have plenty, so an off-by-one day index shows."""
    T = 12
    on = [t % 3 == 1 for t in range(T)]
    w = K.make_world(n=2, t=T, sku={"dispersion": [50.0, 50.0],  # near Poisson: sd about 5 at 20
                                    "log_base": [[0.0, 0.0]] * 8 + [[3.0, -30.0] if o else [-30.0, 3.0]
                                                                    for o in on]})
    for seed in (0, 1):
        d = K.rollout(K.env_for(w), K.const_policy(K.LIST), seed, T).record["demand"]
        assert np.all(d[on, 1] == 0) and np.all(d[[not o for o in on], 0] == 0), seed
        assert d[on, 0].mean() > 8 and d[[not o for o in on], 1].mean() > 8, seed


def _static_world(n_days=10, zero_share=0.0, **kw):
    """List prices in whole dimes, so p_ref x M is exact to the cent and no rounding tie arises."""
    b = [2.25, 2.5, 3.0, 4.0, 2.9, 5.0, 6.5]
    perishable = [3, 5, 2, 6, 0, 0, 0]
    p = [1.00, 2.40, 7.50, 13.90, 3.20, 0.60, 21.00]
    n = len(b)
    w = K.make_world(n=n, t=n_days, sku={
        "list_price": p, "unit_cost": [round(pi * (1 - 1 / bi), 2) for pi, bi in zip(p, b, strict=True)],
        "elasticity": [-bi for bi in b], "shelf_life": perishable, "price_range": [[0, 7]] * n,
        "zero_share": [zero_share] * n, "source": ["data"] * n, "draw_r": [1.0] * n}, **kw)
    return w


def _static_expected(world):
    tr = K.full_truth(world)
    out = np.full((tr.N, 8), np.nan)
    for j in range(8):
        price = np.array([K.grid_price(p, j) for p in tr.p_ref])
        tot = sum(K.mean_demand(tr, t, price) for t in range(tr.T))
        out[:, j] = (price - tr.c) * tot
    for i in range(tr.N):
        out[i, : tr.lo[i]] = np.nan
        out[i, tr.hi[i] + 1:] = np.nan
    return out


@pytest.mark.parametrize("shift", [None, ("s_b", 3.0), ("s_D", -0.5), ("s_c", 3 / 7)])
@pytest.mark.parametrize("zero_share", [0.0, 0.3])
def test_static_profit_follows_its_definition(zero_share, shift):
    """14.3, D-0100: static_profit[j] = sum_t (p_j - c) E[D_t(p_j)] at true values, with the cap and
    any shift factor; null outside [lo, hi] (the free regime's range, whatever the run's regime);
    the same in every episode on the world, whatever the arm does."""
    w = _static_world(zero_share=zero_share, pricing_regime="constrained")
    w["skus"]["price_range"] = [[0, 7], [2, 6], [5, 5], [3, 7], [0, 5], [4, 7], [1, 7]]
    if shift:
        w = K.with_shift(w, *shift)
    a = K.rollout(K.env_for(w), K.random_policy(1), 0, w["T"]).record["static_profit"]
    b = K.rollout(K.env_for(w), K.const_policy(0, 3), 5, w["T"]).record["static_profit"]
    expect = _static_expected(w)
    assert np.array_equal(np.isnan(a), np.isnan(expect))
    assert np.allclose(a, expect, rtol=1e-9, equal_nan=True)
    assert np.array_equal(a, b, equal_nan=True)


@pytest.mark.parametrize("zero_share", [0.0, 0.3])
def test_lerner_list_is_the_static_optimum_at_nominal(zero_share):
    """Item 7, 5.2, D-0099: at r = 1 and nominal values, index 5 holds static_profit's largest entry
    for every SKU whose b_hat is inside its band, under both count families."""
    w = _static_world(zero_share=zero_share)
    sp = K.rollout(K.env_for(w), K.const_policy(K.LIST), 0, w["T"]).record["static_profit"]
    assert np.all(np.nanargmax(sp, axis=1) == K.LIST), sp


def test_lift_cap_binds_below_list():
    """5.1, item 6, P25: the price response is capped at Lambda_max times demand at list. With
    |beta| = 20, the 0.50 multiplier would lift mean demand 10^6 times; capped, it is exactly 8."""
    w = _static_world(n_days=6)
    w["skus"]["elasticity"] = [-20.0] * 7
    w["skus"]["unit_cost"] = [round(0.1 * p, 2) for p in w["skus"]["list_price"]]  # whole cents (item 18)
    sp = K.rollout(K.env_for(w), K.const_policy(K.LIST), 0, 6).record["static_profit"]
    tr = K.full_truth(w)
    for j in range(5):
        price = np.array([K.grid_price(p, j) for p in tr.p_ref])
        ratio = (sp[:, j] / (price - tr.c)) / (sp[:, K.LIST] / (tr.p_ref - tr.c))
        assert np.allclose(ratio, w["lambda_max"], rtol=1e-9), (j, ratio)


def _gof(sample, lam, k, pi):
    """Chi-square goodness of fit against the (zero-inflated) negative binomial; alpha = 1e-4."""
    n = len(sample)
    edges, probs = [0], []  # bin b is [edges[b], edges[b+1]); the last bin is the tail
    acc = cum = 0.0
    x = 0
    while n * (1 - cum) >= 10:  # every closed bin and the tail keep an expected count of at least 5
        p = K.nb_pmf(x, lam, k, pi)
        acc, cum, x = acc + p, cum + p, x + 1
        if n * acc >= 5 and n * (1 - cum) >= 5:
            probs.append(acc)
            edges.append(x)
            acc = 0.0
    probs.append(1 - sum(probs))
    obs = [int(np.sum((sample >= a) & (sample < b))) for a, b in itertools.pairwise(edges)]
    obs.append(int(np.sum(sample >= edges[-1])))
    stat = sum((o - n * p) ** 2 / (n * p) for o, p in zip(obs, probs, strict=True))
    return stat, K.chi2_critical(len(probs) - 1)


@pytest.mark.parametrize("price_index", [K.LIST, 0, 7])
def test_demand_draws_follow_the_count_family_and_static_profit(price_index):
    """5.1: D = CDF^-1(U; lambda(p), k [, pi]), a negative binomial with mean lambda and size k
    (variance lambda + lambda^2/k), or zero-inflated with mean (1 - pi) lambda. Item 7, D-0100:
    static_profit matches a brute-force mean over many shock draws (demand is recorded whatever the
    stock). Constant parameters over days, so every SKU-day is one draw from one distribution."""
    T, seeds = 40, 100
    lam = [3.0, 0.7, 5.0, 12.0, 0.2]
    k = [2.0, 0.8, 3.0, 0.5, 4.0]
    pi = [0.0, 0.0, 0.3, 0.0, 0.25]
    w = K.make_world(n=5, t=T, sku={
        "log_base": [list(np.log(lam))] * (8 + T), "dispersion": k, "zero_share": pi,
        "list_price": [2.0, 4.0, 1.0, 9.0, 3.0], "unit_cost": [1.2, 2.5, 0.7, 6.0, 2.0],
        "elasticity": [-2.5, -20.0, -3.0, -4.0, -2.2], "price_range": [[0, 7]] * 5})
    tr = K.full_truth(w)
    demand = np.concatenate([K.rollout(K.env_for(w), K.const_policy(price_index), s, T).record["demand"]
                             for s in range(seeds)])
    price = np.array([K.grid_price(p, price_index) for p in tr.p_ref])
    lam_p = np.exp(tr.log_base[tr.W]) * np.minimum((price / tr.p_ref) ** tr.beta, tr.lambda_max)
    for i in range(5):
        stat, crit = _gof(demand[:, i], lam_p[i], k[i], pi[i])
        assert stat < crit, (i, stat, crit)
    sp = K.rollout(K.env_for(w), K.const_policy(K.LIST), 0, T).record["static_profit"][:, price_index]
    brute = (price - tr.c) * demand.mean(axis=0) * T
    se = np.abs(price - tr.c) * demand.std(axis=0, ddof=1) / math.sqrt(len(demand)) * T
    assert np.all(np.abs(sp - brute) <= 5 * se + 1e-9), (sp, brute, se)
