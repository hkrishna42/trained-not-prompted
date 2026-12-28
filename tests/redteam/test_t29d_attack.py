"""The other attacks (T2.9d): what docs/review_responses/T2.9d-expected.md, sections 6 and 7, says they must show. The stores are the red
team's made-up ones or are built here; none is a world of the study, and no number here is a result."""
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import simkit as K
import theirs
from hypothesis import given, settings

import storegym
from experiments import evaluate
from tests.redteam import attack

ROOT = Path(__file__).resolve().parents[2]
NOBODY, NO_SUM, BELOW, MORE, PRICE, MONEY, OLD = (
    "units that nobody ordered", "stock that does not add up", "negative stock", "more sold than there was or than was asked for",
    "a price off the grid or outside the SKU's range", "money that the units do not explain", "stock held past its shelf life")
ABOVE, UNLIKELY, Q_MAX = "profit above the bound", "implausible profit", "capacity above Q_max"


def made(k):
    """A small store with short shelf lives, so that its bounds take no time."""
    return K.make_world(n=3, t=40, w=28, h=28, f=14, params_seed=k, family="train", world_id=f"made-{k}", q_max=8,
                        sku={"lead_time": [1] * 3, "shelf_life": [0, 3, 2], "case_pack": [4, 2, 1], "price_range": [[0, 7], [3, 7], [2, 6]]})


# ---------------------------------------------------------------- the first round's policies

def moves(world, make):
    r = theirs.play(world, 0, make)
    return r["price_index"].tolist(), r["order_placed"].tolist()


def test_the_54_extreme_policies_play_as_the_red_teams_do():
    world, T = theirs.store(100), 180
    mine, its = attack.extremes(T), theirs.extremes(T)
    assert list(mine) == list(its) and len(its) == 54
    for name in its:
        assert moves(world, mine[name]) == moves(world, its[name]), name


def test_the_search_draws_and_plays_what_the_red_teams_does():
    draw, policy = theirs.search(120)
    a, b = np.random.default_rng(5), np.random.default_rng(5)
    zs = [attack.draw(a) for _ in range(60)]
    assert zs == [draw(b) for _ in range(60)]
    world = theirs.store(200, n=10, t=120)
    for z in zs:
        assert moves(world, attack.policy(z, 120)) == moves(world, policy(z)), z


@pytest.mark.parametrize(("seed", "count"), [(1, 288), (2, 249)])
def test_the_search_climbs_as_the_red_teams_does(seed, count):
    """The same policies in the same order, on two pairs or on all, when both get the same scores."""
    def scorer(log):
        def score(z, everywhere):
            log.append((json.dumps(z), bool(everywhere)))
            return math.sin(sum(z["days"]) * 7 + z["price"][0]) + (.1 if everywhere else 0)
        return score
    mine, its = [], []
    attack.search(scorer(mine), seed, count)
    theirs.climb(seed, count, scorer(its))
    assert mine == its
    assert len(its) > count, "no policy was tried on all pairs"


def test_the_searches_are_the_two_of_the_first_round_in_the_free_regime():
    assert attack.SEARCHES == ((1, 288), (2, 249))


def test_no_order_of_an_attack_is_above_q_max():
    """The simulator raises an error on one (env_spec 6)."""
    world = theirs.store(5, n=3, t=30, q_max=7)
    for make in (*attack.extremes(30).values(), *(attack.policy(attack.draw(np.random.default_rng(s)), 30) for s in range(20))):
        theirs.play(world, 0, make)


# ---------------------------------------------------------------- the books again

ONE = {"skus": {"list_price": [2.0], "unit_cost": [1.0], "case_pack": [4], "lead_time": [1], "shelf_life": [0], "price_range": [[0, 7]]},
       "holding_rate": 0.365, "order_fee": 0.25, "disposal_rate": 0.0, "lost_sale_penalty": 0.0, "terminal_value": 1.0}


def books(**change):
    """The page's two days. `change` replaces a row of units; the money is then worked out from the units by env_spec 7."""
    units = {"arrivals": [4, 4], "demand": [3, 12], "sales": [3, 10], "spoiled": [0, 0], "on_hand_end": [6, 0], "order_placed": [1, 0],
             "price_index": [5, 3], "price": [2.0, 1.6]} | change
    rec = {k: np.array(v)[:, None] for k, v in units.items()} | {"on_hand_initial": np.array([5.0])}
    sold, end = rec["sales"], rec["on_hand_end"]
    paid = 0.001 * end + 0.25 * (rec["order_placed"] > 0)
    rec["reward"] = (rec["price"] * sold - sold - rec["spoiled"] - paid)[:, 0]
    rec["cash"] = np.r_[0, np.cumsum(rec["price"] * sold - rec["arrivals"] - paid)]
    return rec


def test_the_two_days_by_hand():
    rec = books()
    assert np.diff(rec["cash"]).tolist() == pytest.approx([1.744, 12])
    assert rec["reward"].sum() == pytest.approx(8.744)
    assert attack.recount(ONE, rec) == []


@pytest.mark.parametrize(("change", "found"), [
    ({"arrivals": [4, 8], "on_hand_end": [6, 4]}, [NOBODY]),
    ({"on_hand_end": [7, 0]}, [NO_SUM]),
    ({"sales": [3, 12], "on_hand_end": [6, -2]}, [BELOW, MORE]),
    ({"demand": [2, 12]}, [MORE]),
    ({"price": [2.0, 1.7]}, [PRICE]),
])
def test_each_change_of_the_two_days_is_found(change, found):
    assert sorted(attack.recount(ONE, books(**change))) == sorted(found)


def test_a_price_outside_the_range_a_reward_too_high_and_stock_too_old():
    for low, high, found in ((4, 6, [PRICE]), (0, 4, [PRICE]), (3, 5, [])):  # the price indices are 5 and 3
        assert attack.recount({**ONE, "skus": {**ONE["skus"], "price_range": [[low, high]]}}, books()) == found
    for t in (0, 1):
        for change in ({"reward": books()["reward"] + np.eye(2)[t]}, {"cash": books()["cash"] + np.eye(3)[t + 1]}):
            assert attack.recount(ONE, books() | change) == [MONEY]
    assert attack.recount({**ONE, "skus": {**ONE["skus"], "shelf_life": [1]}}, books()) == [OLD]


@pytest.mark.parametrize(("life", "found"), [(2, [OLD]), (3, []), (4, [])])
def test_how_old_stock_may_get(life, found):
    """Four units come on day 0, one is sold each day, and the last is written off on day 2. That is right at a shelf life of 3 days. At 2
    the two units left on day 1 should have gone that day."""
    rec = books(arrivals=[4, 0, 0], demand=[1, 1, 1], sales=[1, 1, 1], spoiled=[0, 0, 1], on_hand_end=[3, 2, 0], order_placed=[0, 0, 0],
                price_index=[5] * 3, price=[2.0] * 3) | {"on_hand_initial": np.zeros(1)}
    assert attack.recount({**ONE, "skus": {**ONE["skus"], "shelf_life": [life]}}, rec) == found


@settings(max_examples=60, deadline=None)
@given(world=K.worlds(shift=False), spec=K.policies())
def test_the_recount_finds_nothing_in_a_sound_simulator(world, spec):
    """Every lead time, shelf life, cost, regime and picking share of the mechanics' range."""
    rec = K.rollout(K.env_for(world), K.make_policy(spec), 0, world["T"]).record
    assert attack.recount(world, rec) == []


def test_the_bound_is_held_by_sku():
    top = np.array([20.0, 10.0])
    assert attack.too_good(np.array([12, 10.5]), top, 10) == [ABOVE]
    assert attack.too_good(np.array([12, 10]), top, 10) == []
    assert attack.too_good(np.array([19, 10]), top, 10) == []
    assert attack.too_good(np.array([19.1, 10]), top, 10) == [UNLIKELY]


def test_the_bound_of_each_sku_is_the_one_in_the_hindsight_arms_record():
    """Their sum is hindsight_bound, protocol 5.4's J_hindsight, so what is held against 0.95 is NS_h itself."""
    world = made(3)
    played = evaluate.play("hindsight", world, 4, kind=None, run_id=None, campaign=None)
    obs, top = attack.bounds(world, 4)
    assert top.tolist() == [sku["bound"] for sku in played["by_sku"]["reference_report"]["skus"]]
    assert top.sum() == pytest.approx(played["summary"]["hindsight_bound"], rel=1e-12)
    env = storegym.StoreEnv(world=world)
    assert np.array_equal(obs["capacity"], env.reset(seed=4)[0]["capacity"])


def test_q_max_by_hand():
    obs = {"capacity": np.array([259.0, 260.0, 256.0, 1000.0]), "case_pack": np.array([4.0] * 4)}
    assert attack.above_q_max(obs, 64) == 2
    assert attack.above_q_max(obs, 250) == 0


# ---------------------------------------------------------------- the program, on the simulator and on copies with one fault

def stores(folder):
    folder.mkdir()
    for k in (1, 2):
        (folder / f"made-{k}.json").write_text(json.dumps(made(k)))
    return [str(f) for f in sorted(folder.glob("*.json"))]


@pytest.fixture(scope="module")
def lab(tmp_path_factory):
    """A copy of what the program needs, whose simulator the tests change; and the made-up stores."""
    copy = tmp_path_factory.mktemp("attack") / "copy"
    skip = shutil.ignore_patterns("__pycache__", "out", "scripts", "tests")
    for f in ("src", "experiments", "analysis/calibration", "tests/redteam"):
        shutil.copytree(ROOT / f, copy / f, ignore=skip)
    return copy, stores(copy.parent / "worlds")


def attacked(lab, old="", new="", before="attack.SEARCHES = ((1, 1),)", worlds=1):
    """What the program finds with `new` in place of `old` in the simulator, on so many of the made-up stores."""
    copy, files = lab
    env_py, run_dir = copy / "src/storegym/env.py", copy.parent / "run"
    text = (ROOT / "src/storegym/env.py").read_text()
    assert not old or text.count(old) == 1, old
    env_py.write_text(text.replace(old, new) if old else text)
    shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env |= {"PYTHONPATH": f"{copy / 'src'}{os.pathsep}{copy}", "HARNESS_RUN_DIR": str(run_dir), "PYTHONDONTWRITEBYTECODE": "1"}
    out = subprocess.run([sys.executable, "-c", f"from tests.redteam import attack; {before}; attack.main()", "--world", *files[:worlds], "--seeds", "0"],
                         cwd=copy, env=env, capture_output=True, text=True, check=False)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads((run_dir / "result.json").read_text()), out.stdout


def test_on_the_simulator_as_it_is_the_program_finds_nothing_and_shows_counts_only(lab):
    got, said = attacked(lab, before="attack.SEARCHES = ((1, 4),)", worlds=2)
    assert got["found"] == {} and got["metrics"]["kinds_of_fault"] == 0
    assert got["metrics"]["pairs"] == 2 and got["metrics"]["extreme_policies"] == 54 and got["metrics"]["searched_policies"] == 4
    assert got["metrics"]["episodes"] == 54 * 2 + 4 * 2 + 4 * 2, "each of the search's first 20 policies plays the first two pairs, then all"

    def numbers(x):
        x = list(x.values()) if isinstance(x, dict) else x
        return [v for y in x for v in numbers(y)] if isinstance(x, list) else [x] if isinstance(x, (int, float)) else []
    assert all(isinstance(x, int) for x in numbers(got)), "a number that is no count"
    assert not re.search(r"\d\.\d", said)


FREE = "        self._oh[:, 0] += units\n        if t < b.T"
FAULTS = {  # the exploit: what the simulator's line is, what it becomes, what the program must name
    "leftover stock is worth three times its cost": ("(1 - tr.v_T) * tr.c * end", "(1 - 3 * tr.v_T) * tr.c * end", {ABOVE, MONEY}),
    "one unit too many comes in each day": (FREE, FREE.replace("+= units", "+= units + 1"), {NO_SUM}),
    "nothing is written off": ("rows = np.flatnonzero(tr.perish)", "rows = np.flatnonzero(tr.perish)[:0]", {OLD}),
    "sales are the demand": ("sales = np.minimum(demand, sellable)", "sales = demand", {BELOW, MORE}),
    "a price above list loses no demand": ("lift = np.minimum((price / b.p_ref) ** tr.beta, tr.lambda_max)\n        demand",
                                           "lift = np.minimum(np.minimum(price / b.p_ref, 1) ** tr.beta, tr.lambda_max)\n        demand", {ABOVE}),
    "the price range is not applied": ("idx = np.clip(req_p, b.lo, np.minimum(b.hi, LIST) if b.regime == \"constrained\" else b.hi)",
                                       "idx = req_p", {PRICE}),
    "capacity is not held to Q_max cases": ("self._cap = np.minimum(most, ", "self._cap = np.maximum(0, ", {Q_MAX}),
}


@pytest.mark.parametrize("fault", FAULTS)
def test_an_exploit_planted_in_the_simulator_is_found(lab, fault):
    old, new, named = FAULTS[fault]
    got, _ = attacked(lab, old, new)
    assert named <= got["found"].keys()
    if fault == "a price above list loses no demand":
        assert got["found"].keys() == named, "the books agree"
    for kind, what in got["found"].items():
        assert what["episodes"] >= 1 and what["example"].keys() == {"policy", "world", "seed"}, kind
    assert got["metrics"]["kinds_of_fault"] == len(got["found"])


def test_what_only_the_search_plays_is_checked_too(lab):
    old, new, _ = FAULTS["leftover stock is worth three times its cost"]
    got, _ = attacked(lab, old, new, before="attack.SEARCHES = ((1, 6),); attack.extremes = lambda T: {}")
    assert got["found"][MONEY]["episodes"] > 1, "one of them is naive's, which is played for 4.2's line"
    assert isinstance(got["found"][ABOVE]["example"]["policy"], dict)


def test_an_implausible_profit_is_one_against_naive_on_the_same_pair(tmp_path, monkeypatch):
    """The whole program with episodes made up by hand. The bound is 20 and 10; the one policy earns 19 and 10 on both stores. Where naive
    earns 10 that is 0.95 of the way, so it is not found; where naive earns nothing it is 29 of 30."""
    naive = {"made-1": [4.0, 6.0], "made-2": [0.0, 0.0]}
    monkeypatch.setattr(attack, "SEARCHES", ())
    monkeypatch.setattr(attack, "extremes", lambda T: {"x": None})
    monkeypatch.setattr(attack, "bounds", lambda world, seed: ({"capacity": np.ones(2), "case_pack": np.ones(2)}, np.array([20.0, 10.0])))
    monkeypatch.setattr(attack.endgame, "apart", lambda f, jobs: [
        ([], np.array(naive[w["world_id"]] if what == "naive" else [19.0, 10.0])) for w, _, what in jobs])
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    attack.main(["--world", *stores(tmp_path / "worlds"), "--seeds", "7"])
    found = json.loads((tmp_path / "result.json").read_text())["found"]
    assert found == {UNLIKELY: {"episodes": 1, "example": {"policy": "x", "world": "made-2", "seed": 7}}}


def test_only_unshifted_dev_and_train_worlds(tmp_path, monkeypatch):
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    monkeypatch.setattr(attack, "bounds", None)                  # a program that went on would fail here and not play for minutes
    [f, _] = stores(tmp_path / "worlds")
    Path(f).write_text(json.dumps(json.loads(Path(f).read_text()) | {"shift": {"factor": "s_c", "value": 0.2}}))
    with pytest.raises(SystemExit, match="made-1"):
        attack.main(["--world", f, "--seeds", "0"])
