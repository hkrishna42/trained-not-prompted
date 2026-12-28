"""D-0307's check before a commit and a push (scripts/ops/itemcheck.py), on throwaway repositories.

D-0307, with events 2890 and 2914, says what stays out of git: every file, table, log line or document that gives a number of
a single item of a store built from M5. Code, hashes and numbers pooled over a department or more go in."""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
OPS = ROOT / "scripts/ops"
_spec = importlib.util.spec_from_file_location("itemcheck", OPS / "itemcheck.py")
itemcheck = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(itemcheck)

CHECK, PUSH = [sys.executable, "-I", OPS / "itemcheck.py"], ["bash", OPS / "pushcheck.sh"]
VALUES = '{"data_origin": "fitted-M5", "list_price": [1]}'
# a group as worldcheck.py writes it, and one that gives its number of items only (D-0329)
POOLED = {"items": 80, "mean": -1.6, "p10": -2.4, "p25": -2.0, "median": -1.5, "p75": -1.1, "p90": -0.8, "wrong_sign": 2}
CLOSED = {"items": 4, "says": "values not shown, so that no value of a group of fewer than five items can be read or worked out (D-0329); they are in blobs/result_with_small_groups.json"}
DEPARTMENT = {"items": 5, "omega": 0.5, "iterations": 14, "omega_at_floor": False}  # as fit.py writes one
LOG = "results/R-1/stdout.log"  # names an item: passes only if R-1 has been looked at
KEPT = "R-20261228-151901-1a9cca"  # stays out of git by event 4337


def git(*a):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", *a], check=True, capture_output=True)


def put(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text)
    git("add", "-A")


def commit():
    git("commit", "-qm", "c")


@pytest.fixture(autouse=True)
def away(tmp_path, monkeypatch):
    """No git of this file can reach the lab's checkout: every case runs in its own folder, and no variable of git's names
    another repository (GIT_COMMON_DIR and GIT_OBJECT_DIRECTORY would, as GIT_DIR does)."""
    for name in [n for n in os.environ if n.startswith("GIT_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.chdir(tmp_path)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(itemcheck, "LOOKED", tmp_path.parent / f"{tmp_path.name}.list")
    git("init", "-q", "-b", "main")
    put("docs/a.md", "nothing here\n" * 20)
    commit()
    git("update-ref", "refs/remotes/origin/main", "HEAD")


def run(capsys, *args):
    code = itemcheck.main(list(args))
    return code, capsys.readouterr().out


def record(entry):
    """A file as T2.4's programs write it."""
    return json.dumps({"data_origin": "fitted-M5", **entry}, indent=1).encode()


def exit_code(program, *args):
    return subprocess.run([*program, *args], check=False, capture_output=True).returncode


def test_self_check():
    itemcheck.test()


def test_the_list_is_the_one_in_docs():
    spec = importlib.util.spec_from_file_location("itemcheck_fresh", OPS / "itemcheck.py")
    fresh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fresh)
    assert fresh.LOOKED == ROOT / "docs/ops/looked_at_runs.txt"


def test_the_list_is_read_and_arguments_add_to_it(repo, capsys):
    put(LOG, "fitted FOODS_3_090")
    put("results/R-10/stdout.log", "fitted FOODS_3_091")  # R-1 on the list says nothing about R-10
    itemcheck.LOOKED.write_text("R-1\n\n")
    code, out = run(capsys, "--staged")
    assert code == 1 and "R-10/" in out and "R-1/" not in out
    assert run(capsys, "--staged", "R-10")[0] == 0
    commit()
    assert run(capsys, "R-10")[0] == 0


def test_a_missing_list_excuses_nothing(repo, capsys):
    put(LOG, "fitted FOODS_3_090")
    assert not itemcheck.LOOKED.exists()
    assert run(capsys, "--staged")[0] == 1
    commit()
    assert run(capsys)[0] == 1


def test_a_commit_and_a_push_stop(repo, tmp_path, monkeypatch):
    """Event 2890: before each commit and before each push. Only the exit code stops them. gitleaks is a stand-in here."""
    put("bin/gitleaks", "#!/bin/sh\nexit 0\n")
    Path("bin/gitleaks").chmod(0o755)
    monkeypatch.setenv("PATH", os.pathsep.join([str(tmp_path / "bin"), str(Path(sys.executable).parent), os.environ["PATH"]]))
    commit()
    assert (exit_code(CHECK, "--staged"), exit_code(PUSH)) == (0, 0)
    put(LOG, "fitted FOODS_3_090")
    assert (exit_code(CHECK, "--staged"), exit_code(CHECK, "--staged", "R-1")) == (1, 0)
    commit()
    assert (exit_code(PUSH), exit_code(PUSH, "R-1")) == (1, 0)
    put(f"results/{KEPT}/result.json", "{}")  # with the lab's own list, and no argument lets it go
    assert (exit_code(CHECK, "--staged"), exit_code(CHECK, "--staged", KEPT)) == (1, 1)
    commit()
    assert (exit_code(PUSH, "R-1"), exit_code(PUSH, "R-1", KEPT)) == (1, 1)


def test_a_kept_out_run_never_goes(repo, tmp_path, monkeypatch, capsys):
    """Event 4470: every path in the folder of a run on docs/ops/kept_out_runs.txt is refused, of a type that is not read or
    is excused elsewhere too, though the run was looked at. Another run and a page that names it go."""
    monkeypatch.setattr(itemcheck, "KEPT_OUT", tmp_path.parent / f"{tmp_path.name}.kept")
    itemcheck.KEPT_OUT.write_text("R-7\nR-1\n")
    itemcheck.LOOKED.write_text("R-1\n")
    kept = ["docs/R-1/copy.md", "results/R-1/blobs/a.npz", "results/R-1/plot.py", "results/R-1/result.json"]
    for path in [*kept, "results/R-10/result.json", "docs/R-1.md"]:
        put(path, "R-1")

    def refused(*args):
        code, out = run(capsys, *args)
        assert code == 1
        return re.findall(r"BLOCK (.*): in the folder of a run that is kept out", out)

    assert refused("--staged") == refused("--staged", "R-1") == kept
    commit()
    assert refused() == refused("R-1") == kept


def test_without_the_list_of_kept_out_runs_the_check_stops(repo, tmp_path):
    lab = tmp_path.parent / f"{tmp_path.name}.lab"  # a copy of the programs with a list of its own
    shutil.copytree(OPS, lab / "scripts/ops")
    (lab / "docs/ops").mkdir(parents=True)
    check, kept_out = [sys.executable, "-I", lab / "scripts/ops/itemcheck.py"], lab / "docs/ops/kept_out_runs.txt"
    assert exit_code(check, "--staged") != 0 and exit_code(check) != 0
    kept_out.write_text("\n")  # an empty list would let every run go without a word, as a missing one would
    assert exit_code(check, "--staged") != 0 and exit_code(check) != 0
    kept_out.write_text("R-7\n")
    assert (exit_code(check, "--staged"), exit_code(check)) == (0, 0)


def test_the_list_of_kept_out_runs_is_the_one_in_docs():
    assert itemcheck.KEPT_OUT == ROOT / "docs/ops/kept_out_runs.txt"
    runs = itemcheck.KEPT_OUT.read_text().split()
    assert KEPT in runs
    assert all(re.fullmatch(r"R-\d{8}-\d{6}-[0-9a-f]{6}", r) for r in runs), "a line of another form, such as a path, keeps nothing out"


def test_a_check_that_cannot_look_stops(repo):
    git("update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},clone")  # what `git add -A` makes of a clone in the folder
    assert exit_code(CHECK, "--staged") != 0
    git("update-ref", "-d", "refs/remotes/origin/main")  # now git cannot say what goes out
    assert exit_code(CHECK) != 0


def test_staged_and_outgoing_look_at_their_own_files(repo, capsys):
    put("committed.json", VALUES)
    commit()
    put("staged.json", VALUES + " ")
    code, out = run(capsys, "--staged")
    assert code == 1 and "1 staged files" in out and "staged.json" in out and "committed.json" not in out
    code, out = run(capsys)
    assert code == 1 and "1 outgoing files" in out and "committed.json" in out and "staged.json" not in out


def test_a_changed_file_is_read_as_git_holds_it(repo, capsys):
    put("docs/a.md", 'public-real "b_hat"')
    Path("docs/a.md").write_text("clean again in the folder, but not staged")
    assert run(capsys, "--staged")[0] == 1
    commit()
    git("checkout", "-qf", "--detach", "origin/main")
    assert run(capsys)[0] == 1  # main goes out, whatever is checked out


def test_a_file_added_and_later_removed_is_still_found(repo, capsys):
    put("gone.json", VALUES)
    commit()
    git("rm", "-q", "gone.json")
    put("docs/later.md", "so the last commit adds something too")
    commit()
    code, out = run(capsys)
    assert code == 1 and "gone.json" in out


def test_staged_sees_a_renamed_and_changed_file(repo, capsys):
    git("mv", "docs/a.md", "docs/b.md")
    put("docs/b.md", "nothing here\n" * 20 + 'public-real "b_hat"\n')
    code, out = run(capsys, "--staged")
    assert code == 1 and "docs/b.md" in out


def test_staged_sees_a_link_that_became_a_file(repo, capsys):
    Path("docs/l.md").symlink_to("a.md")
    git("add", "-A")
    commit()
    Path("docs/l.md").unlink()
    put("docs/l.md", 'public-real "b_hat"')
    assert run(capsys, "--staged")[0] == 1


def test_every_path_is_seen_however_often_its_content_occurs(repo, capsys):
    put("docs/x.json", "{}")
    put("results/R-2/llm_calls.jsonl", "{}")
    commit()
    code, out = run(capsys)
    assert code == 1 and "2 outgoing files" in out and "results/R-2/llm_calls.jsonl" in out


def test_a_file_that_only_a_merge_commit_adds_is_found(repo, capsys):
    git("checkout", "-qb", "side")
    put("docs/side.md", "s")
    commit()
    git("checkout", "-q", "main")
    put("docs/main.md", "m")
    commit()
    git("merge", "-q", "--no-commit", "side")
    put("merged.json", VALUES)
    commit()
    code, out = run(capsys)
    assert code == 1 and "merged.json" in out


@pytest.mark.parametrize("path", [
    "results/R-1/blobs/skus.json", "results/R-1/fit/parameters.json", "results/R-1/test_store_parameters.json",  # T2.4's
    *(f"{top}/{name}.json" for top in ("worlds", "configs/worlds") for name in ("open/train/w", "sealed/test/w", "open/record", "sealed/record")),  # D-0333
    "results/R-1/trajectories/w.json", "results/R-1/llm_calls.jsonl", "results/R-1/by_sku.jsonl",
    "results/R-1/blobs/plot.py"])  # the folder counts, not the type
def test_the_kinds_that_d0307_names_are_stopped_unread(path):
    assert itemcheck.why(path, b"")


def test_the_index_of_the_worlds_passes():
    """D-0333: the .gitignore of worlds/ lets only itself and index.json through. The index has the mark, hashes and no value."""
    assert itemcheck.why("worlds/index.json", b'{"data_origin": "fitted-M5", "worlds": [{"world_id": "SIM_A1-1582-1", "sha256": "0"}]}') is None
    assert itemcheck.why("worlds/.gitignore", b"*\n!/.gitignore\n!/index.json\n") is None
    assert itemcheck.why("tests/worlds/worldkit.py", b"") is None  # another folder of that name


@pytest.mark.parametrize("name", ["list_price", "list_price_cents", "log_base", "profit_by_sku", "static_profit",
                                  "beta_tilde", "b_hat", "draw_r", "mu_bar", "unit_cost"])
def test_a_marked_value_is_stopped_by_its_name(name):
    for value in (3, 1.5, [1.5], {"0": 1.5, "1": 1.7}):  # 3: a price in cents is a whole number, as a count is
        assert itemcheck.why("docs/x.json", record({name: value})), value
        assert itemcheck.why("docs/x.json", record({name: value})[:-1]), value  # a run that dies leaves half a file


@pytest.mark.parametrize("entry", [
    {"dispersion_limits": {"holdout": {"item_stores": 3, "floored": 0}}},
    {"beta_tilde": {"by_class": {"short": POOLED, "medium": POOLED}}},
    {"beta_tilde": {"by_class": {"short": CLOSED, "medium": {**CLOSED, "items": 80}}}},
    {"loading": {**POOLED, "items": 5}},
    {"fits": {"primary": {"FOODS_1": DEPARTMENT, "FOODS_3": {**CLOSED, "items": 1}}}, "departments": [{"dept": "FOODS_3", **CLOSED}]},
    {"lift_above_8": {"weak": {"items": 0, "skus_with_such_days": 0, "days": 0}}}],
    ids=["fit.py", "worldcheck.py", "worldcheck.py, small class", "worldcheck.py, five items", "fit.py, small department", "fit.py, no item"])
def test_the_open_records_of_the_fit_pass(entry):
    """D-0307 lets in numbers pooled over a department or more, and D-0314 commits these two files of T2.4. Each has a name of
    the list as a key: fit.py counts item-stores under it, and worldcheck.py gives quantiles by shelf-life class. As soon as
    one class has fewer than five items, each stands there with its number of items and no value (D-0329, D-0335). Under any
    other name a group of five passes with its numbers, a smaller one with its number of items, and one of no item with zeros."""
    assert itemcheck.why("results/R-1/result.json", record(entry)) is None


@pytest.mark.parametrize("entry", [
    {"beta_tilde": {"by_class": {"short": POOLED, "medium": {**POOLED, "items": 4}}}},
    {"beta_tilde": {"by_class": {"short": POOLED}, "0": 1.5}},
    {"beta_tilde": {"by_class": {"short": {**POOLED, "values": [1.5, 1.7]}}}},
    {"beta_tilde": {"0": {"value": 1.5}, "1": {"value": 1.7}}},
    {"item_stores": [{"item": 0, "k": 1.5}]}], ids=["fewer than five", "an item beside a group", "a list in a group", "no count", "item-stores"])
def test_what_lets_pooled_numbers_in_keeps_single_items_out(entry):
    assert itemcheck.why("results/R-1/result.json", record(entry))


@pytest.mark.parametrize("entry", [
    {"fits": {"primary": {"FOODS_1": DEPARTMENT, "FOODS_3": {**DEPARTMENT, "items": 1}}}},
    {"candidates": [{"items": 47, "by_class": {"short": {"items": 4, "weak": 0}}}]},
    {"dispersion_limits": {"holdout": {"items": 3, "item_stores": 9}}},
    {"departments": [{"dept": "FOODS_3", **CLOSED, "price_variation": {"sd": [0.1]}}]},
    {"level_correlation": {**CLOSED, "by_source": {"data": {"items": 3}}}},
    {"loading": {**POOLED, "items": 4}},
    {"items": 2, "omega": 0.5}],
    ids=["fit.py", "inside a larger group", "item-stores", "further down", "a count further down", "quantiles", "the whole file"])
def test_a_small_group_gives_its_number_of_items_only(entry):
    """D-0329: a group of one to four items gives no number but that one, under any name and at any depth. So a copy of the
    fit's whole record outside blobs/ is stopped, in a run that has been looked at too: that list is for simulated stores."""
    path, blob = "results/R-1/result_with_small_groups.json", record(entry)
    assert itemcheck.why(path, blob, ["R-1"])
    assert itemcheck.why(path, blob.replace(b"fitted-M5", b"simulated")) is None


def test_a_small_group_in_a_line_of_its_own_counts():
    assert itemcheck.why("results/R-1/metrics.jsonl", b'{"data_origin": "fitted-M5"}\n{"items": 2, "omega": 0.5}\n')
    assert itemcheck.why("results/R-1/metrics.jsonl", f'{{"data_origin": "fitted-M5"}}\n{json.dumps(CLOSED)}\n'.encode()) is None


@pytest.mark.parametrize("item", ["FOODS_3_090", "HOBBIES_1_001", "HOUSEHOLD_2_516", "FOODS_3_090_CA_3_evaluation"])  # the last: M5's own id of a row
def test_an_m5_item_is_stopped_by_its_name(item):
    for path in (LOG, "data/derived/t.csv", "configs/a.json", "worlds/index.json"):
        assert itemcheck.why(path, f"level {item} 1.5".encode()), path


MARKED = b'{"data_origin": "fitted-M5", "b_hat": 1}'


@pytest.mark.parametrize("path", ["configs/x.yaml", "docs/t.html", "docs/n.ipynb", "docs/noext"])
def test_every_file_but_code_is_read(path):
    assert itemcheck.why(path, MARKED)


# The next two hold limits that the script states, not rules of D-0307: values typed into code, and packed files in docs/, pass.
@pytest.mark.parametrize("path", ["a.py", "a.sh", "pyproject.toml", "uv.lock", "a.mk"])
def test_code_is_not_read(path):
    assert itemcheck.why(path, MARKED) is None


@pytest.mark.parametrize("suffix", [".npz", ".npy", ".parquet", ".pkl", ".gz", ".zip", ".pdf"])
def test_a_file_that_cannot_be_read_is_stopped_by_its_type(suffix):
    for top in ("results/R-1/", "data/", "configs/", "worlds/"):
        assert itemcheck.why(f"{top}f{suffix}", b"\x00"), top
    assert itemcheck.why("results/R-1/f" + suffix.upper(), b"\x00")
    assert itemcheck.why("results/R-1/f" + suffix, b"\x00", ["R-1"]) is None
    assert itemcheck.why("docs/f" + suffix, b"\x00") is None


def test_escaped_keys_count():
    assert itemcheck.why("docs/x.json", rb'{"reply": "{\"data_origin\": \"fitted-M5\", \"b_hat\": 1}"}')
    assert itemcheck.why("docs/x.json", rb'"public-real {\\\"unit_cost\\\": 1}"')


@pytest.mark.parametrize("path", [LOG, "docs/x.md"])
def test_a_printed_dict_counts(path):
    """Python prints a dict's names in single quotes, and D-0307 names log lines and documents."""
    text = str({"data_origin": "fitted-M5", "b_hat": [1.5]})
    assert itemcheck.why(path, text.encode())
    assert itemcheck.why(path, text.replace("fitted-M5", "simulated").encode()) is None
    assert itemcheck.why(path, text.replace("b_hat", "median_b_hat").encode()) is None


@pytest.mark.parametrize("path, text", [
    ("docs/t.csv", "item,b_hat,origin\n1,2,fitted-M5\n"),
    ("docs/t.csv", "item,parameter,value,origin\n1,b_hat,2,fitted-M5\n"),
    ("configs/x.yaml", "data_origin: fitted-M5\nb_hat: [1]\n"),
    ("configs/x.yml", "data_origin: fitted-M5\nskus:\n  - {item: 1, b_hat: 2}\n")], ids=["header", "long", "yaml", "yml"])
def test_names_without_quotes_count_in_csv_and_yaml(path, text):
    """D-0307 keeps out any table that gives a number of a single item, and a long table has the names in its rows. This file
    first asked that a name below a .csv's first line pass; that was wrong, so every line counts."""
    assert itemcheck.why(path, text.encode())
    assert itemcheck.why(path, text.replace("fitted-M5", "simulated").encode()) is None
    assert itemcheck.why(path, text.replace("b_hat", "median_b_hat").encode()) is None  # a pooled number has a name of its own
