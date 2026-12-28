"""The comparing run: --against DIR in place of --out DIR (protocol 10.10, row T2.6; event 3034, point 1). A second agent
makes the whole set once more from the same inputs, in a folder that is gone afterwards, and the command compares the two
indexes, so that nobody opens a sealed file."""
import contextlib
import json
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace

import pytest
import worldkit as K
from test_gen_files import ONE, edit_index, files

import storegym.world


def written_at(folder) -> dict:
    """{path: when it was last written} for the folder and everything in it. This opens no file, and one that came and went
    shows in its folder's time."""
    return {path: path.stat().st_mtime_ns for path in (folder, *folder.rglob("*"))}


def hashes(run) -> dict:
    """{path: sha256} of the index, the records and every world, taken from the files themselves."""
    return {name: K.sha256(run.out / name) for name in files(run.out) - {".gitignore"}}


@pytest.fixture
def compare(tiny, tmp_path, monkeypatch):
    """compare() makes the small set once more against a copy of the first writing, and returns the command's end and the
    run's result.json. However it ends, nothing is left in the temporary directory and the copy is as it was."""
    def go(prepare=lambda theirs: None, t=None, kind="smoke", more=()):
        assert tiny.index  # made before the temporary directory is another one
        theirs, temporary, result = shutil.copytree(tiny.out, tmp_path / "theirs"), tmp_path / "temporary", tmp_path / "R-simulated" / "result.json"
        prepare(theirs)
        before = written_at(theirs)
        temporary.mkdir()
        monkeypatch.setattr(tempfile, "tempdir", str(temporary))
        monkeypatch.setenv("TMPDIR", str(temporary))
        args = K.argv(K.write(tmp_path / "in", t or K.tables(K.TINY)), theirs, "--simulated", *more)
        args[args.index("--out")] = "--against"
        with K.registered(kind, result.parent) if kind else contextlib.nullcontext():
            try:
                done = K.command(*args)
            except KeyboardInterrupt:
                done = SimpleNamespace(status=130, text="")  # as Python itself ends on one
        assert not list(temporary.iterdir()) and written_at(theirs) == before, done.text
        return done, json.loads(result.read_text()) if result.exists() else None
    return go


# ---------------------------------------------------------------- the comparison
def only_the_index_can_be_read(theirs):
    for name in files(theirs) - {"index.json"}:
        (theirs / name).write_text("something else")
        (theirs / name).chmod(0)


@pytest.mark.parametrize("kind", ["smoke", None])
def test_an_equal_set_matches_by_its_index_alone(compare, tiny, kind):
    """The paths are the index's own, relative to DIR. Outside a registered run the exit status alone tells."""
    done, result = compare(only_the_index_can_be_read, kind=kind)
    assert done.status == 0, done.text
    assert result == ({"theirs": hashes(tiny), "ours": hashes(tiny), "match": True} if kind else None)


def test_a_set_from_another_input_does_not_match(compare, tiny):
    """An envelope that reaches further adds a shift level (8.2), so this set has worlds that DIR's index does not list."""
    t = K.tables(K.TINY)
    t.params["fitted"]["envelope"]["elasticity"]["up"] = 3.2
    done, result = compare(t=t)
    assert done.status == 1 and result["match"] is False and result["theirs"] == hashes(tiny), done.text
    assert result["ours"].keys() > result["theirs"].keys()


@pytest.mark.parametrize("key", ["sha256", "content_sha256"])
def test_one_changed_hash_in_the_index_is_no_match(compare, tiny, tmp_path, key):
    """A world's second hash stands in neither list, so there the hash of the index itself is all that differs."""
    done, result = compare(lambda theirs: edit_index(theirs, lambda entry: entry.update({key: "0" * 64})))
    theirs = hashes(tiny) | {"index.json": K.sha256(tmp_path / "theirs" / "index.json")} | ({ONE: "0" * 64} if key == "sha256" else {})
    assert done.status == 1 and result == {"theirs": theirs, "ours": hashes(tiny), "match": False}, done.text


# ---------------------------------------------------------------- the folder
@pytest.mark.parametrize("error, says", [(ValueError, "skus.dispersion"), (RuntimeError, "RuntimeError"), (KeyboardInterrupt, "")],
                         ids=["a refused world", "an error that nobody foresaw", "a stop by hand"])
def test_the_folder_lies_in_the_temporary_directory_and_no_bad_end_leaves_it_there(compare, tiny, tmp_path, monkeypatch, error, says):
    """compare() looks afterwards. In the study the folder holds sealed worlds. No such end leaves a result either."""
    assert tiny.index
    held = []

    def check_world(world):
        held.append(list((tmp_path / "temporary").rglob(f"{world['world_id']}.json")))
        raise error(f"world {world['world_id']}: skus.dispersion: a rule")
    monkeypatch.setattr(storegym.world, "check_world", check_world, raising=False)
    done, result = compare()
    assert held and all(held) and result is None and says in done.text, done.text
    assert done.status == 1 if error is ValueError else done.status not in (0, None)


HEARING = """
import os, runpy, shutil, signal, sys
hangup, own, real = getattr(signal, sys.argv.pop(1)), sys.argv.pop(1), shutil.rmtree
signal.signal(signal.SIGHUP, hangup)  # whatever the tests themselves were started under
signal.signal(signal.SIGQUIT, signal.SIG_DFL)  # likewise, since a shell has what it starts with "&" ignore it
def rmtree(*args, **named):
    if own:
        os.kill(os.getpid(), getattr(signal, own))  # just as the deletion begins
    real(*args, **named)
shutil.rmtree = rmtree
runpy.run_module("scripts.worlds", run_name="__main__", alter_sys=True)
"""


@pytest.mark.parametrize("name, hangup, own, status", [("SIGTERM", "SIG_DFL", "", 143), ("SIGHUP", "SIG_DFL", "", 129), ("SIGQUIT", "SIG_DFL", "", 131), ("SIGHUP", "SIG_IGN", "", 0), ("SIGTERM", "SIG_DFL", "SIGTERM", 143), ("", "SIG_DFL", "SIGTERM", 143)],
                         ids=["SIGTERM", "SIGHUP", "SIGQUIT", "SIGHUP under nohup", "SIGTERM twice", "SIGTERM at the end of the run"])
def test_a_signal_that_ends_the_run_leaves_no_sealed_world_behind(full, tmp_path, name, hangup, own, status):
    """A tool's time limit, a stopped agent, a closed terminal or its quit key (SIGQUIT, integrity-auditor r2) ends a run this
    way, and "the same command deletes the folder, whatever the result" (protocol 10.10, row T2.6; integrity-auditor r1,
    blocking). A real process, since nothing within this one can stand for it. The signal goes out once the first sealed file
    lies there, and the large set takes many times longer to write than to look for that file. The exit status is 128 and the
    signal's number, a second signal does not stop the deletion, and a hangup that was ignored when the run began ends
    nothing (D-0338). In the last case none comes from outside: the first one falls into the deletion at the end of a whole
    run and breaks it off, so that nothing but the signal's handler is left to finish it (event 3370)."""
    assert full.index
    temporary, run_dir = tmp_path / "temporary", tmp_path / "R-simulated"
    temporary.mkdir()
    run_dir.mkdir()
    args = K.argv(full.inputs, full.out, "--simulated")
    args[args.index("--out")] = "--against"
    env = K.environment(K.ROOT / "src", K.ROOT, TMPDIR=str(temporary), **K.run_variables("smoke", run_dir))
    with subprocess.Popen([sys.executable, "-c", HEARING, hangup, own, *args], cwd=K.ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as run:
        while not (sealed := next(temporary.glob("worlds-*/sealed/*/*.json"), None)) and run.poll() is None:
            time.sleep(0.002)
        if name:
            run.send_signal(getattr(signal, name))
        said, _ = run.communicate(timeout=60)
    assert sealed and run.returncode == status, said
    assert not [p.relative_to(temporary) for p in temporary.rglob("*")] and (run_dir / "result.json").exists() == (status == 0), said


# ---------------------------------------------------------------- what is refused
def test_a_folder_without_an_index_is_refused(compare):
    """It is no complete set (2.2, step 4), so there is nothing to compare with."""
    done, result = compare(lambda theirs: (theirs / "index.json").unlink())
    assert done.status == 2 and "index" in done.text and result is None, done.text


def test_exactly_one_of_out_and_against_is_given(compare, tmp_path):
    done, result = compare(more=["--out", tmp_path / "out"])
    assert done.status == 2 and "--against" in done.text and result is None and not (tmp_path / "out").exists(), done.text
    args = K.argv(tmp_path / "in", tmp_path / "out", "--simulated")
    at = args.index("--out")
    done = K.command(*args[:at], *args[at + 2:])
    assert done.status == 2 and "--against" in done.text, done.text


def test_who_may_write_is_asked_here_too(compare):
    """V16, one case. The whole table is in test_gen_who.py."""
    done, result = compare(kind="analysis")
    assert done.status == 2 and "run" in done.text and result is None, done.text
