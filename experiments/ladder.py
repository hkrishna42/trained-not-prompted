"""T2.8's sanity ladder and capacity check, an analysis of registered runs (protocol 4.2, 10.10; env_spec 7.1).

    ./h run exec --kind analysis --inputs R-random,R-naive,R-basestock -- uv run python -m experiments.ladder

Reads episodes.jsonl and result.json of each input run (results/<run>/, beside $HARNESS_RUN_DIR), refuses a run that
did not play every world and seed it was asked, and pairs the arms on
(world_id, eval_seed), which share their demand draws (env_spec 13). The criterion (D-0166), fixed before any
ladder run by decision: the ladder holds if, on every world, mean profit over its seeds ranks
random < naive < basestock. Also reported: the share of pairs in each order, and basestock's
capacity-clip share (order_clips over SKU-days, overall and by shelf-life class); above 0.05, D_cap
(P39) is revisited by decision before G2 (env_spec 7.1).

Refuses any episode whose world family is not train or small: no arm is scored on dev worlds before its
attempt 0, and the ladder runs on train worlds (protocol 4.2).

T2.6b's addition (D-0537, D-0548): no run keeps basestock's capacity, demand or lost sales by SKU, so replay() plays
each of its episodes again from the world file (--worlds DIR, <world_id>.json) and stops unless profit and clipped
SKU-days are the record's, exactly. result.json's short_cover is capacity_groups() of what it saw. One process.
"""
import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import storegym
from experiments import evaluate as ev
from scripts.p07_count import opening

ARMS = ("random", "naive", "basestock")
CLIP_LIMIT = 0.05  # env_spec 7.1
SHORT_COVER = 10   # days (P07, D-0537)
SMALLEST = 5       # items; a smaller group gives its number and no value (D-0497, D-0498)


def capacity_groups(rows):
    """rows: one per (world, seed, SKU): class, cover_days (capacity over the window's mean demand a day), days,
    bound_days (days on which capacity bound), lost and demand (units). Groups are shelf-life classes, over the
    SKU-world-seeds with cover under SHORT_COVER. A group's number of items is the most of them in any one world, a
    lower bound on distinct items, so it never holds back too little. "all" is left out if it would give away a small
    group by subtraction."""
    short = [r for r in rows if r["cover_days"] < SHORT_COVER]

    def one(group):
        items = defaultdict(set)
        for r in group:
            items[r["world_id"]].add(r["sku"])
        n = max(map(len, items.values()), default=0)
        if n < SMALLEST:
            return {"items_at_least": n}
        total = {k: sum(r[k] for r in group) for k in ("days", "bound_days", "lost", "demand")}
        return {"items_at_least": n, "sku_days": total["days"], "share_bound": total["bound_days"] / total["days"],
                "lost_units": total["lost"], "lost_share": total["lost"] / total["demand"] if total["demand"] else None}

    out = {c: one([r for r in short if r["class"] == c]) for c in sorted({r["class"] for r in short})}
    hidden = any("share_bound" not in v for v in out.values())
    out["all"] = {"items_at_least": one(short)["items_at_least"]} if hidden else one(short)
    return out


def replay(worlds_dir, episodes):
    """capacity_groups()'s rows of these basestock episodes, each played again with the runner's reset, seed and arm."""
    rows = []
    for e in episodes:
        w, seed = e["world_id"], e["eval_seed"]
        raw = (Path(worlds_dir) / f"{w}.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != e["world_sha256"]:
            sys.exit(f"{w}.json is not the file that the run played")
        world = json.loads(raw)
        env = storegym.StoreEnv(world=world)
        view = storegym.ArmView(env)
        act = ev.load_arm("basestock").make(view.observation_space, view.action_space, ev.arm_seed(world, seed))
        obs, _ = view.reset(seed=seed)
        done = False
        while not done:  # the arm's process gets every field as float64 (ev.arm_process)
            obs, _, _, done, _ = view.step(act({k: np.asarray(v, dtype=np.float64) for k, v in obs.items()}))
        rec = env.episode_record()
        if (profit := float(rec["reward"].sum())) != e["profit"]:
            sys.exit(f"{w}, seed {seed}: the replay's profit is {profit!r}, the record's {e['profit']!r}")
        if (clips := int(rec["order_clipped"].sum())) != e["order_clips"]:
            sys.exit(f"{w}, seed {seed}: the replay has {clips} clipped SKU-days, the record {e['order_clips']}")
        loaded = storegym.load_world(world)
        book, true = loaded.book, loaded.true
        mean = (1 - true.pi) * np.exp(true.log_mean[book.W:book.W + book.T]).mean(axis=0)  # as p07_count.count()
        cover = opening(world, seed)[0] / mean
        cls = ev.shelf_class(world["skus"]["shelf_life"])
        rows += [{"world_id": w, "eval_seed": seed, "sku": i, "class": str(cls[i]), "cover_days": float(cover[i]),
                  "days": int(book.T), "bound_days": int(rec["order_clipped"][:, i].sum()),
                  "lost": int(rec["lost"][:, i].sum()), "demand": int(rec["demand"][:, i].sum())} for i in range(len(cls))]
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worlds", type=Path, default=Path("worlds/open/train"))
    worlds_dir = p.parse_args(argv).worlds
    run_dir = Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec"))
    inputs = [x for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x]
    eps = []
    for rid in inputs:
        folder = run_dir.parent / rid
        own = [json.loads(line) for line in (folder / "episodes.jsonl").read_text().splitlines()]
        done = folder / "result.json"                        # the runner writes it at the end only
        asked = json.loads(done.read_text()) if done.exists() else None
        if not asked or {(e["world_id"], e["eval_seed"]) for e in own} != {(w, s) for w in asked["worlds"] for s in asked["seeds"]}:
            sys.exit(f"{rid} did not play every world and seed it was asked")
        eps += own
    families = sorted({e["world_family"] for e in eps})
    if not set(families) <= {"train", "small"}:
        sys.exit(f"the ladder reads train worlds (and small configurations) only, not {families} (protocol 4.2)")
    profit = defaultdict(dict)                               # (world, seed) -> arm -> profit
    for e in eps:
        key = (e["world_id"], e["eval_seed"])
        if e["arm"] in profit[key]:
            sys.exit(f"two episodes of {e['arm']} on {key}")
        profit[key][e["arm"]] = e["profit"]
    if {e["arm"] for e in eps} != set(ARMS) or any(set(v) != set(ARMS) for v in profit.values()):
        sys.exit(f"every (world, seed) pair needs exactly the arms {ARMS}")
    worlds = sorted({w for w, _ in profit})
    per_world = {}
    for w in worlds:
        means = {a: float(np.mean([v[a] for (ww, _), v in profit.items() if ww == w])) for a in ARMS}
        per_world[w] = {"mean_profit": means, "seeds": sum(ww == w for ww, _ in profit),
                        "in_order": means["random"] < means["naive"] < means["basestock"]}
    pairs = list(profit.values())
    bs = [e for e in eps if e["arm"] == "basestock"]
    by_class = {c: [sum(e["order_clips_by_class"][c][k] for e in bs) for k in ("clipped", "sku_days")]
                for c in bs[0]["order_clips_by_class"]}
    clip = sum(e["order_clips"] for e in bs) / sum(e["sku_days"] for e in bs)
    result = {
        "short_cover": capacity_groups(replay(worlds_dir, bs)),
        "metrics": {
            "replayed": len(bs),  # replay() stops at the first that differs
            "ladder_holds": all(v["in_order"] for v in per_world.values()),
            "worlds": len(worlds), "worlds_in_order": sum(v["in_order"] for v in per_world.values()),
            "pairs": len(pairs),
            "pairs_random_below_naive": sum(p["random"] < p["naive"] for p in pairs) / len(pairs),
            "pairs_naive_below_basestock": sum(p["naive"] < p["basestock"] for p in pairs) / len(pairs),
            "basestock_capacity_clip_share": clip, "capacity_clip_above_limit": clip > CLIP_LIMIT,
        },
        "world_families": families, "inputs": inputs, "per_world": per_world,
        "basestock_capacity_clip_by_class": {c: {"clipped": k, "sku_days": n, "share": k / n if n else None}
                                             for c, (k, n) in by_class.items()},
    }
    (run_dir / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["metrics"], indent=1))


if __name__ == "__main__":
    main()
