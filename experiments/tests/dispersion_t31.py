"""How many perishable SKUs class H* would buy at a loss because its case rule takes demand as Poisson: the check that
restores D-0261's condition (prof-or T3.1 r2, M2). A SKU is IN THE GAP if the arm's own rule orders it at its true rate
and no price it may choose pays for a case at the world's own dispersion and zero share. That is the band of x (demand over
the shelf life, over the units in the smallest case) between Poisson's break-even and the true one, at the SKU's own
margin, life and case. It reads true parameters, so it is a diagnosis: no arm and no tuning author's choice of theta uses it.

    python experiments/tests/dispersion_t31.py                      the smoke configuration at assumed sizes: arithmetic, no episode
    python experiments/tests/dispersion_t31.py WORLD.json [...]     the check, on T2.6's train and dev worlds

Run from the repository root under ./h run exec."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, nbinom, poisson

from experiments.arms.basestock import LIST
from experiments.arms.heuristic import MULT, SHORT, best_case, lift
from storegym.world import load_world

LIMIT = 0.10  # share of a class's SKUs in the gap above which the Poisson count is revisited


def sold(n, life, mean, k, pi):
    """Expected sales of n units over `life` days of env_spec 5.1's demand: each day 0 with probability pi, else negative
    binomial of size k and the given mean. Days not forced to 0 add up to a negative binomial of size k times their number."""
    m = np.arange(1, life + 1)
    return float(binom.pmf(m, life, 1 - pi) @ nbinom.sf(np.arange(n)[:, None], k * m, k / (k + mean)).sum(axis=0))


def gap(world):
    """Per SKU: x, whether it is in the gap, and what a case earns at the price the arm would choose."""
    w = load_world(world)
    b, t = w.book, w.true
    lam = np.exp(t.log_mean[b.W:]).mean(axis=0)                       # mean demand a day at list, zero share not applied
    rate = lam * (1 - t.pi)
    obs = {"list_price": b.p_ref, "unit_cost": b.cost, "case_pack": b.pack, "shelf_life": b.shelf, "disposal_rate": [b.disposal_rate],
           "order_fee": [b.order_fee], "price_range": np.stack([b.lo, b.hi], axis=1)}
    index, earns = best_case(rate, np.full(b.N, LIST), obs)
    true = np.full((b.N, 8), -np.inf)
    for i in np.flatnonzero(b.shelf > 0):
        for j in range(b.lo[i], LIST + 1):
            s = sold(b.pack[i], b.shelf[i], lam[i] * lift(MULT[j], b.p_ref[i] / (b.p_ref[i] - b.cost[i])), t.k[i], t.pi[i])
            true[i, j] = (b.p_ref[i] * MULT[j] * s - b.pack[i] * b.cost[i] - b.disposal_rate * b.cost[i] * (b.pack[i] - s) - b.order_fee)
    return {"class": np.where(b.shelf == 0, "non_perishable", np.where(b.shelf <= SHORT, "short", "medium")), "life": b.shelf,
            "x": rate * b.shelf / b.pack, "in_gap": (b.shelf > 0) & (earns > 0) & (true.max(axis=1) <= 0),
            "loss_a_case": true[np.arange(b.N), index]}


def summary(worlds):
    parts = [gap(w) for w in worlds]
    g = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    out = {}
    for c in ("short", "medium"):
        its, hit = g["class"] == c, (g["class"] == c) & g["in_gap"]
        out[c] = {"skus": int(its.sum()), "in_gap": int(hit.sum()), "share": float(hit.sum() / max(its.sum(), 1)),
                  "x_in_gap": [float(v) for v in np.sort(g["x"][hit])[[0, -1]]] if hit.any() else None,
                  "worst_case_earns": float(g["loss_a_case"][hit].min()) if hit.any() else None,
                  "worst_loss_an_episode": float((g["loss_a_case"] * 180 / np.maximum(g["life"], 1))[hit].min()) if hit.any() else None}
    return {**out, "revisit_the_count": bool(max(out[c]["share"] for c in out) > LIMIT)}


def long_run(mu, stock, k):
    """Where the arm's estimate settles, over the true mean mu, when every day opens with `stock` units and demand is negative
    binomial of size k: a sold-out day is read as E[X | X >= sales], X Poisson (arithmetic_t31.py has it at size 2)."""
    x = np.arange(20000)
    p = nbinom.pmf(x, k, k / (k + mu))
    seen, below = (x * p)[:stock].sum(), p[:stock].sum()
    return brentq(lambda m: seen + (1 - below) * m * poisson.sf(stock - 2, m) / poisson.sf(stock - 1, m) - m, 1e-3 * mu, 2 * mu) / mu


if __name__ == "__main__":
    out = Path(os.environ["HARNESS_RUN_DIR"])
    if sys.argv[1:]:
        metrics = summary([json.loads(Path(p).read_text()) for p in sys.argv[1:]])
        label = "the dispersion check of class H*'s case rule on " + ", ".join(sys.argv[1:])
    else:
        import compare_t31 as C

        def at(k):
            w = C.world(C.BOOK)
            w["skus"]["dispersion"] = [k] * C.N
            return w
        sizes = (0.25, 0.5, 1.0, 2.0, 5.0)
        metrics = {f"size {k:g}": summary([at(k)]) for k in sizes}
        for k in sizes:
            stock = {mu: next(s for s in range(1, 999) if nbinom.sf(s - 1, k, k / (k + mu)) <= 0.2) for mu in (3.0, 10.0)}
            metrics[f"size {k:g}"]["estimate_over_true_in_the_long_run"] = {
                f"{mu:g} a day, {s} units, sold out {nbinom.sf(s - 1, k, k / (k + mu)):.0%} of days": float(long_run(mu, s, k)) for mu, s in stock.items()}
        label = "arithmetic on assumed values: the smoke configuration's rates, lives and cases, one size for every SKU; not a result"
    (out / "result.json").write_text(json.dumps({"label": label, "limit": LIMIT, "metrics": metrics}, indent=1) + "\n")
    print(label, json.dumps(metrics, indent=1), sep="\n")
