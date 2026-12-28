"""T2.6b: how often P07's bound of Q_max cases sets a capacity or cuts an opening stock, on train and dev worlds. No arm is
played, only reset. The page, written first: docs/review_responses/T2.6b-expected.md (D-0532)."""
import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np

from storegym.env import StoreEnv
from storegym.world import FITTED, load_world, moved

SEEDS = range(1000, 1100)
NO_BOUND = 10**9  # a q_max that no capacity reaches


def opening(world: dict, seed: int) -> tuple:
    """(capacity, opening position on hand and on order) by SKU, from the observation of one reset."""
    obs, _ = StoreEnv(world).reset(seed=seed)
    return obs["capacity"], obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1)


def count(worlds: list[dict], seeds=SEEDS) -> dict:
    """Page, section 3, over these worlds of one family under one condition. The shares are not yet held back."""
    bound, cut, value, cover, ratio = [], [], [], [], []
    for w in worlds:
        loaded = load_world(w)
        book, true = loaded.book, loaded.true
        m = (1 - true.pi) * np.exp(true.log_mean[book.W:book.W + book.T]).mean(axis=0)
        free = {**w, "q_max": NO_BOUND}
        cap, ip, cap0, ip0 = np.array([(*opening(w, s), *opening(free, s)) for s in seeds]).transpose(1, 0, 2)  # each seeds x SKUs
        bound.append(cap0 > cap)
        cut.append(ip0 > ip)
        value.append(np.broadcast_to(np.asarray(w["skus"]["list_price"]) * m * book.T, cap.shape))
        cover.append(cap / m)
        ratio.append(cap / (w["d_cap"] * m))
    bound, cut, value, cover, ratio = (np.array(x) for x in (bound, cut, value, cover, ratio))  # worlds x seeds x SKUs
    share, value_share = float(bound.mean()), float(value[bound].sum() / value.sum())
    return {
        "worlds": len(worlds), "seeds": len(seeds), "skus": bound.shape[2],
        "bound_skus": int(bound.any(axis=(0, 1)).sum()), "share_bound": share, "value_share_bound": value_share,
        "share_above_5pct": share > 0.05, "value_share_above_5pct": value_share > 0.05,
        "cover_min_days": float(cover.min()), "cover_below_10_days": bool(cover.min() < 10),
        "cover_below_10_days_where_bound": bool((cover[bound] < 10).any()),
        "cut_skus": int(cut.any(axis=(0, 1)).sum()),
        "ratio": {**dict(zip(("min", "p05", "p50", "p95", "max"), np.quantile(ratio, [0, .05, .5, .95, 1]).tolist(), strict=True)),
                  "seed_sd_median": float(np.median(ratio.std(axis=1)))},
    }


def held_back(found: dict) -> dict:
    """Page, section 4: what may be printed. One SKU's figures are rounded; a share of one to four SKUs is left out."""
    found = {**found, "cover_min_days": round(found["cover_min_days"], 1), "ratio": {k: round(v, 2) for k, v in found["ratio"].items()}}
    if any(0 < n < 5 for n in (found["bound_skus"], found["skus"] - found["bound_skus"])):
        return {**found, "share_bound": None, "value_share_bound": None}
    return found


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worlds", type=Path, default=Path("worlds"), help="the set's folder, with open/train, open/dev, open/arms.json")
    folder = p.parse_args(argv).worlds / "open"
    out = os.environ.get("HARNESS_RUN_DIR")
    levels = json.loads((folder / "arms.json").read_text())["levels"]
    lead = int(max(x["value"] for x in levels if x["name"].startswith("d_L.")))
    moves = {"base": None, "s_D.up3": {"factor": "s_D", "value": 1.0}, f"d_L.up{lead}": {"factor": "d_L", "value": lead}}
    metrics, hashes, origins = {}, {}, set()
    for family in ("train", "dev"):
        worlds = []
        for path in sorted((folder / family).glob("*.json")):
            content = path.read_bytes()
            worlds.append(json.loads(content))
            if worlds[-1]["family"] != family:
                raise SystemExit(f"{path.name}: its family is not {family}")
            hashes[worlds[-1]["world_id"]] = hashlib.sha256(content).hexdigest()
        if not worlds:
            raise SystemExit(f"no world in open/{family}")
        origins |= {w.get("data_origin") for w in worlds}
        if FITTED in origins and not out:
            raise SystemExit("the study's worlds are counted in a registered run only")
        metrics[family] = {name: count([moved(w, name, shift=shift) if shift else w for w in worlds]) for name, shift in moves.items()}
    base = [metrics[family]["base"] for family in ("train", "dev")]
    fires = any(x[key] for x in base for key in ("share_above_5pct", "value_share_above_5pct", "cover_below_10_days"))
    result = {"metrics": {"data_origin": ", ".join(sorted(map(str, origins))), "seeds": [SEEDS[0], SEEDS[-1]], "p07_fires": fires,
                          **{family: {name: held_back(found) for name, found in by.items()} for family, by in metrics.items()}},
              "base_worlds": hashes, "moves": moves}
    text = json.dumps(result, indent=1, allow_nan=False)
    print(text)
    if out:
        Path(out, "result.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
