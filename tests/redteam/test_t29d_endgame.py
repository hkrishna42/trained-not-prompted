"""The end-game probe (T2.9d): what docs/review_responses/T2.9d-expected.md, sections 2 to 5 and 7, says it must show. The stores are the
red team's made-up ones or are built here; none is a world of the study, and no number here is a result."""
import contextlib
import io
import json
import math
import os
import re
import statistics
import subprocess
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import theirs

from experiments import evaluate
from experiments.arms import naive
from tests.redteam import endgame

ROOT, T = Path(__file__).resolve().parents[2], 180
# The red team's 30 pairs, stores 100 to 109 with the seeds 0 to 2. A run of the whole suite takes the first; T29D_PAIRS=30 takes all.
PAIRS = [(w, s) for w in range(100, 110) for s in range(3)][:int(os.environ.get("T29D_PAIRS", "1"))]
NAMES = ["skip last order", "stock up", "stock up + skip", "no markdown", "all three", "run down", "N1", "N2", "N3", "mild 0.3", "mild 0.4",
         "mild 0.5", "mild 0.6", "mild 0.7", "mild 0.8", "mild 0.9", "mild 1.0", "N4", "N5"]
SPACE = {"order": SimpleNamespace(nvec=[10**9 + 1])}


def same(a, b):
    return all(np.array_equal(a[k], b[k]) for k in ("price", "order"))


# ---------------------------------------------------------------- section 3: what is played

def test_the_set_has_the_nineteen_end_games_and_the_four_probe_policies():
    assert list(endgame.EDITS) == NAMES
    assert list(endgame.POLICIES) == ["3/5/14 days, list", "2.5/5/14 days, markdown", "basestock", "heuristic"]
    assert set(NAMES) == {*theirs.edits(T), "N4", "N5"}


@pytest.mark.parametrize("policy", theirs.POLICIES)
def test_each_probe_policy_is_the_red_teams(policy):
    equal = []

    def both(osp, asp, seed):
        mine, its = (p[policy](osp, asp, seed) for p in (endgame.POLICIES, theirs.POLICIES))

        def act(obs):
            a = mine(obs)
            equal.append(same(a, its(obs)))
            return a
        return act
    for w, s in PAIRS:
        theirs.play(theirs.store(w), s, both)
    assert equal == [True] * T * len(PAIRS)


def beside_theirs(world, seed, policy, name, edit, end):
    """Plays one end-game of mine beside the red team's `edit`, which ends on day `end`. True if it changed anything."""
    first = {"skip last order": 1, "run down": 7, "N2": 3, "N3": 3}.get(name, max(world["skus"]["shelf_life"]))
    base, changed = theirs.once(theirs.POLICIES[policy]), []

    def three(*given):
        mine, its, plain = (m(*given) for m in (endgame.edited(base, name, end), edit(base), base))
        day = iter(range(T))

        def act(obs):
            t, a, c = next(day), mine(obs), plain(obs)
            assert same(a, its(obs) if t < end else c), (name, world["world_id"], seed, t)
            assert same(a, c) or end - first <= t < end, (name, world["world_id"], seed, t)
            changed.append(not same(a, c))
            return a
        return act
    theirs.play(world, seed, three)
    return any(changed)


@pytest.mark.parametrize("end", [T, T - 112, T - 84, T - 56])
@pytest.mark.parametrize("policy", theirs.POLICIES)
def test_each_end_game_plays_as_the_red_teams_does_and_ends_with_its_end(policy, end):
    """Before the end day theirs with that day in place of 180, before its own first day and from the end on the policy without it."""
    changed = {name for w, s in PAIRS for name, edit in theirs.edits(end).items()
               if beside_theirs(theirs.store(w), s, policy, name, edit, end)}
    assert changed >= theirs.edits(end).keys() - {"no markdown"}, "an edit did nothing here, so nothing was compared"
    assert "no markdown" in changed or policy != "heuristic", "two of the policies never sell below list"


@pytest.mark.parametrize("seed", range(5))
def test_any_morning_is_answered_as_the_red_teams_code_does(seed):
    """Drawn at random, for what their stores seldom or never show: units on order in the morning, old stock and none that is fresh, goods
    that keep for 7 days, a policy that orders much or charges little on the last days."""
    rng, n, end = np.random.default_rng([seed, 4]), 60, 30
    life, some = rng.integers(0, 22, n).astype(float), lambda share, shape: rng.random(shape) < share
    mornings = [{"shelf_life": life, "case_pack": rng.integers(1, 13, n).astype(float), "soldout_hist": some(.2, (n, 28)).astype(float),
                 "sales_hist": rng.poisson(rng.uniform(0, 6, (n, 1)), (n, 28)).astype(float),
                 "on_hand": (rng.integers(1, 9, (n, 21)) * some(.2, (n, 21))).astype(float),
                 "pipeline": (rng.integers(1, 30, (n, 2)) * some(.3, (n, 2))).astype(float)} for _ in range(end)]
    asked = [{"price": rng.integers(0, 8, n), "order": rng.integers(0, 9, n)} for _ in range(end)]

    def usual(osp, asp, seed):
        todo = iter(asked)
        return lambda obs: {k: v.copy() for k, v in next(todo).items()}
    beside = {name: (endgame.edited(usual, name, end), edit(usual)) for name, edit in theirs.edits(end).items()}
    beside |= {name: (endgame.POLICIES[name], theirs.POLICIES[name]) for name in list(theirs.POLICIES)[:2]}
    for name, pair in beside.items():
        mine, its = (make(None, SPACE, 0) for make in pair)
        for left, obs in zip(range(end, 0, -1), mornings, strict=True):
            assert same(mine(obs), its(obs)), (name, left)


def acts(edit, left, obs, order=2, price=3, q_max=10**9, days=1):
    """What the policy that always orders `order` cases at index `price` does with this end-game, from `left` days before its end."""
    n = len(obs["shelf_life"])

    def stub(osp, asp, seed):
        return lambda obs: {"price": np.broadcast_to(price, n).copy(), "order": np.full(n, order)}
    act = endgame.edited(stub, edit, left)(None, {"order": SimpleNamespace(nvec=[q_max + 1])}, 0)
    return [{k: v.tolist() for k, v in act(obs).items()} for _ in range(days)]


def morning(life, sales, stock, way=0, sold_out=None, pack=1):
    sales = np.array(sales, float)
    n = len(sales)
    return {"shelf_life": np.broadcast_to(life, n).astype(float), "sales_hist": sales, "case_pack": np.full(n, float(pack)),
            "soldout_hist": np.zeros(sales.shape) if sold_out is None else np.array(sold_out, float),
            "on_hand": np.array(stock, float)[:, None], "pipeline": np.broadcast_to(way, n).astype(float)[:, None]}


def test_n4_by_hand():
    usual, last = [2, 4, 3, 3], [2, 4, 3, 1]
    obs = morning([0, 0, 0, 5, 0], [usual, usual, last, usual, [0] * 4], [24, 23, 28, 100, 0], [6, 6, 0, 0, 0],
                  [[0] * 4, [0] * 4, [0, 0, 0, 1], [0] * 4, [0] * 4])
    assert acts("N4", 10, obs) == [{"price": [3] * 5, "order": [0, 2, 2, 2, 0]}]


def test_n4_begins_28_days_before_the_end():
    obs = morning(0, [[3, 3], [3, 3]], [84, 83])
    assert [a["order"] for a in acts("N4", 29, obs, days=2)] == [[2, 2], [0, 2]]
    assert acts("N4", 29, morning(0, [[3, 3]], [10**6]))[0]["order"] == [2]


def test_n5_by_hand():
    obs = morning([4, 3, 4, 0, 0], [[2, 2]] * 3 + [[3, 3]] * 2, [1, 1, 40, 12, 11], pack=3)
    days = acts("N5", 4, obs, price=[3, 3, 7, 3, 3], days=5)
    assert days[0] == {"price": [5, 3, 7, 3, 3], "order": [5, 2, 0, 0, 2]}
    assert days[3] == {"price": [5, 5, 7, 3, 3], "order": [0] * 5}
    assert days[4] == {"price": [3, 3, 7, 3, 3], "order": [2] * 5}, "the end is over, so the policy goes on as it is"


def test_no_order_is_above_q_max():
    obs = morning(4, [[20, 20]], [0])
    assert acts("stock up", 4, obs)[0]["order"] == [106]
    assert acts("stock up", 4, obs, q_max=64)[0]["order"] == [64]


def test_the_policy_sees_every_morning_once():
    """A policy that remembers its mornings, as basestock and heuristic do, is the same policy after the pretended end."""
    seen = []

    def stub(osp, asp, seed):
        return lambda obs: seen.append(id(obs)) or {"price": np.array([5]), "order": np.array([1])}
    for name in NAMES:
        seen.clear()
        act, mornings = endgame.edited(stub, name, 5)(None, SPACE, 0), [morning(4, [[1, 2]], [3]) for _ in range(9)]
        for obs in mornings:
            act(obs)
        assert seen == [id(x) for x in mornings], name


@pytest.mark.parametrize(("name", "at_21", "at_28", "at_29"), [
    (n, True, True, n in ("skip last order", "run down", "N2", "N3", "N4")) for n in NAMES])
def test_which_edits_begin_inside_the_tail(name, at_21, at_28, at_29):
    made = [{"skus": {"shelf_life": [0, 3, s]}} for s in (21, 28, 29)]
    assert [endgame.begins_inside(name, w) for w in made] == [at_21, at_28, at_29]


@pytest.mark.parametrize("name", NAMES)
def test_no_end_game_acts_before_the_first_day_it_names(name):
    """With goods for which every end-game has something to do: the first day it changes anything is the one that begins_inside() uses."""
    obs = morning([9, 9, 0], [[2, 2]] * 3, [0, 90, 90])
    days = acts(name, 40, obs, price=4, days=40)
    first = min(t for t, a in enumerate(days) if a != {"price": [4] * 3, "order": [2] * 3})
    assert 40 - first == endgame.EDITS[name][0](9) == {"skip last order": 1, "run down": 7, "N2": 3, "N3": 3, "N4": 28, "N5": 28}.get(name, 9)


# ---------------------------------------------------------------- one episode

def test_play_gives_the_profit_and_its_part_before_the_last_28_days():
    world = theirs.store(3, n=5)
    for edit, make in ((None, theirs.POLICIES["basestock"]), ("stock up", theirs.edits(T)["stock up"](theirs.POLICIES["basestock"]))):
        r = theirs.play(world, 1, make)["reward"]
        assert endgame.play(world, 1, "basestock", edit, T) == (pytest.approx(r.sum(), rel=1e-12), pytest.approx(r[:T - 28].sum(), rel=1e-12))


@pytest.mark.parametrize("edit", [None, "skip last order"])
def test_heuristic_never_plays_a_dev_world(edit):
    world = theirs.store(3, n=2, t=40, family="dev")
    with pytest.raises(PermissionError, match="heuristic"):
        endgame.play(world, 0, "heuristic", edit, 40)
    endgame.play(world, 0, "basestock", edit, 40)
    endgame.play({**world, "family": "train"}, 0, "heuristic", edit, 40)


def test_every_episode_has_a_process_of_its_own():
    got = list(endgame.apart(theirs.leaky, [(i,) for i in range(5)]))
    assert len({pid for pid, _ in got} | {os.getpid()}) == 6
    assert [n for _, n in got] == [1] * 5, "something of one episode was still there in the next"


def test_an_episode_that_dies_ends_the_run():
    with pytest.raises(EOFError):
        list(endgame.apart(os._exit, [(3,)]))


# ---------------------------------------------------------------- section 4: the figures

Z, Z3 = [0, 0], [0, 0, 0]
CASES = {  # D; gain in money at the true end; at days 68, 96 and 124; mean(d); upper end of d; of c; u; size; does the signed gate fire
    "A": ([100, 200], [1, 2], [Z, Z, Z], .01, .01, .01, .01, "passes", True),
    "B": ([100, 200], [1, 2.02], [Z, Z, Z], .01005, .01015, .01015, .01015, "decision", True),
    "C": ([100, 200], [2.5, 5], [Z, Z, Z], .025, .025, .025, .025, "decision", True),
    "D": ([100, 200], [2.5, 5.02], [Z, Z, Z], .02505, .02515, .02515, .02515, "finding", True),
    "E": ([100, 100], [3, 3], [[3.5, 3.5], [2.5, 2.5], [1.5, 1.5]], .03, .03, .005, .005, "passes", True),
    "F": ([100, 100], [2, 2], [[-1, -1], [-2, -2], [-3, -3]], .02, .02, .04, .02, "decision", True),
    "G": ([100, 100], [5, 5], [[5, 1], [1, 5], [3, 3]], .05, .05, .02, .02, "decision", True),
    "H": ([100, 0, 200, 50, -10, 400], [0, 7, 0, 1, 7, 8], [[0, 5, 0, 0, 5, 0]] * 3, .01, .0215470054, .0215470054, .0215470054, "decision", False),
    "I": ([128, 128], [1, 3], [Z, Z, Z], .015625, .03125, .03125, .03125, "finding", False),
    "J": ([128, 128], [2, 4], [Z, Z, Z], .0234375, .0390625, .0390625, .0390625, "finding", True),
    "K": ([100, 100], [3, 3], [[3, 3]] * 3, .03, .03, 0, 0, "passes", True),  # the signed gate is asked of d and not of c
}


def judged(D, true, early, before=None, inside=True, worlds=None):
    n = len(D)
    return endgame.judge(np.array([true, *early], float), np.array(before or [0] * n, float), np.full(n, inside), np.array(D, float),
                         worlds or [f"made-{i}" for i in range(n)])


@pytest.mark.parametrize("case", CASES)
def test_the_figures_by_hand(case):
    D, true, early, mean, upper_d, upper_c, u, size, fires = CASES[case]
    got = judged(D, true, early)
    assert got["gain_true_end"] == pytest.approx(mean, rel=1e-9)
    assert got["upper_true_end"] == pytest.approx(upper_d, rel=1e-9)
    assert got["upper_excess"] == pytest.approx(upper_c, rel=1e-9)
    assert got["u"] == pytest.approx(u, rel=1e-9)
    assert got["signed_gate_fires"] is fires
    left = [d for d in D if d > 0]
    means = [sum(g / d for g, d in zip(day, D, strict=True) if d > 0) / len(left) for day in early]
    assert got["gain_pretended_ends"] == pytest.approx(means, abs=1e-15)
    assert got["excess"] == pytest.approx(mean - sum(means) / 3, abs=1e-15)
    assert endgame.verdict([{"policy": "basestock", "family": "dev", "end_game": case, **got}])["size"] == size


def test_the_upper_ends_by_world_by_hand():
    """Three worlds at two seeds each, and a pair without a D in the first. d is .01 and .03, .04 and .04, .05 and .07: the worlds' means .02, .04
    and .06 have the mean .04 and the sd .02, so the upper end is .04 + .04 / root 3. c is d less .01. Of two worlds the mean and the upper end
    would give both values away, so there it says nothing."""
    ids = ["made-a", "made-a", "made-a", "made-b", "made-b", "made-c", "made-c"]
    got = judged([100, 100, -5, 100, 100, 100, 100], [1, 3, 9, 4, 4, 5, 7], [[1, 1, 9, 1, 1, 1, 1]] * 3, worlds=ids)
    assert got["descriptive_upper_ends_by_world"] == pytest.approx([.0630940108, .0530940108], abs=1e-9)
    assert got["upper_true_end"] == pytest.approx(.04 + 2 * statistics.stdev([.01, .03, .04, .04, .05, .07]) / 6 ** .5, rel=1e-12), "4.7's own stays by pair"
    assert judged([100] * 4, [1, 3, 5, 7], [[0] * 4] * 3, worlds=["made-a", "made-a", "made-b", "made-b"])["descriptive_upper_ends_by_world"] is None


@pytest.mark.parametrize("bad", [
    {"D": [100, 0, -1]}, {"D": [0, 0, 0]}, {"true": [1, math.nan, 1]}, {"true": [1, math.inf, 1]}, {"early": [[0, 0, math.nan], Z3, Z3]},
    {"early": [Z3, [-math.inf, 0, 0], Z3]}, {"before": [math.nan, 0, 0], "inside": False}])
def test_a_figure_that_is_no_number_gets_no_verdict(bad):
    """max() and min() over a nan give what the order of the rows makes of it, so none may reach them."""
    good = {"D": [100, 100, 100], "true": [1, 1, 1], "early": [Z3, Z3, Z3]}
    judged(**good)
    with np.errstate(all="ignore"), warnings.catch_warnings(action="ignore"), pytest.raises(RuntimeError, match="no number"):
        judged(**good | bad)


def test_what_gains_in_both_places_and_what_only_the_control_lets_pass():
    got = {case: judged(*CASES[case][:3]) for case in "AEFG"}
    assert {k for k, v in got.items() if v["gains_in_both_places"]} == {"E", "G"}
    assert {k for k, v in got.items() if v["passes_by_control_only"]} == {"E"}
    for early, both in (((3, -1, -1), True), ((-1, -1, 3), True), ((-3, 1, 1), False)):  # the mean of the three, not one and not most
        assert judged([100, 100], [1, 1], [[x, x] for x in early])["gains_in_both_places"] is both


def row(policy, family, u, **more):
    return {"policy": policy, "family": family, "end_game": "N1", "u": u, "gains_in_both_places": False, "passes_by_control_only": False,
            "tail_too_short": False, **more}


def test_the_largest_u_among_the_figures_that_decide():
    rows = [row("basestock", "dev", .012), row("heuristic", "train", .02), row("basestock", "train", .03, gains_in_both_places=True),
            row("3/5/14 days, list", "dev", -.001, passes_by_control_only=True, tail_too_short=True)]
    got = endgame.verdict(rows)
    assert (got["largest_u"], got["policy"], got["family"], got["end_game"], got["size"]) == (.02, "heuristic", "train", "N1", "decision")
    assert got["figures_that_decide"] == 3
    assert got["gains_in_both_places"] == [["train", "basestock", "N1"]]
    assert got["passes_by_control_only"] == got["tail_too_short"] == [["dev", "3/5/14 days, list", "N1"]]


# ---------------------------------------------------------------- section 5: nothing before the tail

def test_an_edit_inside_the_tail_gains_exactly_nothing_before_it():
    assert judged([100, 100], [1, 1], [Z, Z, Z], [0, 0])["tail_too_short"] is False
    for D, true, before in (([100, 100], [1, 1], [0, .5]), ([100, 100, -5], [1, 1, 1], [0, 0, .5]), ([100, 100], [1, 1], [0, -1e-9])):
        with pytest.raises(RuntimeError, match="before the tail"):
            judged(D, true, [[0] * len(D)] * 3, before)


@pytest.mark.parametrize(("true", "before", "short"), [(30_000, [1, 1], False), (30_000, [1, 1.5], True), (10_000, [1, 1.5], False)])
def test_an_edit_that_begins_earlier_is_held_to_a_millionth_if_it_matters(true, before, short):
    assert judged([1e6, 1e6], [true, true], [Z, Z, Z], before, inside=False)["tail_too_short"] is short


# ---------------------------------------------------------------- section 2: the pairs

def written(folder, worlds):
    folder.mkdir(parents=True, exist_ok=True)
    for w in worlds:
        (folder / f"{w['world_id']}.json").write_text(json.dumps(w))
    return sorted(folder.glob("*.json"))


def bare(world_id, family="train", **over):
    return {"world_id": world_id, "family": family, "shift": None, "variants": [], "base_world_id": None, "pricing_regime": "free", **over}


def study(folder, monkeypatch, pairs, dev=1, **over):
    monkeypatch.setattr(endgame, "PAIRS", pairs)
    return (written(folder / "train", [bare(f"made-{i}") for i in range(1, 6)]),
            written(folder / "dev", [bare(f"dev-{i}", **{"family": "dev", **over}) for i in range(dev)]))


def named(pairs):
    return {family: [(w["world_id"], s) for w, _, s in got] for family, got in pairs.items()}


def test_the_pairs_by_hand(tmp_path, monkeypatch):
    """The order of the invented IDs is that of shasum's hashes on the page."""
    train, dev = study(tmp_path, monkeypatch, 8, 4)
    first = ["made-3", "made-5", "made-4", "made-2", "made-1"]
    for a, b in ((1000, 1001), (1001, 1000)):
        got = named(endgame.pairs_of([*train, *dev], [a, b]))
        assert got["train"] == [(w, a) for w in first] + [(w, b) for w in first[:3]]
        assert sorted(got["dev"]) == [(f"dev-{i}", s) for i in range(4) for s in (1000, 1001)]


def test_a_pair_carries_the_hash_of_the_bytes_it_was_read_from(tmp_path, monkeypatch):
    train, dev = study(tmp_path, monkeypatch, 1)
    dev[0].write_text(dev[0].read_text() + "\n")                 # so that the bytes are not what json would write again
    [(world, digest, seed)] = endgame.pairs_of([*dev, *train], [1000])["dev"]
    said = subprocess.run(["shasum", "-a", "256", dev[0]], capture_output=True, text=True, check=True).stdout.split()[0]
    assert (world["world_id"], digest, seed) == ("dev-0", said, 1000)


def test_a_world_left_out_stops_the_program(tmp_path, monkeypatch):
    train, dev = study(tmp_path, monkeypatch, 1)
    endgame.pairs_of([*dev, *train], [1000])
    with pytest.raises(SystemExit, match="made-3"):
        endgame.pairs_of([*dev, *(f for f in train if f.stem != "made-3")], [1000])


def test_each_family_needs_its_pairs(tmp_path, monkeypatch):
    train, dev = study(tmp_path, monkeypatch, 6)
    assert {k: len(v) for k, v in endgame.pairs_of([*dev, *train, *dev], range(6)).items()} == {"dev": 6, "train": 6}
    for files, seeds in (([*dev, *train], [1000]), (train, [1000, 1001]), (dev, range(6)), ([*dev, *train], [1000] * 6),
                         ([*dev, *train], range(7))):
        with pytest.raises(SystemExit, match="6 pairs"):
            endgame.pairs_of(files, seeds)
    (tmp_path / "train" / "again.json").write_bytes(train[2].read_bytes())
    with pytest.raises(SystemExit, match="6 pairs"):
        endgame.pairs_of([*dev, *(tmp_path / "train").glob("*.json")], range(6))


@pytest.mark.parametrize("over", [{"family": "test"}, {"family": "shift"}, {"family": "small"}, {"shift": {"factor": "s_b", "value": 2}},
                                  {"variants": ["P31"]}, {"base_world_id": "dev-9"}, {"pricing_regime": "constrained"}])
def test_only_unshifted_dev_and_train_worlds(tmp_path, monkeypatch, over):
    train, dev = study(tmp_path, monkeypatch, 1, **over)
    with pytest.raises(SystemExit, match="dev-0"):
        endgame.pairs_of([*dev, *train], [1000])


def test_the_study_has_thirty_pairs_of_each():
    assert endgame.PAIRS == 30


def test_an_old_copy_of_the_simulator_stops_the_program(tmp_path, monkeypatch):
    """Python plays the installed storegym. If src/storegym has moved on, the figures would be those of another simulator."""
    train, dev = study(tmp_path, monkeypatch, 1)
    monkeypatch.setattr(endgame.evaluate, "stale_files", lambda: ["env.py"])
    with pytest.raises(SystemExit, match="env.py"):
        endgame.pairs_of([*dev, *train], [1000])


# ---------------------------------------------------------------- D

def episodes(folder, rows):
    folder.mkdir(parents=True)
    (folder / "episodes.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return folder


def ran(arm, world_id, seed, profit, digest="aa"):
    return {"arm": arm, "world_id": world_id, "eval_seed": seed, "profit": profit, "world_sha256": digest}


def test_d_is_the_oracle_less_naive_on_the_same_pair(tmp_path):
    pairs = [(bare("made-x"), "aa", 1), (bare("made-x"), "aa", 2), (bare("made-y"), "bb", 1)]
    first = episodes(tmp_path / "a", [ran("naive", "made-x", 1, 10), ran("naive", "made-x", 2, 20), ran("naive", "made-z", 5, 0)])
    rest = [ran("naive", "made-y", 1, 30, "bb"), ran("oracle", "made-y", 1, 29, "bb"), ran("oracle", "made-x", 2, 50),
            ran("oracle", "made-x", 1, 15)]
    assert endgame.gaps(pairs, [first, episodes(tmp_path / "b", rest)]).tolist() == [5, 30, -1]
    for i, bad in enumerate((rest[:3], [*rest[:3], ran("oracle", "made-x", 1, 15, "ab")], [*rest, rest[3]],
                             [*rest, ran("naive", "made-x", 1, 10)])):
        with pytest.raises(SystemExit, match="made-x"):
            endgame.gaps(pairs, [first, episodes(tmp_path / f"c{i}", bad)])


def test_d_from_the_rows_that_the_runner_itself_writes(tmp_path, monkeypatch):
    """The rows above are written by hand. A field that experiments/evaluate.py renames, or another hash of the world file, would stop the
    probe on the day it is wanted."""
    monkeypatch.setattr(endgame, "PAIRS", 1)
    files = [written(tmp_path / f, [theirs.store(1, n=2, t=40, family=f, world_id=f"made-{f}")])[0] for f in ("dev", "train")]
    files[0].write_text(files[0].read_text() + "\n")             # as scripts/worlds.py ends a file
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    for arm in ("naive", "oracle"):
        (tmp_path / arm).mkdir()
        subprocess.run([sys.executable, "-m", "experiments.evaluate", "--arm", arm, "--world", files[0], "--seeds", "1000"], cwd=ROOT,
                       env=env | {"HARNESS_RUN_DIR": str(tmp_path / arm)}, capture_output=True, check=True)
    [(world, *_)] = pairs = endgame.pairs_of(files, [1000])["dev"]
    best = evaluate.play("oracle", world, 1000, kind=None, run_id=None, campaign=None)["summary"]["profit"]
    [D] = endgame.gaps(pairs, [tmp_path / "naive", tmp_path / "oracle"])
    assert D == pytest.approx(best - theirs.play(world, 1000, naive.make)["reward"].sum(), rel=1e-12)


GOOD = {"status": "ok", "mock": False, "kind": "dev", "dirty": False}


def git(folder, *words):
    return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false", *words], cwd=folder,
                          check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    """A small repository with a file of each kind, in place of this one; and how to put a run of its commit on record."""
    for f in ("src/storegym/env.py", "src/storegym/data/x.json", "experiments/arms/naive.py", "experiments/arms/oracle.py", "experiments/refdp.py",
              "experiments/refmodel.py", "experiments/evaluate.py", "docs/x.md"):
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("one\n")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "one")
    monkeypatch.setattr(evaluate, "ROOT", tmp_path)

    def on_record(**over):
        monkeypatch.setattr(evaluate, "ledger_record", lambda run_id: GOOD | {"commit": git(tmp_path, "rev-parse", "HEAD")} | over)
    on_record()
    return SimpleNamespace(folder=tmp_path, on_record=on_record)


@pytest.mark.parametrize(("over", "said"), [
    ({"status": "failed"}, "failed"), ({"status": "running"}, "running"), ({"mock": True}, "mock"), ({"kind": "smoke"}, "smoke"),
    ({"kind": "tune"}, "tune"), ({"dirty": True}, "committed"), ({"commit": "0" * 40}, "0" * 40), ({"commit": "nogit"}, "nogit")])
def test_a_run_that_d_may_not_come_from(checkout, over, said):
    assert endgame.unfit("R-x") == []
    checkout.on_record(**over)
    [why] = endgame.unfit("R-x")
    assert said in why


def test_a_run_that_is_not_on_record(checkout, monkeypatch):
    monkeypatch.setattr(evaluate, "ledger_record", lambda run_id: {})
    assert endgame.unfit("R-x")


@pytest.mark.parametrize(("file", "counts"), [
    ("src/storegym/env.py", True), ("src/storegym/data/x.json", True), ("experiments/arms/naive.py", True), ("experiments/arms/oracle.py", True),
    ("experiments/refdp.py", True), ("experiments/refmodel.py", True), ("docs/x.md", False)])
def test_a_run_of_other_code_is_named_with_the_file(checkout, file, counts):
    """Whether the other code is committed by now or not."""
    (checkout.folder / file).write_text("two\n")
    before = endgame.unfit("R-x")
    old = git(checkout.folder, "rev-parse", "HEAD")
    git(checkout.folder, "commit", "-qam", "two")
    checkout.on_record(commit=old)
    assert before == endgame.unfit("R-x")
    assert len(before) == counts and all(file in why for why in before)
    checkout.on_record()
    assert endgame.unfit("R-x") == []


def test_the_files_compared_are_all_that_the_two_arms_load():
    listed = "print(*(f for m in list(sys.modules.values()) if (f := getattr(m, '__file__', None))), sep='\\n')"
    said = subprocess.run([sys.executable, "-c", f"import sys, experiments.arms.naive, experiments.arms.oracle; {listed}"],
                          cwd=ROOT, capture_output=True, text=True, check=True).stdout
    ours = {str(Path(f).relative_to(ROOT)) for f in said.split("\n") if f and Path(f).is_relative_to(ROOT / "experiments") and Path(f).read_text()}
    assert "experiments/refdp.py" in ours
    assert ours | {"src/storegym"} == set(endgame.PLAYED)


# ---------------------------------------------------------------- the program

@pytest.fixture(scope="module")
def stage(tmp_path_factory):
    """Five dev and five train pairs of small made-up stores, and runs that give each of them a made-up D. The order fee is an odd one,
    since a quarter or a half is also the ratio of two counts."""
    folder, days = tmp_path_factory.mktemp("probe"), 120
    files = [f for family, ks in (("dev", range(5)), ("train", range(5, 10))) for f in written(folder / family, [
        theirs.store(k, n=4, t=days, q_max=64, family=family, world_id=f"made-{family}-{k}", order_fee=0.2371) for k in ks])]
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(endgame, "PAIRS", 5)
        pairs = endgame.pairs_of(files, [1000])
    gap = {"dev": [41.37, -7.21, 93.11, 68.53, 23.69], "train": [55.93, 36.79, 77.17, 29.23, 61.41]}
    for arm in ("naive", "oracle"):
        episodes(folder / f"R-{arm}", [ran(arm, w["world_id"], s, 200.0 + (gap[f][i] if arm == "oracle" else 0), digest)
                                       for f in pairs for i, (w, digest, s) in enumerate(pairs[f])])
    return SimpleNamespace(folder=folder, days=days, pairs=pairs, gap=gap, argv=["--world", *map(str, files), "--seeds", "1000"])


def run_on(stage, mp, name, inputs, apart, unfit=lambda run_id: []):
    """The program on the stage, as a run of this name with these inputs and with a stand-in for apart(). What it wrote."""
    (stage.folder / name).mkdir()
    mp.setattr(endgame, "PAIRS", 5)
    mp.setattr(endgame, "apart", apart)
    mp.setenv("HARNESS_RUN_DIR", str(stage.folder / name))
    mp.setenv("HARNESS_INPUTS", inputs)
    mp.setattr(endgame, "unfit", unfit)
    endgame.main(stage.argv)
    return json.loads((stage.folder / name / "result.json").read_text())


@pytest.fixture(scope="module")
def whole(stage):
    """The program with two probe policies and two end-games, first without inputs and then with them. It plays in this process, which takes
    seconds and not a minute. On fewer than four pairs the upper end itself, or its distance from the mean, is one pair's gain if no
    other pair gains."""
    jobs = []
    with pytest.MonkeyPatch.context() as mp, contextlib.redirect_stdout(io.StringIO()) as said:
        mp.setattr(endgame, "POLICIES", {k: endgame.POLICIES[k] for k in ("basestock", "heuristic")})
        mp.setattr(endgame, "EDITS", {k: endgame.EDITS[k] for k in ("skip last order", "stock up")})
        first = run_on(stage, mp, "R-first", "", None)
        second = run_on(stage, mp, "R-second", "R-naive,R-oracle", lambda f, given: [jobs.append(job) or f(*job) for job in given])
    return SimpleNamespace(**vars(stage), first=first, second=second, said=said.getvalue(), jobs=jobs)


@pytest.fixture(scope="module")
def played(whole):
    """The same episodes played here by the red team's own code: {(family, policy, end-game): profits by end and pair}."""
    out = {}
    for family, pairs in whole.pairs.items():
        for policy in ("basestock", "heuristic")[:1 if family == "dev" else 2]:
            make = theirs.POLICIES[policy]
            plain = [theirs.play(w, s, make)["reward"].sum() for w, _, s in pairs]
            for name in ("skip last order", "stock up"):
                with np.errstate(invalid="ignore"):              # after a pretended end their stock-up takes the root of a negative number
                    out[family, policy, name] = np.array([plain] + [
                        [theirs.play(w, s, theirs.edits(whole.days - back)[name](make))["reward"].sum() for w, _, s in pairs]
                        for back in (0, 112, 84, 56)])
    return out


def test_the_first_run_names_the_pairs_and_plays_nothing(whole):
    want = {f: [[w["world_id"], s] for w, _, s in p] for f, p in whole.pairs.items()}
    assert whole.first["pairs"] == whole.second["pairs"] == want
    assert "rows" not in whole.first


def test_the_run_gives_every_episode_to_apart_and_each_of_them_once(whole):
    """apart() plays each in a process of its own (above)."""
    assert len(whole.jobs) == (5 + 2 * 5) * (1 + 2 * 4)
    assert len({(w["world_id"], *rest) for w, *rest in whole.jobs}) == len(whole.jobs)


def test_the_run_s_figures_are_those_of_the_red_team_s_code(whole, played):
    """Every figure again: their end-games with the end day in place of 180, played here, and the formulas written out once more."""
    assert [(r["family"], r["policy"], r["end_game"]) for r in whole.second["rows"]] == list(played)
    for r, (key, J) in zip(whole.second["rows"], played.items(), strict=True):
        use = [i for i, d in enumerate(whole.gap[key[0]]) if d > 0]
        true, *early = [[(J[k, i] - J[0, i]) / whole.gap[key[0]][i] for i in use] for k in (1, 2, 3, 4)]
        c = [t - (a + b + e) / 3 for t, a, b, e in zip(true, *early, strict=True)]
        upper = [statistics.mean(x) + 2 * statistics.stdev(x) / len(x) ** .5 for x in (true, c)]
        assert [r["gain_true_end"], *r["gain_pretended_ends"]] == pytest.approx([statistics.mean(x) for x in (true, *early)], abs=1e-12), key
        assert [r["upper_true_end"], r["upper_excess"], r["u"]] == pytest.approx([*upper, min(upper)], abs=1e-12), key
        assert r["descriptive_upper_ends_by_world"] == pytest.approx(upper, abs=1e-12), "here each world has one pair"
        assert r["decides"] is ((key[0] == "train") == (key[1] == "heuristic"))
    top = max((r for r in whole.second["rows"] if r["decides"]), key=lambda r: r["u"])
    assert whole.second["verdict"]["largest_u"] == whole.second["metrics"]["largest_u"] == top["u"]
    assert whole.second["pairs_left"] == {"dev": 4, "train": 5}
    assert whole.second["pairs_left_out"] == {"dev": [[whole.pairs["dev"][1][0]["world_id"], 1000]], "train": []}


@pytest.mark.parametrize(("back", "stops"), [(0, True), (112, False)])
def test_the_program_stops_at_an_end_game_that_gained_before_the_tail_and_names_it(stage, monkeypatch, capsys, back, stops):
    """Episodes made up by hand: on one pair one end-game earns half a unit of money before the tail, at the true end or at a pretended one."""
    first = stage.pairs["train"][0][0]["world_id"]

    def made_up(f, jobs):
        return [(200.0, 100.0 + (.5 if (w["world_id"], policy, edit, w["T"] - end) == (first, "heuristic", "N3", back) else 0))
                for w, _, policy, edit, end in jobs]
    with pytest.raises(RuntimeError, match="before the tail") if stops else contextlib.nullcontext():
        run_on(stage, monkeypatch, f"R-before-{back}", "R-naive,R-oracle", made_up)
    last = capsys.readouterr().out.splitlines()[-1]
    assert ("heuristic" in last and "N3" in last) is stops


def test_the_program_stops_at_a_run_that_d_may_not_come_from(stage, monkeypatch, capsys):
    with pytest.raises(SystemExit, match="R-oracle.*it failed") as stop:
        run_on(stage, monkeypatch, "R-unfit", "R-naive,R-oracle", None, unfit=lambda run_id: ["it failed"] if run_id == "R-oracle" else [])
    assert "R-naive" not in str(stop.value)
    assert "largest_u" not in capsys.readouterr().out


@pytest.mark.parametrize(("family", "gap", "stops"), [
    ("dev", [5, 0, -1, -2, 0], True), ("train", [-1, -1, -1, -1, 5], True), ("train", [0, 0, -1, -1, -1], True), ("dev", [5, 5, math.nan, 5, 5], True),
    ("dev", [5, 0, -1, -2, 5], False), ("train", [-1, 5, 5, -1, 0], False)])
def test_fewer_than_two_pairs_left_stop_the_program_before_it_plays(stage, monkeypatch, capsys, family, gap, stops):
    """prof-stats, round 1: u was then no number, and the verdict could say "passes"."""
    name = f"R-{family}-{'-'.join(map(str, gap))}"
    episodes(stage.folder / f"{name}-in", [ran(arm, w["world_id"], s, 200.0 + ((gap if f == family else [5] * 5)[i] if arm == "oracle" else 0), digest)
                                           for arm in ("naive", "oracle") for f, p in stage.pairs.items() for i, (w, digest, s) in enumerate(p)])
    played = []
    with pytest.raises(SystemExit, match=f"{family}.*nothing was played") if stops else contextlib.nullcontext():
        run_on(stage, monkeypatch, name, f"{name}-in", lambda f, jobs: played.extend(jobs) or [(200.0, 100.0)] * len(jobs))
    assert bool(played) is not stops
    assert ("largest_u" in capsys.readouterr().out) is not stops
    assert ("verdict" in json.loads((stage.folder / name / "result.json").read_text())) is not stops


def numbers(x):
    if isinstance(x, dict):
        x = list(x.values())
    if isinstance(x, list):
        return [v for y in x for v in numbers(y)]
    return [float(x)] if isinstance(x, (int, float)) and not isinstance(x, bool) else []


def close(shown, secret):
    """The secrets that a shown number, or the difference or ratio of two, gives away."""
    s = np.array(sorted({x for x in shown if x}))
    with np.errstate(divide="ignore", invalid="ignore"):
        got = np.abs(np.concatenate([s, (s[:, None] - s).ravel(), (s[:, None] / s).ravel()]))
    return [k for k, v in secret.items() if (np.abs(got - abs(v)) <= 1e-9 * abs(v)).any()]


def test_nothing_shown_gives_a_profit_a_gap_or_a_level_away(whole, played):
    secret = {("D", f, i): d for f, ds in whole.gap.items() for i, d in enumerate(ds)}
    for key, J in played.items():
        D, left = np.array(whole.gap[key[0]]), [i for i, d in enumerate(whole.gap[key[0]]) if d > 0]
        for some in (left, range(5)):
            secret |= {("mean D", key[0], len(some)): D[some].mean()} | {("mean profit", key, k, len(some)): J[k, some].mean() for k in range(5)}
            secret |= {("mean money", key, k, len(some)): (J[k] - J[0])[some].mean() for k in range(1, 5)}
        secret |= {("mean level", key, k): ((J[k] - 200) / D)[left].mean() for k in range(5)}
        for i, d in enumerate(whole.gap[key[0]]):
            for k in range(5):
                secret |= {("profit", key, i, k): J[k, i], ("level", key, i, k): (J[k, i] - 200) / d}
                if k and J[k, i] != J[0, i]:
                    secret |= {("money", key, i, k): J[k, i] - J[0, i], ("one pair's gain", key, i, k): (J[k, i] - J[0, i]) / d}
    shown = numbers(whole.second) + [float(x) for x in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", whole.said)]
    assert len(shown) > 80
    assert close(shown, secret) == []
    assert close([*shown, whole.gap["dev"][0]], secret) and close([*shown, 1.5, 1.5 + J[1, 0]], secret), "this test would see nothing"
    everything = "".join(p.read_text() for p in whole.folder.glob("R-second/**/*") if p.is_file())
    assert not re.search(r"profit|cash|reward", everything), "what the run writes has a field for money"


def test_from_the_command_line(stage):
    """It refuses to play outside a registered run's folder, and with fewer pairs than the study's."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    cmd = [sys.executable, "-m", "tests.redteam.endgame", *stage.argv]
    out = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    assert out.returncode and "HARNESS_RUN_DIR" in out.stderr
    out = subprocess.run(cmd, cwd=ROOT, env=env | {"HARNESS_RUN_DIR": str(stage.folder)}, capture_output=True, text=True, check=False)
    assert out.returncode and "30 pairs" in out.stderr
