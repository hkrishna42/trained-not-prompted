"""T3.3: the hindsight bound (experiments/refmip.py) against brute force.

- `best_sequence` replays every action sequence in the simulator: the true hindsight optimum, with no
  model. The bound must be at least it.
- `hindsight_dp` is an exact deterministic DP over the true state with simkit's transition and the
  simulator's own demand table; it equals best_sequence where both run, and reaches longer horizons.
- On small worlds the bound must exceed every policy's realised profit, SKU by SKU, seed by seed.
"""
import numpy as np
import pytest
import simkit as K

from experiments import refdp, refmip, refmodel
from experiments.bruteforce import (
    TINY,
    best_sequence,
    demand_by_simulator,
    hindsight_dp,
    short,
    sku_of,
    tiny,
)


def bounds_of(world, seed, **kw):
    """Each SKU's bound. dp_work=0 forces the programme wherever the one-dimensional DP does not apply."""
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)
    return [refmip.bound(s, D[:, i, :], **kw) for i, s in enumerate(refmodel.skus(obs, priv, q_max=world["q_max"]))]


def fifteen(name):
    base = TINY[name]
    return short(dict(base, T=15, skus=dict(base["skus"], log_base=[[0.6]] * 23),
                      calendar={"events": [[0, 0]] * 19, "snap": [0] * 19}), 15)


def replay(world, seed, b):
    env = K.env_for(world)
    env.reset(seed=seed)
    return sum(env.step({"price": np.array([j]), "order": np.array([q])})[1]
               for j, q in zip(b["prices"], b["orders"], strict=True))


def sku_profit(rec):
    """Each SKU's own J from the record's per-SKU terms (env_spec 7, 14.3)."""
    terms = ("cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost", "lost_sales_penalty",
             "terminal_adjustment")
    return rec["revenue"].sum(axis=0) - sum(rec[k].sum(axis=0) for k in terms)


def test_the_simulators_demand_table_is_the_models():
    for name in ("perishable-S3-phi", "constrained-non-perishable", "elastic-shifted"):
        world = TINY[name]
        env = K.env_for(world)
        obs, _ = env.reset(seed=3)
        assert np.array_equal(refmodel.demand_table(obs, env.privileged("hindsight")), demand_by_simulator(world, 3))


@pytest.mark.parametrize("name", sorted(TINY))
def test_the_exact_hindsight_dp_is_the_best_action_sequence_in_the_simulator(name):
    """Three days, every allowed price and orders of 0 to 2 cases, every sequence replayed in the
    simulator itself: the deterministic DP over the same actions finds the same optimum, and the bound
    is above it."""
    world = short(TINY[name], 3)
    seed = 1
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    lo, hi = (int(v) for v in obs["price_range"][0])
    best, _ = best_sequence(world, seed, range(lo, hi + 1), range(3))
    assert hindsight_dp(world, seed, max_order=2) == pytest.approx(best, abs=1e-9)
    for kw in ({}, {"dp_work": 0}):
        b = bounds_of(world, seed, **kw)[0]
        assert b["bound"] >= hindsight_dp(world, seed) - 1e-9 >= best - 2e-9, kw


@pytest.mark.parametrize("name", sorted(TINY))
def test_the_exact_dp_routes_give_the_hindsight_optimum_and_play_it(name):
    """refmip._line and refmip._exact are exact: the value equals the brute-force hindsight optimum, and
    the plan, replayed in the simulator, earns exactly that value."""
    world = fifteen(name)
    for seed in (0, 1, 2):
        b = bounds_of(world, seed)[0]
        assert b["method"] == "dp", (name, b["method"])
        assert b["dual"] == pytest.approx(hindsight_dp(world, seed), abs=1e-9)
        assert replay(world, seed, b) == pytest.approx(b["dual"], abs=1e-9)


@pytest.mark.parametrize("name", sorted(n for n in TINY if not (TINY[n]["skus"]["shelf_life"][0] == 0
                                                                 and TINY[n]["skus"]["lead_time"][0] == 1)))
def test_the_programme_is_at_least_the_exact_hindsight_optimum_and_close_to_it(name):
    """The programme, forced (dp_work=0), against the exact deterministic DP over fifteen days. Its
    relaxations (free issuance, sales below min(demand, stock)) may only raise it. Under FIFO (phi = 0,
    P43's default, the only value any registered run uses) they cost under 5%; with phi > 0 free issuance
    can sell oldest first where the simulator may not, so only validity is asserted there. Its incumbent
    plan, replayed, earns no more than the bound."""
    world = fifteen(name)
    for seed in (0, 1, 2):
        exact = hindsight_dp(world, seed)
        b = bounds_of(world, seed, dp_work=0)[0]
        assert b["method"] == "mip" and b["bound"] >= exact - 1e-9, (name, seed)
        if world["picking_share"] == 0:
            assert b["dual"] - exact <= 0.05 * max(1.0, abs(exact)), (name, seed, b["dual"], exact)
        assert replay(world, seed, b) <= b["bound"] + 1e-9


def test_the_bound_exceeds_every_policys_profit_sku_by_sku():
    world = K.make_world(n=5, t=20)
    world["skus"]["price_range"] = [[2, 7]] * 5
    for seed in range(4):
        bounds = np.array([b["bound"] for b in bounds_of(world, seed)])
        policies = [K.random_policy(seed), K.naive_policy(q_max=world["q_max"]), K.const_policy(5, 1),
                    K.const_policy(3, 2), K.const_policy(7, 0)]
        for pol in policies:
            ep = K.rollout(K.env_for(world), pol, seed, world["T"])
            assert (sku_profit(ep.record) <= bounds + 1e-9).all()


def test_the_bound_exceeds_the_exact_dp_policy_on_every_seed():
    """The stochastic optimum played in the simulator: its profit on each seed is below that seed's bound,
    and the mean of the bounds is above the DP's expected value (perfect information is worth >= 0)."""
    world = short(dict(TINY["perishable-S3-phi"], T=20, skus=dict(TINY["perishable-S3-phi"]["skus"],
                       log_base=[[0.8]] * 28), calendar={"events": [[0, 0]] * 24, "snap": [0] * 24}), 20)
    bounds, profits, values = [], [], []
    for seed in range(30):
        sku = sku_of(world, seed)
        plan = refdp.solve(sku)
        env = K.env_for(world)
        obs, _ = env.reset(seed=seed)
        for t in range(world["T"]):
            s = refmodel.skus(obs, {**env.privileged("model"), "t": t}, q_max=world["q_max"])[0]
            j, q = plan.act(t, s.on_hand, s.pipeline, s.prev)
            obs, *_ = env.step({"price": np.array([j]), "order": np.array([q])})
        profits.append(float(env.episode_record()["reward"].sum()))
        bounds.append(bounds_of(world, seed)[0]["bound"])
        values.append(plan.value0)
    assert all(p <= b + 1e-9 for p, b in zip(profits, bounds, strict=True))
    assert np.mean(bounds) >= np.mean(values)


def test_the_incumbent_plan_is_a_feasible_policy_below_the_bound():
    world = K.make_world(n=4, t=25)
    env = K.env_for(world)
    obs, _ = env.reset(seed=5)
    priv = env.privileged("hindsight")
    D = refmodel.demand_table(obs, priv)
    res = [refmip.bound(s, D[:, i, :]) for i, s in enumerate(refmodel.skus(obs, priv, q_max=world["q_max"]))]
    for t in range(world["T"]):
        env.step({"price": np.array([r["prices"][t] for r in res]), "order": np.array([r["orders"][t] for r in res])})
    rec = env.episode_record()
    assert not rec["price_clipped"].any()
    got = sku_profit(rec)
    assert (got <= np.array([r["bound"] for r in res]) + 1e-9).all()


def test_the_constrained_regime_bound_holds_against_the_constrained_simulator():
    world = short(tiny(t=6, shelf_life=[0], pricing_regime="constrained", price_range=[[2, 7]],
                       start_date="2013-03-01"), 6)
    for seed in (0, 4):
        exact = hindsight_dp(world, seed)
        b = bounds_of(world, seed)[0]
        assert exact - 1e-9 <= b["bound"] and b["dual"] - exact <= 0.05 * max(1.0, abs(exact))
