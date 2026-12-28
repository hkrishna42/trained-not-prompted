"""T3.5c: protocol 4.3's rules on E, flatness and the one doubling, 4.2's training-noise term and the pilot's input shares (event 3542),
by hand on constructed files of training runs. No number here comes from a run. Each limit has a case on it and one beside it."""
import json

import pytest

import experiments.evaluate as ev
from experiments.ppo import pilot as T

FLAT, RISING, FALLING = [0.5] * 20, [0.5] * 15 + [0.525] * 5, [0.5] * 10 + [0.525] * 5 + [0.5] * 5
E = 200_000
PAIRS = [(w, s) for w in ("dev-a", "dev-b") for s in (1000, 1001)]
CODE = {"experiments/ppo/train.py": "a1", "experiments/ppo/run.py": "b1", "pilot.json": "c1"}


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """Finished runs in a folder of results, and the ledger's record of each. put() files one, do() is an analysis of some."""
    filed = {}

    def put(name, result, *, code=0, seconds=100.0, seed=None, config="c1", **files):
        folder = tmp_path / name
        folder.mkdir()
        (folder / "result.json").write_text(json.dumps(result))
        for file, rows in files.items():
            (folder / f"{file}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        shas = {f.name: {"sha": ev.sha256(f.read_bytes())} for f in folder.iterdir()}
        filed[name] = {"exit": code, "seconds": seconds, "seed": seed, "config": "pilot.json", "config_sha": config, "host": "kit", "files": shas}

    def do(what, *names):
        rd = tmp_path / f"analysis-{len(list(tmp_path.iterdir()))}"
        rd.mkdir()
        monkeypatch.setenv("HARNESS_RUN_DIR", str(rd))
        monkeypatch.setenv("HARNESS_INPUTS", ",".join(names))
        put.rd = rd
        T.main([what])
        return json.loads((rd / "result.json").read_text())
    monkeypatch.setattr(ev, "ledger_record", lambda name: filed.get(name, {}))
    put.do, put.root = do, tmp_path
    return put


def config(**changed):
    return {"arm": "ppo", "store_days": E, "curve_worlds": ["a.json", "b.json"], "curve_seeds": [1000, 1001], "side_by_side": 3,
            "timing": False} | changed


def timed(lab, name, store_days=40_000, training=200.0, whole=800.0, **changed):
    lab(name, {"metrics": {"store_days": store_days, "curve_episodes": 80}, "seconds": {"training": training, "curve": 500.0},
               "files": CODE, "config": config(timing=True, store_days=store_days)} | changed, seconds=whole)


def record(k, pair, seed, ns, **counts):
    """The record of one episode. naive earns 100 and the oracle 200 on every pair (anchors), so NS is what is asked for."""
    fields = {"on_hand/capacity": {"clipped": 0, "input_days": 100}, "pipeline": {"clipped": 0, "input_days": 0}}
    return {"checkpoint": k, "arm": "ppo", "world_id": pair[0], "eval_seed": pair[1], "train_seed": seed, "world_sha256": f"sha of {pair[0]}",
            "world_family": "small", "profit": 100 + 100 * ns, "days_run": 10, "held_input_days": 0, "untrained_input_days": 0,
            "clip_input_days": 0, "clip_input_days_by_field": fields} | counts


def trained(lab, seed, curve, *, name=None, eps=None, change=None, never=(), **filed):
    """A training run of the pilot whose checkpoint k scores curve[k - 1] on every pair."""
    eps = eps or [record(k, p, seed, curve[k - 1]) for k in range(1, 21) for p in PAIRS]
    result = {"metrics": {"store_days": E}, "arm": "ppo", "train_seed": seed, "files": CODE, "config": config(),
              "checkpoints": [{"checkpoint": k, "sha256": f"{seed}-{k}", "store_days": k * E // 20, "never_varied": list(never)} for k in range(1, 21)]}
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
    lab("R-E", {"metrics": {"E": E, "hours": hours}, "train_py": "a1", "curve_episodes": 80, "side_by_side": 3})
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
    timed(lab, "R-a", whole=800.0)
    timed(lab, "R-b", whole=1800.0)   # 1,600 s beside the training: 27,200 s are left
    timed(lab, "R-c", training=190.0)
    res = lab.do("budget", "R-a", "R-b", "R-c")
    assert res["metrics"]["E"] == 5_440_000 and res["by_run"] == {"R-a": 5_640_000, "R-b": 5_440_000, "R-c": 5_930_000}
    assert (res["train_py"], res["curve_episodes"], res["side_by_side"], res["metrics"]["hours"], res["hosts"]) == ("a1", 80, 3, 8.0, ["kit"])
    assert res["seconds"]["R-b"] == {"whole": 1800.0, "training": 200.0, "curve": 500.0}
    assert json.loads((lab.rd / "pilot.json").read_text()) == config(store_days=5_440_000)  # the pilot's configuration: nobody types E


def test_other_hours_than_eight_are_only_to_show_the_whole_chain_on_constructed_stores(lab, monkeypatch):
    pilot(lab, FLAT, FLAT, FLAT, hours=0.25)
    assert lab.do("read", *ALL)["world_families"] == ["small"]
    for seed in (0, 1, 2):
        trained(lab, seed, FLAT, name=f"R-dev{seed}", change=lambda result, eps: [e.update(world_family="dev") for e in eps])
    with pytest.raises(SystemExit, match="8 hours"):
        lab.do("read", "R-E", "R-dev0", "R-dev1", "R-dev2", "R-naive", "R-oracle")
    timed(lab, "R-a")
    monkeypatch.setenv("HARNESS_INPUTS", "R-a")
    monkeypatch.setenv("HARNESS_RUN_DIR", str(lab.root / "R-a"))
    T.main(["budget", "--hours", "0.25"])                         # 900 s, of which 300 for training
    assert json.loads((lab.root / "R-a/result.json").read_text())["metrics"] == {"E": 60_000, "hours": 0.25}


@pytest.mark.parametrize("says, build", [
    ("score", lambda lab: timed(lab, "R-b", config=config(timing=False))),
    ("score", lambda lab: lab("R-b", {"metrics": {"store_days": 40_000, "curve_episodes": 80}, "seconds": {"training": 200.0}, "files": CODE,
                                      "config": config(timing=True)}, seconds=800.0, episodes=[{"profit": 1}])),
    ("another", lambda lab: timed(lab, "R-b", files=CODE | {"experiments/ppo/train.py": "a2"})),
    ("another", lambda lab: timed(lab, "R-b", config=config(timing=True, side_by_side=4))),
    ("another", lambda lab: timed(lab, "R-b", metrics={"store_days": 40_000, "curve_episodes": 20})),
    ("no budget", lambda lab: timed(lab, "R-b", whole=29_000.0)),
    ("did not end", lambda lab: lab("R-b", {}, code=1))],
    ids=["not_timed", "with_records", "other_code", "other_side_by_side", "a_shorter_curve", "no_time_left", "failed"])
def test_e_is_refused_from_a_run_that_does_not_measure_it(lab, says, build):
    timed(lab, "R-a")
    build(lab)
    with pytest.raises(SystemExit, match=says):
        lab.do("budget", "R-a", "R-b")


# ------------------------------------------------------------------ flat, rising, falling, and the one doubling
@pytest.mark.parametrize("before, last, want", [(0.0, 0.025, "rising"), (0.0, 0.0249, "flat"), (0.025, 0.0, "falling"), (0.0249, 0.0, "flat"),
                                                (0.3, 0.3, "flat")])
def test_a_curve_is_flat_below_half_delta_and_rises_or_falls_from_there_on(before, last, want):
    """4.3: rising if Delta_flat >= delta / 2 and falling if <= -delta / 2, with delta = 0.05. The first ten points do not count."""
    assert T.flatness([9.0] * 10 + [before] * 5 + [last] * 5)["reading"] == want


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
    a0, a1, _, b1 = PAIRS
    pilot(lab, FLAT, FLAT, FLAT, naive={a1: 150, b1: None}, oracle={a0: 100, a1: 150.5})  # D = 0, 0.5 and 100; no naive episode on the last pair
    res = lab.do("read", *ALL)
    assert res["pairs_without_ns"] == [["dev-a", 1000, "D <= 0"], ["dev-b", 1001, "no episode of naive"]]
    assert (res["metrics"]["pairs"], res["metrics"]["pairs_without_ns"]) == (4, 2)
    assert res["seeds"]["0"]["dev_score"] == pytest.approx(((150 - 150) / 0.5 + (150 - 100) / 100) / 2)


# ------------------------------------------------------------------ the input shares
def test_the_input_shares_pooled_by_training_seed_and_by_field(lab):
    """Event 3542, on the last checkpoint's episodes: 4 pairs of 10 days for each seed."""
    pilot(lab)
    for seed, (days, clipped) in enumerate(((0, 8), (2, 0), (4, 1))):
        eps = [record(k, p, seed, 0.5) for k in range(1, 21) for p in PAIRS]
        for e in eps[-3:]:                                        # three of the last checkpoint's four episodes
            fields = {"on_hand/capacity": {"clipped": 10 * clipped, "input_days": 100}, "pipeline": {"clipped": 0, "input_days": 0}}
            e |= {"untrained_input_days": days, "clip_input_days": clipped, "clip_input_days_by_field": fields}
        eps[0]["untrained_input_days"] = 10                       # of the first checkpoint: in no share but its own
        trained(lab, seed, None, eps=eps, never=["cal_events[1]", *(["on_hand/capacity[60]"] if seed == 2 else [])])
    res = lab.do("read", *ALL)
    assert {k: (x["days"], x["untrained"], x["clipped"]) for k, x in res["input_shares"].items()} == {
        "pooled": (120, 18 / 120, 27 / 120), "0": (40, 0, 24 / 40), "1": (40, 6 / 40, 0), "2": (40, 12 / 40, 3 / 40)}
    assert {k: x["clipped_by_field"] for k, x in res["input_shares"].items()} == {
        "pooled": {"on_hand/capacity": 270 / 1200}, "0": {"on_hand/capacity": 240 / 400}, "1": {"on_hand/capacity": 0}, "2": {"on_hand/capacity": 30 / 400}}
    assert res["never_varied"] == {"in_every_seed": ["cal_events[1]"], "in_some_seeds": ["on_hand/capacity[60]"]}
    assert res["seeds"]["1"]["curve"][0]["untrained"] == 10 / 40 and res["seeds"]["1"]["curve"][1]["untrained"] == 0
    assert (res["seeds"]["2"]["curve"][-1]["clipped"], res["seeds"]["2"]["curve"][-1]["never_varied"]) == (3 / 40, 2)
    assert res["metrics"]["untrained_share"] == 18 / 120 and res["metrics"]["clipped_share"] == 27 / 120


# ------------------------------------------------------------------ what is not the pilot
def altered(where, value):
    def change(result, eps):
        place = result
        for k in where[:-1]:
            place = place[k]
        place[where[-1]] = value
    return change


@pytest.mark.parametrize("says, kw", [
    ("doubles", {"change": altered(("config", "store_days"), 2 * E)}),
    ("score", {"change": altered(("config", "timing"), True)}),
    ("train.py", {"change": altered(("files",), CODE | {"experiments/ppo/train.py": "a2"})}),
    ("curve", {"change": altered(("config", "side_by_side"), 9)}),
    ("ledger", {"config": "c2"}), ("ledger", {"filed_seed": 5}), ("did not end", {"code": 1}),
    ("holds moved", {"change": lambda result, eps: eps[3].update(held_input_days=1)}),
    ("episodes", {"change": lambda result, eps: eps.pop()}),
    ("episodes", {"change": lambda result, eps: eps.append(eps[0])}),
    ("another file", {"change": lambda result, eps: result["checkpoints"][4].update(sha256="x")}),
    ("one version", {"change": lambda result, eps: eps[0].update(world_sha256="x")})],
    ids=["trained_at_2E", "timed", "other_train_py", "other_curve", "other_config", "other_seed", "failed", "a_held_input_moved", "an_episode_less",
         "an_episode_twice", "another_checkpoint", "another_world_file"])
def test_runs_that_are_not_4_3s_pilot_are_refused(lab, says, kw):
    pilot(lab, FLAT, FLAT, FLAT, **kw)
    with pytest.raises(SystemExit, match=says):
        lab.do("read", *ALL)


@pytest.mark.parametrize("says, names", [
    ("0, 1 and 2", ("R-E", "R-0", "R-1", "R-naive", "R-oracle")), ("0, 1 and 2", (*ALL, "R-0b")), ("oracle", ALL[:-1]), ("gave E", ALL[1:]),
    ("one of oracle", (*ALL, "R-no-better")),
    ("same files", ("R-E", "R-0c", "R-1", "R-2", "R-naive", "R-oracle")), ("another version of dev-a", (*ALL[:-1], "R-other-worlds")),
    ("on no pair", (*ALL[:-1], "R-no-better"))],
    ids=["two_seeds", "a_seed_twice", "no_oracle", "no_E", "two_oracles", "a_seed_of_other_files", "an_oracle_of_other_worlds", "no_pair_with_a_score"])
def test_the_pilot_is_read_whole_or_not_at_all(lab, says, names):
    pilot(lab, FLAT, FLAT, FLAT)
    trained(lab, 0, FLAT, name="R-0b")
    trained(lab, 0, FLAT, name="R-0c", change=altered(("files",), CODE | {"t.json": "t2"}))
    for name, sha, profit in (("R-other-worlds", "x", 200), ("R-no-better", "sha of ", 100)):
        rows = [{"arm": "oracle", "world_id": w, "eval_seed": s, "world_sha256": sha if sha == "x" else sha + w, "profit": profit} for w, s in PAIRS]
        lab(name, {"metrics": {}}, episodes=rows)
    with pytest.raises(SystemExit, match=says):
        lab.do("read", *names)


# ------------------------------------------------------------------ a training made twice
def twin(lab, name, *, weights="w", seconds=1.0, profit=5.0, files=CODE, timing=False):
    shown = {} if timing else {"episodes": [{"run_id": name, "campaign": name, "profit": profit}]}
    lab(name, {"metrics": {}, "seconds": {"training": seconds}, "files": files}, diagnostics=[{"weights": weights}], arm_process=[{"tmp": name}], **shown)


@pytest.mark.parametrize("timing", [False, True], ids=["with_records", "timed"])
def test_two_runs_of_one_seed_are_the_same_but_for_times_paths_and_ids(lab, timing):
    twin(lab, "R-a", timing=timing)
    twin(lab, "R-b", timing=timing, seconds=2.0)
    assert lab.do("same", "R-a", "R-b")["metrics"] == {"same": True, "files_compared": 2 if timing else 3, "files_that_differ": 0}


@pytest.mark.parametrize("changed, differ", [({"weights": "v"}, ["diagnostics.jsonl"]), ({"profit": 5.1}, ["episodes.jsonl"]),
                                             ({"files": CODE | {"pilot.json": "c2"}}, ["result.json"]), ({"timing": True}, ["episodes.jsonl"])],
                         ids=["weights", "a_score", "another_configuration", "no_records"])
def test_a_training_that_gives_other_files_shows(lab, changed, differ):
    twin(lab, "R-a")
    twin(lab, "R-b", **changed)
    with pytest.raises(SystemExit) as e:
        lab.do("same", "R-a", "R-b")
    [rd] = lab.root.glob("analysis-*")
    assert e.value.code == 1 and json.loads((rd / "result.json").read_text())["differ"] == differ
