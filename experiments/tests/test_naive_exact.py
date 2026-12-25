"""T3.3: naive's exact expected profit (experiments/naive_exact.py) against naive played in the simulator.

naive here is simkit's naive_policy, test-engineer's reading of protocol 4.5 from observation fields."""
import numpy as np
import pytest

from experiments.bruteforce import TINY, K, expectimax, sku_of
from experiments.naive_exact import naive_paths, naive_value, unique_rows


def _mc(world, seeds):
    return [float(K.rollout(K.env_for(world), K.naive_policy(q_max=world["q_max"]), s, world["T"]).record["reward"].sum())
            for s in seeds]


@pytest.mark.parametrize("name", ["perishable-S3-phi", "non-perishable-L2", "perishable-L2-costs",
                                  "constrained-non-perishable", "newsvendor-S1"])
def test_naive_value_is_the_mean_of_naive_in_the_simulator(name):
    """Per seed the value is conditional on that seed's morning, so the check is on profit minus value."""
    world = dict(TINY[name], T=30)
    world["skus"] = dict(world["skus"], log_base=[[0.9]] * (world["W"] + 30))
    world["calendar"] = {"events": [[0, 0]] * (30 + world["F"]), "snap": [0] * (30 + world["F"])}
    seeds = range(300)
    value = {}                                       # one exact value per distinct morning
    for s in seeds:
        sk = sku_of(world, s)
        morning = (sk.on_hand, sk.pipeline, sk.cap)
        if morning not in value:
            value[morning] = naive_value(sk)
        value[s] = value[morning]
    diff = np.array(_mc(world, seeds)) - np.array([value[s] for s in seeds])
    assert abs(diff.mean()) <= 4 * diff.std(ddof=1) / np.sqrt(len(diff)) + 1e-9, (diff.mean(), diff.std())


def test_naive_never_beats_the_list_price_optimum():
    """naive charges list, so it is one of the policies the list-only DP maximises over."""
    for name in sorted(TINY):
        for seed in (0, 1):
            assert naive_value(sku_of(TINY[name], seed)) <= expectimax(TINY[name], seed, list_only=True) + 1e-9, name


@pytest.mark.parametrize("cols,hi", [(1, 5), (3, 4), (8, 30), (12, 200), (5, 2**20)])
def test_unique_rows_is_numpys_row_unique_exactly(cols, hi):
    """naive_exact.unique_rows (round 1, for speed) returns np.unique(axis=0)'s rows, order and inverse,
    so naive_value's sums run in the same order and its value is the same to the last bit."""
    rng = np.random.default_rng(cols * 1000 + hi)
    A = rng.integers(0, hi, (4000, cols)).astype(np.int64)
    A = np.vstack([A, A[rng.integers(0, len(A), 3000)]])           # duplicates
    want, winv = np.unique(A, axis=0, return_inverse=True)
    got, ginv = unique_rows(A)
    assert np.array_equal(got, want) and np.array_equal(ginv, winv.ravel())


@pytest.mark.parametrize("name", sorted(TINY))
def test_naive_on_model_paths_has_naives_exact_value(name):
    """naive_paths (round 1) plays naive on model-drawn paths, as refdp.simulate plays the oracle; its
    mean over many paths is naive_value, within sampling error, at every TINY instance (L = 1 and 2,
    perishable and not, phi > 0, the constrained regime)."""
    sku = sku_of(TINY[name], 0)
    v = naive_paths(sku, np.random.default_rng(7).random((4000, sku.T)))
    assert abs(v.mean() - naive_value(sku)) <= 4 * v.std(ddof=1) / np.sqrt(len(v)) + 1e-9
