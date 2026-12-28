"""The constructed stores, the two configurations and the index of T3.5c's cited runs (docs/review_responses/T3.5c-expected.md). Not a test module.
Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/study_t35c.py

Every store is simulated and of family small, and none of its numbers comes from sales data. The small ones are T3.4's reduced store,
5 SKUs over 60 days, on which the oracle is exact, with each SKU's demand moved by a factor of its own. The full ones have the study's
size, 50 SKUs over 180 days, and the test kit's values. The list of fixed inputs is made by T2.6's own function.

Writes into its run's blobs/ the stores, arms.json and small-index.json, the same bytes every time, and small.json and full.json, the
configurations of timed runs of experiments/ppo/run.py, which name the other files by their place in this run. Its result.json gives the
sha256 of each. small-index.json has what experiments/ppo/pilot.py reads of T2.6's index. Its `family` says which part a small store plays
here, train or dev."""
import json
import os
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim")]
import simkit as K

from experiments.ppo import crosscheck as X
from scripts import worlds as W


def small(k):
    w = X.reduced_world()
    w["skus"]["log_base"] = (np.array(w["skus"]["log_base"]) + np.random.default_rng(k).normal(0, 0.2, w["N"])).tolist()
    return w | {"world_id": f"small-{k}", "world_key": 3500 + k}


def full(k):
    return K.make_world(n=50, t=180, w=28, h=28, f=14, params_seed=k, sku={"lead_time": [1] * 50}, world_id=f"full-{k}")


def main():
    folder = Path(os.environ["HARNESS_RUN_DIR"]).resolve() / "blobs"
    folder.mkdir()

    def put(name, content):
        (folder / name).write_text(json.dumps(content) + "\n")
        return os.path.relpath(folder / name, ROOT)
    arms_file = put("arms.json", {"fixed_inputs": W.fixed_inputs(small(0), {})})
    for size, store, train, curve, seeds, store_days in (("small", small, range(4), (8,), [1000, 1001, 1002, 1003, 1004], 61_440),
                                                         ("full", full, range(3), (8,), [1000], 49_152)):
        put(f"{size}.json", {"arm": "ppo", "store_days": store_days, "train_worlds": [put(f"{size}-{k}.json", store(k)) for k in train],
                             "curve_worlds": [put(f"{size}-{k}.json", store(k)) for k in curve], "curve_seeds": seeds,
                             "side_by_side": 3, "arms_file": arms_file, "timing": True})
    part = lambda k, family: {"path": f"small-{k}.json", "family": family, "sha256": sha256((folder / f"small-{k}.json").read_bytes()).hexdigest()}
    put("small-index.json", {"worlds": [*(part(k, "train") for k in range(4)), part(8, "dev")]})
    files = {f.name: sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir())}
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({"metrics": {"files": len(files)}, "sha256": files}, indent=1) + "\n")
    print(*files.items(), sep="\n")


if __name__ == "__main__":
    main()
