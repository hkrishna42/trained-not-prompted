"""The folder that the generator writes: its tree and its index (2.5), the hashes and the names (V1), what git takes (D-0307),
two writings of the same inputs (V14), and --check (2.2). What stands in the two records is in test_gen_records.py."""
import json
import os
import re
import shutil
import subprocess

import numpy as np
import pytest
import scipy
import worldkit as K

import storegym.world

COUNTS = {"full": dict(zip(K.FOLDERS, (4, 2, 12, 12, 34 * 12, 4 * 12), strict=True)), "tiny": dict(zip(K.FOLDERS, (1, 1, 4, 4, 30 * 4, 4 * 4), strict=True))}
BESIDE = {".gitignore", "index.json", "open/record.json", "sealed/record.json", K.ARMS}  # what is no world
INDEX = {"data_origin", "numpy", "scipy", "inputs", "records", "stores", "stores_per_state", "windows", "levels", "reads", "worlds"}
ENTRY = {"path", "world_id", "family", "store", "first_day", "draw", "base_world_id", "level", "sha256", "content_sha256"}
LEVEL = {"name", "factor", "direction", "level", "value", "x", "added", "label", "beyond", "grid_label"}


@pytest.fixture(params=["full", "tiny"])
def run(request):
    return request.getfixturevalue(request.param)


def files(folder) -> set[str]:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}


# ---------------------------------------------------------------- the tree
def test_the_folder_holds_the_worlds_the_records_and_nothing_else(run):
    """open/train and open/dev hold worlds alone, since worldcheck.py loads every *.json there."""
    paths = [e["path"] for e in run.index["worlds"]]
    assert files(run.out) == BESIDE | set(paths) and len(set(paths)) == len(paths)
    assert {f: len(run.pairs(f)) for f in K.FOLDERS} == COUNTS[run.shape.name]


def test_a_world_file_is_the_jsons_text_and_a_line_feed(run):
    for path, world in run.worlds.items():
        assert (run.out / path).read_bytes() == (json.dumps(world, allow_nan=False) + "\n").encode(), path


def test_gitignore_comes_first_and_the_index_last(run):
    """So no world file ever lies open to git add, and a folder without an index is no complete set (2.2, steps 2 and 4)."""
    assert run.done.status == 0, run.done.text
    at = {name: (run.out / name).stat().st_mtime_ns for name in files(run.out)}
    assert (run.out / ".gitignore").read_text() == "*\n!/.gitignore\n!/index.json\n"
    assert at[".gitignore"] == min(at.values()) and at["index.json"] == max(at.values())


def test_git_takes_the_index_and_no_world(tiny, tmp_path):
    """D-0307. In a repository of its own, with nobody's settings."""
    assert tiny.index
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    git = lambda *a: subprocess.run(["git", "-C", tmp_path, *a], env=env, check=True, capture_output=True, text=True).stdout
    shutil.copytree(tiny.out, tmp_path / "worlds")
    git("init", "-q")
    git("add", "-A")
    assert git("ls-files").split() == ["worlds/.gitignore", "worlds/index.json"]


# ---------------------------------------------------------------- the index
def test_the_index_has_exactly_the_interfaces_keys(run):
    """Of the two libraries that the draws go through, both versions (V3 asks for NumPy's; prof-stats r1, minor, for SciPy's,
    whose truncated normal the draws use). A level has 8.2's label and no other: the spread label (protocol 3.5) comes from
    the test stores, and the arms' file has the same list of levels."""
    assert set(run.index) == INDEX and all(set(e) == ENTRY for e in run.index["worlds"]) and all(set(x) == LEVEL for x in run.index["levels"])
    assert run.index["data_origin"] == "simulated" and (run.index["numpy"], run.index["scipy"]) == (np.__version__, scipy.__version__)


def test_the_index_names_every_input_and_every_record_by_its_sha256(run):
    assert run.index["inputs"] == {key: K.sha256(run.inputs / name) for key, name in K.NAMES.items()}
    assert run.index["records"] == {"open": K.sha256(run.out / "open" / "record.json"), "sealed": K.sha256(run.out / "sealed" / "record.json"), "arms": K.sha256(run.out / K.ARMS)}


def test_the_index_gives_the_stores_the_windows_and_what_was_read(run):
    """Protocol 3.2: the assignment, the hashes and the counts per state. The reads without their counts of items and rows,
    which V6 closes for a test store."""
    stores = {s: {"state": state, "role": role, "hash": K.h("store", s)} for s, (state, role) in run.shape.stores.items()}
    assert run.index["stores"] == stores and list(run.index["stores"]) == sorted(stores)
    assert run.index["stores_per_state"] == ({"AA": 3, "BB": 2, "CC": 1} if run.shape.name == "full" else {"CC": 3})
    assert run.index["windows"] == [{"split": split, "first_day": a, "last_day": b, "start_date": K.date_of(a).isoformat()} for split in ("train", "dev", "test") for a, b in run.shape.windows[split]]
    fields = ("purpose", "table", "stores", "first_day", "last_day")
    reads = [{"file": name, **{k: r[k] for k in fields}} for name, table in (("params", run.tables.params["fitted"]), ("test_params", run.tables.test_params)) for r in table["inputs"]]
    in_order = lambda rows: sorted(rows, key=lambda r: json.dumps(r, sort_keys=True))
    assert in_order(run.index["reads"]) == in_order(reads)


def test_each_entry_agrees_with_its_file(run):
    """V1: the file's name, the ID inside it and the hashes."""
    for e, w in run.pairs(*K.FOLDERS):
        base, _, level = w["world_id"].partition(".")
        store, first, draw = base.split("-")
        folder = "sealed/" + ("test" if not level else level if level == "constrained" else w["family"]) if store in run.shape.of_role("test") else "open/" + w["family"]
        assert e == {"path": f"{folder}/{w['world_id']}.json", "world_id": w["world_id"], "family": w["family"], "store": store, "first_day": int(first), "draw": int(draw),
                     "base_world_id": w["base_world_id"], "level": level or None, "sha256": K.sha256(run.out / e["path"]), "content_sha256": K.content_sha256(w)}


def test_the_index_is_in_v1s_order_with_one_entry_on_a_line(run):
    """By folder, then by the base world's ID as a string, so SIM_A1-1001-1 comes before SIM_A1-821-1; then as `levels`
    lists the levels. A trainer takes its worlds in this order. One line each, so that a diff of two indexes names worlds."""
    level = {None: 0, **{x["name"]: k for k, x in enumerate(run.index["levels"])}, "constrained": 0, **{p: k for k, p in enumerate(K.VARIANTS)}}
    entries = run.index["worlds"]
    assert entries == sorted(entries, key=lambda e: (K.FOLDERS.index(e["path"].rpartition("/")[0]), e["base_world_id"] or e["world_id"], level[e["level"]]))
    for folder in ("open/train", "open/dev"):
        assert [e["path"] for e, _ in run.pairs(folder)] == sorted(p.relative_to(run.out).as_posix() for p in (run.out / folder).iterdir())
    lines = [line.strip().removesuffix(",") for line in (run.out / "index.json").read_text().splitlines() if '"content_sha256"' in line]
    assert [json.loads(line) for line in lines] == entries


def decimals(x, path=""):
    if isinstance(x, dict | list):
        for k, v in x.items() if isinstance(x, dict) else ((None, v) for v in x):
            yield from decimals(v, f"{path}.{k}" if k else path)
    elif isinstance(x, float):
        yield path


def test_the_index_shows_no_fitted_value_and_nothing_of_the_run(run):
    """It goes into git (D-0307). Its only decimals are the levels', which protocol 8.1 and 8.2 give."""
    text = (run.out / "index.json").read_text() if run.index else ""
    assert set(decimals(run.index)) == {".levels.value", ".levels.x"}
    assert not K.fitted_shown(run.tables, text)
    assert not [x for x in (str(run.out), str(run.inputs), *K.NAMES.values(), "HARNESS") if x in text]


# ---------------------------------------------------------------- the two hashes
def test_moved_worlds_have_their_bases_second_hash_but_for_p42(run):
    """P42's packs differ. The second hash finds a sealed world that was saved under another name (N4)."""
    entry = {e["world_id"]: e for e in run.index["worlds"]}
    for e, _ in run.moved:
        assert (e["content_sha256"] == entry[e["base_world_id"]]["content_sha256"]) == (e["level"] != "P42")
    base = [e["content_sha256"] for e, _ in run.base]
    assert len(set(base)) == len(base)


def test_a_test_world_saved_as_a_small_configuration_is_found(tiny):
    entry, world = tiny.pairs("sealed/test")[0]
    copy = {**world, "family": "small", "world_id": "SIM_mine", "base_world_id": "SIM_other"}
    del copy["data_origin"]
    assert K.gen().content_sha256(copy) == entry["content_sha256"] == K.gen().content_sha256(world)
    assert K.gen().content_sha256({**copy, "world_key": copy["world_key"] + 1}) != entry["content_sha256"]


def test_two_writings_of_the_same_inputs_are_equal(tiny, tmp_path):
    """V14. The inputs lie elsewhere too, so nothing in a file can come from a path."""
    assert tiny.index
    shutil.copytree(tiny.inputs, tmp_path / "elsewhere")
    done = K.command(*K.argv(tmp_path / "elsewhere", tmp_path / "again", "--simulated"))
    assert done.status == 0, done.text
    assert files(tmp_path / "again") == files(tiny.out)
    assert not [name for name in files(tiny.out) if (tmp_path / "again" / name).read_bytes() != (tiny.out / name).read_bytes()]


# ---------------------------------------------------------------- what is printed
def test_the_command_prints_counts_names_and_hashes_only(run):
    """stdout is committed with the run (2.2). It has no decimal, NumPy's version aside. Which counts it gives is open: the
    number of all worlds, or one for each folder."""
    assert run.index
    text, counts = run.done.text.replace(np.__version__, ""), COUNTS[run.shape.name].values()
    assert not re.findall(r"\d\.\d", text) and (str(sum(counts)) in text or all(str(n) in text for n in counts))


# ---------------------------------------------------------------- --check
ONE = "sealed/test/SIM_C3-641-1.json"


def edit_index(folder, change):
    index = json.loads((folder / "index.json").read_text())
    change(next(e for e in index["worlds"] if e["path"] == ONE))
    (folder / "index.json").write_text(json.dumps(index))


def relabelled(folder):
    """The file and its entry carry another name, and only the ID inside the file still says what it was."""
    (folder / ONE).rename(folder / ONE.replace("-1.json", "-3.json"))
    edit_index(folder, lambda e: e.update(path=ONE.replace("-1.json", "-3.json"), world_id="SIM_C3-641-3"))


BROKEN = {
    "a renamed file": lambda d: (d / ONE).rename(d / ONE.replace("-1.json", "-3.json")),
    "a changed byte": lambda d: (d / ONE).write_bytes((d / ONE).read_bytes().replace(b'"d_cap": 21', b'"d_cap": 22')),
    "an extra file": lambda d: (d / "sealed" / "test" / "SIM_C3-641-4.json").write_bytes((d / ONE).read_bytes()),
    "a missing file": lambda d: (d / ONE).unlink(),
    "another id inside": relabelled,
    "another second hash": lambda d: edit_index(d, lambda e: e.update(content_sha256="0" * 64)),
    "a changed record": lambda d: (d / "sealed" / "record.json").write_text((d / "sealed" / "record.json").read_text() + "\n"),
    "a changed file for the arms": lambda d: (d / K.ARMS).write_text((d / K.ARMS).read_text() + "\n"),
    "no index": lambda d: (d / "index.json").unlink()}


def copy_of(run, tmp_path, monkeypatch):
    """A copy of the folder. Its check never asks check_world, which T2.12 has no need to call on a sealed world."""
    assert run.index
    monkeypatch.setattr(storegym.world, "check_world", lambda world: pytest.fail("--check called check_world"), raising=False)
    return shutil.copytree(run.out, tmp_path / "copy")


def test_a_whole_folder_passes_its_check(tiny, tmp_path, monkeypatch):
    """2.2: names, IDs and hashes. It gives no world to check_world, since T2.12 may run it on the sealed folder."""
    folder, asked = copy_of(tiny, tmp_path, monkeypatch), []
    monkeypatch.setattr(storegym.world, "check_world", asked.append, raising=False)
    done = K.command("--check", folder)
    assert done.status == 0 and not re.findall(r"\d\.\d", done.text) and not asked, done.text


@pytest.mark.parametrize("fault", BROKEN)
def test_the_check_names_the_file_that_does_not_agree(tiny, tmp_path, monkeypatch, fault):
    folder = copy_of(tiny, tmp_path, monkeypatch)
    BROKEN[fault](folder)
    before = files(folder)
    done = K.command("--check", folder)
    assert done.status == 1 and files(folder) == before, done.text  # it writes nothing
    name = {"a changed record": "record.json", "a changed file for the arms": K.ARMS.rpartition("/")[2], "no index": "index.json"}.get(fault, "SIM_C3-641-")
    assert name in done.text and (fault == "no index" or "SIM_C3-821" not in done.text)  # and no file that agrees
