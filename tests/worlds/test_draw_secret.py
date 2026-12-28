"""The script that draws the secret part of the world key: env_spec 13 with V18 (D-0309; event 2948 puts it into T2.6c).

Each test has a folder of its own in the place of the lab's results/, and what is drawn here is thrown away with it. The
words name neither the script nor its option. scripts/draw_secret.py and --decision are the tests' choice."""
import hashlib
import re
import secrets

import pytest
import worldkit as K

NAME = "world-secret.txt"


@pytest.fixture
def results(tmp_path, monkeypatch):
    """A lab with one earlier run, which has another file in its blobs/, and the run that the script is started in."""
    folder = tmp_path / "results"
    (folder / "R-20260101-000000-aaaaaa" / "blobs").mkdir(parents=True)
    (folder / "R-20260101-000000-aaaaaa" / "blobs" / "parameters.json").write_text("{}")
    start(folder, monkeypatch, "R-20260102-000000-bbbbbb")
    return folder


def start(results, monkeypatch, run):
    """What ./h run exec does before it starts a command."""
    (results / run).mkdir()
    for name, value in (("RUN_DIR", results / run), ("RUN_ID", run), ("RUN_KIND", "analysis"), ("WORLDS", "")):
        monkeypatch.setenv(f"HARNESS_{name}", str(value))
    return results / run


def draw(*args):
    return K.command(*args, main=K.drawing().main)


def held(folder) -> dict:
    """{the run: its secret part}"""
    return {p.parents[1].name: p.read_bytes() for p in folder.glob(f"*/blobs/{NAME}")}


def test_it_writes_the_digits_alone_and_prints_only_their_hash(results):
    done = draw()
    assert done.status in (0, None), done.text
    (run, content), = held(results).items()
    assert run == "R-20260102-000000-bbbbbb" and re.fullmatch(rb"[0-9a-f]{64}", content)  # no line break after them
    assert re.findall(r"[0-9a-fA-F]{12,}", done.text) == [hashlib.sha256(content).hexdigest()]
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


def test_a_new_draw_names_haris_decision(results, monkeypatch):
    """The first one stays where it is: the paper prints both hashes. Whether the decision stands is for the ledger to show;
    the script asks for its ID, and a word that is none does not do."""
    assert draw().status in (0, None)
    first = held(results)
    start(results, monkeypatch, "R-20260103-000000-cccccc")
    for args in ((), ("--decision",), ("--decision", ""), ("--decision", "yes")):
        assert draw(*args).status not in (0, None) and held(results) == first, args
    done = draw("--decision", "D-0308")
    assert done.status in (0, None), done.text
    both = held(results)
    assert len(both) == 2 and first.items() <= both.items() and len(set(both.values())) == 2


def test_the_generator_takes_what_the_script_wrote(results, tmp_path, monkeypatch):
    printed = re.search(r"[0-9a-f]{64}", draw().text)[0]
    for name in ("RUN_DIR", "RUN_ID", "RUN_KIND", "WORLDS"):
        monkeypatch.delenv(f"HARNESS_{name}")
    args = K.argv(K.write(tmp_path / "in", K.tables(K.TINY)), tmp_path / "out", "--simulated")
    args[args.index("--secret") + 1] = str(results / "R-20260102-000000-bbbbbb" / "blobs" / NAME)
    args[args.index("--secret-sha256") + 1] = printed
    done = K.command(*args)
    assert done.status == 0 and printed in (tmp_path / "out" / "index.json").read_text(), done.text
