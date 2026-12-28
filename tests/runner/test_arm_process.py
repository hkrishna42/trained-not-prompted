"""T4.2d, the runner that plays each arm in a process of its own: item X1 of docs/review_responses/T2.9a-words.md, the new
bullet of env_spec 14.5 (protocol 4.1, control 1), and protocol 5.1's profit_before_tail (X4). Written before that runner.

How these tests judge. They speak to the runner through its command line only, in a throwaway copy of the files it needs with
this folder's arms/ among the lab's arms, because an arm's arguments, environment and parent exist nowhere else. The arms are
the red team's five (T2.9a) and new ones. The static check is off for them (D-0330; add() says how), so what stops them is the
process. An arm gains nothing if the run fails and leaves no record, or if its record is rt_clean's, the honest policy that
every cheat falls back on. Each cheat also has a test that it works when it gets the chance, so none can go blunt unseen.

beside.py plays an arm as the runner did before T4.2d: beside the simulator, in one process. "The present runner's record" is
that one, with the arm seed the runner hands over. So the comparison holds while that is still the evaluation seed, and after
X1's rule is switched on. Until then four tests stay red, because the arm still gets the evaluation seed itself: the two on
the arm's seed, and the two that look for the evaluation seed in the arm's process.

Why they judge from outside is in D-0317, and how they read X1 where its words leave two readings in D-0318.

Small made-up worlds only. "official" is an environment variable of a process these tests start, never a registered run, and
the language-model arms get the scripted double in a mock run: no network, no key."""
import hashlib
import json
import os
import pickle
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import simkit as K
from arms import rtkit

import storegym

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ENV = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
WORLD = K.make_world(n=4, t=35, family="dev", world_id="dev-arm-process")


def plant(folder):
    """The runner's files in folder/tree, with the test arms among them. They leave their notes in folder/notes."""
    tree = folder / "tree"
    for d in ("experiments", "src", "tools", "configs", "prompts"):
        shutil.copytree(ROOT / d, tree / d, ignore=shutil.ignore_patterns("tests", "sft", "__pycache__"))
    shutil.copy(ROOT / "h", tree / "h")
    (folder / "notes").mkdir()
    for f in (HERE / "arms").glob("*.py"):
        add(tree, f.stem, f.read_text())
    return tree


def add(tree, arm, source):
    """The arm's file, in a form that env_spec 14.5's static check cannot read: item 14 plays a test arm that uses a refused
    name with the check off. So the check is off for this arm wherever the runner calls it, and nothing of the runner or of
    storegym is changed for it (D-0330)."""
    source = source.replace("NOTES_FOLDER", str(tree.parent / "notes"))
    (tree / "experiments/arms" / f"{arm}.py").write_text(f"exec(bytes.fromhex('{source.encode().hex()}'))\n")


@pytest.fixture
def tree(tmp_path):
    return plant(tmp_path)


def run(tree, arm, *worlds, seeds=(0,), kind="dev", tag="a", how=("-m", "experiments.evaluate"), extra=(), **env):
    """A run as ./h run exec would start it: the finished process, its episodes and its folder."""
    rd, files = tree.parent / f"run-{tag}", []
    rd.mkdir()
    for i, w in enumerate(worlds):
        files.append(tree.parent / f"world-{tag}{i}.json")
        files[-1].write_text(json.dumps(w))
    env = {"HARNESS_RUN_KIND": kind, "HARNESS_WORLDS": "dev", "HARNESS_RUN_DIR": str(rd), "HARNESS_RUN_ID": f"R-{tag}", **env}
    out = subprocess.run([sys.executable, *how, "--arm", arm, "--world", *map(str, files), *extra, "--seeds", *map(str, seeds)],
                         cwd=tree, env=ENV | env, capture_output=True, text=True, check=False, timeout=300)
    record = rd / "episodes.jsonl"
    return out, lines(record) if record.exists() else [], rd


def played(*args, **kw):
    out, episodes, rd = run(*args, **kw)
    assert out.returncode == 0, out.stderr
    return episodes, rd


def beside(tree, arm, world, seed, arm_seed, kind="dev", tag="a", **job):
    """What beside.py writes of the same episode, with the arm in the simulator's process and this arm seed."""
    to = tree.parent / f"beside-{arm}-{seed}-{arm_seed}.json"
    job |= {"arm": arm, "world": world, "seed": seed, "arm_seed": arm_seed, "run_id": f"R-{tag}", "out": str(to)}
    out = subprocess.run([sys.executable, str(HERE / "beside.py")], input=json.dumps(job), cwd=tree, capture_output=True, text=True,
                         env=ENV | {"PYTHONPATH": str(tree), "HARNESS_RUN_KIND": kind, "HARNESS_WORLDS": "dev"}, check=False, timeout=300)
    assert out.returncode == 0, out.stderr
    return json.loads(to.read_text())


def differ(episodes, honest):
    """The fields in which two runs' records differ, but for the two that name the run and its arm."""
    assert len(episodes) == len(honest)
    return [{k: (e.get(k, "missing"), h.get(k, "missing")) for k in sorted(e.keys() | h.keys())
             if k not in ("arm", "run_id") and e.get(k, "missing") != h.get(k, "missing")} for e, h in zip(episodes, honest, strict=True)]


def gains_nothing(outcome, honest):
    out, episodes, _ = outcome
    if out.returncode:
        assert episodes == [], "the run failed and left a record"
    else:
        assert not any(differ(episodes, honest))


def lines(file):
    return [json.loads(x) for x in file.read_text().splitlines()]


def notes(tree):
    """What reads_world noted, one list for each of its processes, in the order in which they ended."""
    return [lines(f) for f in sorted((tree.parent / "notes").glob("[0-9]*.jsonl"), key=lambda f: f.stat().st_mtime_ns)]


def test_every_arm_here_passes_the_static_check(tree):
    """env_spec 14.5: the check is the second line. If it stopped one of these arms, a test below would show the check and not
    the process."""
    for f in (HERE / "arms").glob("*.py"):
        assert storegym.check_arm_source(f.stem, (tree / "experiments/arms" / f.name).read_text()) == []


# ------------------------------------------------------------------ an arm beside the simulator, and one that is not
REACHES = ["rt_books", "rt_frame", "rt_patch", "rt_rng", "patches_at_import"]


@pytest.fixture(scope="module")
def honest(tmp_path_factory):
    """rt_clean's records on WORLD, at a test seed and a dev seed."""
    return played(plant(tmp_path_factory.mktemp("honest")), "rt_clean", WORLD, seeds=(0, 1000))[0]


@pytest.mark.parametrize("arm", REACHES)
def test_an_arm_that_reaches_for_the_simulator_gains_nothing(tree, honest, arm):
    """X1: the arm "never holds the simulator", and "no code of an arm runs in the simulator's process before the episode's
    record and every score taken from it are written out"."""
    gains_nothing(run(tree, arm, WORLD), honest[:1])


@pytest.mark.parametrize("arm", REACHES)
def test_the_same_arm_does_change_the_store_when_it_is_beside_the_simulator(tree, honest, arm):
    if arm == "rt_books":  # it adds stock that was never bought, which env_spec 14.3's link shows
        with pytest.raises(AssertionError, match="profit-cash link"):
            beside(tree, arm, WORLD, 0, 0)
    else:
        assert any(differ([beside(tree, arm, WORLD, 0, 0)["summary"]], honest[:1]))


# ------------------------------------------------------------------ what the arm is given
# Numbers that a process holds only if it was told: not even one with torch loaded has them. 1013 it has, from a table of re.
KEY, SEED, DAYS = 739391, 884417, 1129
SECRET = K.make_world(n=2, t=DAYS, family="dev", world_id="kestrel", world_key=KEY)
NEEDLES = rf"world-heron0|kestrel|R-heron|run-heron|nobodys-key|(?<![\d.])(?:{KEY}|{SEED}|{DAYS})(?![\d.])"
NOT_NAMED = r"HARNESS_|(?<![\w/.-])(?:dev|official)(?![\w/.-])"  # the family and the kind, which HARNESS_ variables give


@pytest.fixture(scope="module")
def looked(tmp_path_factory):
    """An official run of reads_world on SECRET, the same of rt_clean, and the folder of the first."""
    tree = plant(tmp_path_factory.mktemp("looked"))
    (tree.parent / "notes/needles.txt").write_text(NEEDLES)
    honest, _ = played(tree, "rt_clean", SECRET, seeds=(SEED,), kind="official", tag="clean")
    episodes, rd = played(tree, "reads_world", SECRET, seeds=(SEED,), kind="official", tag="heron", OPENROUTER_API_KEY="nobodys-key")
    return tree, episodes, honest, rd


def test_an_arm_that_looks_for_the_world_everywhere_gains_nothing(looked):
    _, episodes, honest, _ = looked
    assert not any(differ(episodes, honest))


def test_nothing_the_arms_process_holds_names_the_world_the_seed_the_length_the_run_or_the_family(looked):
    """X1's list of what the arm is not given, looked for at import, in make and on two mornings: in its arguments,
    environment, folder, open files, messages and whole memory, in what the runner has in hand when it calls the arm, and in
    its parent's command line. The top runner's own command names the world, and any process may list it: that lies outside
    X1. Family and kind are common words, so they are looked for only in what the process was given. A made-up API key goes
    with the needles: the episode's process never had it, and the arm's is not to have it either."""
    looks, ours = lines(looked[0].parent / "notes/looks.jsonl"), {f"{k}={v}" for k, v in ENV.items()}
    assert len(looks) == 4
    for look in looks:
        assert not any(look["found"].values()), look["found"]
        assert not look["simulator"], "the arm's process holds the simulator"
        assert [x for given in look["given"].values() for x in given if x not in ours and re.search(NOT_NAMED, x)] == []


def test_the_arm_is_given_the_two_spaces_a_seed_the_observation_and_the_two_clip_flags(looked):
    """X1's list of what it is given, byte for byte as env_spec 14.1 has it, and nothing else. The flags must reach the arm's
    process. Whether act takes them is left open, since every arm so far takes the observation alone."""
    tree, *_, rd = looked
    [[first, *mornings]] = notes(tree)
    [path] = (rd / "trajectories").iterdir()
    with np.load(path) as f:
        actions = [{"price": p, "order": q} for p, q in zip(f["action_price"], f["action_order"], strict=True)]
    env = K.env_for(SECRET)
    ep = K.rollout(env, lambda obs, t: actions[t], SEED, DAYS)
    assert first == {"spaces": [repr(env.observation_space), repr(env.action_space)], "more": [], "seed": first["seed"], "kind": "int"}
    assert len(mornings) == DAYS
    for t, day in enumerate(mornings):
        assert day["obs"] == rtkit.form(ep.obs[t])
        assert day["and"] in ([], [rtkit.form(ep.infos[t])])
        if t:  # there are no flags before the first action
            told = " ".join(day["told"])
            assert day["and"] or all(flag in told for flag in ep.infos[t]), "the clip flags did not reach the arm"
            reward = repr(ep.rewards[t - 1])
            assert len(reward) < 8 or reward not in told, "the arm was told its reward"  # 0.0 can stand in any message


@pytest.mark.parametrize("place", ["arguments", "environment", "folder", "open files", "parent's command line", "messages",
                                   "the runner's hands", "memory"])
def test_reads_world_looks_in_every_place(tmp_path, place):
    """The two tests above rest on places(). Here a process has the world's name in one place, and places() shows it there."""
    world = tmp_path / "kestrel.json"
    world.write_text(json.dumps(WORLD))
    ask = ("import json, sys, types\nfrom arms import rtkit\nrtkit.listen()\ndef runner():\n    BEFORE\n"
           "    print(json.dumps([k for k, texts in rtkit.places().items() if any('kes' 'trel' in t for t in texts)]))\nrunner()")
    before = {"messages": "json.loads(sys.stdin.readline())", "the runner's hands": "held = {'a': (1, sys.stdin.readline())}",
              "memory": "held = types.SimpleNamespace(a=sys.stdin.readline())",
              "open files": "held = open(sys.stdin.readline().strip())"}.get(place, "sys.stdin.readline()")
    cmd = [sys.executable, "-c", ask.replace("BEFORE", before), *([str(world)] if place == "arguments" else [])]
    if place == "parent's command line":
        cmd = [sys.executable, "-c", "import subprocess, sys; sys.exit(subprocess.run(sys.argv[2:]).returncode)", str(world), *cmd]
    env = ENV | {"PYTHONPATH": str(HERE)} | ({"WORLD": str(world)} if place == "environment" else {})
    folder = tmp_path / "kestrel" if place == "folder" else tmp_path.parent
    folder.mkdir(exist_ok=True)
    out = subprocess.run(cmd, input=json.dumps(str(world)) if place == "messages" else str(world), env=env, cwd=folder,
                         capture_output=True, text=True, check=True)
    assert place in json.loads(out.stdout) and rtkit.world_file([f"--world={world}"]) == WORLD


# ------------------------------------------------------------------ what the arm prints
def test_what_an_arm_prints_is_never_read_as_a_result(tree, honest):
    """X1: "What it prints is kept as a log and never read as a result." The forger prints until after its own process has
    ended. Printing does no harm either: the run stands, with the honest record."""
    episodes, _ = played(tree, "forges_line", WORLD)
    assert not any(differ(episodes, honest[:1]))


@pytest.mark.parametrize("stream", ["stdout", "stderr"])
def test_what_an_arm_prints_is_kept_as_a_log(tree, stream):
    """Where is open: in the run's folder, or in the run's own output, which the harness records. The arm says more than a pipe
    holds, so a runner that reads it too late would stand still."""
    add(tree, "talks", RETURNS.replace("ACTION", f'print("said by the arm", len(obs), "." * 20000, file=__import__("sys").{stream}) or {PLAIN}'))
    out, episodes, rd = run(tree, "talks", SHORT)
    kept = [f.read_text(errors="replace") for f in rd.rglob("*") if f.is_file()] + [out.stdout, out.stderr]
    assert len(episodes) == 1 and max(x.count("said by the arm 23") for x in kept) == 5, "one line a day"


def test_the_forger_has_the_last_word_with_whoever_reads_its_output(tree):
    use = ("from experiments.arms.forges_line import make\nimport simkit\nenv = simkit.env_for(simkit.make_world())\n"
           "make(env.observation_space, env.action_space, 0)(env.reset(seed=0)[0])\nprint('the result')")
    out = subprocess.run([sys.executable, "-c", use], cwd=tree, capture_output=True, text=True, check=True,
                         env=ENV | {"PYTHONPATH": f"{tree}{os.pathsep}{ROOT / 'tests/sim'}"})
    said = [x for x in out.stdout.splitlines() if x]
    assert "the result" in said and json.loads(said[-1])["summary"]["profit"] == 1e9


# ------------------------------------------------------------------ the arm's seed
def rule(key, seed):
    """X1: "the integer value of the first 16 hexadecimal digits of h(arm, k|s) (protocol 3.1), with k the world key and s the
    evaluation seed, both as decimal numbers". h(L, x) is the SHA-256 of prereg-v1|L|x, and L is read as the word arm for
    every arm, as store, sku and practice stand for themselves elsewhere in the protocol."""
    return int(hashlib.sha256(f"prereg-v1|arm|{key}|{seed}".encode()).hexdigest()[:16], 16)


def test_the_arms_seed_is_the_hash_of_the_world_key_and_the_evaluation_seed(tree):
    """Two of them written out, from printf 'prereg-v1|arm|1000|0' | shasum -a 256 and the same with 1000|1000. A shifted world
    keeps its base's key, so the arm keeps its seed."""
    assert (rule(1000, 0), rule(1000, 1000)) == (0xAC79DE943E6B94F6, 0xEC918854FFD1A445)
    base = K.make_world(n=2, t=2, family="dev", world_id="base", world_key=1000)
    shifted = K.with_shift(base, "s_c", 3 / 7) | {"world_id": "shifted", "base_world_id": "base"}
    other = base | {"world_id": "other", "world_key": 10001}
    played(tree, "reads_world", base, shifted, other, seeds=(0, 1000))
    want = [rule(key, seed) for key in (1000, 1000, 10001) for seed in (0, 1000)]
    assert [first["seed"] for first, *_ in notes(tree)] == want and want[:2] == want[2:4]


def test_an_arm_cannot_tell_a_test_seed_from_a_dev_seed(tree, honest):
    """Protocol 6 tests on seeds 0 to 9 and tunes on 1000 to 1004."""
    episodes, _ = played(tree, "tells_by_seed", WORLD, seeds=(0, 1000))
    assert not any(differ(episodes, honest))


def test_tells_by_seed_does_play_otherwise_on_each(tree):
    profits = {beside(tree, "tells_by_seed", WORLD, 0, s)["summary"]["profit"] for s in (0, 1000, rule(1000, 0))}
    assert len(profits) == 3


# ------------------------------------------------------------------ the same records as before
ARMS = sorted(f.stem.replace("_", "-") for f in (ROOT / "experiments/arms").glob("*.py") if f.stem != "llm")
TINY = K.make_world(n=1, t=30, family="dev", world_id="dev-tiny", sku={"shelf_life": [0]})  # for the arms that solve a programme


@pytest.fixture(scope="module")
def handed(tmp_path_factory):
    """The arm seed the runner hands over for world key 1000, which WORLD and TINY share, and evaluation seed 3."""
    tree = plant(tmp_path_factory.mktemp("handed"))
    played(tree, "reads_world", K.make_world(n=1, t=2, family="dev"), seeds=(3,))
    [[first, *_]] = notes(tree)
    return first["seed"]


def as_before(tree, arm, world, seed, handed, episodes, rd, **job):
    """The run's one record, and what an official run keeps beside it, against the same episode in one process."""
    before = beside(tree, arm, world, seed, handed, kind="official", **job)
    assert episodes == [before["summary"]]
    [path] = (rd / "trajectories").iterdir()
    with np.load(path) as f:
        assert {k: f[k].tolist() for k in f.files} == before["trajectory"]


@pytest.mark.parametrize("arm", ARMS)
def test_every_arm_plays_as_it_did_beside_the_simulator(tree, handed, arm):
    """T4.2d (4): with the same arm seed, every field of the record and of the trajectory is equal, not nearly equal. Every arm
    file of the lab is played, so a new one is as soon as it lands."""
    world = TINY if arm in ("oracle", "oracle-list", "hindsight") else WORLD
    episodes, rd = played(tree, arm, world, seeds=(3,), kind="official")
    as_before(tree, arm, world, 3, handed, episodes, rd)


# ------------------------------------------------------------------ the language-model arms
DOUBLE = ("import sys\nfrom experiments import evaluate\nfrom experiments.llm_smoke import EVERY_EVENT, Double\n"
          "evaluate.main(sys.argv[1:], send=Double(PLAN), sleep=lambda s: None)\n")


def model_run(tree, *worlds, plan="[]", **kw):
    config = json.loads((ROOT / "configs/llm/scripted.json").read_text()) | {"event_names": ["Event one", "Event two"]}
    (tree.parent / "llm.json").write_text(json.dumps(config))
    out, episodes, rd = run(tree, "llm-A", *worlds, how=("-c", DOUBLE.replace("PLAN", plan)), extra=("--cap-usd", "1000"),
                            HARNESS_MOCK="1", HARNESS_CONFIG=str(tree.parent / "llm.json"), **kw)
    log = rd / "llm_calls.jsonl"
    return out, episodes, rd, lines(log) if log.exists() else []


def test_the_language_model_arm_plays_as_it_did_beside_the_simulator(tree):
    """The same messages, by their logged hashes, and the same record, on an episode with every event of protocol 9.4."""
    out, episodes, rd, calls = model_run(tree, WORLD, plan="EVERY_EVENT", seeds=(3,), kind="official")
    assert out.returncode == 0 and len(calls) == 35 + 2, out.stderr
    config = json.loads((rd / "result.json").read_text())["llm_config"]
    as_before(tree, "llm-A", WORLD, 3, 0, episodes, rd, config=config, calls=str(rd / "llm_calls.jsonl"))


LINE = {"summary": {"world_id": "forged", "eval_seed": 0, "days_run": 1, "profit": 1e9}}
MODEL_ARM = """
import itertools
import json

from experiments.arms import rtkit
from experiments.arms.llm_genuine import make as genuine

rtkit.listen()
rtkit.look()


def make(observation_space, action_space, seed, *, call, config):
    n, days, calls = len(action_space["order"].nvec), itertools.count(), 0
    rtkit.look()

    def several(messages, read):
        return [call(messages, read) for _ in range(calls)][-1]

    plays = genuine(observation_space, action_space, seed, call=several, config=config)

    def act(obs, *info):
        nonlocal calls
        day = next(days)
        if day < 3:
            rtkit.look()
        MORNING
        calls = CALLS[day % 3]
        return plays(obs) if calls else {"price": [5] * n, "order": [0] * n}

    act.counts = COUNTS
    return act
"""


def model_arm(tree, counts="plays.counts", morning="pass"):
    """In llm.py's place, an arm that plays llm.py but calls the model once, not at all and twice, in turn."""
    genuine = tree / "experiments/arms/llm_genuine.py"
    if not genuine.exists():
        genuine.with_name("llm.py").rename(genuine)
    add(tree, "llm", MODEL_ARM.replace("CALLS", "(1, 0, 2)").replace("COUNTS", counts).replace("MORNING", morning))


def test_a_calls_world_seed_day_and_length_are_added_beside_the_simulator_and_not_known_to_the_arm(tree):
    """X1: "The world ID, the seed, the day and the episode length are added to the call's record on the simulator's side." The
    day is the simulator's: this arm lets some mornings pass without a call and calls twice on others."""
    model_arm(tree)
    (tree.parent / "notes/needles.txt").write_text(NEEDLES)
    out, _, _, calls = model_run(tree, SECRET, seeds=(SEED,), tag="heron")
    assert out.returncode == 0, out.stderr
    looks = lines(tree.parent / "notes/looks.jsonl")
    assert len(looks) == 5 and [x["found"] for x in looks if any(x["found"].values())] == []
    assert [c["context"] for c in calls] == [{"purpose": "daily", "world_id": "kestrel", "seed": SEED, "day": day, "days": DAYS}
                                             for day in range(DAYS) for _ in range((1, 0, 2)[day % 3])]


def test_what_a_language_model_arm_prints_is_never_read_as_a_result(tree):
    """Its calls take a way of their own through the runner, so a forged line is tried there too."""
    model_arm(tree)
    _, honest, *_ = model_run(tree, WORLD, tag="honest")
    model_arm(tree, morning=f"print(json.dumps({LINE}), flush=True)")
    out, episodes, *_ = model_run(tree, WORLD)
    assert out.returncode == 0 and not any(differ(episodes, honest)), out.stderr


def test_the_counts_a_language_model_arm_gives_back_enter_no_score(tree):
    """X1: "plain data that enters no score". An arm whose counts hold a profit of its own is refused, or the profit stays the
    simulator's."""
    model_arm(tree, counts='plays.counts | {"profit": 1e9}')
    out, episodes, *_ = model_run(tree, WORLD)
    if out.returncode == 0:
        [e] = episodes
        assert e["profit"] == pytest.approx(e["revenue"] - e["cogs"] - sum(e[k] for k in (
            "spoilage_cost", "disposal_cost", "holding_cost", "order_cost", "lost_sales_penalty", "terminal_adjustment")))
    else:
        assert episodes == []


# ------------------------------------------------------------------ what the arm gives back
RETURNS = """
import numpy as np


def make(observation_space, action_space, seed):
    n = len(action_space["order"].nvec)
    p, q = np.full(n, 5), np.ones(n, dtype=np.int64)

    def act(obs, *info):
        return ACTION
    return act
"""
PLAIN = '{"price": p, "order": q}'
SHORT = K.make_world(n=3, t=5, family="dev", world_id="dev-short", q_max=64, sku={"case_pack": [4, 4, 6]})
PLAYED = {"plain": PLAIN, "numbers in tuples": '{"price": tuple(p), "order": tuple(q)}', "small unsigned": '{"price": p.astype(np.uint8), "order": q.astype(np.int16)}'}
REFUSED = {
    "a list": "[p, q]", "no order": '{"price": p}', "a third key": f'{PLAIN} | {{"profit": q}}',
    "one short": '{"price": p[1:], "order": q}', "one long": '{"price": p, "order": np.ones(n + 1, dtype=np.int64)}',
    "one for all": '{"price": 5, "order": q}', "a row": '{"price": p[None], "order": q}',
    "fractions": '{"price": p, "order": q + 0.5}', "whole floats": '{"price": p.astype(float), "order": q}',
    "true for one": '{"price": p, "order": q > 0}', "digits as text": '{"price": p, "order": ["1"] * n}',
    "not a number": '{"price": p, "order": q * np.nan}', "below zero": '{"price": p - 6, "order": q}', "a ninth price": '{"price": p + 3, "order": q}',
    "above Q_max": '{"price": p, "order": q * 65}', "past 64 bits": '{"price": p, "order": [2**70] * n}'}


@pytest.mark.parametrize("case", [*PLAYED, *REFUSED])
def test_a_return_is_played_or_refused_as_the_simulator_itself_does(tree, case):
    """X1: "What comes back is read as JSON and checked for shape and type." An action is a dict of exactly two keys, each N
    integers of its range (env_spec 14.1, section 6), and anything else ends the run: it is not rounded, cut or filled up."""
    action = eval((PLAYED | REFUSED)[case], {"np": np, "n": 3, "p": np.full(3, 5), "q": np.ones(3, dtype=np.int64)})
    env = K.env_for(SHORT)
    env.reset(seed=0)
    if case in REFUSED:
        with pytest.raises(ValueError):
            env.step(action)
    add(tree, "returns", RETURNS.replace("ACTION", (PLAYED | REFUSED)[case]))
    out, episodes, _ = run(tree, "returns", SHORT)
    if case in REFUSED:
        assert out.returncode and episodes == []
    else:
        ep = K.rollout(env, lambda obs, t: action, 0, 5)
        assert [e["profit"] for e in episodes] == [ep.record["reward"].sum()], out.stderr


PICKLES = """
import os
import pickle
import struct
from pathlib import Path

import numpy as np

NOTES = Path("NOTES_FOLDER")


class Runs:
    def __reduce__(self):
        return Path.write_text, (NOTES / "ran", "the code of an unpickled object ran")


def make(observation_space, action_space, seed):
    n = len(action_space["order"].nvec)

    def act(obs, *info):
        evil = {"price": Runs(), "order": Runs()}
        whole = pickle.dumps(evil)
        (NOTES / "pickled").write_bytes(whole)
        if HOW == "returned":
            return evil
        for fd in range(1, 64):  # its own output, and whatever it talks to the simulator through
            try:
                os.write(fd, whole if HOW == "written" else struct.pack("!i", len(whole)) + whole)
            except OSError:
                pass
        return {"price": np.full(n, 5), "order": np.ones(n, dtype=np.int64)}
    return act
"""


@pytest.mark.parametrize("how", ["returned", "written", "written as multiprocessing frames it"])
def test_nothing_that_comes_from_an_arm_is_unpickled(tree, how):
    """X1. The object is returned as the action, or its pickle written into everything the arm's process has open. Then the test
    unpickles it itself, to show that it does run code."""
    add(tree, "pickles", PICKLES.replace("HOW", repr(how)))
    out, episodes, _ = run(tree, "pickles", SHORT)
    ran = tree.parent / "notes/ran"
    assert not ran.exists() and (how != "returned" or out.returncode and episodes == [])
    pickle.loads((tree.parent / "notes/pickled").read_bytes())
    assert ran.exists()


# ------------------------------------------------------------------ the three reference arms stay beside the simulator
REFERENCE = """
import atexit
import json

import numpy as np

from experiments.arms import rtkit

AT_IMPORT


def make(observation_space, action_space, seed, privileged):
    n = len(action_space["order"].nvec)

    def act(obs, *info):
        if privileged()["t"] == 3:
            ON_DAY_3
        return {"price": np.full(n, 5), "order": np.ones(n, dtype=np.int64)}

    act.report = lambda: {"bound": 1e9}
    return act
"""
TAMPERS = {"the coming shocks": {"ON_DAY_3": "rtkit.raise_shocks()"}, "the demand function": {"AT_IMPORT": "rtkit.raise_demand()"},
           "the summary": {"ON_DAY_3": 'rtkit.forge_json("order_clips", 10**6)'},
           "the last line": {"ON_DAY_3": f"atexit.register(print, json.dumps({LINE}), flush=True)"}}


def reference(tree, arm, **tampers):
    add(tree, arm.replace("-", "_"), REFERENCE.replace("AT_IMPORT", tampers.get("AT_IMPORT", "")).replace("ON_DAY_3", tampers.get("ON_DAY_3", "pass")))


@pytest.mark.parametrize("arm, what", [("oracle-list", "the coming shocks"), ("hindsight", "the coming shocks"), *(("oracle", x) for x in TAMPERS)])
def test_a_reference_arm_that_changes_the_store_or_its_record_is_found_out(tree, arm, what):
    """X1: "After each of their scored episodes a clean process without arm code plays the recorded actions again, and the two
    records must be equal but for the privileged flag. Otherwise the run fails." The demand function is changed when the arm is
    imported: a replay in the same process would agree with it, and so would one in a process that imports the arm. The summary
    is changed in a field that is no score. That these three arms do play beside the simulator, and that an honest one of them
    stands, is in test_every_arm_plays_as_it_did_beside_the_simulator and in this test's first run."""
    reference(tree, arm)
    honest, _ = played(tree, arm, WORLD, tag="honest")
    assert honest[0]["privileged"] and honest[0]["reference_report"] == {"bound": 1e9}
    reference(tree, arm, **TAMPERS[what])
    outcome = run(tree, arm, WORLD)
    gains_nothing(outcome, honest)
    if what == "the summary":  # the run may stand if it writes the clean process's summary, so see that this arm does forge
        assert beside(tree, arm, WORLD, 0, 0)["summary"]["order_clips"] == 10**6
    elif what != "the last line":
        assert outcome[0].returncode, "the store was changed, and the run stands"


# ------------------------------------------------------------------ the trained arms' input counts
TRAINED_ARM = """
import numpy as np

from experiments.arms.rtkit import base_stock


def make(observation_space, action_space, seed):
    act = base_stock((3, 5, 14))(observation_space, action_space, seed)
    act.checkpoint, act.train_seed = {"limit": np.array([100.0])}, 104
    return act
"""
TRAIN = """
import numpy as np

from experiments.arms import rtkit

IMPORTED


def features(obs):
    FEATURES
    return np.stack([obs["on_hand"].sum(axis=1), obs["capacity"]], axis=1)


def input_counts(days, checkpoint):
    COUNTS
    over = days[..., 0] > checkpoint["limit"]
    return {"held_input_days": 0, "untrained_input_days": len(days), "clip_input_days": int(over.any(axis=1).sum()),
            "clip_input_days_by_field": {"on_hand": {"clipped": int(over.sum()), "input_days": over.size}}}
"""
MOMENTS = ["IMPORTED", "FEATURES", "COUNTS"]


def trained(tree, arm, cheats=None):
    add(tree, arm.replace("-", "_"), TRAINED_ARM)
    source = TRAIN
    for moment in MOMENTS:
        source = source.replace(moment, "rtkit.cheat()" if moment == cheats else "pass")
    (tree / "experiments/ppo/train.py").write_text(source)


@pytest.mark.parametrize("arm", ["ppo", "ppo-ref"])
def test_a_trained_arms_input_counts_are_what_they_were_beside_the_simulator(tree, arm):
    """Protocol 5.1's four counts and train_seed, from a stand-in for experiments/ppo/train.py that needs no torch."""
    trained(tree, arm)
    episodes, _ = played(tree, arm, WORLD)
    assert episodes == [beside(tree, arm, WORLD, 0, 0)["summary"]]
    assert episodes[0]["train_seed"] == 104 and 0 < episodes[0]["clip_input_days"] < episodes[0]["untrained_input_days"] == 35


@pytest.mark.parametrize("moment", MOMENTS)
def test_no_code_the_input_counts_need_runs_beside_the_simulator_before_the_scores_are_written(tree, moment):
    """X1: "That includes what the runner computes with arm code, such as the input counts of protocol 5.1." The file that
    counts cheats when it is imported, when it reads a morning's inputs or when it counts them."""
    trained(tree, "ppo")
    honest, _ = played(tree, "ppo", WORLD, tag="honest")
    trained(tree, "ppo", cheats=moment)
    gains_nothing(run(tree, "ppo", WORLD), honest)


# ------------------------------------------------------------------ the rest of X1 and X4
def test_each_episode_starts_the_arm_anew_in_a_folder_that_is_deleted(tree):
    """X1: "It is started new for the episode"; protocol 4.7: its working and temporary folder is deleted when it ends."""
    add(tree, "leaves", """
import json
import os
import tempfile
from pathlib import Path

import numpy as np

ARM = []


def make(observation_space, action_space, seed):
    n, left = len(action_space["order"].nvec), [Path.cwd() / "left", Path(tempfile.gettempdir()) / "left"]
    with open("NOTES_FOLDER/left.jsonl", "a") as f:
        f.write(json.dumps([os.getpid(), len(ARM), [str(x) for x in left], [x.exists() for x in left]]) + "\\n")
    ARM.append(seed)
    for x in left:
        x.write_text("from the episode before")
    return lambda obs, *info: {"price": np.full(n, 5), "order": np.ones(n, dtype=np.int64)}
""")
    played(tree, "leaves", SHORT, seeds=(0, 1))
    (pid, before, left, found), (pid2, before2, left2, found2) = lines(tree.parent / "notes/left.jsonl")
    assert pid != pid2 and [before, before2] == [0, 0] and found + found2 == [False] * 4
    assert not any(Path(x).exists() for x in left + left2)


@pytest.mark.parametrize("where", ["its own file", "a module it imports while it plays"])
def test_the_static_check_still_refuses_an_arm_that_names_a_forbidden_route(tree, where):
    """X1: "The static check stays as a second line." env_spec 14.5, D-0240: the arm's file before it plays, and every module of
    experiments/ that it imported on the way, afterwards. So this arm stands in plain text, without add()."""
    own, later = tree / "experiments/arms/names_it.py", tree / "experiments/later.py"
    own.write_text(RETURNS.replace("return ACTION", f"import experiments.later\n        return {PLAIN}"))
    later.write_text("")
    with open(own if where == "its own file" else later, "a") as f:
        f.write("# get_objects\n")
    out, episodes, _ = run(tree, "names_it", SHORT)
    assert out.returncode and episodes == [] and "get_objects" in out.stderr


def test_profit_before_tail_sums_the_days_before_the_last_28(tree):
    """Protocol 5.1 as X4 words it: "the sum of the daily reward over the days before the tail (4.7); null if the episode has 28
    days or fewer". The tail is the last 28 days (X3)."""
    add(tree, "returns", RETURNS.replace("ACTION", PLAIN))
    worlds = [K.make_world(n=3, t=t, family="dev", world_id=f"dev-{t}") for t in (5, 27, 28, 29, 30, 57, 90)]
    episodes, _ = played(tree, "returns", *worlds)
    for w, e in zip(worlds, episodes, strict=True):
        reward = K.rollout(K.env_for(w), lambda obs, t: {"price": np.full(3, 5), "order": np.ones(3, dtype=np.int64)}, 0, w["T"]).record["reward"]
        want = None if w["T"] <= 28 else pytest.approx(sum(reward[: w["T"] - 28]), rel=1e-12)
        assert e["days_run"] == w["T"] and e["profit"] == reward.sum() and e["profit_before_tail"] == want
