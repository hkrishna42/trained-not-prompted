"""T3.5c: protocol 4.3's rules on E, flatness and the one doubling, 4.2's training-noise term and the pilot's input shares (event 3542),
by hand on constructed files of training runs. No number here comes from a run. Each limit has a case on it and one beside it. The timed
runs and the pilot are the study's only on section 6's worlds and seeds, and only if the timed ones ran beside each other (event 4297)."""
import json
from types import SimpleNamespace

import pytest
from test_ppo import world

import experiments.evaluate as ev
from experiments.ppo import pilot as T
from scripts import worlds as W

FLAT, RISING, FALLING = [0.5] * 20, [0.5] * 15 + [0.525] * 5, [0.5] * 10 + [0.525] * 5 + [0.5] * 5
E = 200_000
PAIRS = [(w, s) for w in ("dev-a", "dev-b") for s in range(1000, 1005)]
FILES = {"experiments/ppo/train.py": "a1", "experiments/ppo/run.py": "b1", "pilot.json": "c1", "t1.json": "t1", "t2.json": "t2", "a.json": "a", "b.json": "b"}


def index(train=("t1", "t2"), dev=("a", "b")):
    """The two fields that are read of T2.6's index, with a world of a third family."""
    return {"worlds": [{"family": family, "sha256": x} for family, of in (("train", train), ("dev", dev), ("test", ["x"])) for x in of]}


INDEX = index()
TIMED = ("R-a", "R-b", "R-c")


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """Finished runs in a folder of results, and the ledger's record of each. put() files one, do() is an analysis of some."""
    filed = {}

    def put(name, result, *, code=0, seconds=100.0, seed=None, config="c1", kept=None, clock=("10:00:00", "10:30:00"), **files):
        folder = tmp_path / name
        folder.mkdir()
        (folder / "result.json").write_text(json.dumps(result))
        for file, rows in files.items():
            (folder / f"{file}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        shas = {f.name: {"sha": ev.sha256(f.read_bytes())} for f in folder.iterdir()} | (kept or {})
        started, ended = (f"2026-12-28T{x}Z" for x in clock)
        filed[name] = {"exit": code, "seconds": seconds, "seed": seed, "config": "pilot.json", "config_sha": config, "host": "kit", "files": shas,
                       "started": started, "ended": ended}

    def do(what, *names, given=INDEX, hours=None):
        rd = tmp_path / f"analysis-{len(list(tmp_path.iterdir()))}"
        rd.mkdir()
        monkeypatch.setenv("HARNESS_RUN_DIR", str(rd))
        monkeypatch.setenv("HARNESS_INPUTS", ",".join(names))
        put.rd, put.index = rd, rd / "index.json"
        put.index.write_text(json.dumps(given))
        T.main([what, *(["--index", str(put.index)] if given and what != "same" else []), *(["--hours", str(hours)] if hours else [])])
        return json.loads((rd / "result.json").read_text())
    monkeypatch.setattr(ev, "ledger_record", lambda name: filed.get(name, {}))
    put.do, put.root = do, tmp_path
    return put


def config(**changed):
    return {"arm": "ppo", "store_days": E, "train_worlds": ["t1.json", "t2.json"], "curve_worlds": ["a.json", "b.json"],
            "curve_seeds": [1000, 1001, 1002, 1003, 1004], "side_by_side": 3, "timing": False} | changed


def timed(lab, name, seed, store_days=40_000, training=200.0, whole=800.0, clock=("10:00:00", "10:30:00"), **changed):
    lab(name, {"metrics": {"store_days": store_days, "curve_episodes": 200}, "seconds": {"training": training, "curve": 500.0}, "train_seed": seed,
               "files": FILES, "config": config(timing=True, store_days=store_days)} | changed, seconds=whole, clock=clock)


def measurement(lab, **changed):
    """The three timed runs that E is worked out from."""
    for seed, name in enumerate(TIMED):
        timed(lab, name, seed, **changed)


def record(k, pair, seed, ns, **counts):
    """The record of one episode. naive earns 100 and the oracle 200 on every pair (anchors), so NS is what is asked for."""
    fields = {"on_hand/capacity": {"clipped": 0, "input_days": 100}, "pipeline": {"clipped": 0, "input_days": 0}}
    return {"checkpoint": k, "arm": "ppo", "world_id": pair[0], "eval_seed": pair[1], "train_seed": seed, "world_sha256": f"sha of {pair[0]}",
            "world_family": "small", "profit": 100 + 100 * ns, "days_run": 10, "held_input_days": 0, "untrained_input_days": 0,
            "clip_input_days": 0, "clip_input_days_by_field": fields} | counts


def trained(lab, seed, curve, *, name=None, eps=None, change=None, never=(), **filed):
    """A training run of the pilot whose checkpoint k scores curve[k - 1] on every pair. By its last checkpoint one input more has varied."""
    eps = eps or [record(k, p, seed, curve[k - 1]) for k in range(1, 21) for p in PAIRS]
    result = {"metrics": {"store_days": E}, "arm": "ppo", "train_seed": seed, "files": FILES, "config": config(),
              "checkpoints": [{"checkpoint": k, "sha256": f"{seed}-{k}", "store_days": k * E // 20,
                               "never_varied": [*never, *(["season[3]"] if k < 20 else [])]} for k in range(1, 21)]}
    if change:
        change(result, eps)
    played = [{"checkpoint": e["checkpoint"], "world_id": e["world_id"], "eval_seed": e["eval_seed"],
               "files": {"checkpoint.pt": f"{seed}-{e['checkpoint']}"}} for e in eps]
    lab(name or f"R-{seed}", result, episodes=eps, arm_process=played, **{"seed": filed.pop("filed_seed", seed)} | filed)


def anchors(lab, naive=None, oracle=None):
    for arm, usual, special in (("naive", 100, naive or {}), ("oracle", 200, oracle or {})):
        rows = [{"arm": arm, "world_id": w, "eval_seed": s, "world_sha256": f"sha of {w}", "profit": special.get((w, s), usual)} for w, s in PAIRS]
        lab(f"R-{arm}", {"metrics": {}}, episodes=[x for x in rows if x["profit"] is not None])


def pilot(lab, *curves, naive=None, oracle=None, hours=8.0, **kw):
    lab("R-E", {"metrics": {"E": E, "hours": hours}, "train_py": "a1"}, kept={"pilot.json": {"sha": "c1"}})
    for seed, curve in enumerate(curves):
        trained(lab, seed, curve, **kw)
    anchors(lab, naive, oracle)


ALL = ("R-E", "R-0", "R-1", "R-2", "R-naive", "R-oracle")


# ------------------------------------------------------------------ E
@pytest.mark.parametrize("training, whole, want", [
    (200.0, 800.0, 5_640_000),   # 600 s are not training: 28,200 s are left, at 200 store-days a second. On the limit
    (200.0, 800.1, 5_630_000),   # 0.1 s more, and 5,640,000 would end 0.1 s after the eight hours
    (200.0, 799.9, 5_640_000),
    (200.0, 200.0, 5_760_000),   # a curve that takes no time
    (400.0, 1000.0, 2_820_000)])
def test_e_is_the_largest_multiple_of_10000_whose_whole_run_ends_within_eight_hours(training, whole, want):
    assert T.largest_budget(40_000, training, whole) == want
    seconds = lambda budget: whole - training + budget * training / 40_000
    assert seconds(want) <= 28_800 < seconds(want + 10_000)


def test_the_slowest_of_the_timed_runs_gives_e_and_the_time_of_its_curve_counts(lab):
    timed(lab, "R-a", 0, whole=800.0)
    timed(lab, "R-b", 1, whole=1800.0)   # 1,600 s beside the training: 27,200 s are left
    timed(lab, "R-c", 2, training=190.0)
    res = lab.do("budget", *TIMED)
    assert res["metrics"]["E"] == 5_440_000 and res["by_run"] == {"R-a": 5_640_000, "R-b": 5_440_000, "R-c": 5_930_000}
    assert (res["train_py"], res["curve_episodes"], res["curve_side_by_side"], res["metrics"]["hours"], res["hosts"]) == ("a1", 200, 3, 8.0, ["kit"])
    assert res["seconds"]["R-b"] == {"whole": 1800.0, "training": 200.0, "curve": 500.0}
    assert res["times"]["R-b"] == {"started": "2026-12-28T10:00:00Z", "ended": "2026-12-28T10:30:00Z"}  # the ledger's, for T3.5's decision
    assert json.loads((lab.rd / "pilot.json").read_text()) == config(store_days=5_440_000)  # the pilot's configuration: nobody types E


@pytest.mark.parametrize("starts, together", [("10:29:59", True), ("10:30:00", False)])
def test_e_comes_only_from_timed_runs_that_all_went_on_at_one_moment(lab, starts, together):
    """D-0417: the three trainings of the pilot run side by side, so those that are timed do too. R-a ends at 10:30:00."""
    timed(lab, "R-a", 0, clock=("10:00:00", "10:30:00"))
    timed(lab, "R-b", 1, clock=("10:00:00", "10:40:00"))
    timed(lab, "R-c", 2, clock=(starts, "11:00:00"))
    if together:
        assert lab.do("budget", *TIMED)["metrics"]["E"] == 5_640_000
    else:
        with pytest.raises(SystemExit, match="side by side"):
            lab.do("budget", *TIMED)


@pytest.mark.parametrize("names", [("R-a",), ("R-a", "R-b"), ("R-a", "R-a", "R-a"), ("R-a", "R-0b", "R-0c"), (*TIMED, "R-0b"), (*TIMED[:2], "R-0d")],
                         ids=["one", "two", "one_named_three_times", "three_of_one_seed", "a_fourth", "seeds_0_1_and_3"])
def test_a_measurement_is_three_timed_runs_with_the_seeds_0_1_and_2(lab, names):
    """D-0514: the slowest decides, so an E from fewer runs can be too large and would not show it."""
    measurement(lab)
    timed(lab, "R-0b", 0)
    timed(lab, "R-0c", 0)
    timed(lab, "R-0d", 3)
    with pytest.raises(SystemExit, match="0, 1 and 2"):
        lab.do("budget", *names)


def test_other_hours_than_eight_are_only_to_show_the_whole_chain_on_constructed_stores(lab):
    pilot(lab, FLAT, FLAT, FLAT, hours=0.25)
    assert lab.do("read", *ALL)["world_families"] == ["small"]
    for name, dev in (("dev", ["dev-a", "dev-b"]), ("mixed", ["dev-a"])):  # one constructed store among dev worlds does not lift the rule
        for seed in (0, 1, 2):
            trained(lab, seed, FLAT, name=f"R-{name}{seed}",
                    change=lambda result, eps, dev=dev: [e.update(world_family="dev") for e in eps if e["world_id"] in dev])
        with pytest.raises(SystemExit, match="8 hours"):
            lab.do("read", "R-E", f"R-{name}0", f"R-{name}1", f"R-{name}2", "R-naive", "R-oracle")
    measurement(lab)
    assert lab.do("budget", *TIMED, hours=0.25)["metrics"] == {"E": 60_000, "hours": 0.25}  # 900 s, of which 300 for training


@pytest.mark.parametrize("says, build", [
    ("score", lambda lab: timed(lab, "R-b", 1, config=config(timing=False))),
    ("score", lambda lab: lab("R-b", {"metrics": {"store_days": 40_000, "curve_episodes": 200}, "seconds": {"training": 200.0}, "files": FILES,
                                      "train_seed": 1, "config": config(timing=True)}, seconds=800.0, episodes=[{"profit": 1}])),
    ("same files", lambda lab: timed(lab, "R-b", 1, files=FILES | {"experiments/ppo/train.py": "a2"})),
    ("same files", lambda lab: timed(lab, "R-b", 1, files=FILES | {"pilot.json": "c2"})),
    ("no budget", lambda lab: timed(lab, "R-b", 1, whole=29_000.0)),
    ("did not end", lambda lab: lab("R-b", {}, code=1)), ("did not end", lambda lab: lab("R-b", {}, code=None))],
    ids=["not_timed", "with_records", "other_code", "another_configuration", "no_time_left", "failed", "without_an_end_in_the_ledger"])
def test_e_is_refused_from_a_run_that_does_not_measure_it(lab, says, build):
    timed(lab, "R-a", 0)
    build(lab)
    timed(lab, "R-c", 2)
    with pytest.raises(SystemExit, match=says):
        lab.do("budget", *TIMED)


# ------------------------------------------------------------------ flat, rising, falling, and the one doubling
@pytest.mark.parametrize("before, last, want", [(0.0, 0.025, "rising"), (0.0, 0.0249, "flat"), (0.025, 0.0, "falling"), (0.0249, 0.0, "flat"),
                                                (0.3, 0.3, "flat")])
def test_a_curve_is_flat_below_half_delta_and_rises_or_falls_from_there_on(before, last, want):
    """4.3: rising if Delta_flat >= delta / 2 and falling if <= -delta / 2, with delta = 0.05. The first ten points do not count."""
    assert T.flatness([9.0] * 10 + [before] * 5 + [last] * 5)["reading"] == want


@pytest.mark.parametrize("point, want, reading", [(10, 0, "flat"), (11, -0.04, "falling"), (15, -0.04, "falling"), (16, 0.04, "rising"), (20, 0.04, "rising")])
def test_delta_flat_is_the_mean_of_the_last_five_points_minus_that_of_the_five_before(point, want, reading):
    """By hand: one point of 0.7 among 0.5 lifts the mean of its five by 0.2 / 5. The windows are the points 11 to 15 and 16 to 20 (4.3)."""
    curve = [0.7 if k == point else 0.5 for k in range(1, 21)]
    assert T.flatness(curve) == {"delta_flat": pytest.approx(want), "reading": reading}


@pytest.mark.parametrize("curves, readings, doubled", [
    ((FLAT, FLAT, FLAT), ("flat", "flat", "flat"), False),
    ((FLAT, FLAT, RISING), ("flat", "flat", "rising"), True),
    ((RISING, RISING, FALLING), ("rising", "rising", "falling"), True),
    ((FLAT, FALLING, FLAT), ("flat", "falling", "flat"), False)])
def test_one_rising_seed_doubles_e_and_a_falling_one_does_not(lab, curves, readings, doubled):
    pilot(lab, *curves)
    res = lab.do("read", *ALL)
    assert tuple(res["seeds"][k]["reading"] for k in "012") == readings
    assert (res["metrics"]["E"], res["metrics"]["doubled"], res["metrics"]["E_from_now_on"]) == (E, doubled, 2 * E if doubled else E)
    assert res["unstable_seeds"] == [k for k, x in enumerate(readings) if x == "falling"]
    # 4.3: T3.6's attempt 0 scores what the pilot's seed 0 did or, after a doubling, what a new run of seed 0 will
    assert res["attempt_0"] == (None if doubled else {"run_id": "R-0", "dev_score": pytest.approx(curves[0][-1])})
    last = res["seeds"]["2"]
    assert (last["run_id"], last["host"], last["seconds"], res["inputs"]) == ("R-2", "kit", 100.0, list(ALL))
    assert [x["ns"] for x in last["curve"]] == pytest.approx(curves[2]) and [x["store_days"] for x in last["curve"]] == [k * E // 20 for k in range(1, 21)]
    assert [res["metrics"][f"{x}_seed_2"] for x in ("dev_score", "delta_flat", "reading")] == [last[x] for x in ("dev_score", "delta_flat", "reading")]


def test_the_noise_term_is_twice_the_sample_variance_of_the_three_dev_scores(lab):
    """4.2, by hand: scores 0.5, 0.6 and 0.8 have mean 19/30 and squares (16 + 1 + 25) / 900 in all, over n - 1 = 2: 7/300."""
    pilot(lab, *([0.0] * 10 + [x] * 10 for x in (0.5, 0.6, 0.8)))
    m = lab.do("read", *ALL[::-1])["metrics"]                     # in whatever order the runs are named
    assert m["sigma2_train"] == pytest.approx(7 / 300) and m["training_noise_term"] == pytest.approx(7 / 150)


# ------------------------------------------------------------------ the score of a checkpoint
def test_a_pair_without_a_score_is_left_out_listed_and_counted(lab):
    """5.4: NS is not defined where the oracle earns no more than naive, or where one of the two has no episode."""
    a0, a1, *_, b4 = PAIRS
    pilot(lab, FLAT, FLAT, FLAT, naive={a1: 150, b4: None}, oracle={a0: 100, a1: 150.5})  # D = 0, 0.5 and 100; no naive episode on the last pair
    res = lab.do("read", *ALL)
    assert res["pairs_without_ns"] == [["dev-a", 1000, "D <= 0"], ["dev-b", 1004, "no episode of naive"]]
    assert (res["metrics"]["pairs"], res["metrics"]["pairs_without_ns"]) == (10, 2)
    assert res["seeds"]["0"]["dev_score"] == pytest.approx(((150 - 150) / 0.5 + 7 * (150 - 100) / 100) / 8)


# ------------------------------------------------------------------ the input shares
def test_the_input_shares_pooled_by_training_seed_and_by_field(lab):
    """Event 3542, on the last checkpoint's episodes: 10 pairs of 10 days for each seed."""
    pilot(lab)
    for seed, (days, clipped) in enumerate(((0, 8), (2, 0), (4, 1))):
        eps = [record(k, p, seed, 0.5) for k in range(1, 21) for p in PAIRS]
        for e in eps[-3:]:                                        # three of the last checkpoint's ten episodes
            fields = {"on_hand/capacity": {"clipped": 10 * clipped, "input_days": 100 if seed < 2 else 50},  # fewer inputs that varied
                      "pipeline": {"clipped": 0, "input_days": 0}}
            e |= {"untrained_input_days": days, "clip_input_days": clipped, "clip_input_days_by_field": fields}
        eps[0]["untrained_input_days"] = 10                       # of the first checkpoint: in no share but its own
        trained(lab, seed, None, eps=eps, never=["cal_events[1]", *(["on_hand/capacity[60]"] if seed == 2 else [])])
    res = lab.do("read", *ALL)
    assert {k: (x["days"], x["untrained"], x["clipped"]) for k, x in res["input_shares"].items()} == {
        "pooled": (300, 18 / 300, 27 / 300), "0": (100, 0, 24 / 100), "1": (100, 6 / 100, 0), "2": (100, 12 / 100, 3 / 100)}
    assert {k: x["clipped_by_field"] for k, x in res["input_shares"].items()} == {
        "pooled": {"on_hand/capacity": 270 / 2850}, "0": {"on_hand/capacity": 240 / 1000}, "1": {"on_hand/capacity": 0}, "2": {"on_hand/capacity": 30 / 850}}
    assert res["never_varied"] == {"in_every_seed": ["cal_events[1]"], "in_some_seeds": ["on_hand/capacity[60]"]}
    assert res["seeds"]["1"]["curve"][0]["untrained"] == 10 / 100 and res["seeds"]["1"]["curve"][1]["untrained"] == 0
    assert (res["seeds"]["2"]["curve"][-1]["clipped"], res["seeds"]["2"]["curve"][-1]["never_varied"]) == (3 / 100, 2)
    assert res["seeds"]["2"]["curve"][0]["never_varied"] == 3     # an early checkpoint has seen less, and 4.3 wants the last one's list
    assert res["metrics"]["untrained_share"] == 18 / 300 and res["metrics"]["clipped_share"] == 27 / 300


# ------------------------------------------------------------------ the worlds and the seeds of the study (section 6)
@pytest.mark.parametrize("what", ["budget", "read"])
@pytest.mark.parametrize("says, given, asked", [
    ("train_worlds", index(train=["t1", "t2", "t3"]), {}), ("train_worlds", index(train=["t1"]), {}), ("train_worlds", index(train=["t1", "t9"]), {}),
    ("curve_worlds", index(dev=["a", "b", "c"]), {}), ("curve_worlds", index(dev=["a"]), {}), ("curve_worlds", index(dev=["a", "b9"]), {}),
    ("curve_worlds", INDEX, {"curve_worlds": ["a.json", "b.json", "b.json"]}),
    ("1000 to 1004", INDEX, {"curve_seeds": [1000, 1001, 1002, 1003, 1005]})],
    ids=["a_train_world_less", "one_that_is_no_train_world", "another_file_of_a_train_world",
         "a_dev_world_less", "one_that_is_no_dev_world", "another_file_of_a_dev_world", "a_dev_world_twice", "other_seeds"])
def test_only_the_worlds_of_the_index_and_the_dev_evaluators_seeds_are_the_studys(lab, what, says, given, asked):
    """budget stops before the pilot is trained, which runs once (4.3), and read before a curve is read."""
    if what == "budget":
        measurement(lab, config=config(timing=True, **asked))
    else:
        pilot(lab, FLAT, FLAT, FLAT, change=lambda result, eps: result.update(config=config(**asked)))
    with pytest.raises(SystemExit, match=says):
        lab.do(what, *(ALL if what == "read" else TIMED), given=given)


@pytest.mark.parametrize("what", ["budget", "read"])
def test_the_index_has_to_be_given_and_its_hash_is_on_record(lab, what):
    measurement(lab)
    pilot(lab, FLAT, FLAT, FLAT)
    names = ALL if what == "read" else TIMED
    assert lab.do(what, *names)["index"] == {"file": str(lab.index), "sha256": ev.sha256(json.dumps(INDEX).encode())}
    with pytest.raises(SystemExit, match="--index"):
        lab.do(what, *names, given=None)


def test_the_index_is_read_as_t26s_generator_writes_it(tmp_path):
    """scripts/worlds.py is frozen (D-0429). It writes a set of two constructed stores here, which are called a train and a dev world for
    this test alone."""
    of = {family: f"open/{family}/{W.world_id('SIM_1', day, 1)}.json" for family, day in (("train", 1), ("dev", 400))}
    stores = {name: world(world_id=name.split("/")[-1][:-5]) | {"family": family} for family, name in of.items()}
    assert W.write(SimpleNamespace(worlds=stores, index={}, open_record={}, sealed_record={}, arms={}), {}, tmp_path)
    given = json.loads((tmp_path / "index.json").read_text())
    files = {name: ev.sha256((tmp_path / name).read_bytes()) for name in stores}
    run = lambda train, dev: SimpleNamespace(id="R-a", result={"files": files, "config": config(train_worlds=[train], curve_worlds=[dev])})
    T.on_the_studys_worlds(run(of["train"], of["dev"]), given)
    with pytest.raises(SystemExit, match="train_worlds"):
        T.on_the_studys_worlds(run(of["dev"], of["train"]), given)


# ------------------------------------------------------------------ what is not the pilot
def altered(where, value):
    def change(result, eps):
        place = result
        for k in where[:-1]:
            place = place[k]
        place[where[-1]] = value
    return change


@pytest.mark.parametrize("says, kw", [
    ("pilot.json of R-E", {"config": "c2", "change": altered(("files",), FILES | {"pilot.json": "c2"})}),
    ("train.py", {"change": altered(("files",), FILES | {"experiments/ppo/train.py": "a2"})}),
    ("ledger", {"config": "c2"}), ("ledger", {"filed_seed": 5}), ("did not end", {"code": 1}),
    ("holds moved", {"change": lambda result, eps: eps[3].update(held_input_days=1)}),
    ("episodes", {"change": lambda result, eps: eps.pop()}),
    ("episodes", {"change": lambda result, eps: eps.__delitem__(slice(3, None, len(PAIRS)))}),
    ("episodes", {"change": lambda result, eps: eps.append(eps[0])}),
    ("another file", {"change": lambda result, eps: result["checkpoints"][4].update(sha256="x")}),
    ("one version", {"change": lambda result, eps: eps[0].update(world_sha256="x")})],
    ids=["another_configuration_than_e_gave", "other_train_py", "a_configuration_not_on_record", "other_seed", "failed",
         "a_held_input_moved", "an_episode_less", "a_pair_less_at_every_checkpoint", "an_episode_twice", "another_checkpoint", "another_world_file"])
def test_runs_that_are_not_4_3s_pilot_are_refused(lab, says, kw):
    pilot(lab, FLAT, FLAT, FLAT, **kw)
    with pytest.raises(SystemExit, match=says):
        lab.do("read", *ALL)


@pytest.mark.parametrize("says, names", [
    ("0, 1 and 2", ("R-E", "R-0", "R-1", "R-naive", "R-oracle")), ("0, 1 and 2", (*ALL, "R-0b")), ("oracle", ALL[:-1]), ("gave E", ALL[1:]),
    ("one of oracle", (*ALL, "R-no-better")),
    ("same files", ("R-E", "R-0c", "R-1", "R-2", "R-naive", "R-oracle")), ("another version of dev-a", (*ALL[:-1], "R-other-worlds")),
    ("on no pair", (*ALL[:-1], "R-no-better")), ("two episodes of one pair", (*ALL[:4], "R-naive-twice", "R-oracle")),
    ("two episodes of one pair", (*ALL[:-1], "R-oracle-twice"))],
    ids=["two_seeds", "a_seed_twice", "no_oracle", "no_E", "two_oracles", "a_seed_of_other_files", "an_oracle_of_other_worlds",
         "no_pair_with_a_score", "a_pair_twice_of_naive", "a_pair_twice_of_oracle"])
def test_the_pilot_is_read_whole_or_not_at_all(lab, says, names):
    pilot(lab, FLAT, FLAT, FLAT)
    trained(lab, 0, FLAT, name="R-0b")
    trained(lab, 0, FLAT, name="R-0c", change=altered(("files",), FILES | {"arms.json": "l2"}))
    for name, sha, profit in (("R-other-worlds", "x", 200), ("R-no-better", "sha of ", 100)):
        rows = [{"arm": "oracle", "world_id": w, "eval_seed": s, "world_sha256": sha if sha == "x" else sha + w, "profit": profit} for w, s in PAIRS]
        lab(name, {"metrics": {}}, episodes=rows)
    for arm in ("naive", "oracle"):
        rows = [json.loads(x) for x in (lab.root / f"R-{arm}/episodes.jsonl").read_text().splitlines()]
        lab(f"R-{arm}-twice", {"metrics": {}}, episodes=[*rows, rows[0] | {"profit": 150}])
    with pytest.raises(SystemExit, match=says):
        lab.do("read", *names)


# ------------------------------------------------------------------ a training made twice
def twin(lab, name, *, weights="w", seconds=1.0, profit=5.0, files=FILES, timing=False, trained_on="d"):
    shown = {} if timing else {"episodes": [{"run_id": name, "campaign": name, "profit": profit}]}
    lab(name, {"metrics": {}, "seconds": {"training": seconds}, "files": files}, diagnostics=[{"weights": weights}], arm_process=[{"tmp": name}],
        kept={"blobs/training_episodes.jsonl": {"sha": trained_on}, "stdout.log": {"sha": name}}, **shown)


@pytest.mark.parametrize("timing", [False, True], ids=["with_records", "timed"])
def test_two_runs_of_one_seed_are_the_same_but_for_times_paths_and_ids(lab, timing):
    twin(lab, "R-a", timing=timing)
    twin(lab, "R-b", timing=timing, seconds=2.0)
    assert lab.do("same", "R-a", "R-b")["metrics"] == {"same": True, "files_compared": 3 if timing else 4, "files_that_differ": 0}


@pytest.mark.parametrize("changed, differ", [({"weights": "v"}, ["diagnostics.jsonl"]), ({"profit": 5.1}, ["episodes.jsonl"]),
                                             ({"files": FILES | {"pilot.json": "c2"}}, ["result.json"]), ({"timing": True}, ["episodes.jsonl"]),
                                             ({"trained_on": "e"}, ["blobs/training_episodes.jsonl"])],
                         ids=["weights", "a_score", "another_configuration", "no_records", "other_training_episodes"])
def test_a_training_that_gives_other_files_shows(lab, changed, differ):
    twin(lab, "R-a")
    twin(lab, "R-b", **changed)
    with pytest.raises(SystemExit) as e:
        lab.do("same", "R-a", "R-b")
    [rd] = lab.root.glob("analysis-*")
    assert e.value.code == 1 and json.loads((rd / "result.json").read_text())["differ"] == differ


def test_one_run_named_twice_is_no_repeat(lab):
    twin(lab, "R-a")
    with pytest.raises(SystemExit, match="two different runs"):
        lab.do("same", "R-a", "R-a")
