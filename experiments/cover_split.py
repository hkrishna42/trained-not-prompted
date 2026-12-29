"""T2.8's addition (D-0561): do the covers under 10 days come from growth or from a quiet prehistory? The rule, written
first, is docs/review_responses/T2.8-expected.md, section 7. No arm is played; a world is only reset. One process.

    ./h run exec --kind analysis --worlds train --inputs R-worlds -- python -m experiments.cover_split [--worlds DIR]

For each SKU-world-seed with a cover under 10 days: g = the window's true mean over the prehistory's true mean, h = the
prehistory's true mean over its drawn mean. Cases whose capacity g*h did not set are counted apart.
"""
import argparse
import hashlib
import json
import math
import os
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

import storegym
from experiments import evaluate as ev
from experiments.ladder import SHORT_COVER, SMALLEST
from scripts.p07_count import opening
from storegym.world import FITTED

SEEDS = range(5)


def classify(cap, mean, pre, drawn, floor, need, ip, most):
    """By SKU: None if the cover is not under SHORT_COVER, else what set the capacity (why; None is the 21-day term) and,
    for those, log g and log h. All arguments are arrays over SKUs; need is the 21-day term."""
    assert (np.minimum(most, np.maximum.reduce([floor, need, ip])) == cap).all(), "not the capacity of env_spec 8, step 6"
    out = []
    for i in range(len(cap)):
        if not cap[i] / mean[i] < SHORT_COVER:
            out.append(None)
            continue
        why = ("bound" if max(floor[i], need[i], ip[i]) > most[i] else "opening" if ip[i] >= max(need[i], floor[i])
               else "floor" if floor[i] >= need[i] else None)
        case = {"why": why}
        if why is None:
            g, h = float(mean[i] / pre[i]), float(pre[i] / drawn[i])
            assert math.isclose(g * h, float(mean[i] / drawn[i]), rel_tol=1e-12)
            case |= {"log_g": math.log(g), "log_h": math.log(h)}
        out.append(case)
    return out


def cases(world: dict, seeds=SEEDS) -> list[dict]:
    """The short-cover cases of one world, from the simulator's own state after each reset."""
    env = storegym.StoreEnv(world=world)
    cls = ev.shelf_class(world["skus"]["shelf_life"])
    out = []
    for seed in seeds:
        cap = opening(world, seed)[0]
        env.reset(seed=seed)
        w = storegym.load_world(world)
        b, tr = w.book, w.true
        true = (1 - tr.pi) * env._lam  # days -W..T-1 by SKU
        drawn = env._hist["sales"][:b.W]  # the prehistory's sales are its demand (env_spec 8, step 3)
        pack = tr.pack.astype(np.float64)
        need = np.array([math.ceil(Fraction(str(tr.d_cap)) * Fraction(int(x), b.W)) for x in drawn.sum(axis=0)])
        got = classify(cap, true[b.W:b.W + b.T].mean(axis=0), true[:b.W].mean(axis=0), drawn.mean(axis=0),
                       tr.n_min * pack, need, env._i0 + env._ordered[:b.W].sum(axis=0), b.q_max * pack)
        out += [{"world": world["world_id"], "seed": seed, "sku": i, "class": str(cls[i]), **c}
                for i, c in enumerate(got) if c]
    return out


def items(group):
    """The most items in any one world, as ladder.capacity_groups counts them."""
    by = defaultdict(set)
    for r in group:
        by[r["world"]].add(r["sku"])
    return max(map(len, by.values()), default=0)


def stats(group):
    if items(group) < SMALLEST:
        return {"items_at_least": items(group)}
    g, h = (np.array([r[k] for r in group]) for k in ("log_g", "log_h"))
    total = g + h
    share = float(np.median(g[total > 0] / total[total > 0])) if (total > 0).any() else None
    says = ("the split does not explain them" if np.mean(total <= 0) > 0.1 else "mostly growth or season" if share > 0.5
            else "mostly the chance of 28 days" if share < 0.5 else None)
    return {"items_at_least": items(group), "cases": len(group), "median_log_g": float(np.median(g)),
            "median_log_h": float(np.median(h)), "median_log_sum": float(np.median(total)), "median_share_g": share, "says": says}


def report(rows):
    counted = [r for r in rows if r["why"] is None]
    by_class = {c: stats([r for r in counted if r["class"] == c]) for c in sorted({r["class"] for r in counted})}
    closed = any("cases" not in v for v in by_class.values())
    apart = {why: [r for r in rows if r["why"] == why] for why in sorted({r["why"] for r in rows if r["why"]})}
    return {"by_class": by_class, "total": {"items_at_least": items(counted)} if closed else stats(counted),
            "apart": {why: {"items_at_least": items(g), **({"cases": len(g)} if items(g) >= SMALLEST else {})}
                      for why, g in apart.items()}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worlds", type=Path, default=Path("worlds/open/train"))
    folder = p.parse_args(argv).worlds
    out = os.environ.get("HARNESS_RUN_DIR")
    rows, digest, n = [], hashlib.sha256(), 0
    for path in sorted(folder.glob("*.json")):
        raw = path.read_bytes()
        world = json.loads(raw)
        if world["family"] != "train":
            raise SystemExit("a world that is not of family train")
        if world.get("data_origin") == FITTED and not out:
            raise SystemExit("the study's worlds are counted in a registered run only")
        rows += cases(world)
        digest.update(raw)
        n += 1
    if not n:
        raise SystemExit("no world")
    result = {"metrics": {"worlds": n, "seeds": [SEEDS[0], SEEDS[-1]], "worlds_sha256": digest.hexdigest(),
                          **report(rows)}}
    text = json.dumps(result, indent=1, allow_nan=False)
    print(text)
    if out:
        Path(out, "result.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
