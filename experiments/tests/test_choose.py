"""T3.3: how the oracle chooses a plan for a SKU its budget restricts (experiments/refdp.choose).

- `simulate`, fed the simulator's own shocks as its one path, earns exactly what the simulator records
  for the same policy; over many model-drawn paths its mean is the exact DP's value.
- An age-blind candidate is a valid policy that reads only the inventory position.
- Where the restriction starves a fast seller, choose() picks a plan that earns more on fresh model
  paths, and its stated value is its mean profit in the simulator.
"""
import numpy as np
import pytest
import simkit as K

from experiments import refdp, refmodel
from experiments.bruteforce import sku_of

TERMS = ("cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost", "lost_sales_penalty",
         "terminal_adjustment")


def fast_seller(t=40, mean=20.0, shelf=8, pack=24, lead=1, **store):
    """One perishable that sells fast for its pack and shelf life: the kind the work budget restricts."""
    sku = {"case_pack": [pack], "shelf_life": [shelf], "lead_time": [lead], "price_range": [[3, 6]],
           "log_base": [[float(np.log(mean))]] * (28 + t), "dispersion": [3.0]}
    w = K.make_world(n=1, t=t, w=28, h=28, f=14, sku=sku, d_cap=21, n_min=2, j_init=3, q_max=64)
    w["calendar"] = {"events": [[0, 0]] * (t + 14), "snap": [0] * (t + 14)}
    w.update(store)
    return w


def play(world, seed, choice):
    """The simulator under the choice's plan; SKU 0's own profit."""
    env = K.env_for(world)
    obs, _ = env.reset(seed=seed)
    sku = choice.sku
    for t in range(world["T"]):
        j, q = choice.act(t, *refmodel.state(obs, 0, sku.L, sku.S))
        obs, *_ = env.step({"price": np.array([j]), "order": np.array([q])})
    rec = env.episode_record()
    return float(rec["revenue"].sum() - sum(rec[k].sum() for k in TERMS))


@pytest.mark.parametrize("world", [fast_seller(t=20, mean=4.0, pack=8, shelf=3),
                                   fast_seller(t=20, mean=3.0, pack=4, shelf=4, lead=2, d_cap=6),
                                   fast_seller(t=20, mean=3.0, pack=6, shelf=0, pricing_regime="constrained",
                                               start_date="2013-03-01")])
def test_simulate_on_the_simulators_own_shocks_is_the_simulators_profit(world):
    for seed in (0, 1, 2):
        env = K.env_for(world)
        obs, _ = env.reset(seed=seed)
        priv = env.privileged("hindsight")
        sku = refmodel.skus(obs, priv, q_max=64)[0]
        choice = refdp.choose(sku, (0, 0), budget=None)
        u = priv["shocks"][priv["W"]:priv["W"] + priv["T"], 0][None, :]
        got, missed = refdp.simulate(sku, refdp._actor(choice), u)
        assert missed == 0 and got[0] == pytest.approx(play(world, seed, choice), abs=1e-9)
        blind = refdp.Choice(sku, refdp.age_blind(sku, 4), True, "age-blind-4", 0.0, 0.0)
        got, missed = refdp.simulate(sku, refdp._actor(blind), u)
        assert missed == 0 and got[0] == pytest.approx(play(world, seed, blind), abs=1e-9)


def test_simulate_over_model_paths_has_the_exact_dps_mean():
    world = fast_seller(t=20, mean=4.0, pack=8, shelf=3)
    sku = sku_of(world, 0)
    choice = refdp.choose(sku, (0, 0), budget=None)
    u = np.random.default_rng(7).random((4000, world["T"]))
    v, missed = refdp.simulate(sku, refdp._actor(choice), u)
    assert missed == 0
    assert abs(v.mean() - choice.value) <= 4 * v.std(ddof=1) / np.sqrt(len(v))


def test_an_age_blind_plan_orders_within_its_stock_limit_and_the_capacity():
    world = fast_seller()
    sku = sku_of(world, 0)
    p = refdp.age_blind(sku, 3)
    mean = np.mean([sku.mean(t, 5) for t in range(sku.T)])
    assert p.cap_plan == int(min(sku.cap, max(sku.pack, np.ceil(3 * mean))))
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    blind = refdp.Choice(sku, p, True, "age-blind-3", 0.0, 0.0)
    for t in range(world["T"]):
        oh, pipe, prev = refmodel.state(obs, 0, sku.L, sku.S)
        j, q = blind.act(t, oh, pipe, prev)
        if q:
            assert sum(oh) + sum(pipe) + q * sku.pack <= p.cap_plan
        obs, *_ = env.step({"price": np.array([j]), "order": np.array([q])})
    assert not env.episode_record()["order_clipped"].any()


def test_where_the_budget_starves_a_fast_seller_choose_finds_a_better_plan_and_states_its_value():
    """A budget far below the exact DP's work restricts the SKU hard. choose() keeps the restricted DP
    only if no candidate beats it on its model paths; here one does, by more than sampling error on fresh
    paths, and the value it states is the mean profit the simulator gives the plan."""
    world = fast_seller()
    sku = sku_of(world, 0)
    starved = refdp.plan(sku, budget=20_000)
    assert starved.cap_plan < sku.cap
    best = refdp.choose(sku, (0, 0), budget=20_000)
    assert best.blind and best.se > 0
    u = np.random.default_rng(11).random((400, world["T"]))
    a, _ = refdp.simulate(sku, refdp._actor(refdp.Choice(sku, starved, False, "restricted", 0.0, 0.0)), u)
    b, _ = refdp.simulate(sku, refdp._actor(best), u)
    d = b - a
    assert d.mean() > 4 * d.std(ddof=1) / np.sqrt(len(d))
    # A plan and its value are conditional on the starting morning, which the seed's prehistory sets:
    # each seed is played with the plan of its own morning (one plan per distinct morning).
    plans, diff, ses = {}, [], []
    for s in range(80):
        sk = sku_of(world, s)
        key = (sk.on_hand, sk.pipeline, sk.cap)
        if key not in plans:
            plans[key] = refdp.choose(sk, (0, 0), budget=20_000)
        c = plans[key]
        diff.append(play(world, s, c) - c.value)
        ses.append(c.se)
    diff = np.array(diff)
    assert abs(diff.mean()) <= 4 * (diff.std(ddof=1) / np.sqrt(len(diff)) + max(ses))


def test_choose_is_deterministic_and_reads_no_episode():
    world = fast_seller()
    sku = sku_of(world, 0)
    a, b = refdp.choose(sku, (0, 0), budget=20_000), refdp.choose(sku, (0, 0), budget=20_000)
    assert (a.method, a.value) == (b.method, b.value)


def test_at_a_long_lead_time_the_choice_is_no_worse_than_a_plain_base_stock_rule():
    """At L = 5 a plan that thinks today's order lands tomorrow leaves a fast seller short (the lead's
    review of 92dc11e). The plan choose() picks must earn at least what an order-up-to rule on the
    inventory position at list earns, its level tuned on separate paths. The rule is written here, apart
    from refdp's own candidates."""
    world = fast_seller(t=60, mean=20.0, shelf=8, pack=24, lead=5)
    sku = sku_of(world, 0)
    best = refdp.choose(sku, (0, 0), budget=20_000)
    mean = np.mean([sku.mean(t, 5) for t in range(sku.T)])

    def rule(level):
        def act(t, X):
            ip = X[:, :sku.S + sku.L - 1].sum(axis=1)                    # S age columns, L - 1 pipeline
            return np.full(len(X), 5), np.ceil(np.maximum(0, level - ip) / sku.pack).astype(np.int64), 0
        return act

    tune = np.random.default_rng(12).random((200, world["T"]))
    level = max(((sku.L + d) * mean for d in (0, 1, 2, 3, 5)),
                key=lambda lv: refdp.simulate(sku, rule(lv), tune)[0].mean())
    u = np.random.default_rng(13).random((300, world["T"]))
    d = refdp.simulate(sku, refdp._actor(best), u)[0] - refdp.simulate(sku, rule(level), u)[0]
    assert d.mean() >= -4 * d.std(ddof=1) / np.sqrt(len(d)), (best.method, d.mean())
