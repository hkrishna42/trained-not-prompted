"""Who may write worlds (2.2's table, V11 and V16), when the code counts as committed, and what a registered run leaves in its
own folder (2.2, D-0307, V9). ./h run exec sets the variables; worldkit.registered does the same in this process."""
import json
import math
import re
import shutil
import subprocess
import sys
from collections import Counter

import pytest
import worldkit as K
from simkit import FITTED

OTHERS = ["dev", "tune", "official", "analysis"]  # every registered kind but smoke


@pytest.fixture
def small_set(tmp_path):
    """TINY's files, under the study's label or as they are, and the command on them in a run of some kind or in none."""
    def go(kind, fitted: bool, **other):
        t = K.labelled_as_fitted(K.tables(K.TINY)) if fitted else K.tables(K.TINY)
        args = K.argv(K.write(tmp_path / "in", t), tmp_path / "out", *([] if fitted else ["--simulated"]))
        if kind is None:
            return K.command(*args)
        with K.registered(kind, tmp_path / "R-simulated", **other):
            return K.command(*args)
    return go


def all_committed() -> list:
    return []


def nothing_written(folder) -> bool:
    return not (folder / "out").exists() and not (folder / "R-simulated" / "result.json").exists()


# ---------------------------------------------------------------- the table
@pytest.mark.parametrize("kind", OTHERS)
def test_simulated_worlds_are_refused_in_a_registered_run(small_set, tmp_path, kind):
    """V16: such a run is the study's. A smoke run may write them, as the large set's fixture does."""
    done = small_set(kind, fitted=False)
    assert done.status == 2 and "run" in done.text and nothing_written(tmp_path), done.text


@pytest.mark.parametrize("kind", [None, "smoke"])
def test_the_studys_worlds_are_written_in_a_registered_run_only(small_set, tmp_path, monkeypatch, kind):
    """V11. A smoke run is registered, but nothing rests on it, so it writes none of the study's worlds either."""
    monkeypatch.setattr(K.gen(), "uncommitted", all_committed)
    done = small_set(kind, fitted=True)
    assert done.status == 2 and "run" in done.text and nothing_written(tmp_path), done.text


@pytest.mark.parametrize("other, says", [({"RUN_ID": None}, "HARNESS_RUN_ID"), ({"RUN_DIR": None}, "HARNESS_RUN_DIR"), ({"RUN_DIR": "no such folder"}, "HARNESS_RUN_DIR"), ({"MOCK": "1"}, "HARNESS_MOCK")],
                         ids=["no run ID", "no run folder", "a run folder that is not there", "a mock run"])
def test_a_kind_alone_makes_no_registered_run(small_set, tmp_path, monkeypatch, other, says):
    """Protocol 3.5: every writing is a registered run, and the paper counts them. Without an ID or a folder the ledger has no
    such run, and nothing may rest on a mock run (integrity-auditor r1, major). The message names what is wrong."""
    monkeypatch.setattr(K.gen(), "uncommitted", all_committed)
    done = small_set("analysis", fitted=True, **other)
    assert done.status == 2 and says in done.text and "registered run" in done.text and nothing_written(tmp_path), done.text


def test_the_studys_worlds_come_from_committed_code_only(small_set, tmp_path, monkeypatch):
    monkeypatch.setattr(K.gen(), "uncommitted", lambda: ["scripts/worlds.py"])
    done = small_set("analysis", fitted=True)
    assert done.status == 2 and "scripts/worlds.py" in done.text and nothing_written(tmp_path), done.text


def test_the_studys_worlds_differ_from_simulated_ones_in_the_label_only(small_set, tmp_path, monkeypatch, tiny):
    """Under the label they get through check_world in an analysis run too (V16)."""
    monkeypatch.setattr(K.gen(), "uncommitted", all_committed)
    done = small_set("analysis", fitted=True)
    assert done.status == 0, done.text
    read = lambda path: json.loads((tmp_path / "out" / path).read_text())
    index = read("index.json")
    assert index["data_origin"] == FITTED == flat(json.loads((tmp_path / "R-simulated" / "result.json").read_text()))["data_origin"]
    assert {e["path"]: {**read(e["path"]), "data_origin": "simulated"} for e in index["worlds"]} == tiny.worlds
    assert {read(e["path"])["data_origin"] for e in index["worlds"]} == {FITTED}


# ---------------------------------------------------------------- committed code
PROBE = """
import json, pathlib, subprocess, sys
sys.path[:0] = ["src", "."]
import scripts.worlds as worlds

root, out = pathlib.Path.cwd(), {}
def ask():
    try:
        return [str(x) for x in worlds.uncommitted()]
    except Exception as e:
        return ["raised " + type(e).__name__]
out["whole"] = ask()
for place in ("src/storegym/env.py", "analysis/calibration/rules.py", "scripts/worlds.py", "configs/params/operating_t25.json", "uv.lock", "docs/a.md", "tests/a.py"):
    was = (root / place).read_bytes()
    (root / place).write_bytes(was + b"\\n")
    out[place] = ask()
    (root / place).write_bytes(was)
new = root / "analysis" / "calibration" / "new.py"
new.write_text("")
out["a new file"] = ask()
subprocess.run(["git", "add", "-A"], check=True)
out["a new file, staged"] = ask()
subprocess.run(["git", "rm", "-qf", "analysis/calibration/new.py"], check=True)
(root / "src/storegym/text.py").unlink()
out["a file gone"] = ask()
subprocess.run(["git", "checkout", "-q", "--", "."], check=True)
out["whole again"] = ask()
(root / ".git").rename(root / "not git")
out["no repository"] = ask()
print(json.dumps(out))
"""


def test_a_change_or_a_new_file_in_the_code_counts_as_uncommitted(tmp_path):
    """2.2: under src, analysis, scripts and configs/params, or in uv.lock. In a repository of its own, with nobody's
    settings. Where git cannot answer, that is no sign that all is committed."""
    K.gen()
    done = subprocess.run([sys.executable, "-c", PROBE], cwd=K.repository(tmp_path), env=K.environment(), capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    named = {"a new file": "new.py", "a new file, staged": "new.py", "a file gone": "text.py"}
    for case, paths in got.items():
        if case in ("whole", "whole again", "docs/a.md", "tests/a.py"):
            assert paths == [], case
        elif case == "no repository":
            assert paths, case
        else:
            assert any(named.get(case, case) in p for p in paths), (case, paths)


# ---------------------------------------------------------------- the simulator that runs is the committed one
AS_IF_COMMITTED = """
import sys
import scripts.worlds as worlds
worlds.uncommitted = lambda: []  # the tree that the tests run from is another matter
sys.exit(worlds.main(sys.argv[1:]))
"""


@pytest.mark.parametrize("mode", ["--out", "--against"])
def test_an_installed_simulator_that_differs_from_the_committed_one_is_refused(tmp_path, mode):
    """What runs is the installed storegym, while git and result.json speak of src/storegym. A command that skips uv's sync can
    leave an old copy installed, and every world would name the hash of code that did not make it (prof-stats r1, major;
    integrity-auditor r1, blocking). In real processes that find a copy of their own first. An equal copy is taken; with one
    line more in one file the same command is refused, and it names the file."""
    K.gen()
    inputs, installed, run_dir = K.write(tmp_path / "in", K.labelled_as_fitted(K.tables(K.TINY))), tmp_path / "installed" / "storegym", tmp_path / "R-simulated"
    shutil.copytree(K.ROOT / "src" / "storegym", installed, ignore=shutil.ignore_patterns("__pycache__"))
    run_dir.mkdir()
    env = K.environment(installed.parent, K.ROOT, **K.run_variables("analysis", run_dir))

    def start(mode, folder):
        args = K.argv(inputs, folder)
        args[args.index("--out")] = mode
        return subprocess.run([sys.executable, "-c", AS_IF_COMMITTED, *args], cwd=K.ROOT, env=env, capture_output=True, text=True, check=False)
    done = start("--out", tmp_path / "set")
    assert done.returncode == 0, done.stdout + done.stderr
    (run_dir / "result.json").unlink()
    with open(installed / "assign.py", "a") as f:
        f.write("# another state of this file\n")
    done = start(mode, tmp_path / {"--out": "another set", "--against": "set"}[mode])
    assert done.returncode == 2 and "assign.py" in done.stdout and "installed" in done.stdout, done.stdout + done.stderr
    assert not (tmp_path / "another set").exists() and not (run_dir / "result.json").exists()


# ---------------------------------------------------------------- what a registered run keeps
def result_of(run) -> dict:
    """The result.json of a smoke run."""
    assert run.index
    return json.loads((run.run_dir / "result.json").read_text())


def flat(result) -> dict:
    """2.2 leaves open whether the label and the families stand inside `metrics` or beside it."""
    return {**result["metrics"], **result}


def leaves(x) -> list:
    return [v for part in (x.values() if isinstance(x, dict) else x) for v in leaves(part)] if isinstance(x, dict | list) else [x]


def test_result_json_counts_the_worlds_and_names_the_code(full):
    from analysis.calibration import fit
    result = result_of(full)
    told = flat(result)
    assert set(told) == {"metrics", "worlds", "checked", "data_origin", "worlds_by_family", "code", "index_sha256", "index", "truncated_mass", "shelf_life_pairs", "fewest_unique_items", "split_test"}
    assert (told["worlds"], told["checked"], told["data_origin"]) == (486, 486, "simulated")
    assert told["worlds_by_family"] == Counter(w["family"] for w in full.worlds.values())
    assert result["code"] == {**fit.code_version(), "generator": K.sha256(K.ROOT / "scripts" / "worlds.py")}
    assert result["index_sha256"] == K.sha256(full.out / "index.json") and result["index"] == {k: v for k, v in full.index.items() if k != "worlds"}
    assert result["split_test"] == full.open_record["split_test"]
    assert result["fewest_unique_items"] == {"train": 8, "dev": 10}


def test_result_json_has_v9s_three_numbers_and_the_pairs_of_shelf_lives(full):
    result = result_of(full)
    three = lambda x: {k: x[k] for k in ("mean", "smallest", "largest")}
    mine = full.open_record["truncated_mass"]
    assert {k: three(result["truncated_mass"][k]) for k in ("elasticity", "level")} == {k: three(mine[k]) for k in ("elasticity", "level")}
    assert set(result["shelf_life_pairs"]) == set(full.open_record["shelf_life"])
    for level, pairs in result["shelf_life_pairs"].items():  # 2.2 gives no form: these whole numbers and no other stand in it
        lives = full.open_record["shelf_life"][level]
        counts = Counter(zip(lives["book"], lives["true"], strict=True))
        numbers = lambda c: sorted(x for (book, true), n in c.items() for x in (book, true, n))
        perishable = Counter({pair: n for pair, n in counts.items() if pair[0]})
        assert sorted(map(int, re.findall(r"\d+", json.dumps(pairs)))) in (numbers(counts), numbers(perishable)), level


def closed_numbers(run) -> set[str]:
    """Every number with many digits in the sealed record, and in the open record beside V9's three."""
    found = set()

    def walk(x, key=None):
        if isinstance(x, dict | list):
            for k, v in x.items() if isinstance(x, dict) else enumerate(x):
                walk(v, k)
        elif isinstance(x, float) and len(repr(x)) > 7 and key not in ("mean", "smallest", "largest"):
            found.add(repr(x).lstrip("-"))
    walk([run.sealed_record, run.open_record["draws"], run.open_record["truncated_mass"]])
    three = run.sealed_record["truncated_mass"]["level"]  # over all nominal worlds, the test stores' among them
    return found | {repr(three[k]) for k in ("mean", "smallest", "largest")} - {repr(run.open_record["truncated_mass"]["level"][k]) for k in ("mean", "smallest", "largest")}


def test_result_json_shows_no_items_value_no_test_stores_number_and_no_key(full):
    """It is committed (D-0307, V6, V18). Of V9's three numbers the ends are each one SKU's, which event 2914 allows."""
    assert result_of(full)
    text = (full.run_dir / "result.json").read_text()
    three = {repr(full.open_record["truncated_mass"][k][n]) for k in ("elasticity", "level") for n in ("mean", "smallest", "largest")}
    assert len(closed_numbers(full)) > 100 and not ((closed_numbers(full) | K.fitted_numbers(full.tables)) - three) & K.decimals_in(text)
    keys = {w["world_key"] for _, w in full.pairs("sealed/test")}
    assert not [k for k in keys if str(k) in text or f"{k:x}" in text] and K.SECRET[:12] not in text


def test_a_group_of_fewer_than_five_skus_gives_its_count_only(tiny_in_a_run):
    """Event 2914 on D-0307. TINY draws two SKUs, so the three numbers of its elasticities are as good as each SKU's own.
    The levels' stay, since five SKUs stand behind them. The open record, which is not committed, has both."""
    told = result_of(tiny_in_a_run)["truncated_mass"]
    assert 2 in leaves(told["elasticity"]) and not [v for v in leaves(told["elasticity"]) if isinstance(v, float)]
    assert all(math.isfinite(told["level"][k]) for k in ("mean", "smallest", "largest"))
    assert tiny_in_a_run.open_record["truncated_mass"]["elasticity"]["mean"] is not None


def test_a_run_leaves_no_trace_in_the_worlds_folder(tiny, tiny_in_a_run):
    """2.2, step 4: a second agent's run gives the same bytes."""
    assert tiny.index and tiny_in_a_run.index
    assert (tiny_in_a_run.out / "index.json").read_bytes() == (tiny.out / "index.json").read_bytes()


def test_a_run_that_ends_badly_leaves_no_result(tmp_path, monkeypatch):
    """2.2: a registered run that ends well writes one. Here check_world refuses a world, and a decision has to follow."""
    import storegym.world
    K.gen()

    def check_world(world):
        if world["world_id"] == "SIM_C1-225-1":
            raise ValueError("world SIM_C1-225-1: skus.dispersion: a rule")
    monkeypatch.setattr(storegym.world, "check_world", check_world, raising=False)
    run = K.Run(tmp_path, K.TINY, kind="smoke")
    assert run.done.status == 1 and "SIM_C1-225-1" in run.done.text and not (run.run_dir / "result.json").exists(), run.done.text
