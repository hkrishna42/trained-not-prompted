"""experiments/ladder.py on constructed episode records: the criterion, the pairing and the refusals."""
import json
import os
import subprocess
import sys

import pytest
import test_evaluate as T

import experiments.evaluate as ev
from experiments.ladder import capacity_groups, replay
from scripts.p07_count import count, opening

CLS = ("short", "medium", "non_perishable")
# Constructed records have no world to play again; the replay has its own tests on runs that the runner made, below.
NO_REPLAY = "import experiments.ladder as L; L.replay = lambda *a: []; L.main([])"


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
    out = subprocess.run([sys.executable, "-c", NO_REPLAY], cwd=ev.ROOT, env=env, capture_output=True,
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
    assert m["ladder_holds"] is None and m["full_set"] is False and m["worlds"] == 2 and m["worlds_in_order"] == 1 and m["pairs"] == 4
    assert m["pairs_random_below_naive"] == 1.0 and m["pairs_naive_below_basestock"] == 0.75
    out, res = ladder(tmp_path / "b", three({("w1", 0): (1, 2, 3), ("w2", 0): (0, 1, 2)}, clipped=6))
    assert res["metrics"]["worlds_in_order"] == 2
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
    assert got["short"] == {"items_at_least": 5, "share_bound": 30, "lost_units": 10, "lost_share": 10.0}


def test_a_group_under_five_items_keeps_its_name_and_number_and_no_value():
    """Four items in two worlds and over two seeds are eight and more rows and still four items (D-0497, D-0498)."""
    small = [r for w in ("w1", "w2") for s in (0, 1) for r in rows("medium", range(4), w, s)]
    got = capacity_groups(small + rows("short", range(5)))
    assert got["medium"] == {"items_at_least": 4}
    assert "share_bound" in got["short"] and "non_perishable" not in got


def test_the_total_is_left_out_where_it_would_give_a_small_group_away():
    assert capacity_groups(rows("medium", range(4)) + rows("short", range(5, 10)))["all"] == {"items_at_least": 9}
    assert capacity_groups(rows("medium", range(5)) + rows("short", range(5, 10)))["all"]["share_bound"] == 30


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """(worlds' folder, runs' folder): the three arms' runs by the runner on two constructed stores, of family train."""
    top = tmp_path_factory.mktemp("made")
    worlds = [T.world(family="train", world_id=f"built-{i}", d_cap=d, n_min=1) for i, d in ((1, 1), (2, 21))]  # a tight and a loose shelf
    (top / "worlds").mkdir()
    (top / "runs").mkdir()
    for w in worlds:
        (top / "worlds" / f"{w['world_id']}.json").write_text(json.dumps(w))
    for arm in ("random", "naive", "basestock"):
        (top / arm).mkdir()
        out, rd = T.call(top / arm, "dev", worlds, (0, 1), arm)
        assert out.returncode == 0, out.stderr
        rd.rename(top / "runs" / f"R-{arm}")
    return top / "worlds", top / "runs"


def own(made):
    return T.lines(made[1] / "R-basestock")


def test_the_replay_of_the_runners_run_sums_to_its_totals(made):
    """replay() stops unless every profit is the recorded one, so that it returns at all says the episodes are the same."""
    eps, got = own(made), replay(made[0], own(made))
    assert len(eps) == 4 and len(got) == 4 * 3
    for e in eps:
        mine = [r for r in got if (r["world_id"], r["eval_seed"]) == (e["world_id"], e["eval_seed"])]
        assert [r["class"] for r in mine] == ["non_perishable", "short", "medium"] and {r["days"] for r in mine} == {21}
        assert [sum(r[k] for r in mine) for k in ("bound_days", "lost", "demand")] == [
            e["order_clips"], e["lost_units"], e["demand_units"]]
    assert sum(e["order_clips"] for e in eps) > 0 and sum(e["lost_units"] for e in eps) > 0  # else the sums say little


def test_the_cover_is_p07s(made):
    world = json.loads((made[0] / "built-2.json").read_text())
    got = replay(made[0], [e for e in own(made) if e["world_id"] == "built-2" and e["eval_seed"] == 0])
    cap, position = opening(world, 0)
    assert (cap > position).all()  # else capacity and opening stock could not be told apart
    assert min(r["cover_days"] for r in got) == count([world], [0])["cover_min_days"]


@pytest.mark.parametrize(("field", "by", "said"), [("profit", 1e-9, "profit"), ("order_clips", 1, "clipped")])
def test_a_record_that_the_replay_does_not_give_stops_the_analysis(made, field, by, said):
    eps = own(made)
    eps[0][field] += by
    with pytest.raises(SystemExit, match=said):
        replay(made[0], eps)


def test_a_world_file_that_is_not_the_one_played_stops_the_analysis(made):
    eps = own(made)
    eps[0]["world_sha256"] = "0" * 64
    with pytest.raises(SystemExit, match="not the file"):
        replay(made[0], eps)


def test_main_on_three_runs(made):
    rd = made[1] / "R-ladder"
    rd.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_DIR=str(rd), HARNESS_INPUTS="R-random,R-naive,R-basestock", HARNESS_RUN_KIND="analysis")
    out = subprocess.run([sys.executable, "-m", "experiments.ladder", "--worlds", str(made[0])], cwd=ev.ROOT, env=env,
                         capture_output=True, text=True, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    res = json.loads((rd / "result.json").read_text())
    assert res["metrics"]["pairs"] == 4 and res["metrics"]["replayed"] == 4
    assert res["short_cover"] == capacity_groups(replay(made[0], own(made)))


def test_five_items_of_which_no_world_has_more_than_three_are_five(tmp_path):
    """D-0585: a group's size is its different items over all worlds."""
    got = capacity_groups(rows("medium", (0, 1, 2)) + rows("medium", (2, 3, 4), world="w2"))
    assert got["medium"]["items_at_least"] == 5 and got["medium"]["share_bound"] == 30
    assert got["all"]["share_bound"] == 30


@pytest.mark.parametrize(("closed", "total_opens"), [((), True), ((5, 6, 7), False), ((5, 6, 7, 8), False), ((5, 6, 7, 8, 9), True)])
def test_the_total_stands_if_what_is_left_of_it_is_five_items_or_none(closed, total_opens):
    """D-0585. The open class is medium, items 0 to 4; the rest are in two classes of fewer than five."""
    got = capacity_groups(rows("medium", range(5)) + rows("short", closed[:3], world="w2")
                          + rows("non_perishable", closed[3:], world="w3"))
    assert got["all"]["items_at_least"] == 5 + len(closed) and ("lost_units" in got["all"]) is total_opens
    assert ("share_bound" in got["all"]) is (not closed)  # D-0587: none while any class is closed


def full(change=None):
    """Three arms on 36 worlds and 5 seeds, in order everywhere but where change = {world: (random, naive, basestock)}."""
    return three({(f"w{i}", s): (change or {}).get(f"w{i}", (1, 2, 3)) for i in range(36) for s in range(5)})


@pytest.mark.parametrize(("change", "holds"), [(None, True), ({"w7": (1, 2, 2)}, False), ({"w7": (2, 2, 3)}, False)])
def test_the_verdict_on_the_full_set_and_a_tie_in_one_world(tmp_path, change, holds):
    out, res = ladder(tmp_path, full(change))
    assert out.returncode == 0, out.stderr
    m = res["metrics"]
    assert m["full_set"] is True and m["ladder_holds"] is holds and m["worlds_in_order"] == 36 - (not holds)


def test_a_world_short_of_the_full_set_gets_no_verdict(tmp_path):
    out, res = ladder(tmp_path, three({(f"w{i}", s): (1, 2, 3) for i in range(35) for s in range(5)}))
    assert out.returncode == 0, out.stderr
    assert res["metrics"]["full_set"] is False and res["metrics"]["ladder_holds"] is None


def test_the_order_is_of_means_and_the_clip_share_of_all_episodes(tmp_path):
    """Means 0, 4, 2: out of order. Medians 0, 1, 2 would be in order."""
    runs = three({("w1", 0): (0, 1, 2), ("w1", 1): (0, 1, 2), ("w1", 2): (0, 10, 2)})
    runs["R-basestock"][0] = ep("basestock", "w1", 0, 2, clipped=6)
    out, res = ladder(tmp_path, runs)
    assert out.returncode == 0, out.stderr
    assert res["metrics"]["worlds_in_order"] == 0 and res["metrics"]["basestock_capacity_clip_share"] == 0.02


def test_the_ladder_refuses_a_doubled_episode_in_one_run(tmp_path):
    runs = three({("w1", 0): (1, 2, 3), ("w1", 1): (1, 2, 3)})
    runs["R-naive"] = runs["R-naive"] + runs["R-naive"][:1]
    out, _ = ladder(tmp_path, runs)
    assert out.returncode != 0 and "two episodes of naive" in out.stderr


def test_beside_a_closed_class_the_total_has_no_share_bound():
    """D-0587, by hand: ten rows of 10 days, 3 of them bound, 2 units lost of 20. Medium is open; short, three items, and
    non_perishable, two, are closed, and five items are left after medium."""
    got = capacity_groups(rows("medium", range(5)) + rows("short", (5, 6, 7)) + rows("non_perishable", (8, 9)))
    assert got == {"medium": {"items_at_least": 5, "share_bound": 30, "lost_units": 10, "lost_share": 10.0},
                   "short": {"items_at_least": 3}, "non_perishable": {"items_at_least": 2},
                   "all": {"items_at_least": 10, "lost_units": 20, "lost_share": 10.0}}


@pytest.mark.parametrize(("bound", "printed"), [(0, "less than 1"), (9, "less than 1"), (10, 1), (14, 1), (16, 2)])
def test_a_share_below_one_per_cent_is_words_and_the_others_are_rounded(bound, printed):
    """D-0587: per 1000 days; 0.9 per cent is below 1, none is too. A lost unit in 30 is 3.3 per cent."""
    group = [r | {"days": 1000, "bound_days": bound, "lost": 1, "demand": 30} for r in rows("short", range(5))]
    got = capacity_groups(group)["short"]
    assert got["share_bound"] == printed and got["lost_share"] == 3.3


@pytest.mark.parametrize("skus", [(5, 6, 7), (5, 6, 7, 8, 9)])  # beside medium: a closed class, and an open one
def test_no_group_has_a_count_of_cases_or_days_by_any_name(skus):
    """D-0601: these keys and no others, in every class and in the total."""
    got = capacity_groups(rows("medium", range(5)) + rows("short", skus))
    assert {key for group in got.values() for key in group} == {"items_at_least", "share_bound", "lost_units", "lost_share"}


def test_the_36_worlds_with_four_seeds_get_no_verdict(tmp_path):
    """The full set is 36 worlds and 180 pairs, not the worlds alone."""
    out, res = ladder(tmp_path, three({(f"w{i}", s): (1, 2, 3) for i in range(36) for s in range(4)}))
    assert out.returncode == 0, out.stderr
    m = res["metrics"]
    assert (m["worlds"], m["pairs"], m["full_set"], m["ladder_holds"]) == (36, 144, False, None)
