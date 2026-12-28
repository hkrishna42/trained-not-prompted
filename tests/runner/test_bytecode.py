"""Bytecode that Python plays in place of the source beside it (D-0371).

env_spec 14.5 has the static check read an arm's files and the runner record their sha256, and a freeze names the runner's and the
simulator's. All of them look at sources. Python plays the file in __pycache__ instead, if its head says that it belongs to the
source, and neither git nor a freeze shows one. So a run is refused if Python would play other code for a file of ours than its
source compiles to: for each file that the runner's own process, the episode's or the arm's loads, the installed storegym's too. A
file there that Python would not play refuses nothing. The wording of a refusal is free, but it names the files (D-0371: it "names the
cause").

T3.5b's part (D-0400, points 1 and 2; D-0406; event 3883): what the reviews of T3.5a left. On the runner of 9520776 the tests of a
forged instruction, stack size and kind of name are red, and so is the one of a package of our name in the environment. The others of
that part are green from the start, and breaks_t35b.py has the break that turns each one red."""
import dis
import importlib.util
import marshal
import py_compile
import re
import shutil
import struct
import sys
import sysconfig
import venv

import pytest
from test_arm_process import SHORT, model_arm, model_run, plant, run

ARM = """
import numpy as np


def make(observation_space, action_space, seed, **handle):
    n, two, one = len(action_space["order"].nvec), 2, 1

    def act(obs, *info):
        from experiments.arms import later, more
        return {"price": np.full(n, 5), "order": np.full(n, two - one + later.NONE + more.NONE)}

    def never(x):
        return lambda: x
    act.report = lambda: {"bound": 1e9}
    return act
"""


@pytest.fixture
def tree(tmp_path):
    """The runner's files with an arm of three files, once as a plain arm and once as a reference arm, and beside them the installed
    storegym, which the runner's own process and the episode's play. The arm's process plays the one in src."""
    tree = plant(tmp_path)
    for arm in ("quiet", "oracle"):
        (tree / f"experiments/arms/{arm}.py").write_text(ARM)
    for name in ("later", "more"):
        (tree / f"experiments/arms/{name}.py").write_text('"""A module of the arm."""\nimport math\n\nNONE = math.isqrt(0)\n')
    shutil.copytree(tree / "src/storegym", tmp_path / "installed/storegym")
    return tree


def beside(source):
    """Where Python looks for the source's bytecode, unless its shell names another folder."""
    return source.parent / "__pycache__" / f"{source.stem}.{sys.implementation.cache_tag}.pyc"


def lay(source, code, dated):
    """Beside the source, the bytecode of code (a text, or what marshal makes of a code object), which Python takes for the source's own.
    Its head says either not to compare the two, or gives the source's date and length, which Python does compare (PEP 552)."""
    now = source.stat()
    beside(source).parent.mkdir(exist_ok=True)
    head = struct.pack("<III", 0, int(now.st_mtime), now.st_size) if dated else struct.pack("<III", 1, 0, 0)
    body = marshal.dumps(compile(code, str(source), "exec", dont_inherit=True)) if isinstance(code, str) else code
    beside(source).write_bytes(importlib.util.MAGIC_NUMBER + head + body)


def play(tree, kind, arm="quiet", **shell):
    shell = {"kind": kind, "PYTHONPATH": str(tree.parent / "installed"), "PYTHONPYCACHEPREFIX": "", **shell}
    if arm != "llm-A":
        return run(tree, arm, SHORT, **shell)
    model_arm(tree)
    return model_run(tree, SHORT, **shell)[:3]


@pytest.mark.parametrize("file, arm, kind, dated, elsewhere", [
    pytest.param("experiments/arms/quiet.py", "quiet", "dev", False, False, id="an arm's own file"),
    pytest.param("experiments/arms/quiet.py", "quiet", "dev", True, False, id="an arm's own file, with its date and length"),
    pytest.param("experiments/arms/later.py", "quiet", "dev", False, False, id="a module that an arm imports while it plays"),
    pytest.param("experiments/arms/later.py", "quiet", "dev", False, True, id="such a module, and the shell keeps bytecode elsewhere"),
    pytest.param("experiments/arms/later.py", "oracle", "dev", False, False, id="a module that a reference arm imports while it plays"),
    pytest.param("experiments/arms/more.py", "oracle", "dev", False, False, id="the second module that it imports"),
    pytest.param("../installed/storegym/access.py", "quiet", "official", False, False, id="the installed storegym"),
    pytest.param("src/storegym/access.py", "quiet", "official", False, False, id="the storegym in src"),
    pytest.param("experiments/evaluate.py", "quiet", "official", False, False, id="the runner"),
    pytest.param("experiments/evaluate.py", "quiet", "official", False, True, id="the runner, and the shell keeps bytecode elsewhere"),
    pytest.param("experiments/llm_client.py", "llm-A", "official", False, False, id="the client that calls the models")])
def test_a_run_is_refused_if_python_would_play_other_code_than_the_source_holds(tree, file, arm, kind, dated, elsewhere):
    """The planted file holds the source's code and one line more, which leaves a note. So the runner's still has the check: against
    a planted runner without it nothing in the runner can help. A shell with PYTHONPYCACHEPREFIX keeps the bytecode of the runner's
    own process and of the episode's in another folder; the arm's process is not told (14.5's list) and looks beside the source."""
    source, note = tree / file, tree.parent / "played"
    lay(source, source.read_text().replace("\nimport ", f"\nopen({str(note)!r}, 'w').close()\nimport ", 1), dated)
    out, episodes, _ = play(tree, kind, arm, **{"PYTHONPYCACHEPREFIX": str(tree.parent / "cache")} if elsewhere else {})
    assert out.returncode and episodes == [], f"the run stands; the planted code played: {note.exists()}"


@pytest.mark.parametrize("what", ["nothing", "their own", "an older version's"])
def test_a_run_stands_on_bytecode_that_changes_nothing_and_leaves_none_of_its_own(tree, what):
    """Beside every source of the runner, of the arms and of both storegyms: nothing, or what Python itself writes there. It holds the
    path that the source had then, and here that is another one: a folder can be moved, and the lab's own is reached by a link too.
    An older version's has another length in its head, so Python plays the source; tests and a new version leave such files behind.
    The shell lets Python write bytecode. The runner's own process may then write its own, but the check may not: beside the arm's
    files and src's storegym, which that process does not import, all stays as it was."""
    for source in [f for d in (tree / "experiments", tree / "src", tree.parent / "installed") for f in d.rglob("*.py") if what != "nothing"]:
        now, older = source.read_bytes(), what == "an older version's"
        if older:
            source.write_bytes(now + b"\nraise SystemExit('an older version plays')\n")
        py_compile.compile(str(source), str(beside(source)), f"/another/folder/{source.name}", doraise=True)
        if older:
            source.write_bytes(now)

    def kept():
        return {f: f.read_bytes() for d in ("experiments/arms", "src") for f in (tree / d).rglob("*.pyc")}
    before = kept()
    out, episodes, _ = play(tree, "official", PYTHONDONTWRITEBYTECODE="")  # empty is as good as unset
    assert out.returncode == 0 and len(episodes) == 1, out.stderr
    assert (what == "nothing") == (before == {}) and kept() == before


@pytest.mark.parametrize("how, shell", [(("-O",), {}), ((), {"PYTHONOPTIMIZE": "1"})], ids=["-O", "PYTHONOPTIMIZE"])
def test_a_run_is_refused_if_python_leaves_out_the_asserts(tree, how, shell):
    """Every assert of the runner and of storegym would be off, and bytecode would have another name for the runner's own process than
    for the arm's. The runner refuses before it writes anything, and says why."""
    out, _, rd = run(tree, "quiet", SHORT, how=(*how, "-m", "experiments.evaluate"), PYTHONPATH=str(tree.parent / "installed"), **shell)
    assert out.returncode and not any(rd.iterdir()), "the run is not refused"
    assert re.search(r"-O\b|(?i:optimi[sz]e)", out.stderr), out.stderr


# ------------------------------------------------------------------ what the reviews of T3.5a left (T3.5b)
def functions(code):
    """This code object and every one inside it."""
    yield code
    for c in code.co_consts:
        if hasattr(c, "co_code"):
            yield from functions(c)


def forged(source, what):
    """The source's own bytecode with one change in a function inside another. never() is not called, so the last two change no run."""
    def change(c, **fields):
        inside = tuple(change(k, **fields) if hasattr(k, "co_code") else k for k in c.co_consts)
        return c.replace(co_consts=inside, **(fields if c.co_name == "never" else {}))
    own = compile(source.read_bytes(), str(source), "exec", dont_inherit=True)
    if what == "another operator":
        return marshal.dumps(compile(source.read_text().replace("two - one", "two + one"), str(source), "exec", dont_inherit=True))
    if what == "another stack size":
        return marshal.dumps(change(own, co_stacksize=9))
    if what == "a plain name for a cell":
        return marshal.dumps(change(own, co_cellvars=()))
    raw, [act] = bytearray(marshal.dumps(own)), [f for f in functions(own) if f.co_name == "act"]
    [minus] = [i.offset for i in dis.get_instructions(act) if i.opname == "BINARY_OP" and i.argrepr == "-"]
    assert raw.count(act.co_code) == 1
    raw[raw.index(act.co_code) + minus] = dis._all_opmap["BINARY_OP_ADD_INT"]  # what CPython itself puts in the place of a + that adds whole numbers
    return bytes(raw)


@pytest.mark.parametrize("what", ["another operator", "an instruction as Python stores it", "another stack size", "a plain name for a cell"])
def test_a_run_is_refused_for_a_planted_file_that_differs_in_one_thing_alone(tree, what):
    """D-0400, point 1, and event 3883: the check compares the instructions as they are stored, the stack size and the kinds of the
    names too, "in every nested code object". The first of these files orders three packs for one and has the source's names and
    constants. The second does the same, and Python's own == takes it for the source's, as it does the last two (CPython 3.12)."""
    source = tree / "experiments/arms/quiet.py"
    lay(source, forged(source, what), dated=True)
    out, episodes, _ = play(tree, "official")
    assert out.returncode and episodes == [], f"the run stands, with {episodes[0]['received_units']} units received"


def test_the_refusal_names_every_file_of_the_runner_and_of_both_storegyms(tree):
    """D-0377: "evaluate.py and storegym as that process imports it … and evaluate.py and src/storegym as the arm's process loads them". Every
    file of the three has a planted one here, so a check that passes over one shows."""
    ours = [tree / "experiments/evaluate.py", *(tree / "src/storegym").glob("*.py"), *(tree.parent / "installed/storegym").glob("*.py")]
    for source in ours:
        lay(source, source.read_text() + "\nPLANTED = True\n", False)
    out, episodes, _ = play(tree, "official")
    assert len(ours) > 10 and out.returncode and episodes == []
    assert [str(f) for f in ours if str(f) not in out.stderr] == []


CALLED = """
import os
import sys
from pathlib import Path

from experiments import evaluate

evaluate.episode(sys.argv[2], Path(sys.argv[4]), 0, None, Path(os.environ["HARNESS_RUN_DIR"]))
"""


def test_an_episode_that_is_played_without_main_is_refused_too(tree):
    """A training run plays its own checkpoints with episode() (D-0342) and never comes to main(), whose check is then not made in its own
    process. D-0377 has it made "again in each episode's"."""
    source = tree.parent / "installed/storegym/access.py"
    lay(source, source.read_text() + "\nPLANTED = True\n", False)
    out, _, _ = play(tree, "dev", how=("-c", CALLED))
    assert out.returncode


def test_a_reference_arms_run_stands_on_a_planted_file_that_no_process_of_it_plays(tree):
    """Event 3579 has a run refused for "Only code that Python would really play", and D-0377 looks where the process that loads a file looks,
    because the other way "refuses a run for a file that no process plays". A reference arm plays beside the simulator, with the installed
    storegym, so nothing takes the file beside the one in src."""
    source, note = tree / "src/storegym/access.py", tree.parent / "played"
    lay(source, source.read_text() + f"\nopen({str(note)!r}, 'w').close()\n", False)
    out, episodes, _ = play(tree, "official", "oracle")
    assert out.returncode == 0 and len(episodes) == 1 and not note.exists(), out.stderr


def test_a_package_of_our_name_in_the_environment_does_not_play_in_place_of_ours(tree, monkeypatch):
    """D-0406: "so that nothing of the same name in the environment plays in their place". Our folder has no __init__.py, and then Python
    prefers a regular package from any later place on its path. The environment here is the test's own and finds all of the lab's packages. The
    package in it notes who loads it and hands on to ours, so that its run stands."""
    environment, note = tree.parent / "environment", tree.parent / "played"
    venv.create(environment, symlinks=True)
    [packages] = environment.glob("lib/python*/site-packages")
    (packages / "the_labs.pth").write_text(sysconfig.get_path("purelib") + "\n")
    (packages / "experiments").mkdir()
    (packages / "experiments/__init__.py").write_text(f"""
import sys

with open({str(note)!r}, "a") as f:
    f.write(next((x for x in ("--episode", "--arm-process") if x in sys.orig_argv), "the runner") + " ")
__path__[:] = [{str(tree / "experiments")!r}]
""")
    monkeypatch.setattr(sys, "executable", str(environment / "bin/python"))
    out, episodes, _ = play(tree, "dev")
    assert not note.exists(), f"it played in {note.read_text()}"
    assert out.returncode == 0 and len(episodes) == 1, out.stderr
