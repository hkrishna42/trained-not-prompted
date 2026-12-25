"""`ppo`, attempt 0 (T3.4): single-file PPO with a shared per-SKU policy and bounded actions.

What the arm is, in order (protocol 4.3: the hold, the substitution and the normaliser are part of it):

1. Layout. Every SKU is one sample. Its network input row is its own fields of env_spec 10 followed by
   the store's fields, through the fixed feature map FEATURES: unit counts are divided by the SKU's
   capacity, the unit cost by the list price, and every other field passes through raw. One network,
   shared by every SKU position, maps a row to that SKU's price and order. SKUs are independent (L1), so
   nothing else couples them.
2. The hold (D-0159). An input is in C when env_spec's rules fix every source field it reads (FIXED_G1 at
   the G1 values; T2.6's list confirms it before G2). Its value is set to the fixed value on the feature
   map's un-normalised output, before the normaliser. The map itself runs on the unheld observation, and
   so does the action decoder (D-0258): the network has no trained response to stock on order, but the
   decoder's inventory position counts it, as H*'s formula does.
3. The normaliser. A running mean and variance per input column, pooled over SKU positions and stores
   (the update of SB3's RunningMeanStd), clipped at CLIP <= 10 (D-0175). It updates only in training.
4. C_run (D-0168, D-0170). The trainer tracks, per column pooled over positions, whether an input outside C
   ever took a second value. A checkpoint carries C_run and x_train as they stand then. At evaluation such
   an input enters as its normalised training value plus (x - x_train) / s, with s its structural scale
   (scales()), never clipped.
5. Rewards. The view gives the store's reward. Each SKU's share is rebuilt from the next observation by
   env_spec 7's formula, checked to sum to the view's reward on every training day, and divided by the
   SKU's list_price x capacity, a structural scale with no estimated spread.
6. Actions, bounded: a price index clipped into [lo, hi], and an order-up-to level j of 0..LEVELS as a
   share j / LEVELS of capacity, ordered in whole cases, never above the room under capacity or Q_max.
7. PPO: GAE(lambda) with a bootstrap of V(o_T) at truncation, the clipped surrogate, separate actor and
   critic MLPs with orthogonal initialisation, Adam: the algorithm and defaults of Stable-Baselines3
   2.9.2's PPO, which sb3_ref.py runs as the library cross-check.

The arm gets arm views from a runner (env_spec 14.5); this file never builds the simulator. Everything it
trains under D-0205 is disposable: checkpoints live in memory and nothing here writes them to disk.
"""
from collections import namedtuple
from itertools import pairwise

import numpy as np
import torch
from torch import nn
from torch.distributions import Categorical

HP = {  # attempt 0's hyperparameters: SB3 2.9.2's PPO defaults, with rollout and minibatch sizes per store
    "n_stores": 8, "n_steps": 256, "n_minibatches": 32, "n_epochs": 10, "lr": 3e-4, "adam_eps": 1e-5, "gamma": 0.99,
    "gae_lambda": 0.95, "clip_range": 0.2, "ent_coef": 0.0, "vf_coef": 0.5, "max_grad_norm": 0.5, "hidden": (64, 64),
    "levels": 20}
CLIP, EPS, COUNT0 = 10.0, 1e-8, 1e-4   # the normaliser's clip and epsilon, and its prior count (as SB3's)
PRICES = 8                              # grid levels (P06); the same in every world (D-0139)
# 4.3's held set at the G1 values, by field: lead time 1 everywhere leaves pipeline empty; P32, P31, P45
# and P47 at their values. ponytail: whole fields only; per-bin entries if T2.6's list ever needs them.
FIXED_G1 = {"pipeline": 0.0, "lead_time": 1.0, "order_fee": 0.25, "holding_rate": 0.25, "disposal_rate": 0.0,
            "pricing_regime": 0.0}

Feature = namedtuple("Feature", "name sources value scale")  # value(obs) -> (N or 1, width); scale: 4.3's list


def capacity(o):
    return o["capacity"][:, None]


def list_price(o):
    return o["list_price"][:, None]


def _store(f):
    return lambda o: np.asarray(o[f], dtype=np.float64).reshape(1, -1)


def _sku(f):
    return lambda o: np.asarray(o[f], dtype=np.float64).reshape(len(o["list_price"]), -1)


def _per_cap(f):
    return lambda o: _sku(f)(o) / capacity(o)


FEATURES = (
    Feature("weekday", ("weekday",), _store("weekday"), 1.0),
    Feature("day_of_year", ("day_of_year",), _store("day_of_year"), 366.0),
    Feature("season", ("season",), _store("season"), 1.0),
    Feature("cal_events", ("cal_events",), _store("cal_events"), 1.0),
    Feature("cal_snap", ("cal_snap",), _store("cal_snap"), 1.0),
    Feature("order_fee", ("order_fee",), _store("order_fee"), None),       # in C by rule: needs no scale
    Feature("holding_rate", ("holding_rate",), _store("holding_rate"), 1.0),
    Feature("disposal_rate", ("disposal_rate",), _store("disposal_rate"), 1.0),
    Feature("pricing_regime", ("pricing_regime",), _store("pricing_regime"), 1.0),
    Feature("category", ("category",), _sku("category"), 1.0),
    Feature("list_price", ("list_price",), _sku("list_price"), list_price),
    Feature("unit_cost/list_price", ("unit_cost", "list_price"),
            lambda o: (o["unit_cost"] / o["list_price"])[:, None], 1.0),
    Feature("case_pack/capacity", ("case_pack", "capacity"), _per_cap("case_pack"), 1.0),
    Feature("lead_time", ("lead_time",), _sku("lead_time"), None),          # in C by rule: needs no scale
    Feature("shelf_life", ("shelf_life",), _sku("shelf_life"), 30.0),
    Feature("price_range", ("price_range",), _sku("price_range"), 7.0),
    Feature("capacity", ("capacity",), _sku("capacity"), capacity),
    Feature("on_hand/capacity", ("on_hand", "capacity"), _per_cap("on_hand"), 1.0),
    Feature("pipeline", ("pipeline",), _sku("pipeline"), capacity),
    Feature("sales_hist/capacity", ("sales_hist", "capacity"), _per_cap("sales_hist"), 1.0),
    Feature("price_hist", ("price_hist",), _sku("price_hist"), 1.0),
    Feature("soldout_hist", ("soldout_hist",), _sku("soldout_hist"), 1.0),
    Feature("spoiled_hist/capacity", ("spoiled_hist", "capacity"), _per_cap("spoiled_hist"), 1.0),
)


# ------------------------------------------------------------------ feature map, hold, normaliser, counts
def held_names(fixed, specs=FEATURES):
    """4.3's rule: an input built only from fixed fields is fixed; one that reads any other field is not."""
    return tuple(f.name for f in specs if set(f.sources) <= set(fixed))


def held_obs(obs, fixed):
    return {**obs, **{k: np.full_like(np.asarray(obs[k], dtype=np.float64), v) for k, v in fixed.items()}}


def features(obs, specs=FEATURES, fixed=None, held=()):
    """The un-normalised network inputs, (N, d). Outputs named in `held` are computed from the fixed values."""
    n, fo = len(obs["list_price"]), held_obs(obs, fixed) if held else obs
    blocks = [f.value(fo if f.name in held else obs) for f in specs]
    return np.hstack([np.broadcast_to(b, (n, b.shape[1])) for b in blocks]).astype(np.float64)


def columns(obs, specs=FEATURES):
    """Each input column's feature name: an env_spec 10 field or a feature-map output."""
    return np.concatenate([[f.name] * f.value(obs).shape[1] for f in specs])


def scales(obs, specs=FEATURES):
    """4.3's structural scale of each input, (N, d), read from this observation; NaN where none applies."""
    n, out = len(obs["list_price"]), []
    for f in specs:
        w = f.value(obs).shape[1]
        s = np.nan if f.scale is None else f.scale(obs) if callable(f.scale) else f.scale
        out.append(np.broadcast_to(np.asarray(s, dtype=np.float64).reshape(-1, 1), (n, w)))
    return np.hstack(out)


def clipped(v, clip=CLIP):
    return np.clip(v, -clip, clip)


def normalise(x, ck):
    return clipped((x - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"]), ck["clip"])


class Encoder:
    """Training side of items 2 to 4: holds C, updates the normaliser and tracks C_run on every training
    observation, and snapshots all three for a checkpoint."""

    def __init__(self, fixed, specs=FEATURES, clip=CLIP, eps=EPS):
        if clip is None or not 0 < clip <= 10:
            raise ValueError(f"the normaliser divides by an estimated spread, so it clips at most at 10 (D-0175): {clip}")
        self.fixed, self.specs, self.clip, self.eps = dict(fixed), specs, float(clip), eps
        self.held, self.batches, self.names = held_names(fixed, specs), 0, None

    def observe(self, obs_list):
        raw = np.vstack([features(o, self.specs) for o in obs_list])
        if self.names is None:
            self.names = columns(obs_list[0], self.specs)
            self.held_cols = np.isin(self.names, self.held)
            held_row = features(obs_list[0], self.specs, self.fixed, self.held)[0]   # held outputs read fixed fields only
            self.fixed_row = np.where(self.held_cols, held_row, 0.0)
            self.mean, self.var, self.count = np.zeros(raw.shape[1]), np.ones(raw.shape[1]), COUNT0
            self.first, self.varied = raw[0].copy(), np.zeros(raw.shape[1], dtype=bool)
        x = np.where(self.held_cols, self.fixed_row, raw)                          # the hold
        if not np.array_equal(raw[:, self.held_cols], x[:, self.held_cols]):
            moved = sorted(set(self.names[self.held_cols & (raw != x).any(axis=0)]))
            raise ValueError(f"a held input moved in training ({moved}): C is wrong for these worlds (protocol 4.3)")
        self.varied |= (raw != self.first).any(axis=0)
        bm, bv, bc = x.mean(axis=0), x.var(axis=0), x.shape[0]   # SB3's RunningMeanStd.update
        delta, tot = bm - self.mean, self.count + bc
        self.mean = self.mean + delta * bc / tot
        self.var = (self.var * self.count + bv * bc + delta**2 * self.count * bc / tot) / tot
        self.count, self.batches = tot, self.batches + 1
        return normalise(x, {"mean": self.mean, "var": self.var, "eps": self.eps, "clip": self.clip})

    def state(self):
        return {"names": self.names, "held_cols": self.held_cols, "fixed_row": self.fixed_row.copy(),
                "c_run": ~self.varied & ~self.held_cols, "first": self.first.copy(), "mean": self.mean.copy(),
                "var": self.var.copy(), "count": self.count, "clip": self.clip, "eps": self.eps,
                "observed_batches": self.batches, "fixed": dict(self.fixed)}


def substitute(raw, scale, ck):
    """Evaluation's encoding of raw inputs (N, d): hold C, normalise as frozen at the checkpoint, and enter
    each input in C_run as its normalised training value plus (x - x_train) / s, unclipped (D-0168)."""
    c = ck["c_run"]
    if np.isnan(scale[:, c]).any():
        raise ValueError(f"an input with no structural scale is in C_run: {sorted(set(ck['names'][c & np.isnan(scale).any(0)]))}")
    z = normalise(np.where(ck["held_cols"], ck["fixed_row"], raw), ck)
    z[:, c] = clipped((ck["first"] - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"]), ck["clip"])[c] + (raw - ck["first"])[:, c] / scale[:, c]
    return z


def encode(obs, ck, specs=FEATURES):
    """(network input z, raw inputs) for one observation at evaluation. Nothing in `ck` changes. A
    checkpoint stores its column names, not the map's functions (so it pickles); they must match."""
    raw = features(obs, specs)
    if not np.array_equal(columns(obs, specs), ck["names"]):
        raise ValueError("the observation's layout differs from the checkpoint's")
    return substitute(raw, scales(obs, specs), ck).astype(np.float32), raw


def input_counts(days, ck):
    """Protocol 5.1's four counts for one episode from its raw inputs, days (T, N, d), against the
    checkpoint's C, C_run and normaliser (4.3, D-0159, D-0170, D-0172). Under the shared layout a network
    input is one entry of one SKU position's row, so a store field counts once per position."""
    held, c_run = ck["held_cols"], ck["c_run"]
    other = ~held & ~c_run
    at_clip = (np.abs((days - ck["mean"]) / np.sqrt(ck["var"] + ck["eps"])) >= ck["clip"]) & other
    T, N = days.shape[:2]
    return {"held_input_days": int((days[..., held] != ck["fixed_row"][held]).any(axis=(1, 2)).sum()),
            "untrained_input_days": int((days[..., c_run] != ck["first"][c_run]).any(axis=(1, 2)).sum()),
            "clip_input_days": int(at_clip.any(axis=(1, 2)).sum()),
            "clip_input_days_by_field": {
                str(f): {"clipped": int(at_clip[..., ck["names"] == f].sum()),
                         "input_days": int(T * N * (other & (ck["names"] == f)).sum())}
                for f in dict.fromkeys(ck["names"])}}


# ------------------------------------------------------------------ rewards and actions
def sku_rewards(obs, nxt, r):
    """env_spec 7's r_t split by SKU, from the morning's observation and the next one (book values equal
    true values on train worlds): (p - c) s - (1 + d) c z - h I_end - K 1(q > 0). The lost-sale penalty and
    the terminal adjustment are not observable, so the shares must sum to the view's r_t, or this raises
    (it does at pi_L = 0 and v_T = 1, the values of P44 and P46)."""
    cents = np.rint(obs["list_price"] * 100).astype(np.int64) * np.rint(nxt["price_hist"][:, -1] * 100).astype(np.int64)
    price, c = (cents + 50) // 100 / 100.0, obs["unit_cost"]
    end = nxt["on_hand"][:, 1:].sum(axis=1)                       # tonight's stock, aged one day
    placed = np.where(obs["lead_time"] == 1, nxt["on_hand"][:, 0], nxt["pipeline"][:, 0]) > 0
    h, k, d = obs["holding_rate"][0] * c / 365.0, obs["order_fee"][0], obs["disposal_rate"][0]
    out = (price - c) * nxt["sales_hist"][:, -1] - (1 + d) * c * nxt["spoiled_hist"][:, -1] - h * end - k * placed
    if not np.isclose(out.sum(), r, rtol=1e-9, atol=1e-9):
        raise ValueError(f"the SKUs' rewards sum to {out.sum()!r}, not the view's {r!r}: a cost this split cannot see")
    return out


def decode(a, obs, q_max, levels):
    """Rows (price action, level) -> the env action. The order brings the inventory position (on hand plus
    pipeline, as `obs` shows them; the arm passes the unheld observation, D-0258) up to at least
    level / levels of capacity, in whole cases."""
    a = np.asarray(a, dtype=np.int64)
    lo, hi = np.rint(obs["price_range"]).astype(np.int64).T
    cap, pack = np.rint(obs["capacity"]).astype(np.int64), np.rint(obs["case_pack"]).astype(np.int64)
    ip = np.rint(obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)).astype(np.int64)
    n = -((levels * ip - a[:, 1] * cap) // (levels * pack))       # ceil((level cap / levels - ip) / pack)
    room = np.maximum(0, cap - ip) // pack
    return {"price": np.clip(a[:, 0], lo, hi), "order": np.clip(n, 0, np.minimum(room, q_max))}


# ------------------------------------------------------------------ the network and PPO
class ActorCritic(nn.Module):
    """SB3's MlpPolicy for this space: separate tanh MLPs for actor and critic, orthogonal initialisation
    with gains sqrt(2), 0.01 (logits) and 1 (value), biases 0. Logits are PRICES + levels + 1 per row."""

    def __init__(self, d, levels, hidden=(64, 64)):
        super().__init__()

        def mlp():
            sizes = (d, *hidden)
            return nn.Sequential(*[m for a, b in pairwise(sizes) for m in (nn.Linear(a, b), nn.Tanh())])

        self.pi, self.vf = mlp(), mlp()
        self.pi_out, self.vf_out = nn.Linear(hidden[-1], PRICES + levels + 1), nn.Linear(hidden[-1], 1)
        for m, gain in ((self.pi, 2**0.5), (self.vf, 2**0.5), (self.pi_out, 0.01), (self.vf_out, 1.0)):
            for layer in m.modules():
                if isinstance(layer, nn.Linear):
                    nn.init.orthogonal_(layer.weight, gain=gain)
                    nn.init.zeros_(layer.bias)

    def forward(self, z):
        return self.pi_out(self.pi(z)), self.vf_out(self.vf(z)).squeeze(-1)


def split(logits, levels):
    return logits.split((PRICES, levels + 1), dim=-1)


def dists(logits, levels):
    return [Categorical(logits=x) for x in split(logits, levels)]


def mode(logits, levels):
    """The deterministic action of 4.3: each categorical's argmax over the network's raw outputs. decode()
    maps several raw outputs to one executed action (indices below lo, levels at or below the stock), so
    this is not always the most likely executed action; the arm plays the raw mode (D-0225)."""
    return tuple(x.argmax(dim=-1).numpy() for x in split(logits.detach(), levels))


def gae(rewards, values, starts, last_values, dones, gamma, lam):
    """GAE(lambda) and lambda-returns over a (T, n) rollout, as SB3's RolloutBuffer computes them: `starts`
    marks the first step of an episode, `dones` whether the last step ended one."""
    adv, last = np.zeros(np.shape(rewards)), 0.0
    for t in reversed(range(len(rewards))):
        nonterminal = 1.0 - (np.asarray(dones, dtype=np.float64) if t == len(rewards) - 1 else starts[t + 1])
        nxt = last_values if t == len(rewards) - 1 else values[t + 1]
        delta = rewards[t] + gamma * nxt * nonterminal - values[t]
        last = delta + gamma * lam * nonterminal * last
        adv[t] = last
    return adv, adv + values


def collect(vec, net, obs, starts, hp):
    """One rollout of hp['n_steps'] vector steps. A truncated episode's last reward gets gamma V(o_T), as
    SB3's collect_rollouts adds it; every episode here is truncated, never terminated (env_spec 9)."""
    T, levels = hp["n_steps"], hp["levels"]
    out = {k: [] for k in ("obs", "actions", "rewards", "starts", "values", "logp")}
    for _ in range(T):
        with torch.no_grad():
            logits, v = net(torch.as_tensor(obs))
            p, q = dists(logits, levels)
            a = torch.stack([p.sample(), q.sample()], dim=1)
            logp = p.log_prob(a[:, 0]) + q.log_prob(a[:, 1])
        nobs, r, done, terminal = vec.step(a.numpy())
        r = np.array(r, dtype=np.float32)
        if terminal:
            rows = sorted(terminal)
            with torch.no_grad():
                r[rows] += hp["gamma"] * net(torch.as_tensor(np.stack([terminal[i] for i in rows])))[1].numpy()
        for k, x in zip(out, (obs, a.numpy(), r, starts, v.numpy(), logp.numpy()), strict=True):
            out[k].append(np.asarray(x))
        obs, starts = nobs, done.astype(np.float32)
    with torch.no_grad():
        last = net(torch.as_tensor(obs))[1].numpy()
    roll = {k: np.stack(v) for k, v in out.items()}
    return roll | {"last_obs": obs, "last_starts": starts, "last_values": last, "dones": done}


def update(net, opt, roll, hp, gen):
    """hp['n_epochs'] passes of the clipped-surrogate update over the rollout in random minibatches."""
    adv, ret = gae(roll["rewards"], roll["values"], roll["starts"], roll["last_values"], roll["dones"],
                   hp["gamma"], hp["gae_lambda"])
    flat = lambda x: torch.as_tensor(np.asarray(x).reshape(-1, *np.shape(x)[2:]))
    obs, act, old, adv, ret = (flat(roll["obs"]), flat(roll["actions"]), flat(roll["logp"]),
                               flat(adv).float(), flat(ret).float())
    size = len(obs)
    batch, stats = size // hp["n_minibatches"], {"pg": [], "vf": [], "ent": [], "kl": [], "clipfrac": []}
    for _ in range(hp["n_epochs"]):
        idx = gen.permutation(size)
        for s in range(0, size, batch):
            b = torch.as_tensor(idx[s:s + batch])
            logits, v = net(obs[b])
            p, q = dists(logits, hp["levels"])
            logp = p.log_prob(act[b, 0]) + q.log_prob(act[b, 1])
            a = adv[b]
            if len(b) > 1:
                a = (a - a.mean()) / (a.std() + 1e-8)
            ratio = torch.exp(logp - old[b])
            pg = -torch.min(a * ratio, a * torch.clamp(ratio, 1 - hp["clip_range"], 1 + hp["clip_range"])).mean()
            vf = nn.functional.mse_loss(ret[b], v)
            ent = -(p.entropy() + q.entropy()).mean()
            loss = pg + hp["ent_coef"] * ent + hp["vf_coef"] * vf
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), hp["max_grad_norm"])
            opt.step()
            with torch.no_grad():
                lr = logp - old[b]
                for k, x in (("pg", pg), ("vf", vf), ("ent", ent), ("kl", ((lr.exp() - 1) - lr).mean()),
                             ("clipfrac", ((ratio - 1).abs() > hp["clip_range"]).float().mean())):
                    stats[k].append(float(x))
    var = float(np.var(ret.numpy()))
    ev = float("nan") if var == 0 else 1 - float(np.var(ret.numpy() - roll["values"].reshape(-1))) / var
    return {k: float(np.mean(v)) for k, v in stats.items()} | {"explained_variance": ev}


def learn(vec, net, rollouts, hp, seed, on_update=None, obs=None):
    """PPO on any vec with n, reset() -> obs (n, d) and step(actions (n, 2)) -> (obs, rewards, dones,
    {row: terminal obs}). The caller seeds torch before building `net`; `seed` drives the minibatches."""
    opt = torch.optim.Adam(net.parameters(), lr=hp["lr"], eps=hp["adam_eps"])
    gen = np.random.default_rng([seed, 2])
    obs = vec.reset() if obs is None else obs
    starts = np.ones(vec.n, dtype=np.float32)
    for k in range(1, rollouts + 1):
        roll = collect(vec, net, obs, starts, hp)
        stats = update(net, opt, roll, hp, gen)
        obs, starts = roll["last_obs"], roll["last_starts"]
        if on_update:
            on_update(k, stats)


# ------------------------------------------------------------------ storegym side: the adapter and training
class SkuVec:
    """Train views of n_stores stores as n_stores x N per-SKU samples (items 1 to 6). Each episode draws its
    seed and world from the training seed's own stream; episode seeds start at 2^32, so they never meet
    an evaluation seed."""

    def __init__(self, views, worlds, fixed, seed, hp, specs=FEATURES, log_rows=None):
        self.views, self.worlds, self.levels, self.log = views, worlds, hp["levels"], log_rows
        self.enc, self.rng = Encoder(fixed, specs), np.random.default_rng([seed, 1])
        self.q_max = int(views[0].action_space["order"].nvec[0]) - 1

    def _new(self, view):
        seed, w = int(self.rng.integers(2**32, 2**62)), self.worlds[int(self.rng.integers(len(self.worlds)))]
        return view.reset(seed=seed, options={"world": w})[0]

    def _observe(self, obs_list):
        if self.log is not None:
            self.log.append(np.vstack([features(o, self.enc.specs) for o in obs_list]))
        return self.enc.observe(obs_list).astype(np.float32)

    def reset(self):
        self.obs = [self._new(v) for v in self.views]
        self.N = len(self.obs[0]["list_price"])
        self.n = len(self.views) * self.N
        z = self._observe(self.obs)
        self.d = z.shape[1]
        return z

    def step(self, actions):
        a, N = np.asarray(actions).reshape(len(self.views), self.N, 2), self.N
        rewards, ended, last = [], [], []
        for j, view in enumerate(self.views):
            o = self.obs[j]
            nxt, r, terminated, truncated, _ = view.step(decode(a[j], o, self.q_max, self.levels))
            if terminated or r is None:
                raise RuntimeError("training needs a train view (reward) and episodes that are truncated, never terminated")
            rewards.append(sku_rewards(o, nxt, r) / (o["list_price"] * o["capacity"]))
            if truncated:
                ended.append(j)
                last.append(nxt)
                nxt = self._new(view)
            self.obs[j] = nxt
        z = self._observe(self.obs + last)
        done, terminal = np.zeros(self.n, dtype=bool), {}
        for k, j in enumerate(ended):
            done[j * N:(j + 1) * N] = True
            terminal.update({j * N + i: z[self.n + k * N + i] for i in range(N)})
        return z[:self.n], np.concatenate(rewards).astype(np.float32), done, terminal


def marks(rollouts, k):
    """The rollouts after whose update the k evenly spaced checkpoints are taken (4.3: 20 of them)."""
    m = sorted({int(np.ceil(i * rollouts / k)) for i in range(1, k + 1)})
    if len(m) != k:
        raise ValueError(f"{rollouts} rollouts cannot hold {k} distinct checkpoints")
    return m


def checkpoint(net_state, vec, k, hp, seed):
    """In memory only (D-0205). C_run, x_train and the normaliser are as they stand after update k (D-0170).
    It names its own training seed, so an arm can report train_seed from the checkpoint itself (D-0240)."""
    return vec.enc.state() | {"net": {n: t.detach().clone() for n, t in net_state.items()}, "rollout": k,
                              "train_seed": seed,
                              "store_days": k * hp["n_steps"] * len(vec.views), "levels": hp["levels"],
                              "hidden": tuple(hp["hidden"]), "q_max": vec.q_max, "d": vec.d}


def train(views, worlds, fixed, seed, rollouts, hp=HP, checkpoints=20, specs=FEATURES, log_rows=None, on_update=None):
    """Train from train views (ArmView(train=True), env_spec 14.5) on `worlds`. Returns the checkpoints."""
    if len(views) != hp["n_stores"]:
        raise ValueError(f"hp['n_stores'] is {hp['n_stores']} but {len(views)} views were given")
    torch.manual_seed(seed)
    vec = SkuVec(views, worlds, fixed, seed, hp, specs, log_rows)
    obs = vec.reset()
    net = ActorCritic(vec.d, hp["levels"], hp["hidden"])
    want, cks = set(marks(rollouts, checkpoints)), []

    def done(k, stats):
        if on_update:
            on_update(k, stats)
        if k in want:
            cks.append(checkpoint(net.state_dict(), vec, k, hp, seed))

    learn(vec, net, rollouts, hp, seed, done, obs)
    return cks


class Policy:
    """A checkpoint's deterministic policy (the raw mode, 4.3). Feed-forward and frozen: acting changes nothing."""

    def __init__(self, ck, specs=FEATURES):
        self.ck, self.specs, self.net = ck, specs, ActorCritic(ck["d"], ck["levels"], ck["hidden"])
        self.net.load_state_dict(ck["net"])
        self.net.eval()

    def act(self, obs):
        z, _ = encode(obs, self.ck, self.specs)
        with torch.no_grad():
            logits, _ = self.net(torch.as_tensor(z))
        a = np.stack(mode(logits, self.ck["levels"]), axis=1)
        return decode(a, obs, self.ck["q_max"], self.ck["levels"])                 # unheld (D-0258)


def describe(obs, fixed=FIXED_G1, specs=FEATURES):
    """The record 4.3 asks T3.4 for: layout, feature map, held set, structural scales, normaliser constants,
    reward scale, action bounds and hyperparameters, for one observation's shapes."""
    held = held_names(fixed, specs)

    def scale(f):
        return None if f.scale is None else f.scale.__name__ if callable(f.scale) else f.scale

    return {"layout": "shared per-SKU: one row per SKU position, its own fields then the store fields",
            "features": [{"name": f.name, "sources": list(f.sources), "width": int(f.value(obs).shape[1]),
                          "structural_scale": scale(f), "held": f.name in held} for f in specs],
            "held_fixed_values": {k: v for k, v in fixed.items()},
            "stock_on_order_read_by_an_unheld_input": any("pipeline" in f.sources and f.name not in held for f in specs),
            "action_decoder": {"reads": ["price_range", "capacity", "case_pack", "on_hand", "pipeline"],
                               "observation": "unheld", "reads_stock_on_order": True,
                               "rule": "order-up-to: IP = on hand + pipeline, whole cases, at most the room and Q_max"},
            "normaliser": {"kind": "running mean and variance per column, pooled over SKU positions and stores",
                           "epsilon": EPS, "clip": CLIP, "prior_count": COUNT0, "updates": "training only"},
            "reward_scale": "each SKU's share of r_t divided by its list_price x capacity",
            "actions": {"price": "index clipped into [lo, hi]",
                        "order": f"up to level/{HP['levels']} of capacity, whole cases, at most the room and Q_max"},
            "hp": {k: list(v) if isinstance(v, tuple) else v for k, v in HP.items()}}
