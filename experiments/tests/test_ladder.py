"""experiments/ladder.py on constructed episode records: the criterion, the pairing and the refusals."""
import json
import os
import subprocess
import sys

import pytest

import experiments.evaluate as ev

CLS = ("short", "medium", "non_perishable")


def ep(arm, world, seed, profit, family="train", clipped=0):
    return {"arm": arm, "world_id": world, "eval_seed": seed, "profit": profit, "world_family": family,
            "order_clips": clipped, "sku_days": 100,
            "order_clips_by_class": {c: {"clipped": clipped if c == "short" else 0, "sku_days": 50 if c == "short" else 25}
                                     for c in CLS}}


def ladder(tmp_path, runs):
    results = tmp_path / "results"
    for rid, eps in runs.items():
        (results / rid).mkdir(parents=True)
        (results / rid / "episodes.jsonl").write_text("".join(json.dumps(e) + "\n" for e in eps))
    rd = results / "R-ladder"
    rd.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_DIR=str(rd), HARNESS_INPUTS=",".join(runs), HARNESS_RUN_KIND="analysis")
    out = subprocess.run([sys.executable, "-m", "experiments.ladder"], cwd=ev.ROOT, env=env, capture_output=True,
                         text=True, check=False, timeout=120)
    return out, (json.loads((rd / "result.json").read_text()) if out.returncode == 0 else None)


def three(profits, family="train", clipped=0):
    """profits: {(world, seed): (random, naive, basestock)}."""
    return {f"R-{a}": [ep(a, w, s, p[i], family, clipped if a == "basestock" else 0) for (w, s), p in profits.items()]
            for i, a in enumerate(("random", "naive", "basestock"))}


def test_the_ladder_holds_only_if_every_worlds_means_are_in_order(tmp_path):
    ok = {("w1", 0): (1, 2, 3), ("w1", 1): (1, 5, 3), ("w2", 0): (0, 1, 2)}  # w1 means 1 < 3.5 > 3
    out, res = ladder(tmp_path, three(ok))
    assert out.returncode == 0, out.stderr
    m = res["metrics"]
    assert m["ladder_holds"] is False and m["worlds"] == 2 and m["worlds_in_order"] == 1 and m["pairs"] == 3
    assert m["pairs_random_below_naive"] == 1.0 and m["pairs_naive_below_basestock"] == pytest.approx(2 / 3)
    out, res = ladder(tmp_path / "b", three({("w1", 0): (1, 2, 3), ("w2", 0): (0, 1, 2)}, clipped=6))
    assert res["metrics"]["ladder_holds"] is True
    assert res["metrics"]["basestock_capacity_clip_share"] == 0.06 and res["metrics"]["capacity_clip_above_limit"]
    assert res["basestock_capacity_clip_by_class"]["short"] == {"clipped": 12, "sku_days": 100, "share": 0.12}


@pytest.mark.parametrize("family", ["dev", "test", "shift"])
def test_the_ladder_refuses_worlds_other_than_train(tmp_path, family):
    out, _ = ladder(tmp_path, three({("w1", 0): (1, 2, 3)}, family=family))
    assert out.returncode != 0 and "protocol 4.2" in out.stderr


def test_the_ladder_refuses_an_unpaired_arm(tmp_path):
    runs = three({("w1", 0): (1, 2, 3), ("w1", 1): (1, 2, 3)})
    runs["R-naive"] = runs["R-naive"][:1]
    out, _ = ladder(tmp_path, runs)
    assert out.returncode != 0 and "exactly the arms" in out.stderr
