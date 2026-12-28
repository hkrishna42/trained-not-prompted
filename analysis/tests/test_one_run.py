"""One registered run makes everything that 7.7 asks of T3.8: what the other modules of analysis/ add to confirm.py's result (T3.7d, T3.7e). The
answers are in section 16 of docs/review_responses/T3.7d-expected.md, written before the code."""
import json
import os
import runpy
import subprocess
import sys

import constructed as C
import pytest
from campaigns import as_a_run
from test_bound import WORDS
from test_results import checked, table, the_size_of_the_constructed_design  # noqa: F401

from analysis import confirm as A
from analysis import describe as D
from analysis import products as P
from analysis import records as R

W1, _ = C.WORLDS
S8 = f"{W1}.constrained"


def with_s8(root):
    """Section 1's campaign and the heuristic on one of S8's worlds, which no confirmatory result reads. (lab, the ID of that run)"""
    def listed(lab):
        lab.line(1, "heuristic", S8, C.SEEDS, campaign="tier1-v1", base_world_id=W1, pricing_regime="constrained")
        C.lists(lab)
    made = []
    return C.base(root, listed=listed, later=lambda lab: made.append(lab.run("heuristic", S8)["run_id"])), *made


def add(res, c):
    """Another module of the run. It reads records of `c` and puts what it found into the one result."""
    found = {k: r for k, r in c.records.items() if k[1] == S8}
    res.used |= {r["run_id"] for r in found.values()}
    res.tables["extra"] = [{"episodes": len(found), "notes": len(R.closing_notes(c.log, (1,))[1])}]
    res.claims["extra.episodes"] = str(len(found))
    res.sentences.append({"place": "extra", "where": "results", "text": "A sentence of another module."})
    res.groups["extra"] = {"items": 50}


def read(out, name):
    return json.loads((out / f"constructed_{name}.json").read_text())


def files(out):
    return {f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file()}


def test_the_inputs_are_asked_once_over_all_that_the_run_reads(tmp_path):
    lab, s8 = with_s8(tmp_path)
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    own = sorted(res.used)
    assert s8 not in own
    with pytest.raises(R.Refused, match=f"{s8} is an input, and none of its records enters a result"):
        A.write(res, c, [*own, s8], tmp_path / "unread", constructed=True)
    A.write(res, c, own, tmp_path / "alone", constructed=True)
    add(res, c)
    with pytest.raises(R.Refused, match=f"a record of {s8} enters a result, and it is not an input"):
        A.write(res, c, own, tmp_path / "missing", constructed=True)
    assert not (tmp_path / "unread").exists() and not (tmp_path / "missing").exists(), "nothing is written before the inputs are checked"
    A.write(res, c, [*own, s8], tmp_path / "all", constructed=True)

    assert files(tmp_path / "all") - files(tmp_path / "alone") == {"tables/constructed_extra.csv", "constructed_groups.json"}
    assert table(tmp_path / "all", "extra") == [{"episodes": "4", "notes": "1"}]
    assert read(tmp_path / "all", "claims") == read(tmp_path / "alone", "claims") | {"extra.episodes": "4"}
    assert read(tmp_path / "all", "sentences") == read(tmp_path / "alone", "sentences") + res.sentences[-1:]
    assert read(tmp_path / "all", "groups") == {"extra": {"items": 50}}
    for name in ("confirmatory", "reruns", "training_seeds"):
        assert table(tmp_path / "all", name) == table(tmp_path / "alone", name)
    assert s8 in {r["run_id"] for r in table(tmp_path / "alone", "other_official_runs")} - {r["run_id"] for r in table(tmp_path / "all", "other_official_runs")}


def test_what_may_not_be_public_goes_to_one_file_of_its_own(tmp_path):
    lab, _ = with_s8(tmp_path)
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    res.closed["held back"] = [{"items": 3}]
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True)
    assert [x for x in files(tmp_path / "out") if x.startswith("blobs/")] == ["blobs/constructed_closed.json"]
    assert json.loads((tmp_path / "out" / "blobs" / "constructed_closed.json").read_text()) == {"held back": [{"items": 3}]}


def test_every_table_of_the_run_stands_there_a_second_time_as_under_the_first_closing_note(tmp_path):
    """10.3: a block with a second closing note. D27: the outcomes are all tables of the run."""
    lab, _ = with_s8(tmp_path)
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    add(res, c)
    marks = []
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True, more=(add, lambda then, _: marks.append(then.first)))
    assert marks == [True] and not res.first, "event 3514: a module knows that it fills the second copy"
    now, then = table(tmp_path / "out", "extra"), table(tmp_path / "out", "first_closing_note_extra")
    assert now == [{"episodes": "4", "notes": "2"}] and then == [{"episodes": "4", "notes": "1"}], "the second call sees the state at the first note"
    assert read(tmp_path / "out", "groups") == {"extra": {"items": 50}, "first_closing_note": {"extra": {"items": 50}}}


def test_the_program_calls_the_modules_that_it_is_given(tmp_path, monkeypatch):
    lab, s8 = with_s8(tmp_path)
    inputs, out = sorted({*A.results(checked(lab, ("H2",)), ("H2",)).used, s8}), tmp_path / "out"
    A.main(["tests", *as_a_run(lab, monkeypatch, out, inputs), "--families", "H2"], constructed=True, more=(add,))
    assert table(out, "extra") == [{"episodes": "4", "notes": "1"}] and read(out, "result")["inputs"] == inputs


@pytest.mark.parametrize("fallback", [False, True])
def test_the_modules_get_the_records_of_closed_blocks_alone(tmp_path, monkeypatch, fallback):
    """10.3: block 3 is asked for and has no closing note. Its episodes are held to nothing, so no module can read them."""
    lab = C.base(tmp_path, close=(1,))
    if fallback:
        lab.config |= {"fallback": lab.decision("The reference planner is not available (4.5)."), "fallback_words": WORDS}
    c, given = checked(lab, ("H2",)), []
    A.main(["tests", *as_a_run(lab, monkeypatch, tmp_path / "out", sorted(A.results(c, ("H2",)).used)), "--families", "H2", "--blocks", "3"], constructed=True,
           more=(lambda res, c: given.append(c),))
    seen, = given
    assert {k[0] for k in seen.records} == {"naive", "oracle", "hindsight", "heuristic", "pto", "ppo"} and seen.closed.keys() == {1, 3} and seen.closed[3]
    assert not any(k[0] == "llm-A" for k in seen.missing) and (seen.records["oracle", W1, 0, None]["profit"] == 250.0) == fallback


def test_the_copy_under_the_first_closing_note_goes_the_same_way(tmp_path):
    lab = C.base(tmp_path, close=(1,))
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    c, given = R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), (1, 3)), []
    res = A.results(c, ("H2",))
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True, more=(lambda then, c: given.append((then.first, {k[0] for k in c.records})),))
    assert given == [(True, {"naive", "oracle", "hindsight", "heuristic", "pto", "ppo"})]


@pytest.mark.parametrize("closed, rows", [((1, 3), [("llm-A/S1-100-1/0/-", "0.200", "0.200")]), ((1,), [])])
def test_no_score_of_an_open_block_among_the_records_that_do_not_count(tmp_path, closed, rows):
    """llm-A finished its first episode in a run that then failed, and its retry counts. Block 3 is read beside H2's."""
    def twice(lab):
        run = lab.run("llm-A", W1, (0,), campaign="llm-v1")
        lab.events[-1]["data"]["exit"] = 1
        lab.retry(run)
        lab.run("llm-A", W1, (0,), campaign="llm-v1")
    lab = C.base(tmp_path, swap={("llm-A", W1, 0): twice}, close=closed)
    c = R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), (1, 3))
    assert [(r["episode"], r["NS"], r["NS_that_counts"]) for r in A.tables_of(A.results(c, ("H2",)), c)["records_not_used"]] == rows


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_the_program_gives_this_tasks_module_to_the_run(monkeypatch):
    """The module that runs is the one that the others import, so a refusal of theirs is one of its own."""
    given = []
    monkeypatch.setattr(A, "main", lambda *, more: given.append(more))
    runpy.run_module("analysis.confirm", run_name="__main__")
    assert given == [(D.add, P.add)]


def test_a_refusal_ends_the_program():
    ended = subprocess.run([sys.executable, "-m", "analysis.confirm", "checks", "--ledger", "none", "--runs", "none"], check=False, capture_output=True, text=True,
                           cwd=R.ROOT, env={k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")})
    assert (ended.returncode, ended.stderr.strip()) == (1, "refused: official records are read only by a run of kind analysis (10.3)")
