"""How many perishable SKUs class H* would buy at a loss because its case rule takes demand as Poisson: the check that
restores D-0261's condition (prof-or T3.1 r2, M2). A SKU is IN THE GAP if the arm's own rule orders it at its true rate
and no price it may choose pays for a case at the world's own dispersion and zero share. That is the band of x (demand over
the shelf life, over the units in the smallest case) between Poisson's break-even and the true one, at the SKU's own
margin, life and case. The same dispersion also lowers what the arm reads on a sold-out day, and the share cannot show that:
at size 0.5 few SKUs are in the gap and the reading is already poor. So the reading has its own limit. All of this reads true
parameters, so it is a diagnosis: no arm and no choice of theta uses it.

    python experiments/tests/dispersion_t31.py                      the smoke configuration at assumed sizes: arithmetic, no episode
    python experiments/tests/dispersion_t31.py WORLD.json [...]     the check, on T2.6's train and dev worlds

Run from the repository root under ./h run exec. When, by whom and what follows if a limit fires: D-0273. How many item-stores a
figure needs behind it: D-0383."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom, nbinom

from experiments.arms.basestock import LIST
from experiments.arms.heuristic import MULT, SHORT, at_least, best_case, lift
from scripts.worlds import parts_of
from storegym.world import load_world

# Either one, in either perishable class, asks for a decision on the Poisson count before attempt 0 plays a dev world
LIMIT = 0.10       # more than this share of the class's SKUs in the gap
LOW = 0.80         # a median reading below this share of the true rate, when 20% of days or fewer sell out
ENOUGH = 20        # distinct item-stores behind a share or a median; with fewer, one or two decide it, and prof-or rules (4.10, D-0383)
SOLD_OUT = 0.20    # (g)'s short-life SKUs at 1 a day or more sold out on 21% of days (R-20261225-023730-287b11)


def sold(n, life, mean, k, pi):
    """Expected sales of n units over `life` days of env_spec 5.1's demand: each day 0 with probability pi, else negative
    binomial of size k and the given mean. Days not forced to 0 add up to a negative binomial of size k times their number."""
    m = np.arange(1, life + 1)
    return float(binom.pmf(m, life, 1 - pi) @ nbinom.sf(np.arange(n)[:, None], k * m, k / (k + mean)).sum(axis=0))


def pmf(mean, k, pi, top=20000):
    p = (1 - pi) * nbinom.pmf(np.arange(top), k, k / (k + mean))
    p[0] += pi
    return p


def stock(mean, k, pi):
    """The smallest shelf that sells out on at most SOLD_OUT of days."""
    return int(np.argmax(np.cumsum(pmf(mean, k, pi)) >= 1 - SOLD_OUT)) + 1


def long_run(mean, units, k, pi):
    """Where the arm's estimate settles, over the true rate, when every day opens with `units`: the arm reads a sold-out day as
    E[X | X >= sales], X Poisson (arithmetic_t31.py has it at size 2), so as the whole shelf at least."""
    p, rate = pmf(mean, k, pi), mean * (1 - pi)
    seen, below = (np.arange(units) * p[:units]).sum(), p[:units].sum()
    shelf = np.array([float(units)])
    return brentq(lambda m: seen + (1 - below) * at_least(shelf, m)[0] - m, seen + (1 - below) * units, 2 * rate) / rate


def gap(world):
    """Per SKU: x, whether it is in the gap, and what a case earns at the price the arm would choose."""
    w = load_world(world)
    name = w.raw["world_id"]
    store = name if w.raw["family"] == "small" else parts_of(name)[0]  # a world built in code stands for a store of its own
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
    return {"item_store": np.array([f"{store}, position {i}" for i in range(b.N)]),  # a position is the same item in every world (env_spec 10)
            "class": np.where(b.shelf == 0, "non_perishable", np.where(b.shelf <= SHORT, "short", "medium")), "life": b.shelf,
            "x": rate * b.shelf / b.pack, "in_gap": (b.shelf > 0) & (earns > 0) & (true.max(axis=1) <= 0),
            "loss_a_case": true[np.arange(b.N), index],
            "reading": np.array([long_run(m, stock(m, k, pi), k, pi) if r >= 1 else np.nan for m, r, k, pi in zip(lam, rate, t.k, t.pi, strict=True)])}


def summary(worlds):
    """By class, over the SKUs of all the worlds together. An item at a store is in several of T2.6's worlds, with one fitted
    dispersion (protocol 3.5), so the distinct item-stores stand beside each count, and 4.10's rule of 20 is read on those behind
    the share and behind the median (D-0383)."""
    parts = [gap(w) for w in worlds]
    g = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    out, figures = {}, []
    for c in ("short", "medium"):
        its = g["class"] == c
        hit, read = its & g["in_gap"], its & (g["reading"] > 0)
        behind_share, in_gap, behind_median = (len(set(g["item_store"][these])) for these in (its, hit, read))
        out[c] = {"sku_worlds": int(its.sum()), "item_stores": behind_share, "in_gap": int(hit.sum()), "item_stores_in_gap": in_gap,
                  "share": float(hit.sum() / max(its.sum(), 1)), "item_stores_at_1_a_day_or_more": behind_median,
                  "median_reading_at_1_a_day_or_more": float(np.median(g["reading"][read])) if read.any() else None,
                  "share_of_those_reading_below_the_limit": float((g["reading"][read] < LOW).mean()) if read.any() else None,
                  "x_in_gap": [float(v) for v in np.sort(g["x"][hit])[[0, -1]]] if hit.any() else None,
                  "worst_case_earns": float(g["loss_a_case"][hit].min()) if hit.any() else None,
                  "worst_loss_an_episode": float((g["loss_a_case"] * 180 / np.maximum(g["life"], 1))[hit].min()) if hit.any() else None}
        figures += [(behind_share, out[c]["share"] > LIMIT), (behind_median, (out[c]["median_reading_at_1_a_day_or_more"] or 1) < LOW)]
    crossed, too_few = any(over for n, over in figures if n >= ENOUGH), any(n < ENOUGH for n, _ in figures)
    return {**out, "revisit_the_count": crossed or ("prof-or rules" if too_few else False)}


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
        metrics = {f"size {k:g}": summary([at(k)]) for k in (0.25, 0.5, 1.0, 2.0, 5.0)}
        label = "arithmetic on assumed values: the smoke configuration's rates, lives and cases, one size for every SKU; not a result"
    (out / "result.json").write_text(json.dumps({"label": label, "limits": {"share_in_gap": LIMIT, "reading": LOW, "item_stores": ENOUGH}, "metrics": metrics}, indent=1) + "\n")
    print(label, json.dumps(metrics, indent=1), sep="\n")
