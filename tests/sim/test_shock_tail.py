"""Section 16 item 25 (env_spec 1.3.4, D-0157): the draw at the dispersion floor, and the zero-inflated
map's guard at the top shock cell (T2.3b).

Spec: docs/env_spec.md version 1.3.4 (commit 9536045), sections 5.1 and 13.

The top shock cell is U = (2^52 - 1 + 0.5) / 2^52 = 1 - 2^-53 (D-0148 (2)). A seeded draw reaches it with
probability 2^-52 per SKU-day, so these tests put it there. storegym draws its shocks through
numpy.random.default_rng (D-0148 (2): cells k = rng.integers(0, 2^52, size=(W+T, N)), U = (k + 0.5) / 2^52);
the tests replace default_rng with a stand-in whose integers() returns chosen cells. Each test checks,
through privileged("hindsight"), that the shocks are the chosen ones, so a change in how storegym draws
them turns the test red instead of quietly testing something else. These readings are D-0169 (4).
"""
import json
import math
import subprocess
import sys

import numpy as np
import pytest
import simkit as K
from scipy.stats import nbinom

K_MIN = 0.01                 # env_spec 5.1 (D-0157)
TOP = 2**52 - 1              # the top cell's index
U_TOP = 1 - 2.0**-53         # its shock, the largest double below 1
TIMEOUT = 60                 # seconds for the k_min draw's whole process, start-up included (D-0169)


class _Cells:
    """Stands in for the Generator storegym draws its shocks from: integers() returns chosen cells."""

    def __init__(self, cells):
        self.cells = np.asarray(cells, dtype=np.int64)
        self.sizes = []

    def integers(self, low, high, size=None, dtype=np.int64):
        self.sizes.append(tuple(np.atleast_1d(size)))
        assert (low, high) == (0, 2**52), (low, high)
        return self.cells.copy()


def _place(monkeypatch, cells):
    fake = _Cells(cells)
    monkeypatch.setattr(np.random, "default_rng", lambda *a, **kw: fake)
    return fake


def _shocks_are(env, fake, cells):
    assert fake.sizes == [np.shape(cells)], ("storegym did not draw its shocks as D-0148 (2) records", fake.sizes)
    u = np.asarray(env.privileged("hindsight")["shocks"])
    assert np.array_equal(u, (np.asarray(cells, dtype=np.int64) + 0.5) / 2.0**52), "the shocks are not the chosen cells"
    return u


def _world(lam, k, pi, w, t):
    """N SKUs, never perishing, at list price, with log lambda = log(lam_i) on every day."""
    n = len(pi)
    return K.make_world(n=n, t=t, w=w, h=w, f=1, j_init=1, sku={
        "lead_time": [1] * n, "shelf_life": [0] * n, "price_range": [[0, 7]] * n,
        "log_base": [[math.log(x) for x in lam]] * (w + t), "dispersion": list(k), "zero_share": list(pi)})


def _log_pmf(x, lam, k):
    return (math.lgamma(x + k) - math.lgamma(k) - math.lgamma(x + 1)
            + k * math.log(k / (k + lam)) + x * math.log(lam / (k + lam)))


def _tail(x, lam, k):
    """S(x) = P(X > x) for the negative binomial (mean lam, size k), summed from the far tail inwards, so
    it is accurate where 1 - F(x) is far below the spacing of doubles near 1. S(-1) = 1."""
    if x < 0:
        return 1.0
    total, j, top = 0.0, x + 1, _log_pmf(x + 1, lam, k)
    while True:
        term = math.exp(_log_pmf(j, lam, k))
        total += term
        j += 1
        if term < 1e-30 * total and _log_pmf(j, lam, k) < top:
            return total


def _is_inverse_near(d, s, lam, k, factor=4.0):
    """d is F_NB's generalised inverse at some q' whose tail 1 - q' lies within `factor` of s. Near 1, F
    as a double cannot tell tails within a factor of about 2 apart (its spacing is 2^-53), so this is
    as close as any float implementation can be asked to come (at lam 3, k 2 and s = 2^-53, the exact
    inverse is 78 and scipy's is 79)."""
    x = int(d)
    return d == x and _tail(x, lam, k) <= factor * s and _tail(x - 1, lam, k) >= s / factor


# ------------------------------------------------------------------- the dispersion floor's draw
CHILD = """
import json, sys, time
import numpy as np
world = json.loads(sys.argv[1])
sizes = []
class Cells:
    def integers(self, low, high, size=None, dtype=None):
        sizes.append(list(size))
        return np.full(size, 2**52 - 1, dtype=np.int64)
import storegym  # imported first: scipy draws from default_rng as it loads
np.random.default_rng = lambda *a, **kw: Cells()
env = storegym.StoreEnv(world=world)
start = time.perf_counter()
o0, _ = env.reset(seed=0)
env.step({"price": np.full(world["N"], 5), "order": np.zeros(world["N"], dtype=np.int64)})
seconds = time.perf_counter() - start
rec = env.episode_record()
print(json.dumps({"sizes": sizes, "shocks": env.privileged("hindsight")["shocks"].ravel().tolist(),
                  "prehistory": o0["sales_hist"].ravel().tolist(), "demand": rec["demand"].ravel().tolist(),
                  "reward": rec["reward"].tolist(), "seconds": seconds}))
"""


def test_a_draw_at_k_min_and_lambda_1e4_at_the_top_cell_finishes_with_a_finite_integer():
    """Item 25: at k_i = k_min, lambda = 10^4 and the top shock cell, the draw returns a finite integer
    within the test's timeout. Run in a child process, so a draw that hangs fails the test instead of
    hanging the suite. Both draws are at the top cell: the prehistory day's and day 0's."""
    w = _world([1e4], [K_MIN], [0.0], w=1, t=1)
    try:
        out = subprocess.run([sys.executable, "-c", CHILD, json.dumps(w)], capture_output=True, text=True,
                             check=False, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        pytest.fail(f"the draw at k_min, lambda 1e4 and the top cell did not finish in {TIMEOUT} s")
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout.strip().splitlines()[-1])
    assert got["sizes"] == [[2, 1]], got["sizes"]
    assert got["shocks"] == [U_TOP, U_TOP], got["shocks"]
    for name in ("prehistory", "demand"):
        d = got[name][0]
        assert math.isfinite(d) and d == int(d) and d > 1e4, (name, d)
    assert all(math.isfinite(r) for r in got["reward"]), got["reward"]


# ------------------------------------------------------------- the zero-inflated map's guard
# pi spread over (0, 1): 201 even steps, of which 16 make (U_TOP - pi) / (1 - pi) round to exactly 1,
# and the ends the loader allows. (lam, k) cycle so the guard is checked at three tail shapes.
PI = sorted(set(np.linspace(0, 1, 203)[1:-1].tolist()) | {1e-12, 1e-6, 1 - 1e-6, 1 - 1e-12})
SHAPES = [(3.0, 2.0), (0.4, 0.5), (15.0, 0.8)]


def _rounds_to_one(u, pi):
    return (u - pi) / (1 - pi) == 1.0


def test_the_spread_of_pi_reaches_the_rounding_case():
    """The cases the guard exists for are in PI, so the next test can fail."""
    assert sum(_rounds_to_one(U_TOP, p) for p in PI) >= 10


@pytest.mark.parametrize("where", ["episode", "prehistory"])
def test_zero_inflated_demand_at_the_top_cell_is_finite(monkeypatch, where):
    """Item 25 and section 5.1 (D-0157): with pi_i > 0 at the top shock cell, demand is finite for pi_i
    spread over (0, 1), and equals F_NB's generalised inverse at q = min((U - pi) / (1 - pi), 1 - 2^-53).
    Without the guard, q rounds to 1 for some pi, demand is infinite, and at pi_L = 0 the lost-sale
    penalty 0 x inf makes the reward NaN; in the prehistory the capacity rule cannot round an infinite
    mean. `where` puts the top cell on day 0 (the prehistory day at a middle cell) or on both days."""
    n = len(PI)
    lam, k = zip(*[SHAPES[i % 3] for i in range(n)], strict=True)
    cells = np.full((2, n), TOP if where == "prehistory" else 2**51, dtype=np.int64)
    cells[1] = TOP
    w = _world(lam, k, PI, w=1, t=1)   # before the stand-in: make_world draws its own noise
    fake = _place(monkeypatch, cells)
    env = K.env_for(w)
    o0, _ = env.reset(seed=0)
    u = _shocks_are(env, fake, cells)
    env.step(K.const_policy(K.LIST)(o0, 0))
    rec = env.episode_record()
    lam_day = np.exp(np.asarray(w["skus"]["log_base"]))
    for row, d in ((0, np.asarray(o0["sales_hist"])[:, -1]), (1, rec["demand"][0])):
        assert np.all(np.isfinite(d)), (row, [p for p, x in zip(PI, d, strict=True) if not np.isfinite(x)][:5])
        for i in range(n):
            if u[row, i] < 0.75:
                continue
            q = min((u[row, i] - PI[i]) / (1 - PI[i]), U_TOP)
            assert _is_inverse_near(d[i], 1 - q, lam_day[row, i], k[i]), (row, PI[i], d[i], lam_day[row, i], k[i])
    assert np.all(np.isfinite(rec["reward"])) and np.all(np.isfinite(rec["lost_sales_penalty"]))


def test_the_guard_leaves_every_other_cell_unchanged(monkeypatch):
    """Item 25 (D-0157): the guard changes only the cells where (U - pi) / (1 - pi) rounds to 1. Every
    other cell's demand is exactly what the map gave before the guard: 0 when U <= pi, else D-0148 (3)'s
    scipy.stats.nbinom.ppf at q = (U - pi) / (1 - pi). That map's agreement with the spec's inverse is
    test_demand.py's; this test pins that the guard does not move it. The cells are the 40 below and at
    the top, where a guard set too wide would act, and 24 spread over (0, 1); pi takes 0, every fifth
    value of PI, and five values at which the top cell rounds."""
    pis = sorted({0.0, *PI[::5], *[p for p in PI if _rounds_to_one(U_TOP, p)][:5]})
    n, W, T = len(pis), 2, 62
    lam, k = zip(*[SHAPES[i % 3] for i in range(n)], strict=True)
    rng = np.random.default_rng(25)
    # prehistory rows: one below the top and a middle cell; then the top, 38 more below it, the bottom two
    plan = np.concatenate([[TOP - 1, 2**51, TOP], TOP - np.arange(2, 40), [0, 1], rng.integers(0, 2**52, W + T - 43)])
    cells = np.repeat(plan[:, None], n, axis=1).astype(np.int64)
    w = _world(lam, k, pis, w=W, t=T)
    fake = _place(monkeypatch, cells)
    env = K.env_for(w)
    obs, _ = env.reset(seed=0)
    u = _shocks_are(env, fake, cells)
    demand = np.vstack([np.asarray(obs["sales_hist"]).T, np.zeros((T, n))])
    policy = K.const_policy(K.LIST)
    for t in range(T):
        obs, *_ = env.step(policy(obs, t))
    demand[W:] = env.episode_record()["demand"]
    lam_day = np.exp(np.asarray(w["skus"]["log_base"]))
    pi, kk = np.asarray(pis), np.asarray(k)
    q = (u - pi) / (1 - pi)
    before = np.where(u <= pi, 0.0, nbinom.ppf(np.clip(q, 0.0, 1.0), kk, kk / (kk + lam_day)))
    other = ~((u > pi) & (q == 1.0))
    assert other.sum() == other.size - sum(_rounds_to_one(U_TOP, p) for p in pis)
    diff = np.argwhere(other & (demand != before))
    assert diff.size == 0, [(int(r), pis[i], demand[r, i], before[r, i]) for r, i in diff[:5]]
