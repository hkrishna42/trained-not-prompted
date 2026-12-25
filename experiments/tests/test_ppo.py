"""T3.4: the single-file PPO (experiments/ppo/train.py), its library cross-check glue (sb3_ref.py) and the
checkpoint evaluator (crosscheck.py), tested against hand-computed values, toy problems with known
answers, Stable-Baselines3's own code, and protocol 4.3's held-input rules (D-0159, D-0168, D-0170,
D-0172, D-0175). Worlds are constructed small configurations (env_spec 14.6) from tests/sim/simkit.py;
nothing here loads a train, dev, test, shift or variant world."""
import copy
import functools
import math
import sys
from pathlib import Path

import numpy as np
import pytest
import stable_baselines3  # D-0220: pinned with torch in uv.lock; a missing pin fails here, never skips
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests" / "sim"))
import simkit as K
from hypothesis import given
from hypothesis import strategies as st
from test_no_peek import _same_up_to, future_perturbed

import storegym
from experiments.ppo import crosscheck as X
from experiments.ppo import sb3_ref as S
from experiments.ppo import train as P

ROOT = Path(__file__).resolve().parents[2]


def same(a, b):
    """Deep equality of checkpoints: nothing at evaluation may change one."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, torch.Tensor):
        return torch.equal(a, b)
    if isinstance(a, np.ndarray):
        return np.array_equal(a, b)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def world(n=3, t=10, **kw):
    """A small configuration with every lead time 1 and the store terms at P31, P32, P45, P47's values,
    so that 4.3's G1 held set is exactly the fixed set below."""
    return K.make_world(n=n, t=t, sku={"lead_time": [1] * n}, **kw)


FIXED = {"pipeline": 0.0, "lead_time": 1.0, "order_fee": 0.25, "holding_rate": 0.25, "disposal_rate": 0.0,
         "pricing_regime": 0.0}
TINY = dict(P.HP, n_stores=2, n_steps=10, n_minibatches=2, n_epochs=2)


def views(w, n=2):
    return [storegym.ArmView(storegym.StoreEnv(world=w), train=True) for _ in range(n)]


def obs_of(w, seed=0):
    return storegym.StoreEnv(world=w).reset(seed=seed)[0]


# ------------------------------------------------------------------ returns and advantages, known values
def test_gae_hand_computed():
    """gamma 0.9, lambda 0.8, three steps, bootstrapped from V = 0.2 after the last. By hand:
    delta = (0.86, 1.87, 2.88); A2 = 2.88, A1 = 1.87 + 0.72 * 2.88 = 3.9436, A0 = 0.86 + 0.72 * 3.9436."""
    r = np.array([[1.0], [2.0], [3.0]])
    v = np.array([[0.5], [0.4], [0.3]])
    adv, ret = P.gae(r, v, np.zeros((3, 1)), np.array([0.2]), np.array([False]), 0.9, 0.8)
    assert np.allclose(adv[:, 0], [3.699392, 3.9436, 2.88])
    assert np.allclose(ret[:, 0], [4.199392, 4.3436, 3.18])
    # lambda = 1 is the discounted return with the bootstrap: 3.18, 2 + 0.9 * 3.18, 1 + 0.9 * 4.862
    _, ret1 = P.gae(r, v, np.zeros((3, 1)), np.array([0.2]), np.array([False]), 0.9, 1.0)
    assert np.allclose(ret1[:, 0], [5.3758, 4.862, 3.18])
    # lambda = 0 is the one-step TD error
    adv0, _ = P.gae(r, v, np.zeros((3, 1)), np.array([0.2]), np.array([False]), 0.9, 0.0)
    assert np.allclose(adv0[:, 0], [0.86, 1.87, 2.88])


def test_gae_does_not_cross_an_episode_boundary():
    """Episodes start at steps 0 and 2. With gamma 0.5, lambda 1, V = 0 and reward 1, each two-step
    episode's returns are 1.5 and 1; the last step's done stops the bootstrap from V = 99."""
    r = np.ones((4, 1))
    starts = np.array([[1.0], [0.0], [1.0], [0.0]])
    _, ret = P.gae(r, np.zeros((4, 1)), starts, np.array([99.0]), np.array([True]), 0.5, 1.0)
    assert np.allclose(ret[:, 0], [1.5, 1.0, 1.5, 1.0])


def test_gae_matches_stable_baselines3():
    """The same rollout through SB3's RolloutBuffer.compute_returns_and_advantage gives the same numbers."""
    from gymnasium import spaces
    from stable_baselines3.common.buffers import RolloutBuffer
    assert stable_baselines3.__version__ == "2.9.2"
    rng = np.random.default_rng(0)
    T, n, g, lam = 40, 6, 0.97, 0.9
    r = rng.normal(size=(T, n)).astype(np.float32)
    v = rng.normal(size=(T, n)).astype(np.float32)
    starts = (rng.random((T, n)) < 0.1).astype(np.float32)
    last_v, dones = rng.normal(size=n).astype(np.float32), rng.random(n) < 0.3
    buf = RolloutBuffer(T, spaces.Box(-1, 1, (1,)), spaces.Discrete(2), device="cpu", gae_lambda=lam, gamma=g, n_envs=n)
    for t in range(T):
        buf.add(np.zeros((n, 1)), np.zeros((n, 1)), r[t], starts[t], torch.tensor(v[t]), torch.zeros(n))
    buf.compute_returns_and_advantage(torch.tensor(last_v), dones)
    adv, ret = P.gae(r, v, starts, last_v, dones, g, lam)
    assert np.allclose(adv, buf.advantages, atol=1e-5) and np.allclose(ret, buf.returns, atol=1e-5)


class ToyVec:
    """n parallel copies of a toy problem with the learner's vec interface. The observation is constant,
    episodes are truncated every `length` steps (never terminated), and reward(a) maps actions to rewards."""

    def __init__(self, reward, n=8, d=3, length=7):
        self.n, self.d, self.length, self.reward = n, d, length, reward
        self.obs = np.ones((n, d), dtype=np.float32)

    def reset(self):
        self.t = np.zeros(self.n, dtype=int)
        return self.obs.copy()

    def step(self, a):
        r = self.reward(a).astype(np.float32)
        self.t += 1
        done = self.t >= self.length
        self.t[done] = 0
        return self.obs.copy(), r, done, {int(i): self.obs[i].copy() for i in np.flatnonzero(done)}


def toy_net(d=3):
    torch.manual_seed(0)
    return P.ActorCritic(d, P.HP["levels"])


def test_value_converges_to_the_known_value_under_truncation():
    """Reward 1 on every step, gamma 0.9, truncated every 7 steps: the infinite-horizon value is 10
    everywhere, and the observation cannot tell the steps apart. Bootstrapping V(s_T) at truncation, as
    SB3 does, makes 10 the fixed point. Treating truncation as termination would give the average
    remaining 7-step return, (1/7) sum over k = 1..7 of (1 - 0.9^k) / 0.1, about 3.3."""
    vec = ToyVec(lambda a: np.ones(len(a)))
    net = toy_net()
    hp = dict(P.HP, n_steps=14, n_minibatches=2, lr=3e-3, gamma=0.9)
    P.learn(vec, net, rollouts=150, hp=hp, seed=0)
    _, v = net(torch.ones(1, 3))
    assert abs(float(v.detach()) - 10.0) < 0.5, float(v.detach())


def test_truncated_reward_gets_the_bootstrap():
    """Protocol-free mechanics: at a truncation the learner adds gamma V(terminal observation) to the reward
    it stores, exactly as SB3's collect_rollouts does (GitHub issue 633)."""
    vec = ToyVec(lambda a: np.zeros(len(a)), n=2, length=2)
    net = toy_net()
    with torch.no_grad():
        net.vf_out.bias.fill_(5.0)
        net.vf_out.weight.zero_()
    hp = dict(P.HP, n_steps=4, gamma=0.5)
    roll = P.collect(vec, net, vec.reset(), np.ones(2), hp)
    assert np.allclose(roll["rewards"][:, 0], [0.0, 2.5, 0.0, 2.5])  # 0 + 0.5 * 5 on each truncation


def test_ppo_learns_the_best_action_of_a_toy_problem():
    """Reward 1 for price index 2 and 1 for order level 5, 0 otherwise: the mode must become (2, 5)."""
    vec = ToyVec(lambda a: (a[:, 0] == 2).astype(float) + (a[:, 1] == 5).astype(float), n=16, length=3)
    net = toy_net()
    P.learn(vec, net, rollouts=40, hp=dict(P.HP, n_steps=8, n_minibatches=4, lr=3e-3, ent_coef=0.0), seed=0)
    logits, _ = net(torch.ones(1, 3))
    p, q = P.split(logits, P.HP["levels"])
    assert int(p.argmax()) == 2 and int(q.argmax()) == 5


# ------------------------------------------------------------------ the feature map, the hold and the counts
def test_arm_file_passes_the_static_check():
    """env_spec 14.5 (D-0141): the PPO arm's file names no simulator internal and not `privileged`."""
    for name in ("train.py",):
        src = (ROOT / "experiments" / "ppo" / name).read_text()
        assert storegym.check_arm_source("ppo", src) == []


def test_held_set_at_the_g1_values():
    """4.3 at the G1 values, shared per-SKU layout: every pipeline bin, lead_time, order_fee,
    holding_rate, disposal_rate and pricing_regime; nothing that reads another field."""
    held = P.held_names(FIXED)
    assert set(held) == {"pipeline", "lead_time", "order_fee", "holding_rate", "disposal_rate", "pricing_regime"}
    assert P.FIXED_G1 == FIXED


def test_structural_scales_follow_protocol_4_3():
    """D-0170's list: unit counts by capacity, currency by list price, indicators, multipliers, rates and
    season by 1, day_of_year by 366, shelf_life by 30, price_range by 7; a feature-map ratio of two
    fields of one unit has scale 1; order_fee and lead_time need none (in C by rule)."""
    o = obs_of(world())
    names, s = P.columns(o), P.scales(o)
    cap, lp = o["capacity"], o["list_price"]
    for name, want in [("capacity", cap), ("pipeline", cap), ("list_price", lp), ("day_of_year", 366.0),
                       ("shelf_life", 30.0), ("price_range", 7.0), ("weekday", 1.0), ("season", 1.0),
                       ("cal_events", 1.0), ("price_hist", 1.0), ("soldout_hist", 1.0), ("holding_rate", 1.0),
                       ("on_hand/capacity", 1.0), ("sales_hist/capacity", 1.0), ("unit_cost/list_price", 1.0)]:
        got = s[:, names == name]
        assert got.size and np.allclose(got, np.broadcast_to(np.asarray(want, float).reshape(-1, 1), got.shape)), name
    assert np.isnan(s[:, (names == "order_fee") | (names == "lead_time")]).all()


def shifted_world():
    """Book lead time 1, true lead time 2 (a small configuration may carry a shift): pipeline holds the
    order placed yesterday, so a held input moves."""
    return K.with_shift(world(), "d_L", 1)


def trained_checkpoint(w=None, rollouts=3, impl="single"):
    w = w or world()
    fn = P.train if impl == "single" else S.train_sb3
    return fn(views(w), [w], fixed=FIXED, seed=0, rollouts=rollouts, hp=TINY, checkpoints=rollouts)


def test_hold_acts_on_the_un_normalised_outputs_before_the_normaliser():
    """4.3: at evaluation each input in C is set to its fixed value before the normaliser, so the network
    sees exactly the encoding of the fixed value, and the normaliser's statistics do not move."""
    ck = trained_checkpoint()[-1]
    frozen = copy.deepcopy(ck)
    env = storegym.StoreEnv(world=shifted_world())
    obs, _ = env.reset(seed=3)
    obs, *_ = env.step({"price": np.full(3, 5), "order": np.full(3, 2)})
    names = P.columns(obs)
    assert (P.features(obs)[:, names == "pipeline"] > 0).any()        # the observation moved
    z, raw = P.encode(obs, ck)
    x = P.features(obs, fixed=FIXED, held=P.held_names(FIXED))
    assert not x[:, names == "pipeline"].any() and raw[:, names == "pipeline"].any()
    assert np.array_equal(z[:, names == "pipeline"], P.normalise(x, ck)[:, names == "pipeline"])
    assert same(ck, frozen)


def moved_obs():
    """A lead-time-shifted small configuration after one order: its pipeline holds that order."""
    env = storegym.StoreEnv(world=shifted_world())
    env.reset(seed=1)
    obs, *_ = env.step({"price": np.full(3, 5), "order": np.full(3, 1)})
    assert obs["pipeline"].any()
    return obs


def test_a_feature_from_pipeline_and_an_unheld_field_sees_the_unheld_value():
    """4.3: the feature map runs on the unheld observation; only outputs built from fixed fields alone are
    held. An inventory position (on_hand + pipeline) is not held and reads the true pipeline, while the
    passed-through pipeline is held at 0: in the map's output, and in what encode() gives the network, the
    path evaluation takes (test-engineer T3.4 r1 B2; the encode() check is test-engineer's)."""
    ip = P.Feature("inventory_position", ("on_hand", "pipeline"),
                   lambda o: (o["on_hand"].sum(1) + o["pipeline"].sum(1))[:, None], lambda o: o["capacity"][:, None])
    specs = (*P.FEATURES, ip)
    held = P.held_names(FIXED, specs)
    assert "pipeline" in held and "inventory_position" not in held
    obs = moved_obs()
    x, names = P.features(obs, specs, fixed=FIXED, held=held), P.columns(obs, specs)
    true_ip, c, pipe = obs["on_hand"].sum(1) + obs["pipeline"].sum(1), names == "inventory_position", names == "pipeline"
    assert np.array_equal(x[:, c][:, 0], true_ip) and not x[:, pipe].any()
    w = world()
    ck = P.train(views(w), [w], fixed=FIXED, seed=0, rollouts=3, hp=TINY, checkpoints=3, specs=specs)[-1]
    z, _ = P.encode(obs, ck, specs)
    assert not ck["c_run"][c].any()
    assert np.allclose(z[:, c][:, 0], P.clipped((true_ip - ck["mean"][c]) / np.sqrt(ck["var"][c] + ck["eps"])), atol=1e-5)
    assert np.array_equal(z[:, pipe], P.normalise(np.zeros_like(x), ck)[:, pipe].astype(np.float32))


def test_training_refuses_a_world_that_moves_a_held_input():
    """A held input that moves in training means C is wrong for the training worlds (4.3: a held-input day
    on an unshifted, unvaried world is a bug), so the trainer stops instead of normalising it."""
    w = shifted_world()
    with pytest.raises(ValueError, match="held input"):
        P.train(views(w), [w], fixed=FIXED, seed=0, rollouts=2, hp=TINY, checkpoints=2)


def constructed_checkpoint():
    """A checkpoint by hand on a 2-SKU, 3-column layout: column 0 is held at 0 (field a), column 1 is in
    C_run with training value 5 and scale 2 (field b), column 2 (field c) has mean 0 and variance 1."""
    names = np.array(["a", "b", "c"])
    return {"names": names, "held_cols": np.array([True, False, False]), "fixed_row": np.array([0.0, 0.0, 0.0]),
            "c_run": np.array([False, True, False]), "first": np.array([0.0, 5.0, 0.0]),
            "mean": np.zeros(3), "var": np.ones(3), "clip": P.CLIP, "eps": P.EPS}


def test_c_run_input_enters_at_its_structural_scale_and_is_never_clipped():
    """D-0168, D-0170: an input in C_run enters as its end-of-training normalised value plus
    (x - x_train) / s, with no clip; at x = x_train it is exactly what training saw."""
    ck = constructed_checkpoint()
    raw = np.array([[0.0, 5.0, 0.0], [0.0, 105.0, 0.0]])
    scale = np.array([[1.0, 2.0, 1.0], [1.0, 2.0, 1.0]])
    z = P.substitute(raw, scale, ck)
    base = P.clipped((5.0 - 0.0) / np.sqrt(1.0 + P.EPS))
    assert z[0, 1] == base and z[1, 1] == base + 50.0 and z[1, 1] > P.CLIP
    counts = P.input_counts(raw[None], ck)
    assert counts["untrained_input_days"] == 1 and counts["clip_input_days"] == 0
    assert counts["clip_input_days_by_field"]["b"] == {"clipped": 0, "input_days": 0}
    # Through encode(), with the scale scales() gives (test-engineer T3.4 r1 B6; their check): every
    # shelf life is 5 in training, so shelf_life is in C_run, and a move of 15 days enters as 15 / 30.
    w = K.make_world(n=3, t=10, sku={"lead_time": [1] * 3, "shelf_life": [5] * 3})
    ck = P.train(views(w), [w], fixed=FIXED, seed=0, rollouts=2, hp=TINY, checkpoints=2)[-1]
    o = obs_of(w)
    c = ck["names"] == "shelf_life"
    assert ck["c_run"][c].all()
    moved = {**o, "shelf_life": np.asarray(o["shelf_life"], float) + 15}
    assert np.allclose((P.encode(moved, ck)[0] - P.encode(o, ck)[0])[:, c], 15 / 30, atol=1e-5)


def test_the_four_counts_on_a_constructed_episode():
    """Protocol 5.1 by hand. The three day counts count days, not SKU-days: on each counted day of each kind
    the input moves on both SKUs at least once, as a store field such as pricing_regime moves on every
    position at once (test-engineer T3.4 r1 B3). Day 0 nominal, with field c at 10 / sqrt(1 + eps), just
    inside the clip. Day 1: the held input moves on both SKUs. Day 2: the C_run input moves on both SKUs and
    field c sits above the clip on SKU 0. Day 3: field c is below -clip on both SKUs and the C_run input
    moves on SKU 0. So held 1 day (2 SKU-days), untrained 2 days (3), clip 2 days (3); field c: 3 clipped
    input-days of 2 SKUs x 4 days."""
    ck = constructed_checkpoint()
    days = np.zeros((4, 2, 3))
    days[:, :, 1] = 5.0
    days[0, 1, 2] = 10.0
    days[1, :, 0] = 1.0
    days[2, :, 1], days[2, 0, 2] = 6.0, 11.0
    days[3, :, 2], days[3, 0, 1] = -20.0, 7.0
    c = P.input_counts(days, ck)
    assert (c["held_input_days"], c["untrained_input_days"], c["clip_input_days"]) == (1, 2, 2)
    assert c["clip_input_days_by_field"] == {"a": {"clipped": 0, "input_days": 0},
                                             "b": {"clipped": 0, "input_days": 0},
                                             "c": {"clipped": 3, "input_days": 8}}


def test_every_normaliser_clips_at_no_more_than_10():
    """D-0175: the normaliser divides by an estimated spread, so it clips, at most at 10 units: the
    constant, the constructor's refusal, the stored clip, and the values that reach the network, at
    evaluation and in training, for an input that would be far beyond 10 unclipped (test-engineer T3.4 r1
    B1; the two value checks are test-engineer's)."""
    assert 0 < P.CLIP <= 10
    with pytest.raises(ValueError):
        P.Encoder(FIXED, clip=10.5)
    with pytest.raises(ValueError):
        P.Encoder(FIXED, clip=None)
    ck, o = trained_checkpoint()[-1], obs_of(world())
    assert ck["clip"] == P.CLIP
    o["list_price"] = o["list_price"] * 1e6
    z, raw = P.encode(o, ck)
    free = ~ck["c_run"] & ~ck["held_cols"]
    assert np.abs((raw - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"]))[:, free].max() > 10
    assert np.abs(z[:, free]).max() <= P.CLIP
    enc, o = P.Encoder(FIXED), obs_of(world())
    for _ in range(200):
        enc.observe([o])
    assert np.abs(enc.observe([{**o, "list_price": o["list_price"] * 1e6}])).max() <= P.CLIP


@pytest.mark.parametrize("impl", ["single", "sb3"])
def test_checkpoint_k_is_the_state_after_update_k(impl):
    """D-0170: the checkpoint at k takes C_run and x_train over the training observations up to k, the
    normaliser as it stands at k, and the weights after update k, in both implementations. C_run, x_train,
    the mean and the variance equal those recomputed from every raw training row logged up to k, and a
    shorter run's checkpoints have the same weights as the longer run's at the same k (test-engineer T3.4
    r1 B5; the normaliser and weight checks are test-engineer's)."""
    fn = P.train if impl == "single" else S.train_sb3
    w, log = world(n=2, t=6), []
    cks = fn(views(w), [w], fixed=FIXED, seed=1, rollouts=4, hp=TINY, checkpoints=4, log_rows=log)
    assert cks[0]["c_run"].sum() > cks[-1]["c_run"].sum()      # else the C_run check below proves nothing
    for ck in cks:
        rows = np.vstack(log[:ck["observed_batches"]])
        one = (rows == rows[0]).all(axis=0) & ~ck["held_cols"]
        assert np.array_equal(ck["c_run"], one) and np.array_equal(ck["first"][one], rows[0][one])
        assert np.allclose(ck["mean"], rows.mean(0), rtol=1e-4, atol=1e-4)
        assert np.allclose(ck["var"], rows.var(0), rtol=1e-2, atol=1e-3)
    assert [ck["observed_batches"] for ck in cks] == sorted({ck["observed_batches"] for ck in cks})
    assert all(ck["train_seed"] == 1 for ck in cks)            # the checkpoint names its own training seed
    # Evenly spaced, with their store-days (test-engineer T3.4 r2 m1; their check): 4.3's 20 checkpoints of
    # 800 rollouts fall every 40, and each checkpoint knows its rollout and store-days.
    assert P.marks(800, 20) == list(range(40, 801, 40)) and P.marks(4, 2) == [2, 4]
    per = TINY["n_steps"] * TINY["n_stores"]
    assert [(ck["rollout"], ck["store_days"]) for ck in cks] == [(k, k * per) for k in (1, 2, 3, 4)]
    short = fn(views(w), [w], fixed=FIXED, seed=1, rollouts=2, hp=TINY, checkpoints=2)
    assert same(short[0]["net"], cks[0]["net"]) and same(short[1]["net"], cks[1]["net"])


@pytest.mark.parametrize("impl", ["single", "sb3"])
def test_no_evaluation_updates_the_normaliser(impl):
    """4.3 (prof-rl G1 r9 minor): evaluation leaves the normaliser, C_run and x_train as they stand at the
    checkpoint, for checkpoints from both implementations."""
    ck = trained_checkpoint(impl=impl)[-1]
    before = copy.deepcopy(ck)
    out = X.evaluate(ck, world(), seeds=[0, 1])
    assert len(out) == 2 and same(ck, before)
    # The policy's own state too: its checkpoint, any attribute it might keep, and its weights, before and
    # after ten days of play (test-engineer T3.4 r1 B4; their check, widened to every attribute).
    pol = P.Policy(ck)

    def state(p):
        return {k: copy.deepcopy(v) for k, v in vars(p).items() if k != "net"} | {"net": copy.deepcopy(p.net.state_dict())}

    start = state(pol)
    view = storegym.ArmView(storegym.StoreEnv(world=world()))
    obs, _ = view.reset(seed=0)
    for _ in range(10):
        obs, *_ = view.step(pol.act(obs))
    assert same(state(pol), start)


# ------------------------------------------------------------------ rewards, actions and the library glue
def test_sku_rewards_are_each_skus_own_terms():
    """env_spec 7 at the defaults (d = 0, pi_L = 0, v_T = 1): each SKU's share, rebuilt from the next
    observation, equals that SKU's own terms in the simulator's record (revenue - cogs - spoilage - disposal -
    holding - order fee) on every day, so it also sums to the view's reward. A split that keeps the sum but
    moves a term between SKUs fails (test-engineer T3.4 r1 M1). Lead times 1 to 4 (orders seen in on_hand
    or in pipeline), random prices and orders; a wrong total is refused."""
    w = K.make_world(n=5, t=20)
    env = storegym.StoreEnv(world=w)
    view = storegym.ArmView(env, train=True)
    obs, _ = view.reset(seed=4)
    act, rows = K.random_policy(7, q_max=6), []
    for t in range(20):
        nxt, r, _, _, _ = view.step(act(obs, t))
        rows.append(P.sku_rewards(obs, nxt, r))
        assert np.isclose(rows[-1].sum(), r, rtol=1e-9, atol=1e-9)
        obs = nxt
    rec = env.episode_record()
    own = rec["revenue"] - rec["cogs"] - rec["spoilage_cost"] - rec["disposal_cost"] - rec["holding_cost"] - rec["order_cost"]
    assert np.allclose(np.array(rows), own, rtol=1e-9, atol=1e-9)
    with pytest.raises(ValueError, match="sum"):
        P.sku_rewards(obs, nxt, r + 1.0)


def test_decoded_actions_stay_inside_every_bound():
    """Bounded actions: prices inside [lo, hi]; orders whole cases, at most Q_max and never above the room
    under capacity, so the simulator never clips either (free regime, lead time 1); level 0 orders nothing
    and the top level fills to within a case of capacity. And what each action means, D-0216 and D-0258, at
    every level and every price index (test-engineer T3.4 r2 M4; their check): level j orders the fewest whole
    cases that bring on hand plus pipeline to at least j/20 of capacity, at most the room and Q_max, and the
    price is the index clipped into [lo, hi]. Checked on a day of this episode and on one with stock on order."""
    L = P.HP["levels"]
    for o in (played(world(n=5)), moved_obs()):
        ip = o["on_hand"].sum(1) + o["pipeline"].sum(1)
        for level in range(L + 1):
            for price in range(P.PRICES):
                n = len(o["capacity"])
                got = P.decode(np.stack([np.full(n, price), np.full(n, level)], 1), o, 6, L)
                for i in range(n):
                    cap, pack, cases = int(o["capacity"][i]), int(o["case_pack"][i]), 0
                    while L * (ip[i] + cases * pack) < level * cap:
                        cases += 1
                    assert got["order"][i] == min(cases, max(0, int(cap - ip[i])) // pack, 6)
                    lo, hi = o["price_range"][i]
                    assert got["price"][i] == min(max(price, lo), hi)
    w = world(n=5, t=30)
    view = storegym.ArmView(storegym.StoreEnv(world=w))
    obs, _ = view.reset(seed=2)
    rng = np.random.default_rng(0)
    q_max, L = 6, P.HP["levels"]
    for _ in range(30):
        a = np.stack([rng.integers(0, 8, 5), rng.integers(0, L + 1, 5)], axis=1)
        act = P.decode(a, obs, q_max, L)
        lo, hi = obs["price_range"].T
        assert ((act["price"] >= lo) & (act["price"] <= hi)).all() and (act["order"] <= q_max).all()
        none = P.decode(np.stack([a[:, 0], np.zeros(5, int)], 1), obs, 10**6, L)["order"]
        full = P.decode(np.stack([a[:, 0], np.full(5, L)], 1), obs, 10**6, L)["order"]
        ip = obs["on_hand"].sum(1) + obs["pipeline"].sum(1)
        assert (none == 0).all() and (ip + full * obs["case_pack"] <= obs["capacity"]).all()
        assert (ip + (full + 1) * obs["case_pack"] > obs["capacity"]).all()
        obs, _, _, _, info = view.step(act)
        assert not info["price_clipped"].any() and not info["order_clipped"].any()


def test_sb3_weights_give_the_same_actions_and_values_in_our_network():
    """The library's trained MlpPolicy, exported into train.ActorCritic, gives SB3's own deterministic
    action and value on random inputs, so one evaluator serves both implementations."""
    w = world()
    model = S.model_for(views(w), [w], fixed=FIXED, seed=0, hp=TINY)
    model.learn(total_timesteps=TINY["n_stores"] * TINY["n_steps"] * 3 * 2)
    net = P.ActorCritic(model.observation_space.shape[0], P.HP["levels"])
    net.load_state_dict(S.export(model.policy))
    z = np.random.default_rng(0).normal(size=(64, model.observation_space.shape[0])).astype(np.float32)
    a_sb3, _ = model.predict(z, deterministic=True)
    logits, v = net(torch.tensor(z))
    assert np.array_equal(np.stack(P.mode(logits, P.HP["levels"]), 1), a_sb3)
    with torch.no_grad():
        v_sb3 = model.policy.predict_values(torch.tensor(z)).flatten()
    assert torch.allclose(v.detach(), v_sb3, atol=1e-6)


def test_sb3_settings_match_the_single_file_hyperparameters(monkeypatch):
    """Matched settings (4.3): the library gets attempt 0's hyperparameters, rollout and minibatch sizes in
    per-SKU samples, and the same network; and the single file's own Adam takes hp's learning rate and
    epsilon, the settings T3.6 will edit (test-engineer T3.4 r2 M2; their check)."""
    got, real = {}, torch.optim.Adam
    monkeypatch.setattr(torch.optim, "Adam", lambda params, **k: got.update(k) or real(params, **k))
    w = world()
    P.train(views(w), [w], fixed=FIXED, seed=0, rollouts=1, hp=dict(TINY, lr=1.25e-3, adam_eps=3e-6), checkpoints=1)
    assert got == {"lr": 1.25e-3, "eps": 3e-6}
    monkeypatch.undo()
    m = S.model_for(views(w), [w], fixed=FIXED, seed=0, hp=TINY)
    n_envs = TINY["n_stores"] * 3
    assert (m.n_steps, m.n_epochs, m.gamma, m.gae_lambda, m.ent_coef, m.vf_coef, m.max_grad_norm) == (
        TINY["n_steps"], TINY["n_epochs"], TINY["gamma"], TINY["gae_lambda"], TINY["ent_coef"], TINY["vf_coef"],
        TINY["max_grad_norm"])
    assert m.batch_size == TINY["n_steps"] * n_envs // TINY["n_minibatches"] and m.env.num_envs == n_envs
    assert m.clip_range(1.0) == TINY["clip_range"] and m.learning_rate == TINY["lr"]
    assert m.policy.optimizer.defaults["eps"] == TINY["adam_eps"]
    assert sorted(S.export(m.policy)) == sorted(P.ActorCritic(m.observation_space.shape[0], P.HP["levels"]).state_dict())


# ------------------------------------------------------------------ the evaluator
def test_evaluation_does_not_depend_on_episode_order():
    """Protocol 4.7's order-invariance, for the checkpoint evaluator: the policy is feed-forward with frozen
    weights and normaliser, so each seed's episode is the same whatever came before it."""
    ck = trained_checkpoint()[-1]
    a = {e["eval_seed"]: e for e in X.evaluate(ck, world(), seeds=[0, 1, 2])}
    b = {e["eval_seed"]: e for e in X.evaluate(ck, world(), seeds=[2, 0, 1])}
    assert a == b


def test_evaluator_writes_the_four_counts_and_zero_held_days_on_a_nominal_world():
    """On a world where C holds, held_input_days is 0 (4.3); the other counts are present and bounded."""
    ck = trained_checkpoint()[-1]
    for e in X.evaluate(ck, world(), seeds=[0]):
        assert e["held_input_days"] == 0 and 0 <= e["untrained_input_days"] <= 10 and 0 <= e["clip_input_days"] <= 10
        assert set(e["clip_input_days_by_field"]) == set(P.columns(obs_of(world())))
    shifted = X.evaluate(ck, shifted_world(), seeds=[0])[0]
    assert shifted["held_input_days"] > 0


def test_agreement_rule_is_welchs_90_percent_interval_inside_delta():
    """Protocol 4.3: Welch two-sided 90% interval for the difference in mean final NS inside (-0.05, 0.05),
    checked against SciPy's own Welch interval."""
    from scipy import stats
    rng = np.random.default_rng(3)
    x, y = rng.normal(0.60, 0.03, 10), rng.normal(0.61, 0.05, 10)
    got = X.welch(x, y)
    ci = stats.ttest_ind(x, y, equal_var=False).confidence_interval(0.90)
    assert np.allclose(got["ci90"], [ci.low, ci.high]) and X.DELTA == 0.05
    assert got["agree"] == (-0.05 < ci.low and ci.high < 0.05)
    assert X.welch(x, y + 0.2)["agree"] is False
    assert X.flatness([0.0] * 15 + [0.03] * 5)["reading"] == "rising"
    assert X.flatness([0.0] * 15 + [-0.03] * 5)["reading"] == "falling"
    assert X.flatness([0.0] * 15 + [0.02] * 5)["reading"] == "flat"
    # the window is the 5 points before the last 5, not every earlier point (test-engineer T3.4 r2 m1; theirs)
    assert np.isclose(X.flatness([9.0] * 10 + [0.1] * 5 + [0.4] * 5)["delta_flat"], 0.3)


@pytest.mark.parametrize("impl", ["single", "sb3"])
def test_training_is_deterministic_for_a_seed(impl):
    """Same seed, same world, same code: the same checkpoints, bit for bit, so a run from main can
    reproduce a scratch run's numbers. And training is random the way the design assumes (test-engineer
    T3.4 r2 M1; their checks): a different training seed gives different initial weights (learning rate 0, so
    nothing else can tell them apart), and every training episode has its own seed, with no seed shared
    between two training seeds. T3.5's variance estimate rests on that independence."""
    a, b = trained_checkpoint(impl=impl), trained_checkpoint(impl=impl)
    assert all(same(x, y) for x, y in zip(a, b, strict=True))
    w, fn = world(), (P.train if impl == "single" else S.train_sb3)
    x, y = (fn(views(w), [w], fixed=FIXED, seed=s, rollouts=1, hp=dict(TINY, lr=0.0), checkpoints=1)[0]["net"]
            for s in (0, 1))
    assert not torch.equal(x["pi.0.weight"], y["pi.0.weight"])

    def episode_seeds(seed, episodes=4):
        stores = [Recorded(w) for _ in range(2)]
        vec = P.SkuVec(stores, [w], FIXED, seed, TINY)
        vec.reset()
        for _ in range(w["T"] * episodes):
            vec.step(np.zeros((vec.n, 2), dtype=int))
        return [x for st_ in stores for x in st_.seeds]

    s0, s1 = episode_seeds(0), episode_seeds(1)
    assert len(s0) == 10 and len(set(s0)) == len(s0) and not set(s0) & set(s1)


def test_a_checkpoint_pickles(tmp_path):
    """T3.6 will keep checkpoints (D-0205 waits for the bucket): one must survive torch.save and load whole.
    The file goes to pytest's temporary folder and is deleted with it; nothing is kept."""
    ck = trained_checkpoint()[-1]
    torch.save(ck, tmp_path / "ck.pt")
    back = torch.load(tmp_path / "ck.pt", weights_only=False)
    assert same(ck, back)
    o = obs_of(world())
    a, b = P.Policy(back).act(o), P.Policy(ck).act(o)
    assert all(np.array_equal(a[k], b[k]) for k in ("price", "order"))


def test_sigterm_leaves_no_child_writing_to_the_run(tmp_path):
    """A run stopped by SIGTERM must take its pool workers and multiprocessing's resource tracker with it
    before it exits, so nothing writes to the run folder after the wrapper has hashed it
    (R-20261224-203022-bdb987). The oracle is stubbed so the script reaches its pool in seconds."""
    import os
    import signal
    import subprocess
    import time
    code = ("from experiments.ppo import crosscheck as X\n"
            "X.oracle_profit = lambda w, s: (1e9, {'restricted_skus': 0})\n"
            "X.main(['--budget', '40960', '--workers', '2', '--impls', 'single', '--seeds', '300', '301'])\n")
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")} | {
        "HARNESS_RUN_DIR": str(tmp_path), "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    log = tmp_path / "stdout.log"
    with open(log, "w") as out:
        proc = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT)
    try:
        kids, t0 = [], time.time()
        while len(kids) < 3 and time.time() - t0 < 120:   # two workers and the resource tracker
            time.sleep(0.2)
            kids = subprocess.run(["pgrep", "-P", str(proc.pid)], check=False, capture_output=True,
                                  text=True).stdout.split()
        assert len(kids) >= 3, f"the pool never started: {log.read_text()[-500:]}"
        proc.send_signal(signal.SIGTERM)
        assert proc.wait(timeout=30) == 143
        size, alive = log.stat().st_size, [int(k) for k in kids]
        for _ in range(50):
            alive = [k for k in alive if subprocess.run(["kill", "-0", str(k)], check=False,
                                                        capture_output=True).returncode == 0]
            if not alive:
                break
            time.sleep(0.1)
        assert alive == [], f"children alive after the parent exited: {alive}"
        time.sleep(1)
        assert log.stat().st_size == size, log.read_text()[-500:]
    finally:                                     # a failing run must not leave orphans training on
        if proc.poll() is None:
            proc.kill()
        for k in kids:
            subprocess.run(["kill", "-9", str(k)], check=False, capture_output=True)


ARM = """
import torch
from experiments.ppo import train as P


def make(observation_space, action_space, seed):
    ck = torch.load(CKPT, weights_only=False)
    pol = P.Policy(ck)

    def act(obs):
        return pol.act(obs)

    act.checkpoint, act.train_seed = ck, ck["train_seed"]
    return act
"""


@pytest.mark.parametrize("arm", ["ppo", "ppo-ref"])
def test_the_episode_runner_counts_with_this_file_as_d0240_says(tmp_path, monkeypatch, arm):
    """D-0240: experiments/evaluate.py checks train.py with env_spec 14.5's static check, calls
    train.features(obs) on each day's observation before the arm acts, and writes
    train.input_counts(days, act.checkpoint) and act.train_seed. Through the real runner, a checkpoint saved
    and loaded as a frozen arm would be gives the same profit and the same four counts as the checkpoint
    evaluator, on a nominal and on a lead-time-shifted world. The checkpoint file lives in pytest's
    temporary folder and is deleted with it (D-0205)."""
    from experiments import evaluate as ev
    src = (ROOT / "experiments" / "ppo" / "train.py").read_text()
    assert storegym.check_arm_source(arm, src) == []
    ev.check_modules(arm, {"experiments.ppo.train"})
    ck = trained_checkpoint()[-1]
    torch.save(ck, tmp_path / "ck.pt")
    (tmp_path / "arms").mkdir()
    (tmp_path / "arms" / f"{arm.replace('-', '_')}.py").write_text(ARM.replace("CKPT", repr(str(tmp_path / "ck.pt"))))
    monkeypatch.setattr(ev, "ARMS_DIR", tmp_path / "arms")
    for w in (world(), shifted_world()):
        s = ev.play(arm, w, 0, kind="dev", run_id="R", campaign=None)["summary"]
        mine = X.evaluate(ck, w, seeds=[0])[0]
        assert s["profit"] == mine["profit"] and s["train_seed"] == 0      # trained_checkpoint's seed
        assert {k: s[k] for k in ev.INPUT_COUNTS} == {k: mine[k] for k in ev.INPUT_COUNTS}
    assert s["held_input_days"] > 0          # the shifted world moved the held pipeline


# ------------------------------------------------------------------ the no-peek test (D-0146)
PINNED = {"age_bins": 61, "pipeline_bins": 16, "H": 1, "F": 1, "season_k": 0, "n_dept": 3}


def pinned(w):
    """A world at the observation shapes of the no-peek checkpoint. The input layout depends on these
    shapes and not on N; none of them moves the dynamics (A and P only add empty bins, H, F and season_k
    only shorten what the observation shows), so every mechanic K.worlds() varies is kept."""
    w = {**w, **PINNED}
    w["calendar"] = {"events": [row[:1] for row in w["calendar"]["events"][:w["T"] + 1]],
                     "snap": w["calendar"]["snap"][:w["T"] + 1]}
    return w


@functools.lru_cache(maxsize=1)
def no_peek_checkpoint():
    """A few rollouts of training on a nominal world at the pinned shapes (lead time 1, store terms at FIXED)."""
    w = pinned(K.make_world(n=3, t=10, sku={"lead_time": [1] * 3}))
    return P.train(views(w), [w], fixed=FIXED, seed=0, rollouts=3, hp=TINY, checkpoints=3)[-1]


def ppo_policy():
    pol = P.Policy(no_peek_checkpoint())   # a fresh policy for each episode (protocol 4.7)
    return lambda obs, t: pol.act(obs)


@given(K.worlds(), st.integers(0, 2**31), st.data())
def test_future_demand_parameters_do_not_reach_the_past(world, seed, data):
    """T2.2's no-peek test (tests/sim/test_no_peek.py, D-0146) with a trained train.Policy in place of the
    kit's policies: moving every demand parameter after day t leaves observations, infos and actions up to
    day t + 1 and rewards up to day t unchanged, and the move does reach the simulator."""
    world = pinned(world)
    if world["T"] < 2:
        return
    t = data.draw(st.integers(0, world["T"] - 2))
    factor = data.draw(st.sampled_from([math.log(50.0), -math.log(50.0)]))
    other = future_perturbed(world, t, factor)
    a = K.rollout(K.env_for(world), ppo_policy(), seed, world["T"])
    b = K.rollout(K.env_for(other), ppo_policy(), seed, world["T"])
    _same_up_to(a, b, t)
    assert not np.allclose(a.record["static_profit"], b.record["static_profit"], equal_nan=True), \
        "the perturbation must reach the simulator"


# ------------------------------------------------------------------ the decoder reads the true pipeline (prof-rl r1)
def old_rule(obs, ck):
    """The decoder before D-0216 was superseded: the network's mode, decoded on the held observation."""
    with torch.no_grad():
        logits, _ = P.Policy(ck).net(torch.as_tensor(P.encode(obs, ck)[0]))
    a = np.stack(P.mode(logits, ck["levels"]), axis=1)
    return P.decode(a, P.held_obs(obs, ck["fixed"]), ck["q_max"], ck["levels"])


def acts_equal(x, y):
    return all(np.array_equal(x[k], y[k]) for k in ("price", "order"))


def test_the_decoder_change_leaves_every_action_unchanged_while_the_pipeline_is_empty():
    """The cross-check (R-20261225-004403-5fd625) ran with every lead time 1, so the pipeline was empty on
    every observation it trained or evaluated on. On all 1,200 observations of t34-reduced-1's 20 evaluation
    episodes, played by a trained policy, the new rule's action equals the old rule's, and so does the
    decoded order at every one of the 21 levels for every SKU."""
    rw = X.reduced_world()
    ck = P.train(X.train_views(rw, TINY["n_stores"]), [rw], fixed=X.fixed_of(rw), seed=0, rollouts=3, hp=TINY,
                 checkpoints=3)[-1]
    seen = 0
    for seed in X.EVAL_SEEDS:
        view = storegym.ArmView(storegym.StoreEnv(world=rw))
        pol, (obs, _), done = P.Policy(ck), view.reset(seed=seed), False
        while not done:
            assert not obs["pipeline"].any()
            new = pol.act(obs)
            assert acts_equal(new, old_rule(obs, ck))
            for level in range(ck["levels"] + 1):
                a = np.stack([np.full(len(obs["capacity"]), 5), np.full(len(obs["capacity"]), level)], axis=1)
                assert acts_equal(P.decode(a, obs, ck["q_max"], ck["levels"]),
                                  P.decode(a, P.held_obs(obs, ck["fixed"]), ck["q_max"], ck["levels"]))
            obs, _, _, done, _ = view.step(new)
            seen += 1
    assert seen == 20 * rw["T"]


def test_the_network_does_not_read_stock_on_order_and_the_decoder_does():
    """D-0258's split (test-engineer T3.4 r1 M2, written for the decoder before D-0258 and turned round for
    it; their check). With the pipeline full and emptied, the network's input is the same, while the order
    differs: the policy is set to the top level, so its order fills the room under capacity, which stock on
    order shrinks."""
    ck = copy.deepcopy(trained_checkpoint()[-1])
    ck["net"]["pi_out.bias"][P.PRICES + ck["levels"]] = 1e3       # always the top order level
    full = moved_obs()
    bare = {**full, "pipeline": np.zeros_like(full["pipeline"])}
    assert np.array_equal(P.encode(full, ck)[0], P.encode(bare, ck)[0])
    pol = P.Policy(ck)
    a, b = pol.act(full), pol.act(bare)
    assert np.array_equal(a["price"], b["price"]) and (a["order"] <= b["order"]).all() and (a["order"] < b["order"]).any()


def test_each_features_declared_sources_are_the_fields_it_reads():
    """The held set (4.3) and describe()'s stock-on-order record are computed from each feature's declared
    sources, so a feature that reads a field it does not declare would put an unheld pipeline into the
    network unseen (test-engineer T3.4 r1 M2; their check, made an equality). list_price may be read only
    for the number of SKUs. And each SKU's row holds the documented values of its own fields: unit counts
    over its own capacity, unit cost over its own list price, every other field raw, the store's fields the
    same in every row (test-engineer T3.4 r2 M3; their check)."""
    o = played(world(n=4))
    x, names, n = P.features(o), P.columns(o), 4
    cap = np.asarray(o["capacity"], float)[:, None]
    want = {f"{f}/capacity": np.asarray(o[f], float).reshape(n, -1) / cap
            for f in ("case_pack", "on_hand", "sales_hist", "spoiled_hist")}
    want |= {f: np.asarray(o[f], float).reshape(n, -1) for f in ("category", "list_price", "lead_time", "shelf_life",
             "price_range", "capacity", "pipeline", "price_hist", "soldout_hist")}
    want |= {f: np.broadcast_to(np.asarray(o[f], float).reshape(1, -1), (n, np.size(o[f])))
             for f in ("weekday", "day_of_year", "season", "cal_events", "cal_snap", "order_fee", "holding_rate",
                       "disposal_rate", "pricing_regime")}
    want["unit_cost/list_price"] = (o["unit_cost"] / o["list_price"])[:, None]
    assert set(want) == set(names)
    for k, v in want.items():
        assert np.allclose(x[:, names == k], v), k
    class Spy(dict):
        def __getitem__(self, k):
            self.seen.add(k)
            return dict.__getitem__(self, k)

    for f in P.FEATURES:
        o = Spy(obs_of(world()))
        o.seen = set()
        f.value(o)
        assert set(f.sources) <= o.seen and o.seen - set(f.sources) <= {"list_price"}, f.name


def test_the_decoder_counts_stock_on_order_at_a_longer_lead_time():
    """Not vacuous: with true lead time 2 the pipeline holds yesterday's order, and the new rule orders less
    than the old one on some day, because it counts that stock; describe() says what the decoder reads."""
    ck = trained_checkpoint()[-1]
    env = storegym.StoreEnv(world=shifted_world())
    view, pol = storegym.ArmView(env), P.Policy(ck)
    obs, _ = view.reset(seed=0)
    differ = 0
    for _ in range(10):
        new, old = pol.act(obs), old_rule(obs, ck)
        assert (new["order"] <= old["order"]).all() and np.array_equal(new["price"], old["price"])
        differ += int(not acts_equal(new, old))
        obs, *_ = view.step(new)
    assert differ > 0
    d = P.describe(obs_of(world()))["action_decoder"]
    assert d["reads_stock_on_order"] is True and "pipeline" in d["reads"] and d["observation"] == "unheld"
    assert P.describe(obs_of(world()))["stock_on_order_read_by_an_unheld_input"] is False


def test_sb3s_own_training_diagnostics_are_kept():
    """prof-rl r1 minor: the library's KL, clip fraction, entropy and explained variance after each update go
    to on_update, as the single file's do, so a run's diagnostics.jsonl can compare the learners directly."""
    w, log = world(), []
    S.train_sb3(views(w), [w], fixed=FIXED, seed=0, rollouts=3, hp=TINY, checkpoints=3,
                on_update=lambda k, s: log.append((k, s)))
    assert [k for k, _ in log] == [1, 2, 3]
    assert all({"approx_kl", "clip_fraction", "entropy_loss", "explained_variance"} <= set(s) for _, s in log)



# ------------------------------------------------------------------ the shared adapter, the learner, the anchor
SKU_FIELDS = ("category", "list_price", "unit_cost", "case_pack", "lead_time", "shelf_life", "price_range", "capacity",
              "on_hand", "pipeline", "sales_hist", "price_hist", "soldout_hist", "spoiled_hist")


def played(w, seed=3, days=6):
    """An observation after a few days of random play, so stock, sales and prices differ between SKUs."""
    env = storegym.StoreEnv(world=w)
    obs, _ = env.reset(seed=seed)
    act = K.random_policy(5, q_max=4)
    for t in range(days):
        obs, *_ = env.step(act(obs, t))
    return obs


class Recorded:
    """An arm view that keeps, for the test, every episode seed it is given and each episode's record at
    truncation (before the adapter resets the store)."""

    def __init__(self, w):
        self.env = storegym.StoreEnv(world=w)
        self.view = storegym.ArmView(self.env, train=True)
        self.action_space, self.seeds, self.records, self.last = self.view.action_space, [], [], None

    def reset(self, *, seed=None, options=None):
        self.seeds.append(seed)
        return self.view.reset(seed=seed, options=options)

    def step(self, action):
        out = self.view.step(action)
        self.last = out[0]
        if out[3]:
            self.records.append(self.env.episode_record())
        return out


def test_the_adapter_routes_rewards_actions_terminals_and_seeds():
    """train.SkuVec, the part both learners share and the cross-check cannot see (test-engineer T3.4 r1 M1;
    their check, rewritten). Over one 10-day episode of two stores: each SKU's reward is its own terms in its
    store's record, over its own list_price x capacity; each store's applied prices and requested orders are
    the decoded actions of its own rows; each terminal observation is the store's last observation as the
    normaliser encodes it, not the next episode's first; and every training episode seed is at least 2^32,
    so none can be an evaluation seed (crosscheck.EVAL_SEEDS, 5000 to 5019, or any other below 2^32)."""
    w = world()
    stores = [Recorded(w) for _ in range(2)]
    vec = P.SkuVec(stores, [w], FIXED, 0, TINY)
    vec.reset()
    first, rng, rewards, wanted = [dict(o) for o in vec.obs], np.random.default_rng(0), [], []
    for _ in range(w["T"]):
        a = np.stack([rng.integers(0, P.PRICES, 6), rng.integers(0, TINY["levels"] + 1, 6)], axis=1)
        wanted.append([P.decode(a.reshape(2, 3, 2)[j], vec.obs[j], vec.q_max, TINY["levels"]) for j in range(2)])
        _, r, done, terminal = vec.step(a)
        rewards.append(r.reshape(2, 3))
    assert done.all() and sorted(terminal) == list(range(6))
    for j, store in enumerate(stores):
        rec = store.records[0]
        own = rec["revenue"] - rec["cogs"] - rec["spoilage_cost"] - rec["disposal_cost"] - rec["holding_cost"] - rec["order_cost"]
        assert np.allclose(np.array(rewards)[:, j], own / (first[j]["list_price"] * first[j]["capacity"]), atol=1e-6)
        assert np.array_equal(rec["order_requested"], [x[j]["order"] for x in wanted])
        assert np.array_equal(rec["price_index"], [x[j]["price"] for x in wanted])
    last = np.vstack([P.normalise(P.features(store.last), vec.enc.state()) for store in stores]).astype(np.float32)
    assert np.array_equal(np.stack([terminal[i] for i in range(6)]), last)
    seeds = [x for store in stores for x in store.seeds]
    assert len(seeds) == 4 and min(seeds) >= 2**32 and not set(seeds) & set(X.EVAL_SEEDS)


def test_an_update_in_minibatches_equals_sb3s_own_update(monkeypatch):
    """The learner against the library's own code (test-engineer T3.4 r1 M3 and r2 M2; their checks). Same
    starting weights, same rollout, 4 minibatches in each of 3 epochs, and the same minibatches on both sides
    (SB3's permutation is set to ours, mapped from our time-major rows to its env-major ones): train.update and
    SB3's PPO.train() end on the same weights, within float error, while the weights move far more than that.
    The entropy term (ent_coef 0.05), the surrogate clip (clip fraction above 0) and the gradient-norm clip
    (max_grad_norm 0.05) are all active, and every minibatch, its shuffling and its own advantage
    normalisation count, so a fault in any of them shows. This replaces round 1's one-minibatch comparison."""
    from stable_baselines3.common.logger import configure
    w = world()
    hp = dict(TINY, n_steps=16, n_minibatches=4, n_epochs=3, lr=3e-3, ent_coef=0.05, max_grad_norm=0.05)
    m = S.model_for(views(w), [w], fixed=FIXED, seed=0, hp=hp)
    m.set_logger(configure(None, []))
    vec = P.SkuVec(views(w), [w], FIXED, 0, hp)
    z = vec.reset()
    net = P.ActorCritic(vec.d, hp["levels"])
    net.load_state_dict(S.export(m.policy))
    opt = torch.optim.Adam(net.parameters(), lr=hp["lr"], eps=hp["adam_eps"])
    roll = P.collect(vec, net, z, np.ones(vec.n, dtype=np.float32), hp)
    buf = m.rollout_buffer
    buf.reset()
    for t in range(hp["n_steps"]):
        buf.add(roll["obs"][t], roll["actions"][t], roll["rewards"][t], roll["starts"][t],
                torch.tensor(roll["values"][t]), torch.tensor(roll["logp"][t]))
    buf.compute_returns_and_advantage(torch.tensor(roll["last_values"]), roll["dones"])
    T, n = hp["n_steps"], vec.n
    perms = [np.random.default_rng(e).permutation(T * n) for e in range(hp["n_epochs"])]

    class Ours:
        def __init__(self):
            self.epoch = -1

        def permutation(self, size):
            self.epoch += 1
            return perms[self.epoch]

    start = {k: v.clone() for k, v in net.state_dict().items()}
    stats = P.update(net, opt, roll, hp, Ours())
    order = iter(perms)

    def theirs(size):                        # our time-major row q is SB3's env-major row (q % n) * T + q // n
        q = next(order)
        return (q % n) * T + q // n

    monkeypatch.setattr(np.random, "permutation", theirs)
    m._current_progress_remaining = 1.0
    m.train()
    monkeypatch.undo()
    theirs, ours = S.export(m.policy), net.state_dict()
    gap = max(float((ours[k] - theirs[k]).abs().max()) for k in ours)
    step = max(float((ours[k] - start[k]).abs().max()) for k in ours)
    assert stats["clipfrac"] > 0 and gap < 1e-4 and step > 1e-2, (gap, step, stats["clipfrac"])


def test_the_naive_anchor_is_the_runners_naive_arm():
    """crosscheck.naive_profit, which sets the NS scale, plays protocol 4.5's naive exactly as T2.8's tested
    arm does through experiments/evaluate.py (test-engineer T3.4 r1 M3; their check), on two of the
    cross-check's own evaluation seeds."""
    from experiments import evaluate as ev
    w = X.reduced_world()
    for seed in (5000, 5007):
        assert X.naive_profit(w, seed) == ev.play("naive", w, seed, kind="dev", run_id="R", campaign=None)["summary"]["profit"]


def test_the_policy_is_shared_across_skus_and_reads_each_skus_own_row():
    """The acceptance's shared per-SKU policy (test-engineer T3.4 r2 M3; their check). With weights perturbed so
    that the action really depends on the row, permuting the SKUs permutes the actions, and changing one SKU's
    stock and sales changes that SKU's network input and no other's."""
    ck = trained_checkpoint(world(n=5))[-1]
    torch.manual_seed(1)
    ck["net"] = {k: t + 0.5 * torch.randn_like(t) for k, t in ck["net"].items()}
    obs, pol, rng = played(world(n=5)), P.Policy(ck), np.random.default_rng(0)
    a = pol.act(obs)
    for _ in range(5):
        perm = rng.permutation(5)
        b = pol.act({k: (np.asarray(v)[perm] if k in SKU_FIELDS else v) for k, v in obs.items()})
        assert all(np.array_equal(a[k][perm], b[k]) for k in a)
    z = P.encode(obs, ck)[0]
    for i in range(5):
        o = {k: np.array(v, copy=True) for k, v in obs.items()}
        o["on_hand"][i] += 3
        o["sales_hist"][i] += 2
        assert np.flatnonzero((P.encode(o, ck)[0] != z).any(axis=1)).tolist() == [i]


def test_one_rollout_equals_sb3s_own_collect():
    """Returns and advantages where V differs between steps and rows (test-engineer T3.4 r2 B1; their check).
    From the same weights, perturbed so that V varies, and the same torch seed, one rollout of train.collect
    equals SB3's own collect_rollouts on the same adapter: observations, actions and episode starts exactly,
    and the rewards with the bootstrap at truncation, the values, the log-probs, the advantages and the returns
    within float error. The rollout crosses one truncation and ends mid-episode, so both the truncation
    bootstrap and the rollout-end bootstrap are compared, row by row."""
    from stable_baselines3.common.callbacks import BaseCallback

    class Nothing(BaseCallback):
        def _on_step(self):
            return True

    w, hp = world(), dict(TINY, n_steps=15)
    m = S.model_for(views(w), [w], fixed=FIXED, seed=4, hp=hp)
    vec = P.SkuVec(views(w), [w], FIXED, 4, hp)
    z = vec.reset()
    with torch.no_grad():
        for p in m.policy.parameters():
            p.add_(0.3 * torch.randn_like(p))
    net = P.ActorCritic(vec.d, hp["levels"])
    net.load_state_dict(S.export(m.policy))
    torch.manual_seed(9)
    roll = P.collect(vec, net, z, np.ones(vec.n, dtype=np.float32), hp)
    _, callback = m._setup_learn(10**6, Nothing())
    torch.manual_seed(9)
    assert m.collect_rollouts(m.env, callback, m.rollout_buffer, n_rollout_steps=hp["n_steps"])
    b = m.rollout_buffer
    assert np.array_equal(b.actions, roll["actions"]) and np.array_equal(b.observations, roll["obs"])
    assert np.array_equal(b.episode_starts, roll["starts"]) and roll["starts"][1:].any() and not roll["dones"].any()
    assert np.allclose(b.rewards, roll["rewards"], atol=1e-6) and np.allclose(b.values, roll["values"], atol=1e-6)
    assert np.allclose(b.log_probs, roll["logp"], atol=1e-6)
    assert np.ptp(roll["values"], axis=1).min() > 0 and np.ptp(roll["values"], axis=0).min() > 0   # V really varies
    adv, ret = P.gae(roll["rewards"], roll["values"], roll["starts"], roll["last_values"], roll["dones"], hp["gamma"],
                     hp["gae_lambda"])
    assert np.allclose(b.advantages, adv, atol=1e-5) and np.allclose(b.returns, ret, atol=1e-5)


def test_training_visits_every_world_it_is_given():
    """T3.5 trains on many train worlds through one adapter: given three worlds, training episodes are drawn
    from all three (test-engineer T3.4 r2 M1; their check)."""
    worlds, seen = [dict(world(), world_id=f"w{i}") for i in range(3)], []

    class Seen(Recorded):
        def reset(self, *, seed=None, options=None):
            seen.append(options["world"]["world_id"])
            return super().reset(seed=seed, options=options)

    vec = P.SkuVec([Seen(worlds[0]) for _ in range(2)], worlds, FIXED, 0, TINY)
    vec.reset()
    for _ in range(worlds[0]["T"] * 15):
        vec.step(np.zeros((vec.n, 2), dtype=int))
    assert set(seen) == {"w0", "w1", "w2"}


def test_evaluation_encodes_an_observation_as_training_did():
    """4.3: at x = x_train an input is exactly what the network saw in training, with the normaliser as it
    stands at k (test-engineer T3.4 r2 M5; their check). After an encoder has trained on one observation,
    encode() of each next observation equals the encoder's own training encoding of it (exactly outside C_run,
    within float error inside), including a rarely filled stock bin that the clip acts on, so evaluation uses
    the training clip and the training statistics."""
    enc, base = P.Encoder(FIXED), obs_of(world())
    for _ in range(300):
        enc.observe([base])
    rare = {**base, "on_hand": np.array(base["on_hand"], copy=True)}
    rare["on_hand"][0, 3] += 1
    for x in (played(world()), rare, base):
        z = enc.observe([x]).astype(np.float32)
        ck = enc.state()
        e = P.encode(x, ck)[0]
        free = ~ck["c_run"]
        assert np.array_equal(e[:, free], z[:, free]) and np.allclose(e, z, atol=1e-5)
    assert np.abs(z).max() <= P.CLIP
