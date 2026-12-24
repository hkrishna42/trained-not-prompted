"""T3.3: the per-SKU model the reference arms plan with (experiments/refmodel.py).

The model is read from the observation and env_spec 14.4's privileged dict only. These tests compare it
with the spec's own oracles in tests/sim/simkit.py and with the simulator's record, never with itself."""
import numpy as np
import pytest
import simkit as K

from experiments import refmodel as M


def _episode(world, seed, policy):
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    priv = env.privileged("hindsight")
    ep = K.rollout(env, policy, seed, world["T"])
    return obs, priv, ep


WORLDS = {
    "kit": K.make_world(n=5, t=12),
    "zero-inflated": K.make_world(n=4, t=10, sku={"zero_share": [0.3, 0.0, 0.6, 0.1]}),
    "elasticity-shift": K.with_shift(K.make_world(n=4, t=10), "s_b", 3.0),
    "demand-shift": K.with_shift(K.make_world(n=4, t=10), "s_D", 1.0),
    "lead-shift": K.with_shift(K.make_world(n=3, t=10, w=12, h=8), "d_L", 2),
    "life-shift": K.with_shift(K.make_world(n=5, t=10), "f_S", 0.5),
    "constrained": K.make_world(n=5, t=12, pricing_regime="constrained"),
}


@pytest.mark.parametrize("name", sorted(WORLDS))
def test_hindsight_demand_equals_the_record_at_the_applied_price(name):
    """env_spec 14.4 (D-0137): the solver's map at the record's applied price gives the record's demand,
    exactly, every day and SKU, for actions that exercise the whole grid and clipping."""
    world = WORLDS[name]
    obs, priv, ep = _episode(world, 7, K.random_policy(3))
    D = M.demand_table(obs, priv)                                   # (T, N, 8)
    rec = ep.record
    t, i = np.meshgrid(np.arange(world["T"]), np.arange(world["N"]), indexing="ij")
    assert np.array_equal(D[t, i, rec["price_index"]], rec["demand"])


def test_hindsight_demand_never_rises_with_price():
    obs, priv, _ = _episode(WORLDS["kit"], 1, K.const_policy(5))
    D = M.demand_table(obs, priv)
    assert (np.diff(D, axis=2) <= 0).all()


@pytest.mark.parametrize("name", sorted(WORLDS))
def test_each_sku_reads_true_values_and_the_morning_state(name):
    """Every field against simkit's Truth (env_spec 12): true lead time, shelf life, cost and holding
    cost; the observed pack, capacity and grid prices; on-hand by age and the pipeline."""
    world = WORLDS[name]
    env = K.env_for(world)
    obs, _ = env.reset(seed=4)
    tr = K.truth(world)
    skus = M.skus(obs, env.privileged("model"), q_max=world["q_max"])
    for i, s in enumerate(skus):
        assert (s.L, s.S, s.pack, s.cap) == (tr.L[i], tr.S[i], tr.pack[i], obs["capacity"][i])
        assert np.isclose(s.c, tr.c[i]) and np.isclose(s.h, tr.h[i]) and s.K == tr.K
        assert s.prices.tolist() == [K.grid_price(tr.p_ref[i], j) for j in range(8)]
        lo, hi = K.allowed_range(tr, i)
        assert s.allowed == tuple(range(lo, hi + 1))
        assert s.hold == (tr.regime == "constrained" and not tr.perishable[i])
        if s.S:
            assert s.on_hand == tuple(obs["on_hand"][i, :s.S].astype(int))
        else:
            assert s.on_hand == (int(obs["on_hand"][i].sum()),)
        assert s.pipeline == tuple(obs["pipeline"][i, :s.L - 1].astype(int))
        assert s.prev == 5
        for t in (0, 3, world["T"] - 1):
            for j in s.allowed:
                assert np.isclose(s.mean(t, j), K.mean_demand(tr, t, np.full(tr.N, K.grid_price(tr.p_ref[i], j)))[i])


def test_saturdays_follow_the_calendar():
    """M5 wday 1 is Saturday (env_spec 6): the simulator holds a non-perishable price on every other day."""
    world = K.make_world(n=2, t=15, start_date="2013-03-01")       # a Friday
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    s = M.skus(obs, env.privileged("model"), q_max=world["q_max"])[0]
    assert [t for t in range(15) if s.saturday[t]] == [1, 8]


def test_list_only_allows_index_five_alone():
    world = WORLDS["kit"]
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    assert all(s.allowed == (5,) for s in M.skus(obs, env.privileged("model"), q_max=world["q_max"], list_only=True))


@pytest.mark.parametrize("lam,k,pi", [(0.4, 0.8, 0.0), (3.0, 2.0, 0.0), (8.0, 10.0, 0.3), (25.0, 0.5, 0.0)])
def test_pmf_and_tail_agree_with_the_inverse_cdf_map(lam, k, pi):
    """The DP's probabilities are those of section 5.1's count family, the distribution the inverse-CDF
    map induces from a uniform shock (D-0137): P(D = x) and P(D >= n) against simkit's own pmf."""
    n = 30
    pmf, ge = M.pmf_ge(lam, k, pi, n)
    want = np.array([K.nb_pmf(x, lam, k, pi) for x in range(n + 1)])
    assert np.allclose(pmf, want, rtol=1e-10, atol=1e-15)
    assert np.isclose(ge[0], 1.0) and np.allclose(ge[1:], 1.0 - np.cumsum(want)[:-1], atol=1e-12)
