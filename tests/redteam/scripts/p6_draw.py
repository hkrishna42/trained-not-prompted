"""Probe 6: the demand draw outside comfortable values: mean and monotonicity of storegym.env.quantile, and what the
loader lets through (env_spec 5.1 sets a floor for the dispersion k but no ceiling)."""
import warnings

import numpy as np
import storegym
from rtkit import play, store
from storegym.env import quantile
from experiments.arms import naive

warnings.simplefilter("ignore")
u = (np.random.default_rng(0).integers(0, 2**52, 200_000) + 0.5) / 2.0**52
print("mean of 200,000 draws at lambda = 3, and variance (NB: 3 + 9/k):")
for k in (0.01, 0.1, 1.0, 1e2, 1e4, 1e6, 1e8, 1e10, 1e12, 1e14, 1e15, 1e16, 1e17, 1e20, 1e300):
    x = quantile(u, np.full(u.shape, 3.0), np.full(u.shape, k), 0.0)
    print(f"  k = {k:7.0e}: mean {np.mean(x):8.4f}, var {np.var(x):8.3f}, nan {np.isnan(x).mean():.3f}, max {np.nanmax(x):.0f}")
rng, bad, n = np.random.default_rng(1), 0, 0
for _ in range(400):
    k, lam, pi = np.exp(rng.uniform(np.log(0.01), np.log(1e6))), np.exp(rng.uniform(-5, 6)), rng.choice([0, rng.uniform(0, .95)])
    uu = (rng.integers(0, 2**52, 500) + 0.5) / 2.0**52
    lifts = np.sort(rng.uniform(0.01, 8, 6))
    D = np.stack([quantile(uu, np.full(500, lam * m), np.full(500, k), pi) for m in lifts])
    bad += int((np.diff(D, axis=0) < 0).sum()) + int((~np.isfinite(D)).sum()) + int((D < 0).sum())
    n += D.size
print(f"{n} draws at random k in [0.01, 1e6], lambda, pi: {bad} not finite, negative or rising with price")
for name, sku in (("k = 1e16", {"dispersion": [1e16] * 20}), ("k = 1e17", {"dispersion": [1e17] * 20}), ("cost twice the list price", None), ("log mean 800", {"log_base": [[800.0] * 20] * 208})):
    w = store(0)
    w["skus"].update(sku or {"unit_cost": [round(2 * p, 2) for p in w["skus"]["list_price"]]})
    try:
        r = play(w, 0, naive.make)
        print(f"loader accepts {name}: demand {np.nansum(r['demand']):.0f} units, sales {r['sales'].sum():.0f}, profit {r['reward'].sum():.0f}")
    except Exception as e:
        print(f"{name}: {type(e).__name__}: {str(e)[:120]}")
print("the same store at its own k: demand", play(store(0), 0, naive.make)["demand"].sum())
