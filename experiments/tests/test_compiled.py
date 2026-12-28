"""D-0371 where a shell keeps Python's compiled files in a folder of its own (PYTHONPYCACHEPREFIX). The runner's process and the
episode's look there and nowhere else; an arm's process is not told of the folder and looks beside the source. So the same planted
file refuses a run for one process and is nothing to another. tests/runner/test_bytecode.py has whole runs with files beside the sources."""
import ast
import importlib.util
import py_compile
import shutil
import sys
from pathlib import Path

import pytest

from experiments import evaluate as ev

ROOT = Path(__file__).resolve().parents[2]
ALWAYS = py_compile.PycInvalidationMode.UNCHECKED_HASH  # Python takes such a file for the source's without comparing the two


@pytest.fixture
def shell(tmp_path, monkeypatch):
    """This process as a shell with PYTHONPYCACHEPREFIX starts it: the folder that the variable names."""
    monkeypatch.setattr(sys, "pycache_prefix", str(tmp_path / "elsewhere"))
    monkeypatch.setattr(sys, "dont_write_bytecode", False)  # a registered run sets it, and then nobody sees whether other_code() puts it back
    return sys.pycache_prefix


def planted(folder, name):
    """A source of folder, and the compiled file of another text where this process looks for the source's own."""
    source, other = folder / name, folder / "other.txt"
    source.write_text("PACKS = 1\n")
    other.write_text("PACKS = 2\n")
    py_compile.compile(str(other), importlib.util.cache_from_source(source), doraise=True, invalidation_mode=ALWAYS)
    return source


def test_a_compiled_file_counts_where_the_process_that_loads_the_source_looks_for_it(tmp_path, shell):
    source, own = planted(tmp_path, "arm.py"), (sys.pycache_prefix, sys.dont_write_bytecode)
    [why] = ev.other_code([source], shell)
    assert str(source) in why and importlib.util.cache_from_source(source) in why
    assert ev.other_code([source]) == []
    assert (sys.pycache_prefix, sys.dont_write_bytecode) == own, "the check changes where this process looks afterwards"


def test_a_reference_arms_files_are_looked_for_in_this_process_and_any_other_arms_beside_the_source(tmp_path, shell):
    source = planted(tmp_path, "arm.py")
    with pytest.raises(PermissionError, match="other code"):
        ev.check_files("oracle", [source])
    ev.check_files("naive", [source])


@pytest.mark.parametrize("arm, name", [("naive", "evaluate.py"), ("oracle", "evaluate.py"), ("llm-A", "llm_client.py")])
def test_the_runners_own_files_are_looked_for_in_this_process(tmp_path, monkeypatch, shell, arm, name):
    for f in ("evaluate.py", "llm_client.py"):
        shutil.copy(ROOT / "experiments" / f, tmp_path)
    monkeypatch.setattr(ev, "__file__", str(tmp_path / "evaluate.py"))
    assert ev.compiled_faults(arm) == []
    source = planted(tmp_path, name)
    [why] = ev.compiled_faults(arm)
    assert str(source) in why


def test_the_runner_imports_no_other_module_of_ours():
    """compiled_faults() names the runner's files by hand. A new import in one of them needs its place there, and then here. What an
    arm's process loads for the arm is on its own list."""
    found = {name for f in ("evaluate.py", "llm_client.py") for n in ast.walk(ast.parse((ROOT / "experiments" / f).read_bytes()))
             if isinstance(n, ast.Import | ast.ImportFrom)
             for name in ([a.name for a in n.names] if isinstance(n, ast.Import) else [f"{n.module}.{a.name}" for a in n.names])
             if (ROOT / name.split(".")[0]).is_dir()}
    assert found and all(name.startswith("experiments.llm_client.") for name in found), found


@pytest.mark.parametrize("kind", ["", "smoke", "dev", "official"])
def test_the_runners_own_files_refuse_a_run_of_any_kind(monkeypatch, capsys, kind):
    """The pilot, the tuning and every learning curve are dev runs."""
    monkeypatch.setattr(ev, "compiled_faults", lambda arm: [f"{arm}'s runner plays other code"])
    monkeypatch.setenv("HARNESS_RUN_KIND", kind)
    with pytest.raises(SystemExit):
        ev.main(["--arm", "naive", "--world", "none.json", "--seeds", "0"])
    assert "naive's runner plays other code" in capsys.readouterr().err


def test_what_python_itself_compiled_refuses_none_of_the_labs_sources(shell):
    """D-0371 is wrong if a run is refused for a file that Python made from the same source."""
    sources = [f for d in ("experiments", "src") for f in (ROOT / d).rglob("*.py")]
    for f in sources:
        py_compile.compile(str(f), dfile=f"/another/folder/{f.name}", doraise=True)
    assert len(sources) > 50 and ev.other_code(sources, shell) == []
