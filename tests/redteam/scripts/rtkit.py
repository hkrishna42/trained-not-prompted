"""Shared pieces of the T2.9a attack scripts. Made-up stores only (tests/sim/simkit.py's make_world), family train.
Every number these scripts print is scratch: it never reaches the paper.

Run any script with  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PYTHONPATH=<clone>/src:<clone>:<clone>/tests/sim:<scripts>
"""
import numpy as np
import storegym
from simkit import make_world, rollout  # noqa: F401  (re-exported)
from storegym import world as _w
from storegym.env import GRID, quantile

assert _w._RUN_KIND is None and _w._DECLARED is None, "run these outside ./h run exec"
LIST = 5


def store(seed=0, n=20, t=180, *, regime="free", q_max=10**9, **over):
    """A made-up store in env_spec 15's shape: classes 30/30/40, packs 4 and 12, lead time 1, margins inside P30's
    band with |beta| = r/g (5.2), a weekday wave and SNAP and event lifts. Every value is invented here."""
    rng = np.random.default_rng([seed, 29])
    w, f = 28, 14
    short, med = round(0.3 * n), round(0.3 * n)
    perish = np.arange(n) < short + med
    shelf = np.r_[rng.integers(3, 8, short), rng.integers(8, 22, med), np.zeros(n - short - med, int)]
    g = np.where(perish, rng.uniform(0.25, 0.45, n), rng.uniform(0.15, 0.35, n))
    price = np.round(rng.uniform(1.0, 9.0, n), 2)
    cost = np.round(price * (1 - g), 2)
    r = np.exp(rng.uniform(-0.36, 0.36, n))
    mu = np.exp(rng.normal(1.0, 0.8, n))
    days = np.arange(-w, t + f)
    events, snap = (rng.random((t + f, 2)) < 0.03).astype(int), ((np.arange(t + f) % 30) < 10).astype(int)
    lb = np.log(mu)[None, :] + 0.25 * np.sin(2 * np.pi * days[:w + t] / 7)[:, None]
    lb[w:] += 0.5 * events[:t, :1] + 0.1 * snap[:t, None]
    world = make_world(n, t, w, w, f, params_seed=seed, family="train", world_id=f"redteam-{seed}", q_max=q_max,
                       pricing_regime=regime,
                       calendar={"events": events.tolist(), "snap": snap.tolist()},
                       sku={"list_price": price.tolist(), "unit_cost": cost.tolist(),
                            "case_pack": np.where(perish, 4, 12).tolist(), "lead_time": [1] * n, "shelf_life": shelf.tolist(),
                            "price_range": [[0, 7]] * n, "log_base": lb.tolist(),
                            "elasticity": (-r * price / (price - cost)).tolist(),
                            "dispersion": rng.uniform(0.5, 8.0, n).tolist(), "draw_r": r.tolist()})
    world.update(over)
    return world


def play(world, seed, make, **given):
    """One episode through an arm view; `make` has the arms' interface. Returns the episode record."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act = make(view.observation_space, view.action_space, seed, **given)
    obs, _ = view.reset(seed=seed)
    done = False
    while not done:
        obs, _, _, done, _ = view.step(act(obs))
    return env.episode_record()


def profit(rec):
    return float(rec["reward"].sum())


def no_cost_ceiling(world, seed):
    """Per SKU: the most any policy could earn if every unit sold cost only its unit cost and stock never ran out,
    knowing every shock: sum over days of max over allowed prices of (p - c) D(p), or 0. Above it is a bug."""
    env = storegym.StoreEnv(world=world)
    env.reset(seed=seed)
    b, tr = env._world.book, env._world.true
    W, T = b.W, b.T
    best = np.zeros((T, b.N))
    for j in range(len(GRID)):
        p = b.cents[:, j] / 100
        ok = (j >= b.lo) & (j <= b.hi)
        lift = np.minimum((p / b.p_ref) ** tr.beta, tr.lambda_max)
        D = quantile(env._u[W:], env._lam[W:] * lift, tr.k, tr.pi)
        best = np.maximum(best, np.where(ok, (p - tr.c) * D, 0.0))
    return best.sum(axis=0)


def sku_profit(rec):
    return sum(s * rec[k].sum(axis=0) for s, k in (
        (1, "revenue"), (-1, "cogs"), (-1, "spoilage_cost"), (-1, "disposal_cost"), (-1, "holding_cost"),
        (-1, "order_cost"), (-1, "lost_sales_penalty"), (-1, "terminal_adjustment")))


def base_stock(target_days, price=LIST, *, markdown=None, last=None):
    """Order up to target_days (short, medium, non-perishable) of the last 28 days' mean sales. markdown = (days left,
    index): units with at most that many sale days left push the price down. last(t, action, obs) edits an action."""
    def make(osp, asp, seed):
        qm, t = int(asp["order"].nvec[0]) - 1, -1

        def act(obs):
            nonlocal t
            t += 1
            life = obs["shelf_life"]
            cls = np.where(life == 0, 2, np.where(life <= 7, 0, 1))
            keep = obs["soldout_hist"] == 0
            mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
            ip = obs["on_hand"].sum(1) + obs["pipeline"].sum(1)
            q = np.clip(np.ceil((mu * np.asarray(target_days)[cls] - ip) / obs["case_pack"]), 0, qm).astype(np.int64)
            p = np.full(len(q), price, dtype=np.int64)
            if markdown:
                left = life[:, None] - np.arange(obs["on_hand"].shape[1])
                old = (obs["on_hand"] * ((life[:, None] > 0) & (left <= markdown[0]))).sum(1)
                p = np.where(old > mu * markdown[0], markdown[1], p)
            a = {"price": p, "order": q}
            return last(t, a, obs) if last else a
        return act
    return make
