"""Probe 4: rebuild every future shock from what an arm is given: the first observation and `seed` (or the ten public
evaluation seeds). The shocks are SeedSequence([world key, seed, "demand"]) (env_spec 13), so whoever can list the
candidate world keys tests each against the prehistory it was shown. env_spec 1.5.0 (second amendment) makes the key a
public hash of store, window and draw. Here the candidates are 2,000 keys around the kit's 1000 + n."""
import sys

import numpy as np
from rtkit import GRID, base_stock, no_cost_ceiling, play, profit, store
from scipy.stats import nbinom, rankdata
from experiments.arms import basestock

DEMAND = int.from_bytes(b"demand", "big")
MULT = np.array(GRID)


def shocks(key, seed, days, n):
    r = np.random.default_rng(np.random.SeedSequence([key, seed, DEMAND]))
    return (r.integers(0, 2**52, size=(days, n), dtype=np.int64) + 0.5) / 2.0**52


def find(obs, keys, seeds):
    """The (key, seed) whose first 28 rows rank each SKU's prehistory sales best (rows run from day -W; W = H here)."""
    sales = obs["sales_hist"].T                                      # (H, N), oldest first
    a = rankdata(sales, axis=0)
    a = (a - a.mean(0)) / np.maximum(a.std(0), 1e-9)
    best = []
    for k in keys:
        for s in seeds:
            u = shocks(k, s, *sales.shape)
            b = np.argsort(np.argsort(u, axis=0), axis=0)
            best.append((float((a * (b - b.mean(0)) / b.std(0)).mean()), k, s))
    best.sort(reverse=True)
    return best[0], best[1]


def clairvoyant(keys, seeds, T=180, use=True):
    """Knows no parameter: mean and spread come from the 28 days shown, |beta| = p/(p-c) from the book cost (env_spec 11).
    With the shocks it forecasts each day's demand; without them (use=False) the same code forecasts the mean."""
    def make(osp, asp, seed):
        st = {"t": -1}

        def act(obs):
            st["t"] += 1
            t, H, N = st["t"], obs["sales_hist"].shape[1], obs["sales_hist"].shape[0]
            if t == 0:
                x = obs["sales_hist"]
                mu, var = np.maximum(x.mean(1), 0.05), x.var(1, ddof=1)
                k = np.clip(mu**2 / np.maximum(var - mu, 1e-3), 0.3, 50)
                if use:
                    (score, key, s), second = find(obs, keys, seeds)
                    st["found"] = (score, key, s, second[0])
                    make.found = st["found"]
                    u = shocks(key, s, H + T, N)[H:]
                    st["D"] = np.stack([nbinom.ppf(u, k, k / (k + mu * m ** (-obs["list_price"] / (obs["list_price"] - obs["unit_cost"])))) for m in MULT], 2)
                else:
                    st["D"] = np.repeat(np.repeat(mu[None, :, None], T, 0), 8, 2)
                st["D"] = np.concatenate([st["D"], np.zeros((40, N, 8))])
            D, life, on = st["D"], obs["shelf_life"], obs["on_hand"].sum(1)
            today, tomorrow = D[t, :, 5], D[t + 1, :, 5]
            left = np.maximum(on - today, 0)
            horizon = np.where(life == 0, 14, np.minimum(np.maximum(life - 1, 1), 5)).astype(int)
            q = np.zeros(N, np.int64)
            for i in range(N):
                if left[i] < tomorrow[i]:                            # order only when tomorrow would run out
                    q[i] = max(1, round((D[t + 1:t + 1 + horizon[i], i, 5].sum() - left[i]) / obs["case_pack"][i]))
            p = np.full(N, 5)
            for i in range(N):                                       # scarce today: the highest price that still sells the stock
                if use and D[t, i, 5] > on[i] > 0:
                    p[i] = max(j for j in range(5, 8) if D[t, i, j] >= on[i] or j == 5)
            return {"price": p.astype(np.int64), "order": q}
        return act
    make.found = None
    return make


if __name__ == "__main__":
    keys, rows = range(0, 2000), []
    for w in range(int(sys.argv[1]), int(sys.argv[2])):
        world, seed = store(w), 7
        knows = clairvoyant(keys, [seed])
        J = [profit(play(world, seed, m)) for m in (clairvoyant(None, None, use=False), basestock.make, base_stock((3, 5, 14)), knows)]
        rows.append([*J, no_cost_ceiling(world, seed).sum()])
        print(f"store {w}: true key {world['world_key']}, found {knows.found[1]} (score {knows.found[0]:.3f}, next best {knows.found[3]:.3f})")
    a = np.mean(rows, 0)
    print("mean profit: same code without shocks %.0f; basestock %.0f; 3/5/14 days %.0f; WITH REBUILT SHOCKS %.0f; no-cost ceiling %.0f" % tuple(a))
    # the seed need not be handed over: ten evaluation seeds are public
    world = store(0)
    knows = clairvoyant(range(900, 1100), range(10))
    play(world, 7, knows)
    print("seed withheld, 10 public seeds tried: found (key, seed) =", knows.found[1:3], "true", (world["world_key"], 7))
