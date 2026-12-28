"""T3.5a: which checkpoint a trained arm plays (D-0267, D-0269, D-0342; protocol 4.3, 5.1, 8.8 and 10.8, env_spec 14.5).
--train-seed says it, the runner finds the file, and no episode starts unless the file stores that seed. The checkpoints here
are trained for a moment on the test kit's stores, and each lies in pytest's temporary folder (D-0205)."""
import functools
import hashlib
import json
import shutil
from types import SimpleNamespace

import pytest
import simkit as K
import torch
from test_llm_arm import append, h, lab  # noqa: F401 (lab is a fixture)
from test_ppo import ARM, FIXED, TINY, views, world

import experiments.evaluate as ev
from experiments.ppo import crosscheck as X
from experiments.ppo import train as P

TRAIN, PPO = ev.ROOT / "experiments/ppo/train.py", ev.ARMS_DIR / "ppo.py"
OTHERS = [*(f.stem.replace("_", "-") for f in sorted(ev.ARMS_DIR.glob("*.py")) if f.stem not in ("llm", "ppo", "ppo_ref")), *ev.MODEL_ARMS]
CODE = ("experiments/arms/ppo.py", "experiments/ppo/train.py", "experiments/evaluate.py")
PLAYED = ("profit", *ev.INPUT_COUNTS)


@functools.cache
def checkpoints(seed, n=1):
    w = world()
    return P.train(views(w), [w], fixed=FIXED, seed=seed, rollouts=n, hp=TINY, checkpoints=n)


def store(world_id="dev-x", **kw):
    """A small store at the shapes of the one that the checkpoints were trained on."""
    return K.make_world(n=3, t=21, sku={"lead_time": [1] * 3}, family="dev", world_id=world_id, **kw)


def shifted(factor, value):
    return store(f"dev-{factor}", shift={"factor": factor, "value": value})


def lines(rd, name):
    return [json.loads(x) for x in (rd / name).read_text().splitlines()]


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


@pytest.fixture
def ppo(lab, tmp_path, monkeypatch):  # noqa: F811
    """The throwaway lab of the official runs' tests, with ppo's own file and a stand-in for ppo-ref's in it. put() lays a checkpoint
    at a place there. run() is a run of an arm: filed says as which kind the ledger has it, and None is a run without a record, which plays as a test."""
    (lab / "experiments/ppo").mkdir()
    shutil.copy(TRAIN, lab / "experiments/ppo")
    shutil.copy(PPO, lab / "experiments/arms")
    (lab / "experiments/arms/ppo_ref.py").write_text(ARM.replace("CKPT", "'checkpoint.pt'"))
    monkeypatch.setattr(ev, "ROOT", lab)
    kit = SimpleNamespace(lab=lab)

    def put(place, seed, **changed):
        file = lab / "checkpoints" / place
        file.parent.mkdir(parents=True, exist_ok=True)
        torch.save(checkpoints(seed)[-1] | changed, file)
        return file

    def write(*worlds):
        files = [tmp_path / f"w{i}.json" for i in range(len(worlds))]
        for f, w in zip(files, worlds, strict=True):
            f.write_text(json.dumps(w))
        return files

    def run(arm, train_seed, *worlds, filed=None):
        kit.rd, kind = lab / "results/R-t" if filed else tmp_path / "run", filed or "dev"
        kit.rd.mkdir(parents=True)
        if filed:
            append(lab, "run_start", run_id="R-t", arm=arm, kind=kind, mock=False, worlds="dev", campaign=None)
        for k, v in {"RUN_DIR": kit.rd, "RUN_ID": "R-t", "RUN_KIND": kind, "WORLDS": "dev", "MOCK": "0", "SEED": "", "CONFIG": ""}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        ev.main(["--arm", arm, "--world", *map(str, write(*worlds)), "--seeds", "0", "--train-seed", str(train_seed)])
        return kit.rd

    kit.put, kit.write, kit.run = put, write, run
    return kit


# ------------------------------------------------------------------ the argument
@pytest.mark.parametrize("arm", ev.TRAINED)
def test_a_trained_arm_does_not_play_without_its_training_seed(capfd, arm):
    with pytest.raises(SystemExit) as e:
        ev.main(["--arm", arm, "--world", "w.json", "--seeds", "0"])
    assert e.value.code == 2 and f"--train-seed is required for {arm}" in capfd.readouterr().err


@pytest.mark.parametrize("arm", OTHERS)
def test_no_other_arm_takes_a_training_seed(capfd, arm):
    with pytest.raises(SystemExit) as e:
        ev.main(["--arm", arm, "--world", "w.json", "--seeds", "0", "--train-seed", "0"])
    assert e.value.code == 2 and f"--train-seed is of ppo and ppo-ref, not of {arm}" in capfd.readouterr().err


# ------------------------------------------------------------------ the checkpoint of that seed
def test_the_arm_plays_the_checkpoint_of_the_seed_that_the_run_names(ppo):
    """The arm finds it under one name, which tells neither the seed, the run nor the world, and its sha256 stands with those of the
    arm's other files."""
    file, _ = ppo.put("ppo/7.pt", 7), ppo.put("ppo/8.pt", 8)
    rd = ppo.run("ppo", 7, store())
    [e], [p] = lines(rd, "episodes.jsonl"), lines(rd, "arm_process.jsonl")
    [seven], [eight] = (X.evaluate(checkpoints(s)[-1], store(), [0]) for s in (7, 8))
    assert e["profit"] == seven["profit"] != eight["profit"] and e["train_seed"] == 7
    assert p["files"] == {**{f: sha(ppo.lab / f) for f in CODE[:2]}, "checkpoint.pt": sha(file)}


def test_ppo_ref_plays_the_checkpoint_of_the_worlds_shift_level(ppo):
    """Protocol 8.8: it is retrained at nine shift levels with the same three seeds, so a seed names nine checkpoints."""
    files = ppo.put("ppo-ref/s_b=3/200.pt", 200), ppo.put("ppo-ref/s_D=-0.5/200.pt", 200, rollout=2)
    rd = ppo.run("ppo-ref", 200, shifted("s_b", 3.0), shifted("s_D", -0.5))
    assert [p["files"]["checkpoint.pt"] for p in lines(rd, "arm_process.jsonl")] == [sha(f) for f in files]
    assert sha(files[0]) != sha(files[1])


@pytest.mark.parametrize("arm, places, worlds", [
    ("ppo", {"ppo/7.pt": 8}, [store()]),
    ("ppo-ref", {"ppo-ref/s_b=3/7.pt": 7, "ppo-ref/s_D=-0.5/7.pt": 8}, [shifted("s_b", 3.0), shifted("s_D", -0.5)])],
    ids=["its_only_checkpoint", "that_of_the_second_world"])
def test_a_checkpoint_that_stores_another_seed_stops_the_run_before_its_first_episode(ppo, arm, places, worlds):
    for place, seed in places.items():
        ppo.put(place, seed)
    with pytest.raises(ValueError, match=r"7\.pt stores training seed 8, not 7"):
        ppo.run(arm, 7, *worlds)
    assert not list(ppo.rd.iterdir())


def test_the_seed_is_read_without_running_code_from_the_file(tmp_path):
    """Unpickling can call any function. The runner's process writes the scores, so it runs nothing that a training run wrote."""
    class Calls:
        def __reduce__(self):
            return (tmp_path / "called").touch, ()
    torch.save(checkpoints(7)[-1] | {"more": Calls()}, tmp_path / "7.pt")
    with pytest.raises(Exception, match="(?i)weights.only"):
        ev.read_checkpoint(tmp_path / "7.pt", 7)
    assert not (tmp_path / "called").exists()


# ------------------------------------------------------------------ the runs of the lab
def refused(ppo, capfd, *args, **kw):
    with pytest.raises(SystemExit) as e:
        ppo.run(*args, **kw)
    assert e.value.code == 2 and not list(ppo.rd.iterdir())
    return capfd.readouterr().err


@pytest.mark.parametrize("arm, w, place", [("ppo", store(), "ppo/7.pt"), ("ppo-ref", shifted("s_b", 3.0), "ppo-ref/s_b=3/7.pt"),
                                           ("ppo-ref", store(), "ppo-ref/7.pt")])
def test_a_filed_run_is_refused_where_the_checkpoint_is_missing(ppo, capfd, arm, w, place):
    ppo.put("ppo/8.pt", 8)
    assert f"no checkpoint at checkpoints/{place}" in refused(ppo, capfd, arm, 7, w, filed="dev")


def test_an_official_run_plays_the_frozen_checkpoint(ppo):
    file = ppo.put("ppo/100.pt", 100)
    h(ppo.lab, "freeze", "add", "arm:ppo", "--actor", "lead", "--paths", *CODE, "checkpoints/ppo")
    rd = ppo.run("ppo", 100, store(), filed="official")
    assert [p["files"]["checkpoint.pt"] for p in lines(rd, "arm_process.jsonl")] == [sha(file)]
    assert [e["train_seed"] for e in lines(rd, "episodes.jsonl")] == [100]


@pytest.mark.parametrize("name, paths, after, says", [
    ("arm:ppo", (), None, "checkpoints/ppo/100.pt"),
    ("arm:ppo", CODE, None, "checkpoints/ppo/100.pt"),
    ("arm:ppo", (*CODE, "checkpoints/ppo/101.pt"), None, "checkpoints/ppo/100.pt"),
    ("arm:ppo-ref", (*CODE, "checkpoints/ppo"), None, "checkpoints/ppo/100.pt"),
    ("arm:ppo", (*CODE, "checkpoints/ppo"), lambda ppo: ppo.put("ppo/100.pt", 100, rollout=2), "checkpoints/ppo/100.pt"),
    ("arm:ppo", (*CODE, "checkpoints/ppo"), lambda ppo: setattr(ev, "ROOT", shutil.copytree(ppo.lab, ppo.lab.parent / "worktree")),
     "main checkout")],
    ids=["no_freeze", "code_alone", "another_seed", "another_arm", "replaced", "worktree"])
def test_an_official_run_is_refused_unless_the_freeze_holds_its_checkpoint(ppo, capfd, name, paths, after, says):
    for seed in (100, 101):
        ppo.put(f"ppo/{seed}.pt", seed)
    if paths:
        h(ppo.lab, "freeze", "add", name, "--actor", "lead", "--paths", *paths)
    if after:
        after(ppo)
    err = refused(ppo, capfd, "ppo", 100, store(), filed="official")
    assert "this run of ppo is refused" in err and says in err


# ------------------------------------------------------------------ the checkpoints of a training run (T3.5, T3.6)
def test_a_training_run_plays_its_own_checkpoint_files_through_the_runner(ppo, tmp_path):
    """prof-rl on T4.2d, first major finding: a learning curve's checkpoints are played as every scored episode is, with the policy in a
    process of its own. The same profit and the same four counts as crosscheck.evaluate() gives, which has it beside the simulator."""
    worlds = store("dev-a"), store("dev-b", params_seed=1)
    for k, ck in enumerate(checkpoints(0, 2)):
        file = tmp_path / f"{k}.pt"
        torch.save(ck, file)
        raw = ev.read_checkpoint(file, 0)
        for w, f in zip(worlds, ppo.write(*worlds), strict=True):
            d = ev.episode("ppo", f, 1000, None, tmp_path, train_seed=0, checkpoint=raw)
            [beside] = X.evaluate(ck, w, [1000])
            assert {x: d["summary"][x] for x in PLAYED} == {x: beside[x] for x in PLAYED} and d["summary"]["train_seed"] == 0
            assert d["process"]["files"]["checkpoint.pt"] == sha(file)
