"""StoreEnv: one grocery store, N SKUs, one day per step (env_spec sections 3 to 10, 13, 14.1, 14.3, 14.4).

shortcut: L1, SKUs are independent (no substitution, cross-price effect, shared shelf, truck or budget);
matters for policies whose advantage would come from coordinating SKUs
shortcut: L17, one store with no competitor and no weather; matters for any competitive response to prices
"""
from __future__ import annotations

import datetime as dt
import json
import math
from fractions import Fraction

import gymnasium as gym
import numpy as np
from scipy.stats import nbinom

from storegym.world import GRID, LIST, declared, load_world

BIG = 1e9  # finite bound for counts and money: gymnasium's checker warns on infinite Box bounds (D-0110 (11))
DEMAND_STREAM = int.from_bytes(b"demand", "big")  # section 13: SeedSequence on (world key, seed, "demand")
COSTS = ("revenue", "cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost",
         "lost_sales_penalty", "purchase_cost", "terminal_adjustment")
DAILY = ("demand", "sales", "lost", "spoiled", "arrivals", "order_requested", "order_placed", "price_index",
         "price", "price_clipped", "order_clipped", "soldout", "on_hand_end", *COSTS)
FLAGS = ("price_clipped", "order_clipped", "soldout")
HIST = ("sales", "mult", "soldout", "spoiled")
MULT = np.asarray(GRID)


def _box(shape, low=0.0, high=BIG):
    return gym.spaces.Box(low, high, shape=shape, dtype=np.float64)


def spaces(b):
    """Section 10 and 14.1. Shapes and bounds depend only on the world's shapes."""
    n = b.N
    obs = gym.spaces.Dict({
        "weekday": _box((7,), high=1.0), "day_of_year": _box((1,), 1.0, 366.0),
        "season": _box((2 * b.K_s,), -1.0, 1.0),
        "cal_events": _box((b.F, b.E), high=1.0), "cal_snap": _box((b.F,), high=1.0),
        "order_fee": _box((1,)), "holding_rate": _box((1,)), "disposal_rate": _box((1,)),
        "pricing_regime": _box((1,), high=1.0),
        "category": _box((n, b.n_dept), high=1.0), "list_price": _box((n,)), "unit_cost": _box((n,)),
        "case_pack": _box((n,)), "lead_time": _box((n,)), "shelf_life": _box((n,)),
        "price_range": _box((n, 2), high=len(GRID) - 1.0), "capacity": _box((n,)),
        "on_hand": _box((n, b.A)), "pipeline": _box((n, b.P)),
        "sales_hist": _box((n, b.H)), "price_hist": _box((n, b.H), high=max(GRID)),
        "soldout_hist": _box((n, b.H), high=1.0), "spoiled_hist": _box((n, b.H)),
    })
    act = gym.spaces.Dict({"price": gym.spaces.MultiDiscrete([len(GRID)] * n),
                           "order": gym.spaces.MultiDiscrete([b.q_max + 1] * n)})
    return obs, act


def quantile(u, lam, k, pi):
    """Section 5.1 (D-0137): the generalised inverse CDF, the smallest x >= 0 with F(x) >= u, where
    F(x) = pi + (1 - pi) F_NB(x) and F_NB is the negative binomial with mean lam and size k. For u <= pi
    that is 0; otherwise F_NB's quantile at q = min((u - pi) / (1 - pi), 1 - 2^-53). The ratio can round
    to exactly 1 at the top shock cell, where the quantile is infinite; the bound, the largest double
    below 1, changes only that case (D-0157). It never decreases in lam, so for a fixed u demand never
    increases with the price."""
    q = np.clip((u - pi) / (1.0 - pi), 0.0, 1.0 - 2.0**-53)
    return np.where(u <= pi, 0.0, nbinom.ppf(q, k, k / (k + lam)))


def take(bins, x):
    """Remove x[i] units from row i, first column first (section 3 step 6)."""
    kept = np.maximum(np.cumsum(bins, axis=1) - x[:, None], 0.0)
    return np.diff(kept, axis=1, prepend=0.0)


def _cases(units, pack):
    return pack * np.ceil(units / pack)


def season_of(doy: int, k_s: int) -> list[float]:
    """Section 10: [sin_1, cos_1, ..., sin_K, cos_K] at 2 pi k doy / 365.25 (D-0051, D-0135)."""
    return [f(2 * math.pi * k * doy / 365.25) for k in range(1, k_s + 1) for f in (math.sin, math.cos)]


def book_fields(b):
    """The fields of section 10 that hold for a whole episode, from book values only (D-0032)."""
    return {
        "order_fee": np.array([b.order_fee]), "holding_rate": np.array([b.holding_rate]),
        "disposal_rate": np.array([b.disposal_rate]), "pricing_regime": np.array([float(b.regime == "constrained")]),
        "category": np.eye(b.n_dept)[b.dept], "list_price": b.p_ref.copy(), "unit_cost": b.cost.copy(),
        "case_pack": b.pack.astype(np.float64), "lead_time": b.lead.astype(np.float64),
        "shelf_life": b.shelf.astype(np.float64), "price_range": np.stack([b.lo, b.hi], axis=1).astype(np.float64),
    }


def observe(b, fixed, t, on_hand, pipeline, capacity, hist):
    """o_t (section 10) from book values and the store's own records only. No argument holds demand,
    shocks or true values, so none can reach the observation (section 11). The calendar is read for
    days t..t+F-1 and the histories for days t-H..t-1, nothing later."""
    # shortcut: L24, the calendar date is observable (weekday, day of year, event lookahead), so on train
    # worlds the day index can be inferred; audited by T2.9 and T3.9
    # shortcut: L15, on-hand is known exactly (no shrink, theft or record errors); matters for replenishment
    day = b.start + dt.timedelta(days=t)
    doy = day.timetuple().tm_yday
    rows = slice(t + b.W - b.H, t + b.W)
    obs = {key: v.copy() for key, v in fixed.items()}
    obs.update(
        weekday=np.eye(7)[day.weekday()], day_of_year=np.array([float(doy)]),
        season=np.array(season_of(doy, b.K_s), dtype=np.float64),
        cal_events=b.events[t:t + b.F].copy(), cal_snap=b.snap[t:t + b.F].copy(), capacity=capacity.copy(),
        on_hand=on_hand.copy(), pipeline=pipeline.copy(),
        sales_hist=hist["sales"][rows].T.copy(), price_hist=hist["mult"][rows].T.copy(),
        soldout_hist=hist["soldout"][rows].T.copy(), spoiled_hist=hist["spoiled"][rows].T.copy(),
    )
    return obs


def static_profit(b, tr, lam):
    """14.3 (D-0100): sum over t = 0..T-1 of (p_j - c) E[D_t(p_j)] at true values with stock not limiting,
    E[D] = (1 - pi) lambda with the lift cap and any shift; NaN outside [lo, hi], the free regime's range
    whatever the run's regime. The lift does not vary by day, so the sum over days factors out."""
    p = b.cents / 100.0                                                       # (N, 8) charged prices
    lift = np.minimum((p / b.p_ref[:, None]) ** tr.beta[:, None], tr.lambda_max)
    out = (p - tr.c[:, None]) * ((1.0 - tr.pi) * lam[b.W:].sum(axis=0))[:, None] * lift
    j = np.arange(len(GRID))
    return np.where((j >= b.lo[:, None]) & (j <= b.hi[:, None]), out, np.nan)


class StoreEnv(gym.Env):
    """The simulator (14.1). gymnasium.Env's metadata already declares no render modes; the text wrapper
    is separate (14.2)."""

    def __init__(self, world):
        self._world = load_world(world)
        self.observation_space, self.action_space = spaces(self._world.book)
        self._t = None

    @property
    def world_family(self) -> str:
        """The loaded world's family (14.7). Not secret: the record carries it too."""
        return self._world.raw["family"]

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if options and "world" in options:
            new = load_world(options["world"])
            if spaces(new.book) != (self.observation_space, self.action_space):
                raise ValueError("reset(options={'world': ...}) needs a world of the same shapes (14.1)")
            self._world = new
        if seed is None:  # gymnasium: an unseeded reset continues from the last seeded one
            seed = int(self.np_random.integers(2**63 - 1))
        b, tr = self._world.book, self._world.true
        N, W, T = b.N, b.W, b.T
        # Section 13: one uniform per day -W..T-1 and SKU from (world key, seed, "demand"), row r for day
        # r - W. Each is the midpoint of one of 2^52 equal cells of (0, 1), so it is strictly inside (0, 1)
        # and exact in float64. Drawn row-major, so U[d, i] depends on neither T nor the agent (D-0110 (9)).
        # shortcut: L6, shocks are independent across SKUs and days (no store-day shock); understates
        # correlated stockouts and the variance of store profit
        rng = np.random.default_rng(np.random.SeedSequence([tr.key, seed, DEMAND_STREAM]))
        self._u = (rng.integers(0, 2**52, size=(W + T, N), dtype=np.int64) + 0.5) / 2.0**52
        self._lam = np.exp(tr.log_mean)  # mean demand at list price, row r = day r - W
        # Section 8. shortcut: L11, the prehistory was fully in stock, at list price, with no write-offs;
        # the first H days of history are cleaner than a real store's
        pre = quantile(self._u[:W], self._lam[:W], tr.k, tr.pi)
        self._hist = {key: np.zeros((W + T, N)) for key in HIST}
        self._hist["sales"][:W], self._hist["mult"][:W] = pre, 1.0
        # Steps 4 and 5. shortcut: L11, at most Q_max cases on hand and on order at the start, kept in the order in
        # which they reach the shelf (D-0361); a SKU that needs more opens with its most recent orders cut
        most = b.q_max * tr.pack.astype(np.float64)
        left = most.copy()
        self._oh = np.zeros((N, b.A))
        for j in range(int(tr.J.max()), 0, -1):  # the cohort received on day -j has age j
            units = np.minimum(np.where(tr.J >= j, _cases(pre[W - j], tr.pack), 0.0), left)
            self._oh[:, min(j, b.A - 1)] += units
            left -= units
        self._ordered = np.zeros((W + T, N))  # units ordered per day, row r = day r - W
        for k in range(int(tr.L.max()), 0, -1):  # one order on each of days -L..-1
            units = np.minimum(np.where(tr.L >= k, _cases(pre[W - k], tr.pack), 0.0), left)
            self._ordered[W - k] = units
            left -= units
        self._i0 = self._oh.sum(axis=1)
        d_cap = Fraction(str(tr.d_cap))
        need = np.array([math.ceil(d_cap * Fraction(int(x), W)) for x in pre.sum(axis=0)], dtype=np.float64)
        # Step 6. shortcut: L28, capacity comes from each episode's own prehistory, so two seeds of one world are
        # stores with different shelves; matters where an arm's order is a share of capacity
        self._cap = np.minimum(most, np.maximum.reduce([tr.n_min * tr.pack.astype(np.float64), need,
                                                        self._i0 + self._ordered[:W].sum(axis=0)]))
        self._rec = {key: np.zeros((T, N), dtype=bool if key in FLAGS else np.int64 if key == "price_index"
                                   else np.float64) for key in DAILY}
        self._cash, self._reward = np.zeros(T + 1), np.zeros(T)
        self._t, self._prev, self._seed, self._privileged = 0, np.full(N, LIST), seed, False
        self._fixed = book_fields(b)
        self._static = static_profit(b, tr, self._lam)
        self._arrive(0)
        return self._observe(), {}

    def _arrive(self, t):
        """Section 3 step 1: the order placed on day t - L arrives as an age-0 cohort, paid on day t."""
        # shortcut: L9, deterministic lead times and full deliveries, no supplier failure; safety stock
        # earns less than it would against variable supply
        # shortcut: L10, deliveries arrive before opening and there is no intra-day timing; no intra-day markdowns
        b, tr = self._world.book, self._world.true
        units = self._ordered[t + b.W - tr.L, np.arange(b.N)]
        self._oh[:, 0] += units
        if t < b.T:  # day T's arrivals appear in o_T only, unpaid and unrecorded (section 9, D-0142)
            self._rec["arrivals"][t] = units

    def _pipeline(self, t):
        """Units ordered k = 1..P days ago and not yet arrived, in column k - 1 (section 10)."""
        b, L = self._world.book, self._world.true.L
        k = np.arange(1, b.P + 1)
        units = self._ordered[np.maximum(t + b.W - k, 0)].T
        return np.where(k[None, :] < L[:, None], units, 0.0)

    def _observe(self):
        self._pipe = self._pipeline(self._t)
        return observe(self._world.book, self._fixed, self._t, self._oh, self._pipe, self._cap, self._hist)

    def _action(self, action):
        """Section 6, validity: outside the action space is a programming error, and step raises."""
        b = self._world.book
        if not isinstance(action, dict) or set(action) != {"price", "order"}:
            raise ValueError("an action is a dict with exactly the keys 'price' and 'order' (14.1)")
        out = []
        for key, levels in (("price", len(GRID)), ("order", b.q_max + 1)):
            a = np.asarray(action[key])
            if a.shape != (b.N,) or not np.issubdtype(a.dtype, np.integer) or a.min() < 0 or a.max() >= levels:
                raise ValueError(f"action[{key!r}] must be {b.N} integers in 0..{levels - 1} (section 6)")
            out.append(a.astype(np.int64))
        return out

    def step(self, action):
        b, tr, t = self._world.book, self._world.true, self._t
        if t is None or t >= b.T:
            raise RuntimeError("step() needs an episode in progress: call reset() (section 9)")
        req_p, req_q = self._action(action)
        N, r, sku = b.N, t + b.W, np.arange(b.N)
        # Step 4: the price index into [lo, hi] and the regime's rule (section 6, P47).
        idx = np.clip(req_p, b.lo, np.minimum(b.hi, LIST) if b.regime == "constrained" else b.hi)
        if b.regime == "constrained" and (b.start + dt.timedelta(days=t)).weekday() != 5:  # M5 wday 1 is Saturday
            idx = np.where(b.shelf == 0, self._prev, idx)
        price = b.cents[sku, idx] / 100.0
        # Step 4: the order into whole cases of room under capacity, IP after this morning's arrivals.
        # shortcut: L13, capacity bounds inventory position, not shelf space; orders clip earlier than a
        # real backroom would require
        ip = self._oh.sum(axis=1) + self._pipe.sum(axis=1)
        q = np.minimum(req_q, np.floor(np.maximum(0.0, self._cap - ip) / tr.pack))
        self._ordered[r] = q * tr.pack
        # Step 5: demand at today's applied price, from today's shock and today's parameters only.
        # shortcut: L3, demand has no memory of past prices; frequent price changes are not punished
        # shortcut: L22, the price lift is capped at Lambda_max; deep markdowns earn less than constant
        # elasticity says
        lift = np.minimum((price / b.p_ref) ** tr.beta, tr.lambda_max)
        demand = quantile(self._u[r], self._lam[r] * lift, tr.k, tr.pi)
        # Step 6: sales are censored demand; floor(phi s + 0.5) units newest first, the rest oldest first.
        # shortcut: L7, FIFO by default and one price per SKU-day; understates spoilage and the value of
        # markdowns, against price-and-order policies
        sellable = self._oh.sum(axis=1)
        sales = np.minimum(demand, sellable)
        newest = np.floor(tr.phi * sales + 0.5)
        oh = take(self._oh, newest)
        oh = take(oh[:, ::-1], sales - newest)[:, ::-1]
        # Step 8: after sales every unit of age S - 1 is written off; non-perishables never spoil.
        # shortcut: L8, deterministic shelf life and full life at receipt; no variation in freshness
        rows = np.flatnonzero(tr.perish)
        spoiled = np.zeros(N)
        spoiled[rows] = oh[rows, tr.S[rows] - 1]
        oh[rows, tr.S[rows] - 1] = 0.0
        end = oh.sum(axis=1)
        # Steps 7, 9 and 10: money at true values (section 7).
        lost = demand - sales
        money = {
            "revenue": price * sales, "cogs": tr.c * sales, "spoilage_cost": tr.c * spoiled,
            "disposal_cost": tr.d * tr.c * spoiled, "holding_cost": tr.h * end, "order_cost": tr.K * (q > 0),
            # shortcut: L2, lost sales carry no goodwill loss by default (pi_L = 0) and lose no future
            # customers; favours lean stock
            "lost_sales_penalty": tr.pi_L * b.p_ref * lost,
            "purchase_cost": tr.c * self._rec["arrivals"][t],
            # shortcut: L12, leftover stock is worth v_T x cost whatever its remaining life; an end-game that
            # over-stocks perishables avoids spoilage; probed by T2.9
            "terminal_adjustment": (1 - tr.v_T) * tr.c * end if t == b.T - 1 else np.zeros(N),
        }
        reward = float(np.sum(money["revenue"] - money["cogs"] - money["spoilage_cost"] - money["disposal_cost"]
                              - money["holding_cost"] - money["order_cost"] - money["lost_sales_penalty"]
                              - money["terminal_adjustment"]))
        # shortcut: L18, no cash constraint (D-0033); cash is tracked for the identity and never observed;
        # a policy could tie up working capital no store would finance
        self._cash[t + 1] = self._cash[t] + float(np.sum(money["revenue"] - money["purchase_cost"]
                                                           - money["holding_cost"] - money["order_cost"]
                                                           - money["disposal_cost"]))
        self._reward[t] = reward
        price_clipped, order_clipped, soldout = idx != req_p, q != req_q, sales == sellable
        day = dict(money, demand=demand, sales=sales, lost=lost, spoiled=spoiled, order_requested=req_q,
                   order_placed=q, price_index=idx, price=price, price_clipped=price_clipped,
                   order_clipped=order_clipped, soldout=soldout, on_hand_end=end)
        for key in DAILY:
            if key != "arrivals":
                self._rec[key][t] = day[key]
        for key, v in (("sales", sales), ("mult", MULT[idx]), ("soldout", soldout), ("spoiled", spoiled)):
            self._hist[key][r] = v
        # Step 10: overnight every cohort ages a day; the last bin holds "A - 1 or older" (section 4).
        aged = np.zeros_like(oh)
        aged[:, 1:] = oh[:, :-1]
        aged[:, -1] += oh[:, -1]
        self._oh, self._prev, self._t = aged, idx, t + 1
        self._arrive(t + 1)
        return self._observe(), reward, False, self._t == b.T, {"price_clipped": price_clipped,
                                                                 "order_clipped": order_clipped}

    def episode_record(self):
        """14.3. It raises before truncation. Only the runner and metric code read it (14.5)."""
        if self._t is None or self._t < self._world.book.T:
            raise RuntimeError("episode_record() is available only after the episode is truncated (14.3)")
        w = self._world
        rec = {key: v.copy() for key, v in self._rec.items()}
        rec.update(reward=self._reward.copy(), cash=self._cash.copy(), on_hand_initial=self._i0.copy(),
                   source=list(w.true.source), draw_r=w.true.draw_r.copy(), static_profit=self._static.copy(),
                   seed=self._seed, privileged=self._privileged, declared_worlds=declared(),
                   world_family=w.raw["family"], world_id=w.raw["world_id"], base_world_id=w.raw["base_world_id"],
                   shift=json.loads(json.dumps(w.raw["shift"])), variants=json.loads(json.dumps(w.raw["variants"])))
        return rec

    def privileged(self, kind):
        """14.4 (D-0136): the reference arms' channel. "model" returns exactly 14.4's keys at true values;
        "hindsight" adds the shock array U, row r for day r - W. No key depends on the seed, and every
        value is a copy. A call marks this episode's record as privileged."""
        if kind not in ("model", "hindsight"):
            raise ValueError("privileged(kind): kind is 'model' or 'hindsight' (14.4)")
        if self._t is None:
            raise RuntimeError("privileged() needs an episode: call reset() first")
        self._privileged = True
        b, tr = self._world.book, self._world.true
        out = {"t": self._t, "T": b.T, "W": b.W, "shift": json.loads(json.dumps(self._world.raw["shift"])),
               "lambda_max": tr.lambda_max, "picking_share": tr.phi, "order_fee": tr.K, "disposal_rate": tr.d,
               "lost_sale_penalty": tr.pi_L, "terminal_value": tr.v_T, "lead_time": tr.L.copy(),
               "shelf_life": tr.S.copy(), "unit_cost": tr.c.copy(), "holding_cost": tr.h.copy(),
               "elasticity": tr.beta.copy(), "dispersion": tr.k.copy(), "zero_share": tr.pi.copy(),
               "log_mean_at_list": tr.log_mean.copy()}
        if kind == "hindsight":
            out["shocks"] = self._u.copy()
        return out
