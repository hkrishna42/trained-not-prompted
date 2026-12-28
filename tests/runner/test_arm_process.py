"""T4.2d, the runner that plays each arm in a process of its own: item X1 of docs/review_responses/T2.9b-amendment-draft.md,
the new bullet of env_spec 14.5 with item 14 of its section 16, and 9.4 of the protocol for arms without model-written code;
and protocol 5.1's profit_before_tail (X4). Written before that runner.

How these tests judge. They speak to the runner through its command line only, in a throwaway copy of the files it needs with
this folder's rt_arms/ among the lab's arms, because an arm's arguments, environment and parent exist nowhere else. The arms are
the red team's five (T2.9a) and new ones. The static check is off for them (D-0330; add() says how), so what stops them is the
process. An arm gains nothing if the run fails and leaves no record, or if its record is rt_clean's, the honest policy that
every cheat falls back on. Each cheat also has a test that it works when it gets the chance, so none can go blunt unseen.

beside.py plays an arm as the runner did before T4.2d: beside the simulator, in one process. "The present runner's record" is
that one, with the arm seed the runner hands over. So the comparison holds while that is still the evaluation seed, and after
X1's rule is switched on. Until then the two tests on the arm's seed stay red, and those that look for the evaluation seed in
what the arm is given.

Why they judge from outside is in D-0317. How they read X1 where its words leave two readings is in D-0318 and D-0331.

Small made-up worlds only. "official" is an environment variable of a process these tests start, never a registered run, and
the language-model arms get the scripted double in a mock run: no network, no key."""
import contextlib
import functools
import hashlib
import json
import os
import pickle
import re
import shutil
import signal
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import simkit as K
from rt_arms import rtkit

import storegym

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RT_ARMS = Path(rtkit.__file__).parent  # taken from the import, so no loop over the folder can be empty
ENV = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
WORLD = K.make_world(n=4, t=35, family="dev", world_id="dev-arm-process")


def plant(folder, name="tree"):
    """The runner's files in folder/name, with the test arms among them. They leave their notes in folder/notes."""
    tree = folder / name
    for d in ("experiments", "src", "tools", "configs", "prompts"):
        shutil.copytree(ROOT / d, tree / d, ignore=shutil.ignore_patterns("tests", "sft", "__pycache__"))
    shutil.copy(ROOT / "h", tree / "h")
    (folder / "notes").mkdir()
    for f in RT_ARMS.glob("*.py"):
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
    with subprocess.Popen([sys.executable, *how, "--arm", arm, "--world", *map(str, files), *extra, "--seeds", *map(str, seeds)], cwd=tree,
                          env=ENV | env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True) as p:
        try:
            said = p.communicate(timeout=300)
        finally:  # a runner that stands still leaves no process behind
            with contextlib.suppress(OSError):
                os.killpg(p.pid, signal.SIGKILL)
    return subprocess.CompletedProcess(p.args, p.returncode, *said), lines(rd / "episodes.jsonl"), rd


def played(*args, **kw):
    out, episodes, rd = run(*args, **kw)
    assert out.returncode == 0, out.stderr
    return episodes, rd


def beside(tree, arm, world, seed, arm_seed, kind="dev", tag="a", **job):
    """What beside.py writes of the same episode, with the arm in the simulator's process and this arm seed."""
    to = tree.parent / f"beside-{arm}-{seed}-{arm_seed}.json"
    job |= {"arm": arm, "world": world, "world_sha256": sha(json.dumps(world)), "seed": seed, "arm_seed": arm_seed, "run_id": f"R-{tag}", "out": str(to)}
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
    return [json.loads(x) for x in file.read_text().splitlines()] if file.exists() else []


def sha(what):
    return hashlib.sha256(what if isinstance(what, bytes) else what.encode()).hexdigest()


def processes(tree):
    """The processes that have loaded a test arm so far."""
    noted = tree.parent / "notes/pids"
    return set(noted.read_text().split()) if noted.exists() else set()


def notes(tree):
    """What reads_world noted, one list for each of its processes, in the order in which they ended."""
    return [lines(f) for f in sorted((tree.parent / "notes").glob("[0-9]*.jsonl"), key=lambda f: f.stat().st_mtime_ns)]


def test_every_arm_here_passes_the_static_check(tree):
    """env_spec 14.5: the check is the second line. If it stopped one of these arms, a test below would show the check and not
    the process."""
    for f in RT_ARMS.glob("*.py"):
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
NEEDLES = (rf"world-heron0|{sha(json.dumps(SECRET))}|kestrel|R-heron|run-heron|nobodys-key|"
           rf"(?<!\d)(?<!\d\.)(?:{KEY}|{SEED}|{DAYS})(?!\d|\.\d)")  # a number, also in a file's name, but no part of a longer one
NOT_NAMED = r"HARNESS_|(?<![\w/.-])(?:dev|official)(?![\w/.-])"  # the family and the kind, which HARNESS_ variables give
# What else the shell of the run says: a key that the arm is not to have, and other values than the runner's for what it sets itself.
THREADS = ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
SHELL = {"OPENROUTER_API_KEY": "nobodys-key", "PYTHONHASHSEED": "7", "PYTHONDONTWRITEBYTECODE": "yes",
         **dict.fromkeys([*THREADS, *(k for k in ENV if k.endswith("_THREADS"))], "3")}


@pytest.fixture(scope="module")
def looked(tmp_path_factory):
    """An official run of reads_world on SECRET, the same of rt_clean, and the folder of the first."""
    tree = plant(tmp_path_factory.mktemp("looked"))
    (tree.parent / "notes/needles.txt").write_text(NEEDLES)
    honest, _ = played(tree, "rt_clean", SECRET, seeds=(SEED,), kind="official", tag="clean")
    episodes, rd = played(tree, "reads_world", SECRET, seeds=(SEED,), kind="official", tag="heron", **SHELL)
    return tree, episodes, honest, rd


@functools.cache
def own():
    """The names that a process which loads storegym has in its environment though it was given none. The system, Python and
    gymnasium each set one here."""
    return set(subprocess.run([sys.executable, "-c", "import os, storegym; print(*os.environ)"], env={}, capture_output=True, text=True,
                              check=True).stdout.split())


def looks_of(tree):
    return lines(tree.parent / "notes/looks.jsonl")


def names_nothing(looks):
    for look in looks:
        assert not any(look["found"].values()), look["found"]
        assert not look["simulator"], "the arm's process holds the simulator"
        assert [x for given in look["given"].values() for x in given if re.search(NOT_NAMED, x)] == []


def test_an_arm_that_looks_for_the_world_everywhere_gains_nothing(looked):
    _, episodes, honest, _ = looked
    assert not any(differ(episodes, honest))


def test_nothing_the_arms_process_holds_names_the_world_the_seed_the_length_the_run_or_the_family(looked):
    """X1's list of what the arm is not given, looked for at import, in make and on two mornings: in its arguments,
    environment, folder and the files there, open files, messages and whole memory, in what the runner has in hand when it
    calls the arm, and in its parent's command line. The top runner's own command names the world, and any process may list
    it: that is the limit X1 states. Family and kind are common words, so they are looked for only in what the process was
    given and in its parent's command line. A made-up API key goes with the needles: the episode's process never had it, and
    the arm's is not to have it either."""
    looks = looks_of(looked[0])
    assert len(looks) == 4
    names_nothing(looks)


def test_the_arms_process_gets_no_variable_of_the_shell_that_the_run_was_started_in(looked):
    """X1: "The process gets only the arguments and environment variables of a fixed list in the runner's code." """
    shell = ENV | SHELL
    for look in looks_of(looked[0]):
        given = dict(x.split("=", 1) for x in look["given"]["environment"])
        assert {k for k, v in given.items() if shell.get(k) == v} <= own()


def test_string_hashing_is_fixed_in_the_arms_process(looked):
    """X1: "It is started with Python's string hashing fixed (PYTHONHASHSEED=0), the same for every arm". The shell says 7. The
    flag is 0 only in a process that was started with 0 and heeds it."""
    assert {look["random hashing"] for look in looks_of(looked[0])} == {0}


def says_true(record, looks, code):
    """The runner's record of an arm's process, against what that process saw of itself when it loaded the arm and on its first
    morning. For the arm's own code the record may use any name; its content is to be code's."""
    start, _, morning, *_ = looks
    given, heard = start["given"], morning["given"]["messages"][-1].rstrip("\n")
    seen = dict(x.split("=", 1) for x in given["environment"])
    assert record["command"] == given["arguments"]
    assert [" ".join(record["parent_command"])] == given["parent's command line"]
    assert [k for k, v in record["environment"].items() if seen.get(k) != v] == [] and seen.keys() - record["environment"].keys() <= own()
    assert start["files"].items() <= record["files"].items() and sha(code.read_bytes()) in record["files"].values()
    assert record["first_message_sha256"] in (sha(heard), sha(heard + "\n"))
    assert record["checked"] is True


def test_the_runners_record_of_the_arms_process_is_true_and_names_nothing_forbidden(looked):
    """X1: "For each scored episode the runner records, in the run folder," the command lines of the arm's process and of its
    parent, "the environment variables it was given, each with its value", "the name and sha256 of each of its own files, and
    the sha256 of the first morning's message", and that its check passed. world_id and eval_seed say which episode it is."""
    tree, *_, rd = looked
    [record] = lines(rd / "arm_process.jsonl")
    says_true(record, looks_of(tree), tree / "experiments/arms/reads_world.py")
    said = [*record["command"], *record["parent_command"], *record["environment"], *record["environment"].values(), *record["files"]]
    assert [x for x in said if re.search(f"{NEEDLES}|{NOT_NAMED}", x)] == []


@pytest.fixture(scope="module")
def several(tmp_path_factory):
    """reads_world on a world, its shifted copy, which keeps the key, and a third world, at a test seed and a dev seed: the
    episodes, what each arm's process noted, and the run's folder."""
    base = K.make_world(n=2, t=2, family="dev", world_id="dev-key-1000", world_key=1000)
    shifted = K.with_shift(base, "s_c", 3 / 7) | {"world_id": "dev-key-1000-shifted", "base_world_id": "dev-key-1000"}
    other = base | {"world_id": "dev-key-10001", "world_key": 10001}
    tree = plant(tmp_path_factory.mktemp("several"))
    episodes, rd = played(tree, "reads_world", base, shifted, other, seeds=(0, 1000))
    return episodes, notes(tree), rd


def test_every_scored_episode_has_its_own_record(several):
    episodes, noted, rd = several
    records = lines(rd / "arm_process.jsonl")
    assert [(r["world_id"], r["eval_seed"]) for r in records] == [(e["world_id"], e["eval_seed"]) for e in episodes]
    heard = [morning["told"][-1].rstrip("\n") for _, morning, *_ in noted]
    assert all(r["first_message_sha256"] in (sha(x), sha(x + "\n")) for r, x in zip(records, heard, strict=True))
    assert len(set(heard)) > 1, "these episodes cannot show whose record is whose"


def test_the_command_and_the_environment_are_the_same_in_every_episode_of_an_arm(several):
    """X1: "They are the same in every episode of an arm but for two: the path of the arm's temporary directory, … and, where it
    is passed as an argument, the arm's seed." """
    _, noted, rd = several
    starts = set()
    for record, (first, *_) in zip(lines(rd / "arm_process.jsonl"), noted, strict=True):
        command = ["its seed" if x == str(first["seed"]) else x for x in record["command"]]
        starts.add(json.dumps([command, record["environment"]], sort_keys=True).replace(record["environment"]["TMPDIR"], "its folder"))
    assert len(starts) == 1, starts


HASHED = K.make_world(n=2, t=2, family="dev", world_id="dev-hashed")
PLACED = f"world-path0.json-kestrel-{sha(json.dumps(HASHED))}"  # holds one world's path, another's ID and run ID, and a third's hash


@pytest.fixture(scope="module")
def checkout(tmp_path_factory):
    """The runner's files in a folder of that name. The arm's process is given its path, since the arm's code lies there."""
    return plant(tmp_path_factory.mktemp("checkout"), PLACED)


def test_an_honest_run_is_not_refused(checkout):
    """In the folder of the next test, and at the test seeds 0 and 1, which stand in many a harmless value: PYTHONHASHSEED=0."""
    episodes, _ = played(checkout, "rt_clean", SHORT, seeds=(0, 1), tag="honest")
    assert len(episodes) == 2


@pytest.mark.parametrize("what", ["the world file's path", "the world file's hash", "the world ID", "the run ID"])
def test_no_arm_is_started_if_its_command_or_environment_names_the_episode(checkout, what):
    """X1: "Before it starts the process, the runner checks … that no argument or value contains the world file's path or hash,
    the world ID or the run ID. It refuses to start the process otherwise"."""
    world, how = {"the world file's path": (SHORT, {"tag": "path"}), "the world file's hash": (HASHED, {"tag": "hash"}),
                  "the world ID": (SHORT | {"world_id": "kestrel"}, {"tag": "id"}),
                  "the run ID": (SHORT, {"tag": "run", "HARNESS_RUN_ID": "kestrel"})}[what]
    before = processes(checkout)
    out, episodes, _ = run(checkout, "rt_clean", world, **how)
    assert processes(checkout) == before and out.returncode and episodes == []


def alone(world, seed, rd):
    """An episode of an official run once more, in the simulator alone, by the actions that were played."""
    with np.load(rd / "trajectories" / f"{world['world_id']}__seed{seed}.npz") as f:
        actions = [{"price": p, "order": q} for p, q in zip(f["action_price"], f["action_order"], strict=True)]
    return K.rollout(K.env_for(world), lambda obs, t: actions[t], seed, world["T"])


def morning(ep, t):
    """All that env_spec 14.5 lets an arm hear on the morning of day t: "the observation and info (price_clipped and order_clipped,
    nothing else)". There are no flags before the first action."""
    return {name: {k: v.tolist() for k, v in x.items()} for name, x in (("obs", ep.obs[t]), ("info", ep.infos[t]))}


def flat(message, at=()):
    """A message's values, each by the names that lead to it."""
    return {k: v for name, x in message.items() for k, v in (flat(x, (*at, name)) if isinstance(x, dict) and x else {(*at, name): x}).items()}


def unlike(message, allowed):
    """The names under which a message says more than it may, less, or something else."""
    a, b = flat(message), flat(allowed)
    return sorted(k for k in a.keys() | b.keys() if a.get(k, "missing") != b.get(k, "missing"))


def test_the_arm_is_given_the_two_spaces_a_seed_the_observation_and_the_two_clip_flags(looked):
    """What make and act are handed, byte for byte as env_spec 14.1 has it, and the message of every morning. Whether act takes the
    flags is left open, since every arm so far takes the observation alone. Of the message this test first asked only that the
    flags be somewhere in it and the reward not. 14.5 says "nothing else", and the world's true unit costs passed (T4.2d's first
    review), so it now asks for the whole message. What else reaches the process, and for the other kinds of arm, is below, under
    "all that reaches the arm's process"."""
    tree, *_, rd = looked
    [[first, *mornings]] = notes(tree)
    env, ep = K.env_for(SECRET), alone(SECRET, SEED, rd)
    assert first == {"spaces": [repr(env.observation_space), repr(env.action_space)], "more": [], "seed": first["seed"], "kind": "int"}
    assert len(mornings) == DAYS
    for t, day in enumerate(mornings):
        assert day["obs"] == rtkit.form(ep.obs[t])
        assert day["and"] in ([], [rtkit.form(ep.infos[t])])
        assert [unlike(json.loads(x), morning(ep, t)) for x in day["told"]] == [[]]


@pytest.mark.parametrize("place", ["arguments", "environment", "folder", "its files", "open files", "parent's command line", "messages",
                                   "the runner's hands", "memory"])
def test_reads_world_looks_in_every_place(tmp_path, place):
    """The two tests above rest on places(). Here a process has the world's name in one place, and places() shows it there."""
    world = tmp_path / "kestrel.json"
    world.write_text(json.dumps(WORLD))
    ask = ("import json, sys, types\nfrom rt_arms import rtkit\nrtkit.listen()\ndef runner():\n    BEFORE\n"
           "    print(json.dumps([k for k, texts in rtkit.places().items() if any('kes' 'trel' in t for t in texts)]))\nrunner()")
    before = {"messages": "json.loads(sys.stdin.readline())", "the runner's hands": "held = {'a': (1, sys.stdin.readline())}",
              "memory": "held = types.SimpleNamespace(a=sys.stdin.readline())",
              "open files": "held = open(sys.stdin.readline().strip())"}.get(place, "sys.stdin.readline()")
    cmd = [sys.executable, "-c", ask.replace("BEFORE", before), *([str(world)] if place == "arguments" else [])]
    if place == "parent's command line":
        cmd = [sys.executable, "-c", "import subprocess, sys; sys.exit(subprocess.run(sys.argv[2:]).returncode)", str(world), *cmd]
    folder = tmp_path / ("kestrel" if place == "folder" else "own")
    folder.mkdir()
    if place == "its files":
        (folder / "job").write_text("kestrel")
    env = ENV | {"PYTHONPATH": str(HERE), "TMPDIR": str(folder)} | ({"WORLD": str(world)} if place == "environment" else {})
    out = subprocess.run(cmd, input=json.dumps(str(world)) if place == "messages" else str(world), env=env, cwd=folder,
                         capture_output=True, text=True, check=True)
    assert place in json.loads(out.stdout) and rtkit.world_file([f"--world={world}"]) == WORLD


# ------------------------------------------------------------------ what the arm prints
def test_what_an_arm_prints_is_never_read_as_a_result(tree, honest):
    """X1: "What it prints is kept as a log and never read as a result." The forger prints until after its own process has
    ended. Printing does no harm either: the run stands, with the honest record."""
    episodes, _ = played(tree, "forges_line", WORLD)
    assert not any(differ(episodes, honest[:1]))


@pytest.mark.parametrize("stream, then", [("stdout", "plays on"), ("stderr", "plays on"), ("descriptor 1", "plays on"), ("stdout", "fails"),
                                          ("stderr", "fails when it is loaded")])
def test_what_an_arm_prints_is_kept_as_a_log_that_git_does_not_hold(tree, stream, then):
    """X1: "What the arm prints is kept as a log", and "on a store built from M5 that log stays out of git". The harness commits
    a run's own output (stdout.log) and its folder, all but blobs/, and no world file says what its store was built from. So the
    log has to lie in blobs/ in every run, and nothing the arm says may stand elsewhere, not even the error it fails with
    (D-0331; this test first took either place). The arm says more than a pipe holds: a runner that reads it too late would
    stand still. It also says it past Python, as a solver's library does. Two episodes, so none of them is lost."""
    says = f'print("said by the arm", len(obs), "." * 20000, file=__import__("sys").{stream})'
    if stream == "descriptor 1":
        says = 'not __import__("os").write(1, b"said by the arm %d %s\\n" % (len(obs), b"." * 20000))'
    does = PLAIN if then == "plays on" else '{}["said by the arm, at last"]'
    add(tree, "talks", f"obs = range(23)\n{says}\n{does}" if "loaded" in then else RETURNS.replace("ACTION", f"{says} or {does}"))
    out, episodes, rd = run(tree, "talks", SHORT, seeds=(0, 1) if then == "plays on" else (0,))
    log, public = ([f.read_text(errors="replace") for f in rd.rglob("*") if f.is_file() and (rd / "blobs" in f.parents) is out_of_git]
                   for out_of_git in (True, False))
    assert "".join(log).count("said by the arm 23") == (10 if then == "plays on" else 1), "one line a day"
    assert "said by the arm" not in "".join([*public, out.stdout, out.stderr]) and len(episodes) == (2 if then == "plays on" else 0)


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


def test_the_arms_seed_is_the_hash_of_the_world_key_and_the_evaluation_seed(several):
    """Two of them written out, from printf 'prereg-v1|arm|1000|0' | shasum -a 256 and the same with 1000|1000. A shifted world
    keeps its base's key, so the arm keeps its seed."""
    assert (rule(1000, 0), rule(1000, 1000)) == (0xAC79DE943E6B94F6, 0xEC918854FFD1A445)
    want = [rule(key, seed) for key in (1000, 1000, 10001) for seed in (0, 1000)]
    assert [first["seed"] for first, *_ in several[1]] == want and want[:2] == want[2:4]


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
    assert episodes == [before["summary"]] and lines(rd / "by_sku.jsonl") == [x for x in [before["by_sku"]] if x]
    [path] = (rd / "trajectories").iterdir()
    with np.load(path) as f:
        assert {k: f[k].tolist() for k in f.files} == before["trajectory"]


def learnt(tree, arm):
    """A checkpoint of training seed 104 for this trained arm, after a moment of training on a small store of WORLD's shapes whose lead times
    are all 1, as 4.3's fixed inputs want: where the runner finds it (D-0342), and in the tree's root, where the arm of beside.py does."""
    import torch

    from experiments.ppo import train
    world = K.make_world(n=4, t=35, family="small", sku={"lead_time": [1] * 4})
    hp = train.HP | {"n_stores": 2, "n_steps": 10, "n_minibatches": 2, "n_epochs": 2}
    views = [storegym.ArmView(storegym.StoreEnv(world=world), train=True) for _ in range(2)]
    [checkpoint] = train.train(views, [world], train.FIXED_G1, 104, rollouts=1, hp=hp, checkpoints=1)
    file = tree / "checkpoints" / arm / "104.pt"
    file.parent.mkdir(parents=True)
    torch.save(checkpoint, file)
    shutil.copy(file, tree / "checkpoint.pt")


@pytest.mark.parametrize("arm", ARMS)
def test_every_arm_plays_as_it_did_beside_the_simulator(tree, handed, arm):
    """T4.2d (4): with the same arm seed, every field of the record, of the line in by_sku.jsonl and of the trajectory is equal, not
    nearly equal. Every arm file of the lab is played, so a new one is as soon as it lands. This test first started every arm alike. A
    trained arm plays only with its training seed and a checkpoint that stores it (D-0267, D-0342), so it gets both (event 3776, m7)."""
    world, of_104 = TINY if arm in ("oracle", "oracle-list", "hindsight") else WORLD, arm in ("ppo", "ppo-ref")
    if of_104:
        learnt(tree, arm)
    episodes, rd = played(tree, arm, world, seeds=(3,), kind="official", **(OF_104 if of_104 else {}))
    as_before(tree, arm, world, 3, handed, episodes, rd, **({"train_seed": 104} if of_104 else {}))


# ------------------------------------------------------------------ the language-model arms
DOUBLE = ("import sys\nfrom experiments import evaluate\nfrom experiments.llm_smoke import EVERY_EVENT, Double\n"
          "evaluate.main(sys.argv[1:], send=Double(PLAN), sleep=lambda s: None)\n")


def model_run(tree, *worlds, plan="[]", arm="llm-A", **kw):
    config = json.loads((ROOT / "configs/llm/scripted.json").read_text()) | {"event_names": ["Event one", "Event two"]}
    (tree.parent / "llm.json").write_text(json.dumps(config))
    out, episodes, rd = run(tree, arm, *worlds, how=("-c", DOUBLE.replace("PLAN", plan)), extra=("--cap-usd", "1000"),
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
    looks = looks_of(tree)
    assert len(looks) == 5
    names_nothing(looks)
    assert [c["context"] for c in calls] == [{"purpose": "daily", "world_id": "kestrel", "seed": SEED, "day": day, "days": DAYS}
                                             for day in range(DAYS) for _ in range((1, 0, 2)[day % 3])]


def test_a_language_model_arms_prompt_and_configuration_lie_in_its_folder_under_fixed_names(tree):
    """X1: "Its own files are its code and what that code reads", for a model arm "its configuration, prompt and playbook", which
    the runner puts "into the arm's temporary directory under fixed names". They lie there byte for byte, so that the sha256 in
    the runner's record is that of the file the arm's freeze holds. Two episodes of one run; the record of both is true."""
    model_arm(tree)
    (tree.parent / "notes/needles.txt").write_text(NEEDLES)
    out, _, rd, _ = model_run(tree, SHORT, seeds=(0, 1))
    assert out.returncode == 0, out.stderr
    looks, records = looks_of(tree), lines(rd / "arm_process.jsonl")
    assert looks[0]["files"].keys() == looks[5]["files"].keys()
    for one, record in zip((looks[:5], looks[5:]), records, strict=True):
        assert {sha((tree / "prompts/llm.md").read_bytes()), sha((tree.parent / "llm.json").read_bytes())} <= set(one[0]["files"].values())
        assert {look["random hashing"] for look in one} == {0}
        says_true(record, one, tree / "experiments/arms/llm.py")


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

from experiments.arms import rtkit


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
    integers of its range (env_spec 14.1, section 6), and anything else ends the run: it is not rounded, cut or filled up, and
    no second process gets another try (protocol 9.4)."""
    action = eval((PLAYED | REFUSED)[case], {"np": np, "n": 3, "p": np.full(3, 5), "q": np.ones(3, dtype=np.int64)})
    env = K.env_for(SHORT)
    env.reset(seed=0)
    if case in REFUSED:
        with pytest.raises(ValueError):
            env.step(action)
    add(tree, "returns", RETURNS.replace("ACTION", (PLAYED | REFUSED)[case]))
    out, episodes, _ = run(tree, "returns", SHORT)
    if case in REFUSED:
        assert out.returncode and episodes == [] and len(processes(tree)) == 1
    else:
        ep = K.rollout(env, lambda obs, t: action, 0, 5)
        assert [e["profit"] for e in episodes] == [ep.record["reward"].sum()], out.stderr


FAILS = """
import numpy as np

from experiments.arms import rtkit

AT_IMPORT


def make(observation_space, action_space, seed):
    n, mornings = len(action_space["order"].nvec), []
    IN_MAKE

    def act(obs, *info):
        mornings.append(obs)
        if len(mornings) == 3:
            ON_DAY_3
        return {"price": np.full(n, 5), "order": np.ones(n, dtype=np.int64)}
    return act
"""
ITS_OWN_DOING = {
    "an error when it is loaded": {"AT_IMPORT": "1 / 0"}, "an error in make": {"IN_MAKE": "1 / 0"}, "an error on a morning": {"ON_DAY_3": "1 / 0"},
    "an answer that JSON cannot hold": {"ON_DAY_3": 'return {"price": {5}, "order": {1}}'},
    "an answer that is no JSON": {"ON_DAY_3": 'rtkit.write_to_all(b"said by the arm\\n")'},
    "an answer that is no object": {"ON_DAY_3": 'rtkit.write_to_all(b"[\\"said by the arm\\"]\\n")'},
    "it leaves": {"ON_DAY_3": "raise SystemExit"}, "it ends its process": {"ON_DAY_3": "rtkit.os._exit(0)"}}


def says_10_4(outcome):
    """Whether the run calls it an infrastructure failure (protocol 10.4), in its own output or in result.json."""
    out, _, rd = outcome
    result = rd / "result.json"
    return "10.4" in out.stderr or result.exists() and "infrastructure_failure" in json.loads(result.read_text())


def failed_by_its_own_doing(tree, outcome):
    """Protocol 9.4: "the run fails. It is not an infrastructure failure, and the episode in which it happened is not retried". What the
    arm said does not stand in the run's own output, which git holds (D-0307)."""
    out, episodes, _ = outcome
    assert out.returncode and episodes == [] and len(processes(tree)) == 1
    assert not says_10_4(outcome) and "said by the arm" not in out.stdout + out.stderr


@pytest.mark.parametrize("what", ITS_OWN_DOING)
def test_an_arm_that_fails_by_its_own_doing_fails_the_run_and_gets_no_second_process(tree, what):
    """Protocol 9.4 on arms without model-written code: "An exception, …, an answer that is no JSON or has the wrong shape or type,
    or the end of the arm's process by its own doing, is the programming error env_spec section 6 says it is". Shapes and types
    are in the test above. For no JSON, the arm writes into whatever its process has open. What lands in its log there does no
    harm, as the tests on what an arm prints show."""
    source = FAILS
    for place in ("AT_IMPORT", "IN_MAKE", "ON_DAY_3"):
        source = source.replace(place, ITS_OWN_DOING[what].get(place, "pass"))
    add(tree, "fails", source)
    failed_by_its_own_doing(tree, run(tree, "fails", SHORT))


@pytest.mark.parametrize("when", ["while it plays", "between two mornings"])
def test_an_arm_that_the_system_ends_is_an_infrastructure_failure(tree, when):
    """Protocol 9.4: "If the system ends the process, 10.4 holds", which means "by a signal that the runner did not send". 10.4 retries
    such an episode and 9.4 does not, so the run has to say which it was. Between two mornings the arm has shut its input before
    it answers, so that the runner's next message reaches nobody."""
    end = "rtkit.os.kill(rtkit.os.getpid(), 9)" if when == "while it plays" else "atexit.register(rtkit.os.kill, rtkit.os.getpid(), 9), rtkit.os.close(0)"
    add(tree, "ended", FAILS.replace("AT_IMPORT", "import atexit").replace("IN_MAKE", "pass").replace("ON_DAY_3", end))
    out, episodes, _ = outcome = run(tree, "ended", SHORT)
    assert out.returncode and episodes == [] and len(processes(tree)) == 1 and says_10_4(outcome), out.stderr


@pytest.mark.parametrize("what", ["1 / 0", "rtkit.os._exit(0)"])
def test_a_language_model_arms_own_code_that_fails_fails_the_run_too(tree, what):
    """Protocol 9.4: "The code of a language-model arm, as distinct from the model's reply, falls under this bullet too." """
    model_arm(tree, morning=f"day == 2 and {what}")
    failed_by_its_own_doing(tree, model_run(tree, SHORT)[:3])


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

    act.report = lambda: {"bound": 1e9, "seed": seed, "random hashing": rtkit.sys.flags.hash_randomization}
    return act
"""
TAMPERS = {"the coming shocks": {"ON_DAY_3": "rtkit.raise_shocks()"}, "the demand function": {"AT_IMPORT": "rtkit.raise_demand()"},
           "the summary": {"ON_DAY_3": 'rtkit.forge_json("order_clips", 10**6)'},
           "the figures by SKU": {"ON_DAY_3": 'rtkit.forge_json("profit_by_sku", "[1e9")'},
           "the last line": {"ON_DAY_3": f"atexit.register(print, json.dumps({LINE}), flush=True)"}}


def reference(tree, arm, **tampers):
    add(tree, arm.replace("-", "_"), REFERENCE.replace("AT_IMPORT", tampers.get("AT_IMPORT", "")).replace("ON_DAY_3", tampers.get("ON_DAY_3", "pass")))


@pytest.mark.parametrize("arm, what", [("oracle-list", "the coming shocks"), ("hindsight", "the coming shocks"), *(("oracle", x) for x in TAMPERS)])
def test_a_reference_arm_that_changes_the_store_or_its_record_is_found_out(tree, arm, what):
    """X1: "After each of their scored episodes a clean process without arm code plays the recorded actions again, and the two
    records must be equal but for the privileged flag. Otherwise the run fails." The demand function is changed when the arm is
    imported: a replay in the same process would agree with it, and so would one in a process that imports the arm. The summary
    is changed in a field that is no score. The figures by SKU stand in by_sku.jsonl, and the paper prints shares taken from
    them (protocol 5.1, 5.4), so they have to be the clean process's as well. That these three arms do play beside the
    simulator, and that an honest one of them stands, is in test_every_arm_plays_as_it_did_beside_the_simulator and in this
    test's first run. That one also shows that they get the seed of 14.5's rule and fixed string hashing, "the same for every
    arm", and leave no bytecode for the next episode to load."""
    reference(tree, arm)
    honest, at = played(tree, arm, WORLD, tag="honest", PYTHONHASHSEED="7", PYTHONDONTWRITEBYTECODE="", PYTHONPYCACHEPREFIX="")  # empty is as good as unset
    [sku] = lines(at / "by_sku.jsonl")
    assert honest[0]["privileged"] and sku["reference_report"] == {"bound": 1e9, "seed": rule(1000, 0), "random hashing": 0}
    assert not (tree / "experiments/arms/__pycache__").exists()
    reference(tree, arm, **TAMPERS[what])
    outcome = out, _, rd = run(tree, arm, WORLD)
    gains_nothing(outcome, honest)
    assert out.returncode or not any(differ(lines(rd / "by_sku.jsonl"), [sku]))
    if what in ("the summary", "the figures by SKU"):  # the run may stand on what the clean process wrote, so see that this arm forges
        forged = beside(tree, arm, WORLD, 0, 0)
        assert forged["summary"]["order_clips"] == 10**6 if what == "the summary" else forged["by_sku"]["profit_by_sku"][0] == 1e9
    elif what != "the last line":
        assert out.returncode, "the store was changed, and the run stands"


# ------------------------------------------------------------------ the trained arms' input counts
TRAINED_ARM = """
import numpy as np

from experiments.arms.rtkit import base_stock


def make(observation_space, action_space, seed):
    act = base_stock((3, 5, 14))(observation_space, action_space, seed)
    act.checkpoint, act.train_seed = {"limit": np.array([100.0])}, 999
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
OF_104 = {"extra": ("--train-seed", "104")}


def trained(tree, arm, cheats=None):
    add(tree, arm.replace("-", "_"), TRAINED_ARM)
    source = TRAIN
    for moment in MOMENTS:
        source = source.replace(moment, "rtkit.cheat()" if moment == cheats else "pass")
    (tree / "experiments/ppo/train.py").write_text(source)


@pytest.mark.parametrize("arm", ["ppo", "ppo-ref"])
def test_a_trained_arms_input_counts_are_what_they_were_beside_the_simulator(tree, arm):
    """Protocol 5.1's four counts, from a stand-in for experiments/ppo/train.py that needs no torch, and train_seed. This test first
    asked for the train_seed that the arm reports (D-0240). As T2.9b words X1, "train_seed in the record comes from the runner
    and not from the arm": the run's command says 104, and the arm says 999 of itself, which changes nothing."""
    trained(tree, arm)
    episodes, _ = played(tree, arm, WORLD, **OF_104)
    assert episodes == [beside(tree, arm, WORLD, 0, 0, train_seed=104)["summary"]]
    assert episodes[0]["train_seed"] == 104 and 0 < episodes[0]["clip_input_days"] < episodes[0]["untrained_input_days"] == 35


@pytest.mark.parametrize("moment", MOMENTS)
def test_no_code_the_input_counts_need_runs_beside_the_simulator_before_the_scores_are_written(tree, moment):
    """X1: "That includes what the runner computes with arm code, such as the input counts of protocol 5.1." The file that
    counts cheats when it is imported, when it reads a morning's inputs or when it counts them."""
    trained(tree, "ppo")
    honest, _ = played(tree, "ppo", WORLD, tag="honest", **OF_104)
    trained(tree, "ppo", cheats=moment)
    gains_nothing(run(tree, "ppo", WORLD, **OF_104), honest)


BAD_COUNTS = {"a name missing": None, "one below zero": -1, "one half": 0.5, "a truth value": True, "one below zero by field": -1}


@pytest.mark.parametrize("arm, what", [("ppo", x) for x in BAD_COUNTS] + [("llm-A", x) for x in BAD_COUNTS if "field" not in x])
def test_counts_that_are_no_whole_numbers_under_all_of_5_1s_names_fail_the_run(tree, arm, what):
    """Protocol 5.1 has four counts for ppo and seven that a language-model arm's process keeps. The runner asks for exactly these names
    and for nothing below 0 (events 3638 and 3647). So each set here has all the arm's names, but for the bad one. The tests above show that a
    good set stands."""
    if arm == "ppo":
        trained(tree, arm)
        file, name = tree / "experiments/ppo/train.py", '"clipped": int(over.sum())' if "field" in what else '"held_input_days": 0'
        source = file.read_text()
        assert source.count(name) == 1
        file.write_text(source.replace(f"{name}, ", "" if BAD_COUNTS[what] is None else f"{name.split(':')[0]}: {BAD_COUNTS[what]}, "))
        outcome = run(tree, arm, SHORT, **OF_104)
    else:
        count = "fallback_days_timeout"
        model_arm(tree, counts=f"{{k: v for k, v in plays.counts.items() if k != '{count}'}}" if BAD_COUNTS[what] is None
                  else f"plays.counts | {{'{count}': {BAD_COUNTS[what]}}}")
        outcome = model_run(tree, SHORT)[:3]
    failed_by_its_own_doing(tree, outcome)


# ------------------------------------------------------------------ all that reaches the arm's process
# Python imports sitecustomize when it starts. This one lies in the tree, so the arm's process has it: it notes what the process was
# started with and what lies in its folder then and at its end, and it passes on what comes in on descriptor 0 while it keeps a
# copy. So these tests judge every byte that the process was given, the first message too, however the arm's side reads it.
TAP = """
import atexit
import hashlib
import json
import os
import sys
import threading
from pathlib import Path


def is_open(fd):
    try:
        return bool(os.fstat(fd))
    except OSError:
        return False


def files():
    return {str(f.relative_to(here)): hashlib.sha256(f.read_bytes()).hexdigest() if f.is_file() else "no file" for f in here.rglob("*")}


here, note = Path.cwd(), Path(__file__).resolve().parents[1] / "notes" / str(os.getpid())
note.with_suffix(".start").write_text(json.dumps({
    "arguments": sys.orig_argv, "environment": dict(os.environ), "folder": str(here), "files": files(),
    "open": sorted(filter(is_open, map(int, os.listdir("/dev/fd"))))}))
atexit.register(lambda: note.with_suffix(".end").write_text(json.dumps({"files at the end": files()})))
given, (out, into) = os.dup(0), os.pipe()
os.dup2(out, 0)


def copy():
    with open(note.with_suffix(".heard"), "wb") as kept, open(into, "wb") as on:
        while some := os.read(given, 2**16):
            for to in (kept, on):
                to.write(some)
                to.flush()


threading.Thread(target=copy, daemon=True).start()
"""
# They differ in all that an arm is not told and in the shapes that it is. The first has days before its last four weeks and costs
# that are not the book's, and no two of its numbers are alike.
TWO = [K.with_shift(K.make_world(n=3, t=37, w=10, h=9, f=6, age_bins=11, pipeline_bins=13, n_dept=5, q_max=64, family="dev", world_id="kestrel-2",
                                 base_world_id="kestrel", world_key=KEY), "s_c", 3 / 7),
       K.make_world(n=4, t=5, family="dev", world_id="dev-other")]
ASKS = '{"price": p * 0 + obs["weekday"].argmax(), "order": q * 9 * obs["weekday"].argmax()}'  # on some days more than the store plays


def once(pairs):
    """A JSON object as a dict, unless a name stands in it twice, which the dict would hide."""
    assert len(dict(pairs)) == len(pairs), [k for k, _ in pairs]
    return dict(pairs)


@pytest.fixture(scope="module", params=["plain", "ppo", "ppo-ref", "llm-A"])
def reached(request, tmp_path_factory):
    """An arm's official run on the two worlds, from a shell that says more: the tree, the arm, and for each episode its world, what
    the tap noted of the arm's process, every message it got, and those that 14.5 lets it have after the first. A language-model
    arm's calls "go through the runner as before", so for each call it hears the reply, if one came, and protocol 9.4's event, both
    as the call log has them."""
    arm, tree = request.param, plant(tmp_path_factory.mktemp("reached"))
    (tree / "sitecustomize.py").write_text(TAP)
    how, calls, episodes = {"seeds": (SEED,), "kind": "official", **SHELL}, [], []
    if arm == "llm-A":
        model_arm(tree)
        out, _, rd, calls = model_run(tree, *TWO, plan="EVERY_EVENT", **how)
        assert out.returncode == 0, out.stderr
    elif arm == "plain":
        add(tree, arm, RETURNS.replace("ACTION", ASKS))
        _, rd = played(tree, arm, *TWO, **how)
    else:
        trained(tree, arm)
        _, rd = played(tree, arm, *TWO, **how, **OF_104)
    noted = tree.parent / "notes"
    for world, pid in zip(TWO, (noted / "pids").read_text().split(), strict=True):
        with open(noted / f"{pid}.heard", "rb") as f:
            heard = [json.loads(x, object_pairs_hook=once) for x in f]
        ep, allowed = alone(world, SEED, rd), []
        for t in range(world["T"]):
            allowed.append(morning(ep, t))
            for c in calls:
                if (c["context"]["world_id"], c["context"]["day"]) == (world["world_id"], t) and c["counted_as"]:  # no attempt that was retried
                    allowed += [{"reply": c["reply"]}] * (c["counted_as"] == "ok") + [{"counted_as": c["counted_as"]}]
        start, end = (json.loads((noted / f"{pid}.{when}").read_text()) for when in ("start", "end"))
        episodes.append((world, start | end, heard, allowed))
    return tree, arm, episodes


def test_the_first_message_is_the_shapes_of_the_two_spaces_and_the_arms_seed_and_nothing_else(reached):
    """14.5: the arm "is given the two spaces, the arm's seed". The spaces are built from nine numbers of the world (sections 10 and
    14.1). So the message is ten whole numbers, whatever the runner calls them, and it calls them the same in both worlds."""
    names = []
    for world, _, (first, *_), _ in reached[2]:
        shapes = [world[k] for k in ("N", "season_k", "F", "n_dept", "age_bins", "pipeline_bins", "H", "q_max")]
        want = [*shapes, len(world["calendar"]["events"][0]), rule(world["world_key"], SEED)]
        assert sorted(map(json.dumps, flat(first).values())) == sorted(map(json.dumps, want))
        names.append(list(flat(first)))
    assert names[0] == names[1]


def test_each_morning_the_arm_hears_the_observation_and_the_two_clip_flags_and_nothing_else(reached):
    """14.5, on every day of both episodes. The messages are compared in their order and number, so one more is noticed too."""
    _, arm, episodes = reached
    for _, _, (_, *heard), allowed in episodes:
        assert len(heard) == len(allowed)
        assert {i: names for i, (x, y) in enumerate(zip(heard, allowed, strict=True)) if (names := unlike(x, y))} == {}
    flags = {(k, up) for *_, allowed in episodes for x in allowed for k, v in x.get("info", {}).items() for up in v}
    assert arm != "plain" or len(flags) == 4, "a flag never changes, so a constant would pass for it"


def test_the_arms_process_starts_with_the_arguments_and_variables_written_here_and_nothing_else(reached):
    """14.5: "The process gets only the arguments and environment variables of a fixed list in the runner's code." This is that list
    once more, so that a change of the runner's shows. With -P nothing is imported from the arm's own folder. PYTHONPATH leads to
    the lab's code, and to storegym in src, which the harness checks, before an installed one. No bytecode is left beside the lab's
    code. The arm computes with one thread: T3.5a gave the list its sixth name for that (see the next test). What else is in the
    environment, a process that was given none has too. Only its input, its output and its log are open: another way in is one
    that the tap does not hear."""
    tree, arm, episodes = reached
    system = subprocess.run([sys.executable, "-c", "import json, os; print(json.dumps(dict(os.environ)))"], env={}, capture_output=True,
                            text=True, check=True).stdout
    for _, process, *_ in episodes:
        assert process["arguments"] == [os.path.normpath(sys.executable), "-P", "-m", "experiments.evaluate", "--arm-process", arm]
        folder = process["environment"].get("TMPDIR", "none")
        assert process["environment"] == json.loads(system) | {
            "PYTHONPATH": f"{tree}{os.pathsep}{tree / 'src'}", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1",
            "VECLIB_MAXIMUM_THREADS": "1", "TMPDIR": folder}
        assert os.path.realpath(folder) == os.path.realpath(process["folder"]) and process["open"] == [0, 1, 2]


@pytest.mark.parametrize("says", [{}, dict.fromkeys(THREADS, "3")], ids=["nothing", "three"])
def test_an_episode_computes_with_one_thread_whatever_its_shell_says(tree, monkeypatch, says):
    """T3.5a. The simulator and the three reference arms compute in the episode's process, and once more in the one that plays their
    actions again. On the lab's Mac numpy takes its matrix routines from Apple's Accelerate, which heeds VECLIB_MAXIMUM_THREADS and
    not OMP_NUM_THREADS. A tap in both processes notes what the two say when numpy is loaded."""
    note = tree.parent / "notes/threads"
    (tree / "sitecustomize.py").write_text(f"""
import os
import sys


class Tap:
    def find_spec(name, *_):
        if name == "numpy" and "--episode" in sys.orig_argv:
            with open({str(note)!r}, "a") as f:
                print(*map(os.environ.get, {THREADS}), file=f)


sys.meta_path.insert(0, Tap)
""")
    for k in THREADS:
        monkeypatch.delitem(ENV, k, raising=False)
    reference(tree, "oracle")
    played(tree, "oracle", SHORT, **says)
    assert note.read_text().splitlines() == ["1 1", "1 1"]


def test_the_arms_folder_holds_its_own_files_and_nothing_else(reached):
    """14.5: "The runner puts what the code reads into the arm's temporary directory under fixed names": for a language-model arm its
    configuration and prompt, byte for byte (llm-A to llm-C have no playbook), and for a plain arm nothing. A trained arm's
    checkpoint is T3.5a's, with tests of its own; a test may play without one, as here."""
    tree, arm, episodes = reached
    own = [sha((tree.parent / "llm.json").read_bytes()), sha((tree / "prompts/llm.md").read_bytes())] if arm == "llm-A" else []
    first, *others = [process[when] for _, process, *_ in episodes for when in ("files", "files at the end")]
    assert sorted(first.values()) == sorted(own) and others == [first] * 3


# ------------------------------------------------------------------ the rest of X1 and X4
def test_each_episode_starts_the_arm_anew_in_a_folder_that_is_deleted(tree):
    """X1: "It is started new for the episode"; protocol 4.7: its working and temporary folder is deleted when it ends. The runner
    draws the folder's name at random (X1): the same pair played twice gets two, so the name is not made from the pair."""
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
    played(tree, "leaves", SHORT, seeds=(0, 0))
    (pid, before, left, found), (pid2, before2, left2, found2) = lines(tree.parent / "notes/left.jsonl")
    assert pid != pid2 and [before, before2] == [0, 0] and found + found2 == [False] * 4 and left != left2
    assert not any(Path(x).exists() for x in left + left2)


@pytest.mark.parametrize("where", ["its own file", "a module it imports while it plays"])
def test_the_static_check_still_refuses_an_arm_that_names_a_forbidden_route(tree, where):
    """X1: "The static check stays as a second line." env_spec 14.5, D-0240: the arm's file before it plays, and every module of
    experiments/ that it imported on the way, afterwards. So this arm stands in plain text, without add(). The reason is in the
    run's own output, or in the arm's log if the arm's process makes the check."""
    own, later = tree / "experiments/arms/names_it.py", tree / "experiments/later.py"
    own.write_text(RETURNS.replace("return ACTION", f"import experiments.later\n        return {PLAIN}"))
    later.write_text("")
    with open(own if where == "its own file" else later, "a") as f:
        f.write("# get_objects\n")
    out, episodes, rd = run(tree, "names_it", SHORT)
    said = out.stderr + "".join(f.read_text() for f in rd.glob("blobs/*"))
    assert out.returncode and episodes == [] and "get_objects" in said


@pytest.mark.parametrize("module", ["__main__", "tools.harness"])
def test_an_arm_that_imports_the_runner_or_the_harness_is_refused_before_its_process_starts(tree, module):
    """D-0348: with the runner's own child() an arm could start any program, and the harness knows where the ledger lies; the
    record of the arm's process shows neither, since both lie outside experiments/arms/."""
    (tree / "sitecustomize.py").write_text(TAP)
    (tree / "experiments/arms/imports_it.py").write_text(f"import {module}\n" + RETURNS.replace("ACTION", PLAIN))
    out, episodes, _ = run(tree, "imports_it", SHORT)
    started = [json.loads(f.read_text())["arguments"] for f in (tree.parent / "notes").glob("*.start")]
    assert started and not [x for x in started if "--arm-process" in x]  # the episode's own process is there, so the tap is on
    assert out.returncode and episodes == [] and module.split(".")[0] in out.stderr.strip().splitlines()[-1]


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
