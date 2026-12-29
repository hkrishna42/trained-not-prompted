"""experiments/ladder.py on constructed episode records: the criterion, the pairing and the refusals."""
import json
import os
import subprocess
import sys

import pytest

import experiments.evaluate as ev
from experiments.ladder import capacity_groups

CLS = ("short", "medium", "non_perishable")


def ep(arm, world, seed, profit, family="train", clipped=0):
    return {"arm": arm, "world_id": world, "eval_seed": seed, "profit": profit, "world_family": family,
            "order_clips": clipped, "sku_days": 100,
            "order_clips_by_class": {c: {"clipped": clipped if c == "short" else 0, "sku_days": 50 if c == "short" else 25}
                                     for c in CLS}}


def ladder(tmp_path, runs, asked=None):
    """asked: {run: (worlds, seeds)} of its result.json where that is not what its episodes hold; None: no result.json."""
    results = tmp_path / "results"
    for rid, eps in runs.items():
        (results / rid).mkdir(parents=True)
        (results / rid / "episodes.jsonl").write_text("".join(json.dumps(e) + "\n" for e in eps))
        a = (asked or {}).get(rid, (sorted({e["world_id"] for e in eps}), sorted({e["eval_seed"] for e in eps})))
        if a:
            (results / rid / "result.json").write_text(json.dumps({"worlds": a[0], "seeds": a[1]}))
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
    ok = {("w1", 0): (1, 2, 3), ("w1", 1): (1, 5, 3), ("w2", 0): (0, 1, 2), ("w2", 1): (0, 1, 2)}  # w1 means 1 < 3.5 > 3
    out, res = ladder(tmp_path, three(ok))
    assert out.returncode == 0, out.stderr
    m = res["metrics"]
    assert m["ladder_holds"] is False and m["worlds"] == 2 and m["worlds_in_order"] == 1 and m["pairs"] == 4
    assert m["pairs_random_below_naive"] == 1.0 and m["pairs_naive_below_basestock"] == 0.75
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


@pytest.mark.parametrize("asked", [None, (["w1", "w2"], [0]), (["w1"], [0, 1])])
def test_the_ladder_refuses_a_run_that_did_not_play_all_it_was_asked(tmp_path, asked):
    """All three arms short of the same episode would pair up, so the pairing alone does not see it."""
    runs = three({("w1", 0): (1, 2, 3)})
    out, _ = ladder(tmp_path, runs, asked=dict.fromkeys(runs, asked))
    assert out.returncode != 0 and "did not play" in out.stderr


def rows(cls, skus, world="w1", seed=0, cover=5.0, bound=3, lost=2):
    return [{"world_id": world, "eval_seed": seed, "sku": i, "class": cls, "cover_days": cover, "days": 10,
             "bound_days": bound, "lost": lost, "demand": 20} for i in skus]


def test_capacity_counts_only_the_covers_under_ten_days():
    got = capacity_groups(rows("short", range(5)) + rows("short", range(5, 10), cover=10.0, bound=10, lost=20))
    assert got["short"] == {"items_at_least": 5, "sku_days": 50, "share_bound": 0.3, "lost_units": 10, "lost_share": 0.1}


def test_a_group_under_five_items_keeps_its_name_and_number_and_no_value():
    """Four items in two worlds and over two seeds are eight and more rows and still four items (D-0497, D-0498)."""
    small = [r for w in ("w1", "w2") for s in (0, 1) for r in rows("medium", range(4), w, s)]
    got = capacity_groups(small + rows("short", range(5)))
    assert got["medium"] == {"items_at_least": 4}
    assert "share_bound" in got["short"] and "non_perishable" not in got


def test_the_total_is_left_out_where_it_would_give_a_small_group_away():
    assert capacity_groups(rows("medium", range(4)) + rows("short", range(5, 10)))["all"] == {"items_at_least": 9}
    assert capacity_groups(rows("medium", range(5)) + rows("short", range(5, 10)))["all"]["share_bound"] == 0.3
