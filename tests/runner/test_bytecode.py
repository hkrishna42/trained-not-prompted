"""Bytecode that Python plays in place of the source beside it (D-0371).

env_spec 14.5 has the static check read an arm's files and the runner record their sha256, and a freeze names the runner's and the
simulator's. All of them look at sources. Python plays the file in __pycache__ instead, if its head says that it belongs to the
source, and neither git nor a freeze shows one. So a run is refused if Python would play other code for a file of ours than its
source compiles to: for each file that the runner's own process, the episode's or the arm's loads, the installed storegym's too. A
file there that Python would not play refuses nothing. The wording of a refusal is free."""
import importlib.util
import marshal
import py_compile
import re
import shutil
import struct
import sys

import pytest
from test_arm_process import SHORT, model_arm, model_run, plant, run

ARM = """
import numpy as np


def make(observation_space, action_space, seed, **handle):
    n = len(action_space["order"].nvec)

    def act(obs, *info):
        from experiments.arms import later
        return {"price": np.full(n, 5), "order": np.full(n, later.PACKS)}
    act.report = lambda: {"bound": 1e9}
    return act
"""


@pytest.fixture
def tree(tmp_path):
    """The runner's files with an arm of two files, once as a plain arm and once as a reference arm, and beside them the installed
    storegym, which the runner's own process and the episode's play. The arm's process plays the one in src."""
    tree = plant(tmp_path)
    for arm in ("quiet", "oracle"):
        (tree / f"experiments/arms/{arm}.py").write_text(ARM)
    (tree / "experiments/arms/later.py").write_text('"""The arm\'s second file."""\nimport math\n\nPACKS = math.isqrt(1)\n')
    shutil.copytree(tree / "src/storegym", tmp_path / "installed/storegym")
    return tree


def beside(source):
    """Where Python looks for the source's bytecode, unless its shell names another folder."""
    return source.parent / "__pycache__" / f"{source.stem}.{sys.implementation.cache_tag}.pyc"


def lay(source, text, dated):
    """Beside the source, the bytecode of text, which Python takes for the source's own. Its head says either not to compare the two,
    or gives the source's date and length, which Python does compare (PEP 552)."""
    now = source.stat()
    beside(source).parent.mkdir(exist_ok=True)
    head = struct.pack("<III", 0, int(now.st_mtime), now.st_size) if dated else struct.pack("<III", 1, 0, 0)
    beside(source).write_bytes(importlib.util.MAGIC_NUMBER + head + marshal.dumps(compile(text, str(source), "exec", dont_inherit=True)))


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
