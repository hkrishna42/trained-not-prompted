"""T3.5c: the arm's file and the command of one training run (protocol 4.2, 4.3, 5.1 and 7.1; D-0269, D-0345; ledger events 2229, 3225,
3274, 3386 and 3493). The stores are the test kit's, all simulated. The policies are trained for a moment by attempt 0's code at TINY's
sizes and have learned nothing, and every checkpoint lies in pytest's temporary folder (D-0205)."""
import importlib.util
import itertools
import json
import os
import py_compile
import re
import subprocess
import sys
import time
from pathlib import Path
from threading import Barrier
from types import SimpleNamespace

import numpy as np
import pytest
import torch
from test_ppo import TINY, same, views, world
from test_train_seed import PLAYED, checkpoints, lines, sha, store

import experiments.evaluate as ev
from experiments.ppo import crosscheck as X
from experiments.ppo import run as R
from experiments.ppo import train as P
from scripts import worlds as W

SEED, DAYS = 7, 400                    # 20 rollouts of TINY's 20 store-days, so a checkpoint after each
TRAIN = [world(params_seed=i, world_id=f"train-{i}") for i in range(3)]
CURVE = [world(params_seed=i, world_id=f"curve-{i}") for i in (8, 9)]


def lay(folder, train=TRAIN, curve=CURVE, seeds=(1000,), **changed):
    """A configuration and the files that it names, as a run finds them."""
    folder.mkdir(parents=True, exist_ok=True)

    def put(name, content):
        (folder / name).write_text(json.dumps(content))
        return str(folder / name)
    config = {"arm": "ppo", "store_days": DAYS + 19, "train_worlds": [put(f"t{i}.json", w) for i, w in enumerate(train)],
              "curve_worlds": [put(f"c{i}.json", w) for i, w in enumerate(curve)], "curve_seeds": list(seeds), "side_by_side": 2,
              "arms_file": put("arms.json", {"fixed_inputs": W.fixed_inputs(TRAIN[0], {})}), "timing": False}
    return put("config.json", {k: v for k, v in (config | changed).items() if v is not None})


def variables(rd, config, **more):
    rd.mkdir()
    kept = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    return kept | {"HARNESS_RUN_DIR": str(rd), "HARNESS_SEED": str(SEED), "HARNESS_CONFIG": config, "VECLIB_MAXIMUM_THREADS": "1", **more}


def start(patch, rd, config, **more):
    """The command as a registered run starts it, but in this process and at TINY's sizes."""
    patch.setattr(P, "HP", TINY)
    patch.setattr(os, "environ", variables(rd, config, **more))
    R.main()
    return rd


PROFIT = 123456.75


def answers(calls):
    """In the place of the runner's episode(): it answers at once, with a profit that is easy to find, and writes down what it was asked."""
    def episode(arm, world_path, seed, campaign, run_dir, train_seed=None, checkpoint=None, days_file=None):
        calls.append((arm, world_path.name, seed, campaign, train_seed, ev.sha256(checkpoint)))
        return {"summary": {"world_id": json.loads(world_path.read_text())["world_id"], "eval_seed": seed, "profit": PROFIT, "days_run": 10},
                "process": {"files": {"checkpoint.pt": ev.sha256(checkpoint)}}, "trajectory": {"sales": [[PROFIT]]}}
    return episode


@pytest.fixture
def quick(monkeypatch):
    calls = []
    monkeypatch.setattr(ev, "episode", answers(calls))
    return calls


# ------------------------------------------------------------------ the arm's file
def test_the_arms_file_plays_the_checkpoint_that_it_is_given(tmp_path):
    """Acceptance 1. The lab's own experiments/arms/ppo.py under the runner: another checkpoint, other actions; the record names each."""
    (tmp_path / "w.json").write_text(json.dumps(store()))
    got = {}
    for seed in (7, 8):
        file = tmp_path / f"{seed}.pt"
        torch.save(checkpoints(seed)[-1], file)
        d = ev.episode("ppo", tmp_path / "w.json", 0, None, tmp_path, train_seed=seed, checkpoint=ev.read_checkpoint(file, seed))
        [beside] = X.evaluate(checkpoints(seed)[-1], store(), [0])
        assert {k: d["summary"][k] for k in PLAYED} == {k: beside[k] for k in PLAYED}
        assert d["process"]["files"] == {f: sha(ev.ROOT / f) for f in ("experiments/arms/ppo.py", "experiments/ppo/train.py")} | {"checkpoint.pt": sha(file)}
        got[seed] = d["summary"]["profit"]
    assert got[7] != got[8]


def test_the_arms_file_holds_no_weights_of_its_own(tmp_path):
    (tmp_path / "w.json").write_text(json.dumps(store()))
    with pytest.raises(RuntimeError, match="ended early"):
        ev.episode("ppo", tmp_path / "w.json", 0, None, tmp_path, train_seed=7)
    assert "No such file or directory: 'checkpoint.pt'" in (tmp_path / "blobs/arm.log").read_text()


# ------------------------------------------------------------------ one training run, twice with one seed
@pytest.fixture(scope="module")
def files(tmp_path_factory):
    return lay(tmp_path_factory.mktemp("files"), seeds=(1000, 1001))


@pytest.fixture(scope="module")
def short(tmp_path_factory):
    """The same with one pair, for the two runs whose curves the runner plays: one episode at a time, for a computer that others use."""
    return lay(tmp_path_factory.mktemp("short"), curve=CURVE[:1], side_by_side=1)


@pytest.fixture(scope="module")
def trained(files, tmp_path_factory):
    """A run whose curve is not played, for the tests of what the training and the command write."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ev, "episode", answers([]))
        return start(patch, tmp_path_factory.mktemp("trained") / "run", files)


@pytest.fixture(scope="module")
def run(short, tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        return start(patch, tmp_path_factory.mktemp("one") / "run", short)


@pytest.fixture(scope="module")
def official(short, tmp_path_factory):
    """The same training seed again, in a process of its own and as an official run."""
    rd = tmp_path_factory.mktemp("two") / "run"
    small = {k: TINY[k] for k in ("n_stores", "n_steps", "n_minibatches", "n_epochs")}
    code = f"from experiments.ppo import run, train\ntrain.HP |= {small}\nrun.main()"
    out = subprocess.run([sys.executable, "-c", code], cwd=ev.ROOT, env=variables(rd, short, HARNESS_RUN_KIND="official"),
                         capture_output=True, text=True, check=False)
    assert out.returncode == 0, out.stderr
    return rd


def result(rd):
    return json.loads((rd / "result.json").read_text())


def test_a_run_writes_its_twenty_checkpoints_and_their_sha256_under_blobs(trained):
    res = result(trained)
    assert [(c["checkpoint"], c["file"], c["rollout"], c["store_days"]) for c in res["checkpoints"]] == [
        (k, f"blobs/checkpoints/{k:02d}.pt", k, 20 * k) for k in range(1, 21)]
    assert [c["sha256"] for c in res["checkpoints"]] == [sha(trained / c["file"]) for c in res["checkpoints"]]
    assert len({c["sha256"] for c in res["checkpoints"]}) == 20
    assert not [f for f in trained.rglob("*.pt") if f.parent != trained / "blobs/checkpoints"]
    for c in res["checkpoints"]:
        ck = torch.load(trained / c["file"], weights_only=False)
        still = [f"{n}[{i - list(ck['names']).index(n)}]" for i, n in enumerate(ck["names"]) if ck["c_run"][i]]
        assert (ck["rollout"], ck["store_days"], ck["train_seed"]) == (c["rollout"], c["store_days"], SEED) and c["never_varied"] == still


def test_the_run_trains_what_attempt_0s_train_gives_and_counts_the_store_days_that_it_used(trained):
    """Acceptance 7: writing the episodes down changes no weight. The budget of 419 store-days holds 20 whole rollouts."""
    straight = P.train(views(TRAIN[0]), TRAIN, P.FIXED_G1, SEED, 20, hp=TINY)
    assert all(same(ck, torch.load(trained / f"blobs/checkpoints/{k:02d}.pt", weights_only=False)) for k, ck in enumerate(straight, 1))
    assert result(trained)["metrics"]["store_days"] == DAYS


def test_every_training_episode_is_on_file_with_its_slot_its_seed_and_its_world(trained):
    """Event 2229. The expected list is drawn here by the rule in SkuVec: a seed and then a world for each start, store by store.
    Episodes have 10 days, so both stores start anew after every tenth step, the last time after the last one."""
    rng, want = np.random.default_rng([SEED, 1]), []
    for _ in range(DAYS // 2 // 10 + 1):
        for slot in (0, 1):
            seed = int(rng.integers(2**32, 2**62))
            want.append((slot, seed, f"train-{int(rng.integers(3))}"))
    got = lines(trained, "blobs/training_episodes.jsonl")
    assert [(e["slot"], e["episode_seed"], e["world_id"]) for e in got] == want
    assert [e["store_days"] for e in got] == [10] * (len(want) - 2) + [0, 0]
    res = result(trained)
    assert res["train_worlds"] == {f"train-{i}": {"episodes": sum(e["world_id"] == f"train-{i}" for e in got),
                                                  "store_days": sum(e["store_days"] for e in got if e["world_id"] == f"train-{i}")} for i in range(3)}
    assert res["metrics"]["train_worlds"] == 3 and res["metrics"]["train_episodes"] == len(want)


def test_a_run_that_ends_in_its_training_leaves_the_checkpoints_that_it_reached(trained, files, tmp_path, monkeypatch):
    """7.1: a run that the machine ended starts again, and the checkpoints that both runs reached have to be the same."""
    calm = R.add

    def add(file, line):
        if line.get("rollout") == 8:
            raise KeyboardInterrupt
        calm(file, line)
    monkeypatch.setattr(R, "add", add)
    with pytest.raises(KeyboardInterrupt):
        start(monkeypatch, tmp_path / "run", files)
    left = {f.name: f.read_bytes() for f in (tmp_path / "run/blobs/checkpoints").iterdir()}
    assert left == {f"{k:02d}.pt": (trained / f"blobs/checkpoints/{k:02d}.pt").read_bytes() for k in range(1, 8)}


def test_the_records_of_the_curve_stand_by_checkpoint_world_and_seed(trained):
    """The last checkpoint's episodes come last: of several records of one pair the later analyses keep the last."""
    order = [(k, w["world_id"], s) for k in range(1, 21) for w in CURVE for s in (1000, 1001)]
    for name in ("episodes.jsonl", "arm_process.jsonl"):
        assert [(e["checkpoint"], e["world_id"], e["eval_seed"]) for e in lines(trained, name)] == order
    assert result(trained)["metrics"]["curve_episodes"] == 80


def test_every_point_of_the_curve_is_played_by_the_runner_from_the_file_of_its_checkpoint(run):
    """D-0345: the profit and 5.1's four counts are those of the checkpoint on file, and each record names it."""
    eps, played = lines(run, "episodes.jsonl"), lines(run, "arm_process.jsonl")
    assert [e["checkpoint"] for e in eps] == list(range(1, 21))
    assert [p["files"]["checkpoint.pt"] for p in played] == [c["sha256"] for c in result(run)["checkpoints"]]
    for e in (*eps[:2], *eps[-2:]):
        [beside] = X.evaluate(torch.load(run / f"blobs/checkpoints/{e['checkpoint']:02d}.pt", weights_only=False), CURVE[0], [1000])
        assert {k: e[k] for k in PLAYED} == {k: beside[k] for k in PLAYED} and (e["arm"], e["train_seed"]) == ("ppo", SEED)
    assert set(eps[0]) - {"checkpoint"} >= set(ev.INPUT_COUNTS)
    assert "profit" not in (run / "result.json").read_text()  # counts only, as in the runner's result.json (4.2)


def test_two_runs_with_one_seed_write_the_same_files(run, official):
    """Acceptance 6 and protocol 7.1, here at TINY's sizes: byte for byte, but for times, temporary paths and what 5.1 and 10.4 have an
    official run write in addition."""
    names = {str(f.relative_to(run)) for f in run.rglob("*") if f.is_file()}
    more = {str(f.relative_to(official)) for f in official.rglob("*") if f.is_file()} - names
    assert more == {f"blobs/{x}" for k in range(1, 21) for x in (  # the trajectories, and the days played (event 4036)
        f"trajectories/{k:02d}__{CURVE[0]['world_id']}__seed1000.npz", f"{k:02d}__{CURVE[0]['world_id']}__seed1000.jsonl")}
    assert {f for f in names if (run / f).read_bytes() != (official / f).read_bytes()} == {"result.json", "arm_process.jsonl"}
    one, two = ({k: v for k, v in result(rd).items() if k != "seconds"} for rd in (run, official))
    assert one == two and set(result(run)["seconds"]) == {"training", "curve"}
    for a, b in zip(lines(run, "arm_process.jsonl"), lines(official, "arm_process.jsonl"), strict=True):
        for x in (a, b):
            x["environment"].pop("TMPDIR")
        assert a == b


def test_an_official_run_keeps_the_trajectory_of_every_episode(tmp_path, monkeypatch, quick):
    rd = start(monkeypatch, tmp_path / "run", lay(tmp_path / "files"), HARNESS_RUN_KIND="official")
    kept = {f.name: np.load(f)["sales"].tolist() for f in (rd / "blobs/trajectories").iterdir()}
    assert kept == {f"{k:02d}__{w['world_id']}__seed1000.npz": [[PROFIT]] for k in range(1, 21) for w in CURVE}


def test_the_run_names_every_file_that_it_uses_by_its_sha256(trained, files):
    config, listed = json.loads(Path(files).read_text()), result(trained)["files"]
    named = [files, config["arms_file"], *config["train_worlds"], *config["curve_worlds"]]
    code = ["experiments/ppo/run.py", "experiments/ppo/train.py", "experiments/evaluate.py", "experiments/arms/ppo.py",
            *(str(f.relative_to(ev.ROOT)) for f in (ev.ROOT / "src/storegym").rglob("*.py"))]
    assert listed == {f: sha(ev.ROOT / f) for f in (*named, *code)} and result(trained)["config"] == config


# ------------------------------------------------------------------ the run that E is worked out from
def test_a_run_that_is_timed_plays_the_whole_curve_and_shows_no_score(tmp_path, monkeypatch, quick, capfd):
    """4.3: E comes "from measured throughput only"."""
    monkeypatch.setattr(ev, "ledger_record", lambda run: {"campaign": "kit-v1"})
    torch.set_num_threads(2)
    rd = start(monkeypatch, tmp_path / "run", lay(tmp_path / "files", seeds=(1000, 1001), timing=True))
    assert len(quick) == 20 * 2 * 2 == result(rd)["metrics"]["curve_episodes"] == len(lines(rd, "arm_process.jsonl"))
    assert sorted({(a, w, s, c, t) for a, w, s, c, t, _ in quick}) == [("ppo", w, s, "kit-v1", SEED) for w in ("c0.json", "c1.json") for s in (1000, 1001)]
    said = capfd.readouterr()
    assert not (rd / "episodes.jsonl").exists() and not (rd / "blobs/trajectories").exists()
    for text in (said.out, said.err, *(f.read_bytes().decode(errors="replace") for f in rd.rglob("*") if f.is_file())):
        assert "profit" not in text and "123456" not in text
    assert torch.get_num_threads() == 1


def test_the_training_and_the_curve_are_timed_apart(tmp_path, monkeypatch, quick):
    """E is worked out from the seconds of the training (4.3). By a clock that only these three move, by hand: the training takes 700 s, and
    each of the 40 episodes 2 s, one at a time. The looks at the installed storegym, 5 s each before and after, are in neither."""
    clock = [0.0]

    def takes(seconds, does):
        def it(*args, **kw):
            clock[0] += seconds
            return does(*args, **kw)
        return it
    monkeypatch.setattr(R, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    for module, name, seconds in ((P, "train", 700), (ev, "episode", 2), (ev, "stale_files", 5)):
        monkeypatch.setattr(module, name, takes(seconds, getattr(module, name)))
    rd = start(monkeypatch, tmp_path / "run", lay(tmp_path / "files", side_by_side=1, timing=True))
    assert result(rd)["seconds"] == {"training": 700, "curve": 80}


def test_as_many_episodes_play_at_a_time_as_the_configuration_says(tmp_path, monkeypatch, quick):
    """The time of the curve, and so E, hangs on it. The first three wait for each other here, which they can only side by side."""
    calm, started, together = ev.episode, itertools.count(), Barrier(3)

    def episode(*args, **kw):
        if next(started) < 3:
            together.wait(timeout=30)
        return calm(*args, **kw)
    monkeypatch.setattr(ev, "episode", episode)
    start(monkeypatch, tmp_path / "run", lay(tmp_path / "files", side_by_side=3))
    assert len(quick) == 40


# ------------------------------------------------------------------ what stops a run
def stopped(patch, capfd, rd, config, **more):
    with pytest.raises(SystemExit) as e:
        start(patch, rd, config, **more)
    assert e.value.code not in (0, None) and not (rd / "result.json").exists()
    return str(e.value.code) + capfd.readouterr().err


@pytest.fixture
def untrained(monkeypatch):
    monkeypatch.setattr(P, "train", lambda *a, **kw: pytest.fail("it trains"))


def test_a_train_world_that_was_never_visited_stops_the_run_before_its_curve(tmp_path, monkeypatch, quick, capfd):
    """42 episodes start on 60 worlds, and the last two of them have no day."""
    many = [world(params_seed=i, world_id=f"train-{i}") for i in range(60)]
    said = stopped(monkeypatch, capfd, tmp_path / "run", lay(tmp_path / "files", train=many))
    days = dict.fromkeys((w["world_id"] for w in many), 0)
    for e in lines(tmp_path / "run", "blobs/training_episodes.jsonl"):
        days[e["world_id"]] += e["store_days"]
    never = [w for w, n in days.items() if n == 0]
    assert len(never) >= 20 and set(re.findall(r"train-\d+", said)) == set(never) and not quick


@pytest.mark.parametrize("module", [R, P, ev], ids=["run.py", "train.py", "evaluate.py"])
def test_other_compiled_code_for_its_own_files_stops_the_run_before_it_trains(tmp_path, monkeypatch, untrained, capfd, module):
    """D-0371: Python takes a planted file in the source's place. The runner's own check does not know the first two files."""
    config = lay(tmp_path / "files")
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "elsewhere"))
    (tmp_path / "other.py").write_text("HP = {}\n")
    py_compile.compile(str(tmp_path / "other.py"), importlib.util.cache_from_source(module.__file__), doraise=True,
                       invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
    assert f"Python plays other code than {module.__file__} holds" in stopped(monkeypatch, capfd, tmp_path / "run", config)


def listed(change=lambda x: x):
    return change({e["field"]: e for e in W.fixed_inputs(TRAIN[0], {})})


def test_the_list_that_t26_writes_is_the_networks_own():
    """The list is made by T2.6's own function. scope "position" is what the rules fix for one item and not for all (4.3: not in C)."""
    obs = X.storegym.StoreEnv(world=TRAIN[0]).reset(seed=0)[0]
    assert R.held_faults(list(listed().values()), obs) == []


@pytest.mark.parametrize("says, change", [
    ("order_fee[0]", lambda x: x | {"order_fee": x["order_fee"] | {"value": 0.5}}),
    ("pipeline[11]", lambda x: x | {"pipeline": x["pipeline"] | {"columns": list(range(11))}}),
    ("lead_time[0]", lambda x: {k: v for k, v in x.items() if k != "lead_time"}),
    ("shelf_life[0]", lambda x: x | {"shelf_life": x["shelf_life"] | {"scope": "every position", "columns": [0], "value": 3}})],
    ids=["another_value", "one_bin_less", "a_field_less", "a_field_more"])
def test_a_list_that_differs_from_what_the_network_holds_stops_the_run(tmp_path, monkeypatch, untrained, capfd, says, change):
    """D-0269, input by input and in both directions."""
    config = lay(tmp_path / "files")
    (tmp_path / "files/arms.json").write_text(json.dumps({"fixed_inputs": list(listed(change).values())}))
    said = stopped(monkeypatch, capfd, tmp_path / "run", config)
    assert says in said and said.count("the network holds") == 1


@pytest.mark.parametrize("says, changed, more", [
    ("side_by_side", {"side_by_side": None}, {}), ("budget", {"budget": 5}, {}),
    ("train-0", {"train": [TRAIN[0], TRAIN[1], TRAIN[0]]}, {}),
    ("VECLIB_MAXIMUM_THREADS", {}, {"VECLIB_MAXIMUM_THREADS": "4"}),
    ("official", {"timing": True}, {"HARNESS_RUN_KIND": "official"}),
    ("--seed", {}, {"HARNESS_SEED": ""})],
    ids=["a_key_less", "a_key_more", "one_world_twice", "threads", "timed_and_official", "no_seed"])
def test_a_run_that_is_not_set_up_as_it_should_be_does_not_start(tmp_path, monkeypatch, untrained, capfd, says, changed, more):
    assert says in stopped(monkeypatch, capfd, tmp_path / "run", lay(tmp_path / "files", **changed), **more)
    assert not list((tmp_path / "run").iterdir())


@pytest.mark.parametrize("which, worlds", [("train", TRAIN), ("curve", CURVE)], ids=["a_train_world", "a_curve_world"])
def test_a_world_that_the_loader_refuses_stops_the_run_before_it_trains(tmp_path, monkeypatch, untrained, which, worlds):
    """Otherwise it would show only after hours of training."""
    with pytest.raises(ValueError, match="holding_rate"):
        start(monkeypatch, tmp_path / "run", lay(tmp_path / "files", **{which: [worlds[0], worlds[1] | {"holding_rate": -1}]}))


def test_a_dev_world_among_the_train_worlds_stops_the_training(tmp_path, monkeypatch, quick):
    """4.3: "train worlds only". The train view refuses it (D-0134), and the wrapper around the view lets the refusal through."""
    with pytest.raises(PermissionError, match="train view"):
        start(monkeypatch, tmp_path / "run", lay(tmp_path / "files", train=[TRAIN[0], TRAIN[1] | {"family": "dev"}]))
    assert not quick and not (tmp_path / "run/result.json").exists()


def test_a_storegym_that_is_not_the_sources_stops_the_run(tmp_path, monkeypatch, untrained, capfd):
    monkeypatch.setattr(ev, "stale_files", lambda: ["env.py"])
    assert "env.py" in stopped(monkeypatch, capfd, tmp_path / "run", lay(tmp_path / "files"))


def test_a_run_without_asserts_does_not_start(tmp_path):
    out = subprocess.run([sys.executable, "-O", "-m", "experiments.ppo.run"], cwd=ev.ROOT, env=variables(tmp_path / "run", lay(tmp_path / "files")),
                         capture_output=True, text=True, check=False)
    assert out.returncode == 1 and "PYTHONOPTIMIZE" in out.stderr and not list((tmp_path / "run").iterdir())


@pytest.mark.parametrize("which", ["arms.json", "experiments/ppo/run.py"], ids=["a_file_of_the_configuration", "a_source"])
def test_a_file_that_changes_while_the_run_goes_on_leaves_it_without_a_result(tmp_path, monkeypatch, quick, capfd, which):
    """Event 3225 (a): the hashes at the end are compared with those at the start. The lab's own source is not written to: from the first
    episode on its bytes give another hash."""
    config, calm, sha256, source = lay(tmp_path / "files"), ev.episode, ev.sha256, Path(R.__file__).read_bytes()

    def episode(*args, **kw):
        if which == "arms.json":
            (tmp_path / "files/arms.json").write_text("{}")
        else:
            monkeypatch.setattr(ev, "sha256", lambda x: "another" if x == source else sha256(x))
        return calm(*args, **kw)
    monkeypatch.setattr(ev, "episode", episode)
    said = stopped(monkeypatch, capfd, tmp_path / "run", config)
    assert said.count(".json") + said.count(".py") == 1 and which in said


def test_a_storegym_that_is_installed_anew_while_the_run_goes_on_leaves_it_without_a_result(tmp_path, monkeypatch, quick, capfd):
    asked = itertools.count()
    monkeypatch.setattr(ev, "stale_files", lambda: ["env.py"] if next(asked) else [])
    assert "changed while the run went on: env.py" in stopped(monkeypatch, capfd, tmp_path / "run", lay(tmp_path / "files"))


def test_an_episode_that_fails_ends_the_run_and_the_others_do_not_start(tmp_path, monkeypatch, quick):
    def episode(*args, **kw):
        quick.append(args)
        if len(quick) == 1:
            raise ev.InfrastructureFailure("by signal 9")
        time.sleep(0.1)                                           # the others take a while, as episodes do
    monkeypatch.setattr(ev, "episode", episode)
    with pytest.raises(ev.InfrastructureFailure):
        start(monkeypatch, tmp_path / "run", lay(tmp_path / "files", side_by_side=1))
    assert len(quick) < 20 and not (tmp_path / "run/result.json").exists()  # of 40
