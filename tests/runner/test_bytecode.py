"""Bytecode that Python plays in place of the source beside it (D-0371).

env_spec 14.5 has the static check read an arm's files and the runner record their sha256, and a freeze names the runner's and the
simulator's. All of them look at sources. Python takes the file in __pycache__ instead, if it says that it belongs to the source, and
neither git nor a freeze shows one. So a run is refused if such a file holds other code than its source compiles to: beside every
file of an arm that the runner checks in any run, and beside the runner and storegym where an official run refuses stale files. The
wording of the refusal is free."""
import importlib.util
import marshal
import py_compile
import shutil
import struct
from pathlib import Path

import pytest
from test_arm_process import RETURNS, SHORT, plant, run


@pytest.fixture
def tree(tmp_path):
    """The runner's files with a plain arm of two files, and beside them the installed storegym, which the simulator's process plays."""
    tree = plant(tmp_path)
    (tree / "experiments/arms/quiet.py").write_text(
        RETURNS.replace("return ACTION", 'from experiments import later\n        return {"price": p, "order": q * later.PACKS}'))
    (tree / "experiments/later.py").write_text('"""An arm\'s second file."""\nimport math\n\nPACKS = math.isqrt(1)\n')
    shutil.copytree(tree / "src/storegym", tmp_path / "installed/storegym")
    return tree


def lay(source, text, dated):
    """Beside the source, the bytecode of text, which Python takes for the source's own. Its head says either not to compare the two,
    or gives the source's date and length, which Python does compare (PEP 552)."""
    kept, now = Path(importlib.util.cache_from_source(str(source))), source.stat()
    kept.parent.mkdir(exist_ok=True)
    head = struct.pack("<III", 0, int(now.st_mtime), now.st_size) if dated else struct.pack("<III", 1, 0, 0)
    kept.write_bytes(importlib.util.MAGIC_NUMBER + head + marshal.dumps(compile(text, str(source), "exec", dont_inherit=True)))


def play(tree, kind):
    return run(tree, "quiet", SHORT, kind=kind, PYTHONPATH=str(tree.parent / "installed"))


@pytest.mark.parametrize("file, dated, kind", [
    pytest.param("experiments/arms/quiet.py", False, "dev", id="an arm's own file"),
    pytest.param("experiments/arms/quiet.py", True, "dev", id="an arm's own file, with its date and length"),
    pytest.param("experiments/later.py", False, "dev", id="a module that an arm imports while it plays"),
    pytest.param("../installed/storegym/access.py", False, "official", id="the installed storegym"),
    pytest.param("src/storegym/access.py", False, "official", id="the storegym in src"),
    pytest.param("experiments/evaluate.py", False, "official", id="the runner")])
def test_a_run_is_refused_if_the_bytecode_beside_a_checked_file_holds_other_code(tree, file, dated, kind):
    """The planted file holds the source's code and one line more, which leaves a note. So the runner's still has the check: against
    a planted runner without it nothing in the runner can help."""
    source, note = tree / file, tree.parent / "played"
    lay(source, source.read_text().replace("\nimport ", f"\nopen({str(note)!r}, 'w').close()\nimport ", 1), dated)
    out, episodes, _ = play(tree, kind)
    assert out.returncode and episodes == [], f"the run stands; the planted code played: {note.exists()}"


def test_a_run_stands_if_the_bytecode_beside_its_files_is_their_own(tree):
    """As Python writes it, beside every source of the runner, of the arms and of both storegyms. It holds the path that the source
    had then, and here that is another one: a folder can be moved, and the lab's own is reached by a link too."""
    for folder in (tree / "experiments", tree / "src", tree.parent / "installed"):
        for source in folder.rglob("*.py"):
            py_compile.compile(str(source), dfile=f"/another/folder/{source.name}", doraise=True)
    out, episodes, _ = play(tree, "official")
    assert out.returncode == 0 and len(episodes) == 1, out.stderr
