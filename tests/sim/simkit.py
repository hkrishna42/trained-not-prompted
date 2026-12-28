"""Test kit for storegym (T2.2), written from docs/env_spec.md before the simulator exists.

Spec: docs/env_spec.md version 1.3.2, sha256 99f5e3f33d9e91f8bfdfe6501261ad113b402f818aa51d691f7dbe6edd31e3e1
(commit 2936cd2). Written against 1.0 (sha256 2626e621); 1.1 added section 16 item 23 (test_assign.py);
1.3.2 added item 24 (D-0134 to D-0139, D-0141 to D-0143), followed throughout.
Protocol: docs/RESEARCH_PROTOCOL.md v1.5.8. Section numbers below are the spec's unless marked "protocol".

Everything here is independent of the simulator: the oracles re-derive each quantity from the spec, so a
test compares the simulator with the spec, never with itself. The contract the simulator builds to is
this module plus the decision records filed with T2.2. Nothing here produces a result.

THE CONTRACT (the parts the spec does not name are pinned by T2.2's decision records)
----------------------------------------------------------------------------------
  import storegym
  env = storegym.StoreEnv(world=<world dict>)          # gymnasium.Env; calls storegym.load_world
  obs, info = env.reset(seed=s, options={"world": w})  # options["world"] optional (14.1); same shapes
  obs, reward, terminated, truncated, info = env.step({"price": int[N], "order": int[N]})
                                                       # o_T: day T's morning, its arrivals on hand (9)
  env.episode_record() -> dict                         # RuntimeError before truncation (14.3)
  env.privileged("model" | "hindsight") -> dict        # exactly 14.4's keys, MODEL_KEYS; marks the record
  storegym.load_world(world) -> any                    # ValueError: malformed, oversized, grid not P06;
                                                       # PermissionError: seal (14.7)
  storegym.ArmView(env, *, train=False)                # reset, step, spaces only; reward None unless
                                                       # train=True on a train or small world (14.5)
  storegym.check_arm_source(arm, source) -> list[str]  # violations of 14.5's static check
  storegym.text.render(obs, event_names=None) -> str   # 14.2; E1..E_cat without a name list
  storegym.text.parse_observation(text, observation_space, event_names=None) -> dict
  storegym.assign.DEFAULTS, case_packs, shelf_lives, book_lead_times   # item 23 (D-0119)
  storegym.params.load(path), assign_params(rows), elasticity_source(beta_tilde, s, band)  # item 15 (D-0140)

T2.3b (env_spec 1.3.4, commit 9536045) adds tests for D-0148's readings and section 16 item 25 in
test_loader.py, test_interface.py and test_shock_tail.py (they gate T2.3c), and for 14.2's end-of-episode
summary at the end of test_text_wrapper.py (it gates T2.7), where storegym.text.Recorder's contract is
written out. test_shock_tail.py places chosen shock cells by replacing numpy.random.default_rng, through
which D-0148 (2) records that storegym draws its shocks; each of its tests checks the shocks it got.
Their readings are D-0169. env_spec 1.3.5 (commit 7d5ac99, sha256 7293afbc) changes none of the rules they
test: its 5.1 addition says which k each report uses (D-0163).

T2.3e (env_spec 1.4.0, D-0361): Q_max also bounds the opening position and the capacity (section 8, steps
5 and 6), and opening() and expected_capacity() below follow it. make_world's default Q_max has been Q_KIT
since T2.3a, out of the kit's worlds' reach (at Q_max = 64 some had 168 cases of capacity), so the tests keep
their worlds. The kit's policies keep their own order sizes. So no kit world makes Q_max bind:
test_bounds.py's "at most Q_max" holds by the space alone, and only test_qmax.py, test_stock.py's
test_initial_state and test_text_reply.py's Q_max = 12 world exercise a binding Q_max (prof-or T2.3a r1
minor).

THE WORLD DICT (a resolved world; small configurations of 14.6 use it with family "small")
-------------------------------------------------------------------------------------------
JSON-native. Store level: family, data_origin (V16; none in family small), world_id, base_world_id, world_key, N, T, W, H, F, age_bins (A),
pipeline_bins (P), start_date (ISO date of day 0), season_k (K_s), n_dept, price_grid (P06), q_max (P07),
lambda_max (P25), holding_rate (P31), order_fee (P32), lost_sale_penalty (P44), disposal_rate (P45),
terminal_value (P46), picking_share (P43), pricing_regime ("free"|"constrained", P47), d_cap (P39),
n_min (P40), j_init (P41), calendar {"events": (T+F) x E_cat of 0/1, "snap": T+F of 0/1}; row r = day r.
shift: null or {"factor": "s_b"|"s_D"|"d_L"|"f_S"|"s_c", "value": x} (section 12).
variants: [] or [{"param": "P31"|"P32"|"P42"|"P45", "value": x}] (12.1).
Per SKU, under "skus", lists of length N in position order: dept, list_price (book = true), unit_cost
(book), case_pack, lead_time (book), shelf_life (book; 0 = non-perishable), price_range [lo, hi],
log_base ((W+T) x N: log lambda at list price with every non-price term at nominal; row r = day r - W),
elasticity (beta_i of 5.2 step 4, before s_b), dispersion (k_i), zero_share (pi_i; 0 = negative
binomial), source (5.2), draw_r.

THE EPISODE RECORD (14.3) as the tests read it
----------------------------------------------
(T, N): demand, sales, lost, spoiled, arrivals (units), order_requested, order_placed (cases),
price_index, price (currency), price_clipped, order_clipped, soldout, on_hand_end, revenue, cogs,
spoilage_cost, disposal_cost, holding_cost, order_cost, lost_sales_penalty, purchase_cost,
terminal_adjustment (non-zero only on day T-1). (T,): reward. (T+1,): cash, cash[0] = 0.
(N,): on_hand_initial (I_0, before day-0 arrivals), source, draw_r. (N, 8): static_profit, NaN outside
[lo, hi]. Scalars: seed, privileged, declared_worlds, world_family, world_id, base_world_id, shift,
variants.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
from dataclasses import dataclass, field
from fractions import Fraction

import numpy as np

GRID = [0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]  # P06
LIST = 5  # grid index of list price (section 6)
# Q_max of the kit's worlds (T2.3a): above the capacity in cases that section 8's other terms give any kit world and seed,
# the top shock cell's prehistory in test_shock_tail.py included (about 1.5e8 cases at k_min and lambda 1e4)
Q_KIT = 10**9
# The label of a world whose parameters were fitted on M5's public data (V16, D-0308; env_spec 14.7). Without it the loader
# takes a train, dev, test, shift or variant world only outside a registered run and in a smoke run. The tests of the seal,
# the loader, Q_max, the runner and the evaluator act as registered runs of the other kinds, so make_world puts the label on
# every world of those families, although the kit's worlds are simulated throughout and nothing in them was fitted
# (T2.6c-gaps.md, 2.10 and 2.12 point 6). Every test that needs the label takes it from here. What the loader does with
# worlds that are marked as simulated, or not marked at all, is tested in test_data_origin.py.
FITTED = "fitted-M5"

OBS_FIELDS = {  # section 10
    "weekday", "day_of_year", "season", "cal_events", "cal_snap", "order_fee", "holding_rate", "disposal_rate",
    "pricing_regime", "category", "list_price", "unit_cost", "case_pack", "lead_time", "shelf_life",
    "price_range", "capacity", "on_hand", "pipeline", "sales_hist", "price_hist", "soldout_hist",
    "spoiled_hist",
}
INFO_FIELDS = {"price_clipped", "order_clipped"}  # 14.1

# Protocol 8.1, exact expressions.
SHIFT_LEVELS = {
    "s_b": [3 ** (-1 / 3), 3 ** (-2 / 3), 1 / 3, 3 ** (1 / 3), 3 ** (2 / 3), 3.0],
    "s_D": [2 ** (-1 / 3) - 1, 2 ** (-2 / 3) - 1, -0.5, 2 ** (1 / 3) - 1, 2 ** (2 / 3) - 1, 1.0],
    "d_L": [1, 2, 3, 4],
    "f_S": [2 ** (-1 / 3), 2 ** (-2 / 3), 0.5, 2 ** (1 / 3), 2 ** (2 / 3), 2.0],
    "s_c": [(10 / 7) ** (-1 / 3) - 1, (10 / 7) ** (-2 / 3) - 1, -0.3, (10 / 7) ** (1 / 3) - 1,
            (10 / 7) ** (2 / 3) - 1, 3 / 7],
}
# Protocol 8.2 at the G1 values adds lead-time levels +5 and +6 (P38's non-perishable range 1 to 7).
# Only the random worlds use them, since they size the prehistory to the true lead time.
EXTENDED_LEVELS = {"d_L": [5, 6]}


def sg():
    """Import storegym inside each test, so that before the simulator exists every test fails on its
    own (ModuleNotFoundError) instead of the whole file failing to collect."""
    import storegym
    return storegym


def env_for(world):
    return sg().StoreEnv(world=world)


def _cycle(values, n):
    return [values[i % len(values)] for i in range(n)]


def make_world(n=3, t=10, w=8, h=8, f=4, *, sku=None, params_seed=0, **store):
    """A small resolved world with fixed, readable defaults. `sku` overrides per-SKU lists; `store`
    overrides store-level keys. Margins follow the Lerner rule at r = 1 (5.2): beta = -1/g."""
    rng = np.random.default_rng(params_seed)
    margins = _cycle([0.40, 0.25, 0.45, 0.30, 0.35], n)
    prices = _cycle([2.49, 5.00, 0.99, 12.75, 3.10], n)
    means = _cycle([3.0, 8.0, 1.0, 0.4, 15.0], n)
    log_base = (np.log(means)[None, :] + rng.normal(0.0, 0.2, size=(w + t, n))).tolist()
    skus = {
        "dept": [i % 2 for i in range(n)],
        "list_price": prices,
        "unit_cost": [round(p * (1 - g), 2) for p, g in zip(prices, margins, strict=True)],
        "case_pack": _cycle([4, 1, 6, 2, 3, 12], n),
        "lead_time": _cycle([1, 2, 3, 1, 4], n),
        "shelf_life": _cycle([3, 0, 5, 1, 8, 2], n),
        "price_range": _cycle([[0, 7], [3, 6], [5, 5], [2, 7], [4, 7]], n),
        "log_base": log_base,
        "elasticity": [-1 / g for g in margins],
        "dispersion": _cycle([2.0, 5.0, 0.8, 10.0], n),
        "zero_share": [0.0] * n,
        "source": ["data"] * n,
        "draw_r": [1.0] * n,
    }
    skus.update(sku or {})
    world = {
        "family": "small", "world_id": f"small-{params_seed}", "base_world_id": None,
        "world_key": 1000 + params_seed,
        "N": n, "T": t, "W": w, "H": h, "F": f, "age_bins": 61, "pipeline_bins": 12,
        "start_date": "2013-03-01", "season_k": 1, "n_dept": 2,
        "price_grid": list(GRID), "q_max": Q_KIT, "lambda_max": 8.0,
        "holding_rate": 0.25, "order_fee": 0.25, "lost_sale_penalty": 0.0, "disposal_rate": 0.0,
        "terminal_value": 1.0, "picking_share": 0.0, "pricing_regime": "free",
        "d_cap": 21, "n_min": 2, "j_init": 3,
        "calendar": {"events": [[int(d % 7 == 3), int(d % 11 == 0)] for d in range(t + f)],
                     "snap": [int(d % 10 < 3) for d in range(t + f)]},
        "shift": None, "variants": [],
        "skus": skus,
    }
    world.update(store)
    if world["family"] != "small":
        world.setdefault("data_origin", FITTED)
    return world


def official_size_world():
    """N = 50, T = 180, W = H = 28, F = 14 at the sealed shapes A = 61, P = 12 (P01 to P05, section 4):
    one explicit example for the property tests, so the long-horizon paths a learner exercises
    (ageing into the last bin, 180 days of cash) are covered (prof-or T2.2 r1 minor)."""
    return make_world(n=50, t=180, w=28, h=28, f=14, params_seed=50)


def with_shift(world, factor, value):
    w = json.loads(json.dumps(world))
    w["shift"] = {"factor": factor, "value": value}
    return w


# ---------------------------------------------------------------- what the spec says the truth is
@dataclass
class Truth:
    """True values of a world, derived from its book values and shift factor (section 12)."""
    N: int
    T: int
    W: int
    H: int
    A: int
    P: int
    pack: np.ndarray
    L: np.ndarray          # true lead time
    S: np.ndarray          # true shelf life; 0 = non-perishable
    c: np.ndarray          # true unit cost
    h: np.ndarray          # holding cost per unit-day, at true cost
    p_ref: np.ndarray
    lo: np.ndarray
    hi: np.ndarray
    perishable: np.ndarray
    beta: np.ndarray       # true elasticity, s_b applied
    lam_scale: float       # 1 + s_D
    log_base: np.ndarray   # (W+T, N)
    k: np.ndarray
    pi: np.ndarray
    K: float
    d: float
    pi_L: float
    v_T: float
    phi: float
    regime: str
    lambda_max: float
    q_max: int
    start: dt.date
    holding_rate: float
    extra: dict = field(default_factory=dict)


def truth(world) -> Truth:
    s = world["skus"]
    shift = world.get("shift") or {}
    fac, val = shift.get("factor"), shift.get("value")
    store = {"holding_rate": world["holding_rate"], "order_fee": world["order_fee"],
             "disposal_rate": world["disposal_rate"]}
    for v in world.get("variants") or []:  # 12.1: book and true both take the value
        key = {"P31": "holding_rate", "P32": "order_fee", "P45": "disposal_rate"}.get(v["param"])
        if key:
            store[key] = v["value"]
    S_book = np.asarray(s["shelf_life"], dtype=int)
    S = S_book.copy()
    if fac == "f_S":
        S = np.where(S_book > 0, np.maximum(1, np.floor(S_book / val + 0.5)).astype(int), 0)
    L = np.asarray(s["lead_time"], dtype=int) + (int(val) if fac == "d_L" else 0)
    c = np.asarray(s["unit_cost"], dtype=float) * (1 + (val if fac == "s_c" else 0.0))
    pr = np.asarray(s["price_range"], dtype=int)
    return Truth(
        N=world["N"], T=world["T"], W=world["W"], H=world["H"], A=world["age_bins"],
        P=world["pipeline_bins"], pack=np.asarray(s["case_pack"], dtype=int), L=L, S=S, c=c,
        h=store["holding_rate"] * c / 365.0, p_ref=np.asarray(s["list_price"], dtype=float),
        lo=pr[:, 0], hi=pr[:, 1], perishable=S_book > 0,
        beta=np.asarray(s["elasticity"], dtype=float) * (val if fac == "s_b" else 1.0),
        lam_scale=1.0 + (val if fac == "s_D" else 0.0),
        log_base=np.asarray(s["log_base"], dtype=float), k=np.asarray(s["dispersion"], dtype=float),
        pi=np.asarray(s["zero_share"], dtype=float), K=store["order_fee"], d=store["disposal_rate"],
        pi_L=world["lost_sale_penalty"], v_T=world["terminal_value"], phi=world["picking_share"],
        regime=world["pricing_regime"], lambda_max=world["lambda_max"], q_max=world["q_max"],
        start=dt.date.fromisoformat(world["start_date"]), holding_rate=store["holding_rate"],
    )


def lam(tr: Truth, day: int, price: np.ndarray) -> np.ndarray:
    """lambda_{i,day}(p) of 5.1 at true values: the lift cap, s_b in beta and s_D. day runs -W..T-1."""
    lift = np.minimum((np.asarray(price, dtype=float) / tr.p_ref) ** tr.beta, tr.lambda_max)
    return np.exp(tr.log_base[tr.W + day]) * tr.lam_scale * lift


def mean_demand(tr: Truth, day: int, price: np.ndarray) -> np.ndarray:
    """E[D_{i,day}] at `price` (5.1, 5.2): lambda, times (1 - pi) for the zero-inflated form."""
    return (1 - tr.pi) * lam(tr, day, price)


# Keys of privileged("model") (14.4: every true parameter, any shift factor, t and T; not the shocks),
# named as in the world dict and valued at true values. Pinned by T2.2's decision record.
MODEL_KEYS = {"t", "T", "W", "shift", "lambda_max", "picking_share", "order_fee", "disposal_rate",  # 14.4's
              "lost_sale_penalty", "terminal_value", "lead_time", "shelf_life", "unit_cost",           # table,
              "holding_cost", "elasticity", "dispersion", "zero_share", "log_mean_at_list"}            # D-0136


def model_truth(tr: Truth, world) -> dict:
    """What privileged("model") must hold, key by key, at section 12's true values (14.4, D-0136)."""
    return {"T": tr.T, "W": tr.W, "shift": world.get("shift"), "lambda_max": tr.lambda_max,
            "picking_share": tr.phi, "order_fee": tr.K, "disposal_rate": tr.d, "lost_sale_penalty": tr.pi_L,
            "terminal_value": tr.v_T, "lead_time": tr.L, "shelf_life": tr.S, "unit_cost": tr.c,
            "holding_cost": tr.h, "elasticity": tr.beta, "dispersion": tr.k, "zero_share": tr.pi,
            "log_mean_at_list": tr.log_base + np.log(tr.lam_scale)}


def grid_price_cents(p_ref: float, j: int) -> int:
    """Section 6 (D-0138): floor((P m + 50) / 100) with P = 100 p_ref and m = 100 M_j, both integers."""
    return (round(p_ref * 100) * round(GRID[j] * 100) + 50) // 100


def grid_price(p_ref: float, j: int) -> float:
    return grid_price_cents(p_ref, j) / 100


def is_cents(x) -> bool:
    x = np.asarray(x, dtype=float)
    return bool(np.all(np.abs(x * 100 - np.round(x * 100)) < 1e-6))


def is_int(x) -> bool:
    x = np.asarray(x, dtype=float)
    return bool(np.all(x == np.round(x)))


def ceil_cases(units, pack):
    return pack * np.ceil(np.asarray(units, dtype=float) / pack)


# ----------------------------------------------------------------------------------- policies
def random_policy(seed, q_max=64):
    """Uniform price index over the whole space (so clipping is exercised); orders mostly small, never above q_max."""
    rng = np.random.default_rng(seed)

    def act(obs, t):
        n = obs["list_price"].shape[0]
        u = rng.random(n)
        order = np.where(u < 0.4, 0, np.where(u < 0.8, rng.integers(1, min(q_max, 3) + 1, n), rng.integers(0, q_max + 1, n)))
        return {"price": rng.integers(0, 8, n).astype(np.int64), "order": order.astype(np.int64)}
    return act


def const_policy(price_index, order=0):
    def act(obs, t):
        n = obs["list_price"].shape[0]
        return {"price": np.full(n, price_index, dtype=np.int64), "order": np.full(n, order, dtype=np.int64)}
    return act


def naive_policy(q_max=64):
    """Protocol 4.5's `naive`, built from observation fields only. Protocol 4.5 does not say what
    naive does when floor(u / pack) exceeds Q_max; here it orders Q_max and carries the rest in u,
    so the action stays inside the space (section 6). Its q_max defaults to P07's 64, not a kit world's
    Q_KIT: as protocol 4.5's naive on a kit world, pass the world's q_max."""
    state = {}

    def act(obs, t):
        pack = np.asarray(obs["case_pack"], dtype=np.int64)
        if t == 0:
            state["u"] = np.zeros_like(pack)
        else:
            state["u"] = state["u"] + np.asarray(obs["sales_hist"])[:, -1].astype(np.int64) \
                + np.asarray(obs["spoiled_hist"])[:, -1].astype(np.int64)
        n = np.minimum(state["u"] // pack, q_max)
        state["u"] = state["u"] - n * pack
        return {"price": np.full(pack.shape, LIST, dtype=np.int64), "order": n.astype(np.int64)}
    return act


# ------------------------------------------------------------------------------------ rollout
@dataclass
class Episode:
    obs: list          # obs[t] is o_t; obs[T] is the final observation
    actions: list
    rewards: list
    infos: list        # infos[0] from reset; infos[t+1] from step t
    record: dict


def rollout(env, policy, seed, T, options=None) -> Episode:
    obs, info = env.reset(seed=seed, options=options)
    ep = Episode([obs], [], [], [info], {})
    for t in range(T):
        a = policy(obs, t)
        obs, r, term, trunc, info = env.step(a)
        assert not term, "terminated is never True (section 9)"
        assert bool(trunc) == (t == T - 1), f"truncated must be True exactly after day T-1 (day {t})"
        ep.actions.append(a)
        ep.rewards.append(float(r))
        ep.obs.append(obs)
        ep.infos.append(info)
    ep.record = {k: (np.asarray(v) if isinstance(v, (list, tuple, np.ndarray)) and k not in
                     ("source", "shift", "variants") else v) for k, v in env.episode_record().items()}
    return ep


def _digest(h, v):
    if isinstance(v, dict):
        for k in sorted(v):
            h.update(str(k).encode())
            _digest(h, v[k])
    elif isinstance(v, np.ndarray) or (isinstance(v, (list, tuple)) and v and not isinstance(v[0], (str, dict))):
        a = np.ascontiguousarray(np.asarray(v))
        h.update(f"{a.dtype}{a.shape}".encode())
        h.update(a.tobytes())
    else:
        h.update(json.dumps(v, sort_keys=True, default=str).encode())


def digest(*values) -> str:
    h = hashlib.sha256()
    for v in values:
        _digest(h, v)
    return h.hexdigest()


def episode_digest(ep: Episode) -> str:
    return digest(ep.record, ep.obs, ep.rewards, ep.infos)


# -------------------------------------------------------------------- oracles from the spec
def prehistory_demand(obs0, tr: Truth, day: int) -> np.ndarray:
    """D_{i,day} for a prehistory day (negative): prehistory sales equal demand (section 8, step 3),
    and sales_hist's last column is day -1."""
    assert -tr.H <= day <= -1
    return np.asarray(obs0["sales_hist"], dtype=float)[:, tr.H + day]


def opening(obs0, tr: Truth, i: int) -> tuple[dict, dict]:
    """SKU i's opening position, section 8 steps 4-5: ({age: units received}, {day: units ordered}). Each holds the
    whole cases of its prehistory day's demand, as far as Q_max cases in all still leave room in the order in which
    they reach the shelf: from age J down to 1, then from day -L_i to -1 (D-0361)."""
    j_init, left = tr.extra["j_init"], float(tr.q_max * tr.pack[i])
    J = min(j_init, tr.S[i] - 1) if tr.perishable[i] else j_init
    received, ordered = {}, {}
    for into, key, day in [(received, j, -j) for j in range(J, 0, -1)] + [(ordered, d, d) for d in range(-tr.L[i], 0)]:
        into[key] = min(float(ceil_cases(prehistory_demand(obs0, tr, day)[i], tr.pack[i])), left)
        left -= into[key]
    return received, ordered


def expected_initial_on_hand(obs0, tr: Truth) -> tuple[np.ndarray, np.ndarray]:
    """(on_hand after day-0 arrivals, I_0 before them), section 8 steps 4-5."""
    oh = np.zeros((tr.N, tr.A))
    i0 = np.zeros(tr.N)
    for i in range(tr.N):
        received, ordered = opening(obs0, tr, i)
        for j, u in received.items():
            oh[i, min(j, tr.A - 1)] += u
            i0[i] += u
        oh[i, 0] += ordered[-tr.L[i]]
    return oh, i0


def initial_order_units(obs0, tr: Truth, i: int, day: int) -> float:
    """Units of the prehistory order placed on `day` (one of -1..-L_i), section 8 step 5."""
    return opening(obs0, tr, i)[1][day]


def expected_pipeline(ep: Episode, tr: Truth, t: int) -> np.ndarray:
    """pipeline at o_t: column k-1 holds units ordered k days ago and not yet arrived (section 10)."""
    pl = np.zeros((tr.N, tr.P))
    placed = ep.record["order_placed"]
    for i in range(tr.N):
        for k in range(1, tr.L[i]):
            day = t - k
            if day >= 0:
                pl[i, k - 1] = placed[day, i] * tr.pack[i]
            else:
                pl[i, k - 1] = initial_order_units(ep.obs[0], tr, i, day)
    return pl


def expected_arrivals(ep: Episode, tr: Truth, t: int) -> np.ndarray:
    """Arrivals on day t: the order of day t - L_true, from the initial pipeline if t < L (item 3)."""
    out = np.zeros(tr.N)
    for i in range(tr.N):
        day = t - tr.L[i]
        out[i] = (ep.record["order_placed"][day, i] * tr.pack[i] if day >= 0
                  else initial_order_units(ep.obs[0], tr, i, day))
    return out


def pick_and_spoil(on_hand_row: np.ndarray, sales: int, S: int, phi: float):
    """Section 3 steps 6 and 8 for one SKU: take floor(phi*s + 0.5) newest-first and the rest
    oldest-first, then write off what is left at age S-1. Returns (after write-off, written off)."""
    oh = on_hand_row.astype(float).copy()
    n_new = math.floor(phi * sales + 0.5)
    for ages, need in ((range(len(oh)), n_new), (range(len(oh) - 1, -1, -1), sales - n_new)):
        for a in ages:
            take = min(oh[a], need)
            oh[a] -= take
            need -= take
        assert need == 0, "sales exceed on-hand"
    z = 0.0
    if S > 0:
        z = oh[S - 1]
        oh[S - 1] = 0.0
    return oh, z


def age_overnight(oh: np.ndarray) -> np.ndarray:
    out = np.zeros_like(oh)
    out[1:] = oh[:-1]
    out[-1] += oh[-1]  # the last bin holds "A-1 or older" (section 4)
    return out


def allowed_range(tr: Truth, i: int):
    hi = min(tr.hi[i], LIST) if tr.regime == "constrained" else tr.hi[i]
    return tr.lo[i], hi


def expected_price_index(tr: Truth, t: int, requested: np.ndarray, prev: np.ndarray) -> np.ndarray:
    """Section 6: clip to [lo, hi]; under `constrained` also to <= list, and a non-perishable SKU may
    change only on M5 wday 1 (a Saturday), else it keeps yesterday's index."""
    out = np.zeros(tr.N, dtype=int)
    saturday = (tr.start + dt.timedelta(days=t)).weekday() == 5
    for i in range(tr.N):
        lo, hi = allowed_range(tr, i)
        out[i] = min(max(int(requested[i]), lo), hi)
        if tr.regime == "constrained" and not tr.perishable[i] and not saturday:
            out[i] = prev[i]
    return out


def ceil_close(x: Fraction) -> set[int]:
    """ceil of an exact rational, allowing the float neighbour when x is an integer."""
    c = math.ceil(x)
    return {c, c + 1} if x == int(x) else {c}


def expected_capacity(obs0, tr: Truth, ip0: np.ndarray) -> list[set[int]]:
    """Section 8 step 6: max(n_min * pack, ceil(D_cap * mean prehistory demand), initial IP), and at most Q_max * pack."""
    out = []
    for i in range(tr.N):
        mean = Fraction(int(sum(prehistory_demand(obs0, tr, d)[i] for d in range(-tr.W, 0))), tr.W)
        out.append({min(tr.q_max * int(tr.pack[i]), max(tr.extra["n_min"] * int(tr.pack[i]), c, int(ip0[i])))
                    for c in ceil_close(Fraction(tr.extra["d_cap"]).limit_denominator() * mean)})
    return out


def full_truth(world) -> Truth:
    tr = truth(world)
    tr.extra.update(j_init=world["j_init"], n_min=world["n_min"], d_cap=world["d_cap"])
    return tr


# ------------------------------------------------------------- negative binomial, for the GoF test
def nb_pmf(x: int, lam: float, k: float, pi: float = 0.0) -> float:
    """Negative binomial with mean lam and size k (variance lam + lam^2/k), zero-inflated by pi (5.1)."""
    logp = (math.lgamma(x + k) - math.lgamma(k) - math.lgamma(x + 1)
            + k * math.log(k / (k + lam)) + x * math.log(lam / (k + lam)))
    return (pi if x == 0 else 0.0) + (1 - pi) * math.exp(logp)


def nb_quantile(u: float, lam_: float, k: float, pi: float = 0.0, max_x: int = 1_000_000):
    """The inverse CDF of 5.1: the smallest x with F(x) >= u, for the negative binomial with mean
    lam_ and size k, zero-inflated by pi. Returns (x, F(x-1), F(x)), F(-1) = 0, so a caller can tell a
    numerical tie at a CDF step from a real disagreement. Recursion p(x+1) = p(x) (x+k)/(x+1) q'."""
    q = k / (k + lam_)
    p = q ** k
    assert p > 0, ("p(0) underflows; use a log-space start for this k and lambda", k, lam_)  # prof-or r2 minor
    prev, cdf, x = 0.0, pi + (1 - pi) * p, 0
    while cdf < u and x < max_x:
        p *= (x + k) / (x + 1) * (1 - q)
        x += 1
        prev, cdf = cdf, cdf + (1 - pi) * p
    return x, prev, cdf


def assert_inverse_cdf(d, u, lam_, k, pi, where, tie=1e-9):
    """d must be the inverse CDF at u. A neighbour is accepted only at a numerical tie: u within
    `tie` of the CDF step between them (float CDFs differ in the last digits between methods)."""
    x, f_lo, f_hi = nb_quantile(u, lam_, k, pi)
    if d == x:
        return
    ok = (d == x - 1 and abs(u - f_lo) <= tie) or (d == x + 1 and abs(u - f_hi) <= tie)
    assert ok, (where, "demand", d, "inverse CDF", x, "u", u, "lambda", lam_, "k", k, "pi", pi)


def chi2_critical(df: int, z: float = 3.719) -> float:
    """Wilson-Hilferty upper quantile of chi-square; z = 3.719 is the 1 - 1e-4 normal quantile."""
    return df * (1 - 2 / (9 * df) + z * math.sqrt(2 / (9 * df))) ** 3


# --------------------------------------------------------------------- hypothesis: random worlds
def worlds(shift=True, costs=True):
    """Small worlds over the mechanics' whole range: perishable and not, packs, lead times, tight and
    loose capacity, odd-cent prices, both count families, every shift family, P43 to P47."""
    from hypothesis import strategies as st

    @st.composite
    def build(draw):
        n = draw(st.integers(1, 4))
        t = draw(st.integers(1, 14))
        f = draw(st.integers(1, 4))
        e_cat = draw(st.integers(1, 2))
        sh = None
        if shift and draw(st.booleans()):
            fac = draw(st.sampled_from(sorted(SHIFT_LEVELS)))
            sh = {"factor": fac, "value": draw(st.sampled_from(SHIFT_LEVELS[fac] + EXTENDED_LEVELS.get(fac, [])))}
        S_book = draw(st.lists(st.sampled_from([0, 1, 2, 3, 4, 6]), min_size=n, max_size=n))
        # P38 ranges in env_spec 1.1: non-perishable 1 to 7; short 1 to 2 and medium 1 to 4 (here 1 to 4)
        L_book = [draw(st.integers(1, 7 if s == 0 else 4)) for s in S_book]
        L_true = np.asarray(L_book) + (sh["value"] if sh and sh["factor"] == "d_L" else 0)
        S_true = np.asarray(S_book)
        if sh and sh["factor"] == "f_S":
            S_true = np.where(S_true > 0, np.maximum(1, np.floor(S_true / sh["value"] + 0.5)), 0)
        j_init = draw(st.integers(1, 4))
        w = int(max(L_true.max(), j_init)) + draw(st.integers(0, 3))
        a = int(max(S_true.max() + 1, 2)) + draw(st.integers(0, 3))
        p = int(L_true.max()) + 1 + draw(st.integers(0, 2))
        cents = draw(st.lists(st.integers(50, 2500), min_size=n, max_size=n))
        g = draw(st.lists(st.floats(0.15, 0.45), min_size=n, max_size=n))
        mu = draw(st.lists(st.floats(0.05, 12.0), min_size=n, max_size=n))
        noise = draw(st.integers(0, 2 ** 31))
        rng = np.random.default_rng(noise)
        start = dt.date(2011, 1, 29) + dt.timedelta(days=draw(st.integers(0, 1900)))
        world = make_world(
            n, t, w, w, f, params_seed=noise % 997,
            sku={
                "dept": draw(st.lists(st.integers(0, 2), min_size=n, max_size=n)),
                "list_price": [c / 100 for c in cents],
                "unit_cost": [round(c / 100 * (1 - gi), 2) for c, gi in zip(cents, g, strict=True)],
                "case_pack": draw(st.lists(st.sampled_from([1, 2, 3, 4, 6, 12]), min_size=n, max_size=n)),
                "lead_time": L_book,
                "shelf_life": S_book,
                "price_range": [[draw(st.integers(0, 5)), draw(st.integers(5, 7))] for _ in range(n)],
                "log_base": (np.log(mu)[None, :] + rng.normal(0, 0.3, (w + t, n))).tolist(),
                "elasticity": draw(st.lists(st.floats(-8.0, -0.3), min_size=n, max_size=n)),
                "dispersion": draw(st.lists(st.floats(0.3, 10.0), min_size=n, max_size=n)),
                "zero_share": draw(st.lists(st.sampled_from([0.0, 0.25]), min_size=n, max_size=n)),
            },
            age_bins=a, pipeline_bins=p, n_dept=3, j_init=j_init, season_k=draw(st.integers(0, 2)),
            start_date=start.isoformat(),
            d_cap=draw(st.sampled_from([1, 3, 21])), n_min=draw(st.integers(1, 3)),
            # 0.25 is exact in binary, so floor(phi s + 0.5) is the same in float and exact arithmetic,
            # ties at phi s = k + 1/2 included (prof-or T2.2 r1 minor); 0.3 was not
            picking_share=draw(st.sampled_from([0.0, 0.25, 1.0])),
            pricing_regime=draw(st.sampled_from(["free", "constrained"])),
            calendar={"events": rng.binomial(1, 0.15, (t + f, e_cat)).tolist(),
                      "snap": rng.binomial(1, 0.3, t + f).tolist()},
            shift=sh,
        )
        if costs:
            world.update(
                lost_sale_penalty=draw(st.sampled_from([0.0, 0.2, 0.5])),
                terminal_value=draw(st.sampled_from([1.0, 0.6, 0.5])),
                disposal_rate=draw(st.sampled_from([0.0, 0.08, 0.10])),
                order_fee=draw(st.sampled_from([0.0, 0.25, 1.0])),
                holding_rate=draw(st.sampled_from([0.10, 0.25, 0.40])),
            )
        return world

    return build()


def policies():
    from hypothesis import strategies as st
    return st.one_of(
        st.integers(0, 2 ** 31).map(lambda s: ("random", s)),
        st.just(("naive", 0)),
        st.integers(0, 7).map(lambda j: ("const", j)),
    )


def make_policy(spec):
    kind, arg = spec
    return {"random": lambda: random_policy(arg), "naive": naive_policy,
            "const": lambda: const_policy(arg, 1)}[kind]()
