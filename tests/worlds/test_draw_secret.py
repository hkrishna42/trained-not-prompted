"""The script that draws the secret part of the world key: env_spec 13 with V18 (D-0309; event 2948 puts it into T2.6c).

Each test has a folder of its own in the place of the lab's results/, and what is drawn here is thrown away with it. The
words name neither the script nor its option. scripts/draw_secret.py and --decision are the tests' choice.

What the script asks for before it draws is env_spec 13's "a registered run of a committed script". The draw happens once and
cannot be tried, so each wrong start costs a decision by Hari and a line in the paper (integrity-auditor r1, major)."""
import hashlib
import json
import re
import secrets
import shutil
import subprocess
import sys

import pytest
import worldkit as K

NAME = "world-secret.txt"


@pytest.fixture
def results(tmp_path, monkeypatch):
    """A lab with one earlier run, which has another file in its blobs/ and a result of its own, and the run that the script is
    started in. No test here asks what the tree is like that the tests run from; one has a repository of its own for that."""
    folder = tmp_path / "results"
    (folder / "R-20260101-000000-aaaaaa" / "blobs").mkdir(parents=True)
    (folder / "R-20260101-000000-aaaaaa" / "blobs" / "parameters.json").write_text("{}")
    (folder / "R-20260101-000000-aaaaaa" / "result.json").write_text(json.dumps({"metrics": {"skus": 5}, "sha256": "0" * 64}))
    for script in (K.drawing(), K.gen()):
        monkeypatch.setattr(script, "uncommitted", list, raising=False)
    start(folder, monkeypatch, "R-20260102-000000-bbbbbb")
    return folder


def start(results, monkeypatch, run):
    """What ./h run exec does before it starts a command, with the kind that the script's own words give."""
    (results / run).mkdir()
    for name, value in K.run_variables("dev", results / run).items():
        monkeypatch.setenv(name, value)
    return results / run


def draw(*args):
    return K.command(*args, main=K.drawing().main)


def recorded(results, run) -> dict:
    return json.loads((results / run / "result.json").read_text())


def held(folder) -> dict:
    """{the run: its secret part}"""
    return {p.parents[1].name: p.read_bytes() for p in folder.glob(f"*/blobs/{NAME}")}


def test_it_writes_the_digits_alone_and_prints_only_their_hash(results):
    done = draw()
    assert done.status in (0, None), done.text
    (run, content), = held(results).items()
    assert run == "R-20260102-000000-bbbbbb" and re.fullmatch(rb"[0-9a-f]{64}", content)  # no line break after them
    assert done.text.split() == [hashlib.sha256(content).hexdigest()]  # and no word beside it (V18)
    said = recorded(results, run)  # D-0324: the same hash, the count 1, and the decision behind a new draw, which this is not
    assert done.text.strip() in said.values() and list(said["metrics"].values()) == [1] and not [x for x in said.values() if re.fullmatch(r"D-\d+", str(x))]
    others = [p for p in results.rglob("*") if p.is_file() and p.name != NAME]
    assert not [p for p in others if content[:12] in p.read_bytes()]


def test_the_digits_come_from_one_call_of_token_hex(results, monkeypatch):
    asked = []

    def token_hex(nbytes=None):
        asked.append(nbytes)
        return K.SECRET
    script = K.drawing()
    monkeypatch.setattr(secrets, "token_hex", token_hex)
    monkeypatch.setattr(script, "token_hex", token_hex, raising=False)
    draw()
    assert asked == [32] and list(held(results).values()) == [K.SECRET.encode()]


def test_outside_a_run_nothing_is_drawn(results, monkeypatch, tmp_path):
    K.drawing()
    monkeypatch.delenv("HARNESS_RUN_DIR")
    monkeypatch.chdir(tmp_path)
    assert draw().status not in (0, None) and not held(results) and not list(tmp_path.rglob(NAME))


@pytest.mark.parametrize("holder", ["an earlier run", "this run"])
def test_while_a_run_holds_a_secret_part_no_second_one_is_drawn(results, holder):
    K.drawing()
    run = {"an earlier run": "R-20260101-000000-aaaaaa", "this run": "R-20260102-000000-bbbbbb"}[holder]
    (results / run / "blobs").mkdir(exist_ok=True)
    (results / run / "blobs" / NAME).write_text(K.SECRET)
    done = draw()
    assert done.status not in (0, None) and held(results) == {run: K.SECRET.encode()}
    assert not [i for i in range(53) if K.SECRET[i:i + 12] in done.text], done.text


def test_no_run_draws_twice_not_even_for_a_decision(results):
    """V18: one call and one file for each draw, and the paper prints the hash of each. A second draw in the same run would
    write over the first."""
    assert draw().status in (0, None)
    first = held(results)
    done = draw("--decision", "D-0308")
    assert done.status not in (0, None) and held(results) == first, done.text


def test_a_run_whose_result_records_a_draw_is_a_holder_without_its_blobs_too(results, monkeypatch):
    """git ignores blobs/, so a fresh clone or a tidied folder has the committed result.json alone. That one shows that a draw
    was made, and the paper counts every one. The earlier run's result.json records none, so it stops nobody."""
    assert draw().status in (0, None)
    shutil.rmtree(results / "R-20260102-000000-bbbbbb" / "blobs")
    again = draw("--decision", "D-0308")  # the same run, which never draws twice
    assert again.status not in (0, None) and not held(results), again.text
    start(results, monkeypatch, "R-20260103-000000-cccccc")
    done = draw()
    assert done.status not in (0, None) and "R-20260102-000000-bbbbbb" in done.text and not held(results), done.text
    done = draw("--decision", "D-0308")
    assert done.status in (0, None) and list(held(results)) == ["R-20260103-000000-cccccc"], done.text


@pytest.mark.parametrize("name, value, says", [("HARNESS_RUN_ID", None, "HARNESS_RUN_ID"), ("HARNESS_MOCK", "1", "HARNESS_MOCK"),
                                               *(("HARNESS_RUN_KIND", kind, "HARNESS_RUN_KIND") for kind in ("smoke", "tune", "official", "analysis", None))])
def test_only_a_registered_run_of_the_scripts_own_kind_draws(results, monkeypatch, name, value, says):
    """The kind is dev, as the script's own words have it (D-0324). The message names the variable that is wrong."""
    monkeypatch.delenv(name) if value is None else monkeypatch.setenv(name, value)
    done = draw()
    assert done.status not in (0, None) and says in done.text and not held(results), done.text
    assert not (results / "R-20260102-000000-bbbbbb" / "result.json").exists()


def test_only_a_committed_script_draws(tmp_path):
    """The harness marks a dev run with changed code and lets it go on. In a repository of its own and a real process: once
    the script itself has one more line than the commit, it refuses and names itself; as it was committed, it draws."""
    K.drawing()
    code, results = K.repository(tmp_path / "code"), tmp_path / "results"

    def in_a_run(run):
        (results / run).mkdir(parents=True)
        env = K.environment(code / "src", code, **K.run_variables("dev", results / run))
        return subprocess.run([sys.executable, "-m", "scripts.draw_secret"], cwd=code, env=env, capture_output=True, text=True, check=False)
    script = code / "scripts" / "draw_secret.py"
    committed = script.read_text()
    script.write_text(committed + "# one more line\n")
    done = in_a_run("R-20260102-000000-bbbbbb")
    assert done.returncode == 2 and "scripts/draw_secret.py" in done.stdout and not held(results), done.stdout + done.stderr
    script.write_text(committed)
    done = in_a_run("R-20260103-000000-cccccc")
    assert done.returncode == 0 and list(held(results)) == ["R-20260103-000000-cccccc"], done.stdout + done.stderr


def test_a_new_draw_names_haris_decision(results, monkeypatch):
    """The first one stays where it is: the paper prints both hashes. Whether the decision stands is for the ledger to show;
    the script asks for its ID, and a word that is none does not do."""
    assert draw().status in (0, None)
    first = held(results)
    start(results, monkeypatch, "R-20260103-000000-cccccc")
    for args in ((), ("--decision",), ("--decision", ""), ("--decision", "yes"), ("--decision", "*")):
        assert draw(*args).status not in (0, None) and held(results) == first, args
    done = draw("--decision", "D-0308")
    assert done.status in (0, None) and "D-0308" in recorded(results, "R-20260103-000000-cccccc").values(), done.text
    both = held(results)
    assert len(both) == 2 and first.items() <= both.items() and len(set(both.values())) == 2


def test_the_id_of_a_decision_that_nobody_filed_does_not_do(results, monkeypatch):
    """D-0339. Otherwise a slip of the pen would be the ground on which a second secret part was drawn."""
    assert draw().status in (0, None)
    first = held(results)
    start(results, monkeypatch, "R-20260103-000000-cccccc")
    done = draw("--decision", "D-9999")
    assert done.status not in (0, None) and "D-9999" in done.text and held(results) == first, done.text


def test_the_generator_takes_what_the_script_wrote(results, tmp_path, monkeypatch):
    printed = re.search(r"[0-9a-f]{64}", draw().text)[0]
    for name in K.run_variables("dev", results):
        monkeypatch.delenv(name)
    args = K.argv(K.write(tmp_path / "in", K.tables(K.TINY)), tmp_path / "out", "--simulated")
    args[args.index("--secret") + 1] = str(results / "R-20260102-000000-bbbbbb" / "blobs" / NAME)
    args[args.index("--secret-sha256") + 1] = printed
    done = K.command(*args)
    assert done.status == 0 and printed in (tmp_path / "out" / "index.json").read_text(), done.text
